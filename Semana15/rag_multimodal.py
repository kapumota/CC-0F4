"""CC-0F4 Semana 15. RAG multimodal con evidencia citada sobre MS COCO val2017.

Sistema evaluado (consulta de texto -> imagen citada, galeria ligera de Semana 14)
  A0_recuperacion   OpenCLIP (embeddings de la Semana 14): responde con la imagen top-1.
  A1_rerank_vlm     OpenCLIP recupera k candidatas; un VLM (SmolVLM-256M) puntua cada una con
                    logits de los tokens validos Yes/No a la pregunta "la imagen corresponde a la descripcion?";
                    se responde y se cita la candidata de mayor puntuacion.

Contrato de trazas (mismo principio que la Semana 13)
  * cited_ids debe ser subconjunto de observed (lo que el sistema recupero) y contener la respuesta.
  * observed debe pertenecer a la coleccion; question_id no puede repetirse por arquitectura.
  * Una traza invalida vale 0 y se registra el motivo.

Notas de honestidad
  * Las consultas son captions humanas de COCO; el positivo es la imagen anotada. Otras imagenes pueden
    ser validas y no figurar en los qrels. Hay posible contaminacion (LAION-2B).
  * Citar la imagen correcta NO demuestra que el VLM haya usado esa evidencia de forma causal.
  * Disenio docente: no esta validado contra otro sistema ni contra jueces humanos.
No hay resultados simulados; las corridas se generan con el corpus real descargado.
"""
from __future__ import annotations

import argparse
import json
import platform
import re
from pathlib import Path

import numpy as np

from Semana14 import coco_real as cr
from Semana15 import textvqa_real as tv

BASE = Path(__file__).resolve().parent
RES = BASE / "resultados"
SEMILLA = 2026
K_DEFECTO = 2
MUESTRA_DEFECTO = 8
N_IMAGENES = 48
CAPTIONS_POR_IMAGEN = 5
DISPOSITIVO_EMBEDDINGS = "cpu"
ARQUITECTURAS = ("A0_recuperacion", "A1_rerank_vlm")
PROMPT_VERIFICADOR = ('Does this image match the description "{q}"? '
                      "Answer with Yes or No.")


# ----------------------------------------------------------------------------
# Reutilizacion ESTRICTA de los 48 originales y embeddings reales de Semana14
# ----------------------------------------------------------------------------
def cargar_base_ligera(n_imagenes: int = N_IMAGENES, captions: int = CAPTIONS_POR_IMAGEN,
                      dispositivo: str = DISPOSITIVO_EMBEDDINGS):
    """Solo lee datos/caches de Semana 14. Nunca descarga ni recalcula OpenCLIP."""
    from Semana14 import coco_ligero as cl

    corpus = cl.preparar(n_imagenes, captions, descargas=False)
    ruta = cl.RESULTS / f"n{n_imagenes}_c{captions}" / dispositivo / "openclip_embeddings.npz"
    if not ruta.is_file():
        raise FileNotFoundError(f"Falta cache real: {ruta}. Ejecuta primero Semana14.coco_ligero --evaluar.")
    with np.load(ruta, allow_pickle=False) as z:
        I, T = z["image_features"], z["text_features"]
        huella = cr._fingerprint(corpus, cr.MODEL, cr.PRETRAINED)
        if str(z["fingerprint"]) != huella:
            raise ValueError("Huella de embeddings distinta del corpus y checkpoint de Semana14")
        if (I.ndim != 2 or T.ndim != 2 or I.shape[0] != n_imagenes
                or T.shape[0] != len(corpus["texts"]) or I.shape[1] != T.shape[1]
                or not np.isfinite(I).all() or not np.isfinite(T).all()):
            raise ValueError("Cache de Semana14 con dimensiones o valores invalidos")
        if not (np.allclose(np.linalg.norm(I, axis=1), 1, atol=0.01)
                and np.allclose(np.linalg.norm(T, axis=1), 1, atol=0.01)):
            raise ValueError("Embeddings no normalizados; revisa la cache de Semana14")
    return corpus, I, T, huella, ruta


# ----------------------------------------------------------------------------
# Consultas y recuperacion (funciones puras)
# ----------------------------------------------------------------------------
def muestrear_consultas(corpus: dict, n: int, semilla: int = SEMILLA) -> list:
    """n imagenes distintas al azar y UNA caption por imagen. Se fija antes de ver resultados.

    Una caption por imagen evita consultas correlacionadas dentro de la muestra.
    """
    n_img = len(corpus["image_ids"])
    if not 1 <= n <= n_img:
        raise ValueError(f"muestra={n} fuera de [1, {n_img}]: no se recorta silenciosamente")
    rng = np.random.default_rng(semilla)
    imagenes = np.sort(rng.choice(n_img, size=n, replace=False))
    cuentas = np.bincount(corpus["cap_img"], minlength=n_img)
    out = []
    for i in imagenes:
        k = int(corpus["starts"][i]) + int(rng.integers(int(cuentas[i])))
        out.append({"caption_index": k, "caption_id": int(corpus["caption_ids"][k]),
                    "image_idx": int(i), "image_id": int(corpus["image_ids"][i]),
                    "query": corpus["texts"][k]})
    return out


def recuperar(q: np.ndarray, I: np.ndarray, k: int):
    """Top-k por similitud coseno (vectores unitarios). Empate exacto: gana el indice menor."""
    return cr.top_k_imagenes(q, I, k)


# ----------------------------------------------------------------------------
# Trazas y validacion
# ----------------------------------------------------------------------------
def generar_trazas(consultas: list, corpus: dict, I: np.ndarray, T: np.ndarray, k: int, scorer=None) -> list:
    """Produce las trazas A0 y (si hay scorer) A1 para cada consulta.

    scorer(texto_consulta, indice_imagen) -> float. Es un VLM real en `run`; en los tests es un
    objeto de prueba. Sin scorer solo se generan trazas A0.
    """
    if not 1 <= k <= len(corpus["image_ids"]):
        raise ValueError("k fuera del tamano de la galeria")
    trazas = []
    for c in consultas:
        idx, sims = recuperar(T[c["caption_index"]], I, k)
        observed = [{"id": str(corpus["image_ids"][int(j)]), "rank_recuperacion": r + 1,
                     "score_recuperacion": round(float(s), 6), "score_vlm": None}
                    for r, (j, s) in enumerate(zip(idx, sims))]
        base = {"question_id": str(c["caption_id"]), "query": c["query"]}
        trazas.append({**base, "architecture": ARQUITECTURAS[0],
                       "trace": {"answer": observed[0]["id"], "cited_ids": [observed[0]["id"]],
                                 "observed": [dict(o) for o in observed],
                                 "stop_reason": "RECUPERACION_TOP1", "model_calls": 0}})
        if scorer is None:
            continue
        obs1 = [dict(o) for o in observed]
        for o, j in zip(obs1, idx):
            o["score_vlm"] = round(float(scorer(c["query"], int(j))), 6)
        # Mayor puntuacion VLM; ante empate, mejor rango de recuperacion.
        mejor = max(obs1, key=lambda o: (o["score_vlm"], -o["rank_recuperacion"]))
        trazas.append({**base, "architecture": ARQUITECTURAS[1],
                       "trace": {"answer": mejor["id"], "cited_ids": [mejor["id"]], "observed": obs1,
                                 "stop_reason": "RERANK_VLM", "model_calls": len(obs1)}})
    return trazas


def validar_traza(t: dict, coleccion: set, vistos: set):
    """(valida, motivo). Una traza invalida no se corrige: vale 0."""
    try:
        tr = t["trace"]
        qid, arq = str(t["question_id"]), t["architecture"]
        ans = str(tr["answer"])
        cited = [str(x) for x in tr["cited_ids"]]
        observed = [str(o["id"]) for o in tr["observed"]]
    except (KeyError, TypeError):
        return False, "ESQUEMA_INVALIDO"
    if arq not in ARQUITECTURAS:
        return False, "ARQUITECTURA_DESCONOCIDA"
    if (arq, qid) in vistos:
        return False, "QUESTION_ID_REPETIDO"
    if not observed or any(o not in coleccion for o in observed):
        return False, "OBSERVADO_FUERA_DE_COLECCION"
    if not cited:
        return False, "SIN_CITA"
    if not set(cited) <= set(observed):
        return False, "CITA_NO_OBSERVADA"
    if ans not in cited:
        return False, "RESPUESTA_NO_CITADA"
    return True, ""


def evaluar_trazas(trazas: list, qrels: dict, coleccion: set, semilla: int = SEMILLA) -> dict:
    """qrels: question_id -> image_id positivo (str). Devuelve resumen por arquitectura y pareado A1-A0."""
    vistos, filas = set(), []
    for t in trazas:
        ok, motivo = validar_traza(t, coleccion, vistos)
        qid, arq = str(t.get("question_id")), t.get("architecture")
        gold = qrels.get(qid)
        grupo = gold if gold is not None else f"_sin_qrels_{qid}"  # unidad de remuestreo
        if ok and gold is None:
            ok, motivo = False, "QUESTION_ID_SIN_QRELS"
        if ok:
            vistos.add((arq, qid))
            tr = t["trace"]
            obs = [str(o["id"]) for o in tr["observed"]]
            filas.append({"architecture": arq, "question_id": qid, "gold": gold, "grupo": grupo, "valida": True, "motivo": "",
                          "acierto": int(str(tr["answer"]) == gold),
                          "cita_contiene_gold": int(gold in {str(x) for x in tr["cited_ids"]}),
                          "gold_en_observados": int(gold in obs),
                          "rango_gold_recuperacion": (obs.index(gold) + 1) if gold in obs else None,
                          "llamadas_modelo": int(tr.get("model_calls", 0))})
        else:
            filas.append({"architecture": arq, "question_id": qid, "gold": gold, "grupo": grupo, "valida": False, "motivo": motivo,
                          "acierto": 0, "cita_contiene_gold": 0, "gold_en_observados": 0,
                          "rango_gold_recuperacion": None, "llamadas_modelo": 0})
    por_arq = {a: [f for f in filas if f["architecture"] == a] for a in ARQUITECTURAS}
    out = {"n_trazas": len(filas), "arquitecturas": {}, "pareado_A1_menos_A0": None}
    for a, fs in por_arq.items():
        if not fs:
            continue
        grupos = [f["grupo"] for f in fs]  # unidad de remuestreo: imagen positiva
        d = {"n": len(fs), "validas": sum(f["valida"] for f in fs),
             "tasa_validas": sum(f["valida"] for f in fs) / len(fs),
             "motivos_invalidez": _contar(f["motivo"] for f in fs if not f["valida"])}
        for m in ("acierto", "cita_contiene_gold", "gold_en_observados"):
            d[m] = tv._ic_por_imagen([f[m] for f in fs], grupos, seed=semilla)
        d["llamadas_modelo_por_consulta"] = float(np.mean([f["llamadas_modelo"] for f in fs]))
        out["arquitecturas"][a] = d
    a0 = {f["question_id"]: f for f in por_arq[ARQUITECTURAS[0]]}
    a1 = {f["question_id"]: f for f in por_arq[ARQUITECTURAS[1]]}
    comunes = sorted(set(a0) & set(a1))
    if comunes:
        dif = [a1[q]["acierto"] - a0[q]["acierto"] for q in comunes]
        pareado = tv._ic_por_imagen(dif, [a0[q]["grupo"] for q in comunes], seed=semilla)
        pareado.update({"n": len(comunes), "rescatadas": int(sum(x > 0 for x in dif)),
                        "rotas": int(sum(x < 0 for x in dif)), "igual": int(sum(x == 0 for x in dif))})
        out["pareado_A1_menos_A0"] = pareado
    return out, filas


def _contar(it) -> dict:
    out = {}
    for x in it:
        out[x] = out.get(x, 0) + 1
    return out


def tabla_pareada(filas: list):
    """DataFrame por consulta con A0 y A1 lado a lado (para el laboratorio)."""
    import pandas as pd
    df = pd.DataFrame(filas)
    a = df[df.architecture == ARQUITECTURAS[0]].set_index("question_id")
    b = df[df.architecture == ARQUITECTURAS[1]].set_index("question_id")
    t = a[["gold", "acierto", "rango_gold_recuperacion"]].rename(columns={"acierto": "acierto_A0"}) \
        .join(b[["acierto"]].rename(columns={"acierto": "acierto_A1"}), how="inner")
    t["estado"] = np.select([(t.acierto_A0 == 0) & (t.acierto_A1 == 1), (t.acierto_A0 == 1) & (t.acierto_A1 == 0)],
                            ["rescatada", "rota"], default="igual")
    return t.reset_index()


# ----------------------------------------------------------------------------
# Verificador VLM real
# ----------------------------------------------------------------------------
def _abrir_vlm(device: str):
    import torch
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Se pidio CUDA pero el contenedor no dispone de GPU; utiliza --device cpu")
    proc, model = tv._cargar_modelo(torch, device)
    return torch, proc, model, device


def crear_verificador(corpus: dict, device: str = "cpu"):
    """Un forward del VLM por imagen. Nunca se usan prefijos de tokens incompletos."""
    from PIL import Image
    torch, proc, model, dev = _abrir_vlm(device)
    tok = proc.tokenizer

    def ids_validos(palabra):
        # Una alternativa de varios tokens NO puede puntuarse mirando solo el primero.
        validos = set()
        for variante in (palabra, palabra.lower(), " " + palabra, " " + palabra.lower()):
            ids = tok.encode(variante, add_special_tokens=False)
            if len(ids) == 1 and tok.decode(ids).strip().lower() == palabra.lower():
                validos.add(int(ids[0]))
        return sorted(validos)

    si, no = ids_validos("Yes"), ids_validos("No")
    if not si or not no or set(si) & set(no):
        raise RuntimeError("SmolVLM: no hay tokens completos y disjuntos Yes/No. No se inventa un score.")
    revision = str(getattr(model.config, "_commit_hash", None) or "NO_DECLARADA")

    def scorer(texto: str, idx_imagen: int) -> float:
        with Image.open(corpus["paths"][idx_imagen]) as im:
            imagen = im.convert("RGB")
        msgs = [{"role": "user", "content": [{"type": "image", "image": imagen},
                                                {"type": "text", "text": PROMPT_VERIFICADOR.format(q=texto)}]}]
        inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True,
                                       return_dict=True, return_tensors="pt").to(dev)
        with torch.inference_mode():
            logits = model(**inp).logits[0, -1].float()
        return float((torch.logsumexp(logits[si], 0) - torch.logsumexp(logits[no], 0)).item())

    return scorer, revision


def generar_respuesta(corpus: dict, texto: str, image_id: str, device: str = "cpu") -> dict:
    """Generacion libre real sobre UNA imagen observada; demostracion, NO metrica de A1."""
    from PIL import Image
    torch, proc, model, dev = _abrir_vlm(device)
    ids = {str(i): k for k, i in enumerate(corpus["image_ids"])}
    if str(image_id) not in ids:
        raise ValueError("No se puede generar con una imagen fuera de la coleccion")
    with Image.open(corpus["paths"][ids[str(image_id)]]) as im:
        imagen = im.convert("RGB")
    prompt = ("Describe in one short sentence what is visible in this image, "
              "relevant to the following search description. Do not invent details. "
              f"Search description: {texto}")
    mensajes = [{"role": "user", "content": [{"type": "image", "image": imagen},
                                                  {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(mensajes, add_generation_prompt=True, tokenize=True,
                                   return_dict=True, return_tensors="pt").to(dev)
    with torch.inference_mode():
        output = model.generate(**inp, do_sample=False, max_new_tokens=40)
    # Eliminar el prompt, que los modelos decoder-only devuelven junto con el texto.
    tokens = output[:, inp["input_ids"].shape[1]:]
    respuesta = proc.batch_decode(tokens, skip_special_tokens=True)[0].strip()
    if not respuesta:
        raise RuntimeError("El VLM no genero texto: no se crea una respuesta ficticia")
    return {"consulta": texto, "respuesta_generada": respuesta, "cited_ids": [str(image_id)],
            "image_id": str(image_id), "modelo": tv.MODEL, "generacion": "real_una_imagen",
            "advertencia": "La cita es trazable; la fidelidad de la descripcion necesita revision humana."}


# ----------------------------------------------------------------------------
# Corrida y resumen
# ----------------------------------------------------------------------------
def _meta(modo, n, k, semilla, huella, revision, arquitecturas, dispositivo, origen):
    return {"modo": modo, "n_objetivo": n, "k": k, "semilla": semilla,
            "huella_embeddings": huella, "ruta_embeddings": str(origen),
            "n_imagenes": N_IMAGENES, "captions_por_imagen": CAPTIONS_POR_IMAGEN,
            "modelo_recuperacion": f"{cr.MODEL}/{cr.PRETRAINED}", "modelo_vlm": tv.MODEL if len(arquitecturas) > 1 else None,
            "prompt_verificador": PROMPT_VERIFICADOR if len(arquitecturas) > 1 else None,
            "model_revision": revision, "device_vlm": dispositivo,
            "arquitecturas": list(arquitecturas), "python": platform.python_version(),
            "limite": "COCO 48; no benchmark oficial ni prueba de fidelidad causal"}


def _leer_trazas(path: Path) -> list:
    trazas = []
    if not path.exists():
        return trazas
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            trazas.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise ValueError(f"JSONL incompleto en linea {n}: no se omite silenciosamente") from e
    return trazas


def run(muestra: int = MUESTRA_DEFECTO, k: int = K_DEFECTO, semilla: int = SEMILLA,
        piloto: int = 0, device: str = "cpu", solo_a0: bool = False) -> Path:
    corpus, I, T, huella, cache = cargar_base_ligera()
    n = piloto or muestra
    if not 1 <= n <= len(corpus["image_ids"]):
        raise ValueError("La muestra debe estar entre 1 y 48; no se permite truncamiento silencioso")
    if not 1 <= k <= len(corpus["image_ids"]):
        raise ValueError("k fuera del numero de imagenes")
    modo = (f"PILOTO{n}_no_reportar" if piloto else f"muestra{n}_k{k}_semilla{semilla}")
    if solo_a0:
        modo = "a0_" + modo
    consultas = muestrear_consultas(corpus, n, semilla)
    # Solo el modo completo descarga el VLM; A0 usa datos originales y embeddings locales.
    if solo_a0:
        scorer, revision = None, "NO_APLICA"
    else:
        scorer, revision = crear_verificador(corpus, device=device)
    arqs = ARQUITECTURAS[:1] if solo_a0 else ARQUITECTURAS
    meta = _meta(modo, n, k, semilla, huella, revision, arqs, device, cache)
    RES.mkdir(parents=True, exist_ok=True)
    path, meta_path = RES / f"rag_{modo}.jsonl", RES / f"rag_{modo}.meta.json"
    if meta_path.exists():
        previa = json.loads(meta_path.read_text(encoding="utf-8"))
        # No se mezcla una ejecucion con otra configuracion o dispositivo.
        claves = ("n_objetivo", "k", "semilla", "huella_embeddings", "modelo_vlm", "prompt_verificador",
                  "model_revision", "device_vlm", "arquitecturas")
        if any(previa.get(c) != meta.get(c) for c in claves):
            raise ValueError(f"Ya existe {meta_path.name} con otra configuracion. Utiliza otro modo o conserva la corrida.")
    else:
        if path.exists():
            raise ValueError("Hay trazas sin manifiesto: se rechaza mezclar corridas")
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    existentes = _leer_trazas(path)
    pares = [(str(t.get("question_id")), t.get("architecture")) for t in existentes]
    if len(pares) != len(set(pares)):
        raise ValueError("La corrida contiene trazas duplicadas: no se agregan otras")
    hechas = set(pares)
    esperados = {(str(c["caption_id"]), a) for c in consultas for a in arqs}
    if not hechas <= esperados:
        raise ValueError("La corrida contiene consultas o arquitecturas ajenas a esta seleccion")
    with path.open("a", encoding="utf-8") as fp:
        for pos, c in enumerate(consultas, 1):
            qid = str(c["caption_id"])
            if all((qid, a) in hechas for a in arqs):
                continue
            for tr in generar_trazas([c], corpus, I, T, k, scorer):
                par = (qid, tr["architecture"])
                if par not in hechas:
                    fp.write(json.dumps(tr, ensure_ascii=False) + "\n")
                    fp.flush()
                    hechas.add(par)
            print("Consulta", pos, "de", n, "terminada")
    print("Archivo:", path, "| consultas:", n, "| VLM:", "no" if solo_a0 else "si")
    return path


def resumir(path) -> dict:
    path = Path(path)
    if "PILOTO" in path.name:
        raise ValueError("Un PILOTO es diagnostico y no se reporta como resultado.")
    meta_path = path.with_name(path.name.replace(".jsonl", ".meta.json"))
    if not meta_path.exists():
        raise ValueError("Falta el manifiesto de la corrida. No se publican resultados sin configuracion.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    trazas = _leer_trazas(path)
    arqs = meta.get("arquitecturas", ARQUITECTURAS)
    if not arqs or any(a not in ARQUITECTURAS for a in arqs):
        raise ValueError("Arquitecturas no reconocidas")
    # Un archivo con 2*n lineas no implica completitud si las ids estan repetidas.
    pares = [(str(t.get("question_id")), t.get("architecture")) for t in trazas]
    if len(pares) != len(set(pares)):
        raise ValueError("Trazas duplicadas en el archivo")
    por_arq = {a: {qid for qid, b in pares if b == a} for a in arqs}
    if any(len(v) != meta["n_objetivo"] for v in por_arq.values()) or len(trazas) != meta["n_objetivo"] * len(arqs):
        raise ValueError("Corrida incompleta: faltan trazas de alguna arquitectura")
    corpus, _, _, huella, _ = cargar_base_ligera()
    if meta.get("huella_embeddings") is not None and meta["huella_embeddings"] != huella:
        raise ValueError("La huella del corpus difiere de la corrida guardada")
    consultas = muestrear_consultas(corpus, meta["n_objetivo"], meta["semilla"])
    qids = {str(c["caption_id"]) for c in consultas}
    if any(ids != qids for ids in por_arq.values()):
        raise ValueError("Las consultas registradas no coinciden con la semilla y seleccion")
    qrels = {str(corpus["caption_ids"][k]): str(corpus["image_ids"][int(corpus["cap_img"][k])])
             for k in range(len(corpus["caption_ids"]))}
    resumen, filas = evaluar_trazas(trazas, qrels, {str(i) for i in corpus["image_ids"]}, meta["semilla"])
    resumen = {"archivo": path.name, "k": meta["k"], "n_consultas": meta["n_objetivo"],
               "configuracion": meta, **resumen,
               "limites": ["Corpus real de 48 imagenes; no es COCO 5K.",
                           "Muestra pequena: IC95 exploratorios, no evidencia de superioridad estadistica.",
                           "Una cita valida no prueba fidelidad ni causalidad."]}
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"resumen_{path.stem}.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    import pandas as pd
    pd.DataFrame(filas).to_csv(RES / f"trazas_evaluadas_{path.stem}.csv", index=False)
    return resumen


def archivo_resultados() -> Path:
    # Se prefieren las corridas con VLM; se omiten pilotos.
    ms = sorted(RES.glob("rag_muestra*_k*_semilla*.jsonl"),
                key=lambda p: p.stat().st_mtime)
    if not ms:
        ms = sorted(RES.glob("rag_a0_muestra*_k*_semilla*.jsonl"),
                    key=lambda p: p.stat().st_mtime)
    if not ms:
        raise FileNotFoundError("No hay corrida declarada. Ejecuta --evaluar; los pilotos no cuentan.")
    return ms[-1]


def demostrar(path=None, device: str = "cpu") -> Path:
    """Genera una sola respuesta sobre una imagen recuperada y previamente observada."""
    ruta = Path(path) if path is not None else archivo_resultados()
    rep = resumir(ruta)  # valida completitud y huella antes de generar
    trazas = _leer_trazas(ruta)
    a1 = next((t for t in trazas if t.get("architecture") == ARQUITECTURAS[1]), None)
    if a1 is None:
        raise ValueError("La demostracion requiere una corrida A1 con el VLM, no solo A0")
    corpus, _, _, _, _ = cargar_base_ligera()
    elegido = str(a1["trace"]["answer"])
    observados = {str(o["id"]) for o in a1["trace"]["observed"]}
    if elegido not in observados:
        raise ValueError("No se puede generar desde una imagen no observada")
    salida = generar_respuesta(corpus, a1["query"], elegido, device)
    salida["corrida"] = ruta.name
    salida["question_id"] = a1["question_id"]
    destino = RES / f"demostracion_{ruta.stem}.json"
    destino.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    return destino


def mostrar_consulta(corpus: dict, traza: dict, gold_image_id: int | str):
    """Galeria de las imagenes observadas por una traza, con puntajes y la positiva en verde."""
    pos = {str(i): k for k, i in enumerate(corpus["image_ids"])}
    obs = traza["trace"]["observed"]
    titulos = []
    for o in obs:
        t = f"#{o['rank_recuperacion']} clip={o['score_recuperacion']:.3f}"
        if o.get("score_vlm") is not None:
            t += f"\nvlm={o['score_vlm']:.2f}"
        if o["id"] in traza["trace"]["cited_ids"]:
            t += "\nCITADA"
        titulos.append(t)
    print("Consulta:", traza["query"])
    cr.galeria(corpus, [pos[o["id"]] for o in obs], titulos, resaltar=pos[str(gold_image_id)])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--evaluar", action="store_true")
    g.add_argument("--resumir", nargs="?", const="auto", metavar="ARCHIVO")
    g.add_argument("--demostrar", nargs="?", const="auto", metavar="ARCHIVO")
    p.add_argument("--muestra", type=int, default=MUESTRA_DEFECTO)
    p.add_argument("--piloto", type=int, default=0, help="N consultas reales; no reportable")
    p.add_argument("--k", type=int, default=K_DEFECTO)
    p.add_argument("--semilla", type=int, default=SEMILLA)
    p.add_argument("--device", choices=("cpu", "cuda", "auto"), default="cpu")
    p.add_argument("--solo-a0", action="store_true", help="reutiliza OpenCLIP sin descargar SmolVLM")
    a = p.parse_args()
    if a.evaluar:
        print(run(a.muestra, a.k, a.semilla, a.piloto, a.device, a.solo_a0))
    elif a.demostrar is not None:
        ruta = None if a.demostrar == "auto" else a.demostrar
        print("Demostracion real guardada:", demostrar(ruta, a.device))
    else:
        ruta = archivo_resultados() if a.resumir == "auto" else a.resumir
        print(json.dumps(resumir(ruta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
