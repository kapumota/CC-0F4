"""CC-0F4 Semana 15. TextVQA validation real, VLM con imagen sola frente a imagen + evidencia OCR.

Condiciones
  imagen            pregunta + imagen
  ocr_recuperado    pregunta + imagen + unidades OCR seleccionadas por solapamiento lexico
  ocr_completo      (opcional) pregunta + imagen + OCR completo con tope

Notas de honestidad (esta es la Parte B; la Parte A esta en rag_multimodal.py)
  * La 'recuperacion' es lexica y acotada a la imagen; NO es RAG abierto.
  * Si ninguna unidad OCR solapa con la pregunta se devuelve el inicio del OCR y se marca fallback.
  * La precision VQA aqui sigue el promedio leave-one-out de 10 anotadores; la normalizacion
    replica el evaluador estandar salvo su tabla de contracciones.
No hay datos ni resultados precalculados.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import re
import shutil
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "datos"
MANIFEST = DATA / "validacion.jsonl"
IMAGE_DIR = DATA / "imagenes"
RES = BASE / "resultados"
OCR_CACHE = DATA / "ocr_tesseract"
MODEL = "HuggingFaceTB/SmolVLM-256M-Instruct"
N_PREGUNTAS = 5000
SEMILLA = 2026
CONDICIONES = ("imagen", "ocr_recuperado", "ocr_completo")
CONDICIONES_DEFECTO = ("imagen", "ocr_recuperado")


# ----------------------------------------------------------------------------
# Datos
# ----------------------------------------------------------------------------
def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare() -> list:
    try:
        from datasets import load_dataset
    except ImportError as e:
        raise RuntimeError("Instalar datasets. No hay muestras sinteticas de sustitucion.") from e
    ds = load_dataset("facebook/textvqa", split="validation")
    if len(ds) != N_PREGUNTAS:
        raise ValueError(f"Se esperan {N_PREGUNTAS} preguntas oficiales, hay {len(ds)}")
    tiene_ocr = "ocr_tokens" in ds.column_names
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    sha_por_archivo, rows = {}, []
    for item in ds:
        iid, qid = str(item["image_id"]), str(item["question_id"])
        p = IMAGE_DIR / f"{iid}.jpg"
        if not p.is_file():
            item["image"].convert("RGB").save(p, quality=95)
        if p.name not in sha_por_archivo:
            sha_por_archivo[p.name] = _sha256(p)
        rows.append({"image_id": iid, "question_id": qid, "question": item["question"],
                     "answers": [str(a) for a in item["answers"]], "image_file": p.name,
                     "sha256": sha_por_archivo[p.name],
                     "ocr_tokens": [str(t) for t in item["ocr_tokens"]] if tiene_ocr else None})
    MANIFEST.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return check()


def check(deep: bool = False) -> list:
    if not MANIFEST.exists():
        raise FileNotFoundError("TextVQA sin preparar. Ejecutar --preparar fuera de clase.")
    rows = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8").splitlines()]
    if len(rows) != N_PREGUNTAS or len({r["question_id"] for r in rows}) != N_PREGUNTAS:
        raise ValueError("Faltan preguntas oficiales")
    if not all(r["answers"] and r["question"].strip() for r in rows):
        raise ValueError("Datos incompletos")
    visto = {}
    for r in rows:
        visto.setdefault(r["image_file"], r["sha256"])
    for fn, sha in visto.items():
        p = IMAGE_DIR / fn
        if not p.is_file():
            raise ValueError(f"Imagen ausente: {fn}")
        if deep and _sha256(p) != sha:
            raise ValueError(f"Imagen no verificada: {fn}")
    return rows


# ----------------------------------------------------------------------------
# Metrica VQA
# ----------------------------------------------------------------------------
_NUM = {"none": "0", "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
_ART = {"a", "an", "the"}
_PUNCT = [";", "/", "[", "]", '"', "{", "}", "(", ")", "=", "+", "\\", "_", "-", ">", "<", "@", "`", ",", "?", "!"]
_PERIOD = re.compile(r"(?!<=\d)(\.)(?!\d)")
_COMMA = re.compile(r"(\d)(,)(\d)")


def normaliza(s) -> str:
    t = str(s).replace("\n", " ").replace("\t", " ").strip().lower()
    out = t
    for p in _PUNCT:
        if (p + " " in t or " " + p in t) or re.search(_COMMA, t):
            out = out.replace(p, "")
        else:
            out = out.replace(p, " ")
    out = _PERIOD.sub("", out)
    toks = [_NUM.get(w, w) for w in out.split()]
    return " ".join(w for w in toks if w not in _ART)


def vqa_accuracy(pred, answers) -> float:
    """Promedio leave-one-out: para cada anotador omitido, min(#coincidencias entre los demas / 3, 1)."""
    p = normaliza(pred)
    gts = [normaliza(a) for a in answers]
    if len(gts) < 2:
        return float(p in gts)
    accs = []
    for i in range(len(gts)):
        otros = gts[:i] + gts[i + 1:]
        accs.append(min(1.0, sum(g == p for g in otros) / 3.0))
    return sum(accs) / len(accs)


# ----------------------------------------------------------------------------
# Evidencia OCR
# ----------------------------------------------------------------------------
_STOP = {"what", "which", "where", "who", "how", "does", "do", "the", "a", "an", "is", "are", "of", "on", "in",
         "to", "and", "this", "that", "can", "you", "read", "it", "its", "there", "written", "say", "says"}


@lru_cache(maxsize=1)
def tesseract_version() -> str:
    if not shutil.which("tesseract"):
        raise RuntimeError("El binario tesseract no existe dentro de Docker")
    import pytesseract
    return str(pytesseract.get_tesseract_version())


def unidades_ocr(row: dict, fuente: str) -> list:
    if fuente == "oficial":
        if row.get("ocr_tokens") is None:
            raise RuntimeError("facebook/textvqa no tiene ocr_tokens; usar OCR Tesseract real")
        return [str(t).strip() for t in row["ocr_tokens"] if t and str(t).strip()]
    if fuente != "tesseract":
        raise ValueError("Fuente OCR desconocida")
    # Cache por imagen, contenido y version del extractor. Evita OCR repetido
    # cuando varias preguntas reales comparten una imagen.
    version = tesseract_version()
    key = str(row["image_id"])
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", key):
        raise ValueError("image_id incompatible con archivo de cache")
    archivo = OCR_CACHE / f"{key}.json"
    if archivo.is_file():
        c = json.loads(archivo.read_text(encoding="utf-8"))
        if c.get("image_sha256") == row["sha256"] and c.get("tesseract_version") == version:
            return c["unidades"]
    import pytesseract
    from PIL import Image
    with Image.open(IMAGE_DIR / row["image_file"]) as im:
        texto = pytesseract.image_to_string(im.convert("RGB"), lang="eng")
    unidades = [ln.strip() for ln in texto.splitlines() if ln.strip()]
    OCR_CACHE.mkdir(parents=True, exist_ok=True)
    temp = archivo.with_suffix(".json.tmp")
    temp.write_text(json.dumps({"image_sha256": row["sha256"],
                                "tesseract_version": version,
                                "unidades": unidades}, ensure_ascii=False), encoding="utf-8")
    temp.replace(archivo)
    return unidades


def recuperar_evidencia(pregunta: str, unidades: list, top_k: int = 4) -> tuple:
    """Solapamiento lexico (Jaccard) entre terminos de la pregunta y cada unidad OCR.

    Devuelve (evidencia, fallback). fallback=True indica que nada solapo y se devolvio el inicio del OCR,
    es decir, que NO hubo recuperacion para esa pregunta.
    """
    q = {t for t in re.findall(r"[a-z0-9]+", pregunta.lower()) if t not in _STOP}
    puntuadas = []
    for i, u in enumerate(unidades):
        terms = set(re.findall(r"[a-z0-9]+", u.lower()))
        hit = len(q & terms)
        if hit:
            puntuadas.append((hit / max(len(q | terms), 1), i, u))
    puntuadas.sort(key=lambda x: (-x[0], x[1]))
    if puntuadas:
        return [{"unidad_id": i, "puntaje": round(s, 5), "texto": u} for s, i, u in puntuadas[:top_k]], False
    return [{"unidad_id": i, "puntaje": 0.0, "texto": u} for i, u in enumerate(unidades[:top_k])], True


def ocr_contiene_respuesta(unidades: list, answers: list) -> bool:
    """Cota superior diagnostica: alguna respuesta humana aparece en el OCR (como secuencia de tokens)."""
    texto = " " + normaliza(" ".join(unidades)) + " "
    return any(g and (" " + g + " ") in texto for g in {normaliza(a) for a in answers})


# ----------------------------------------------------------------------------
# Evaluacion con VLM real
# ----------------------------------------------------------------------------
def _cargar_modelo(torch, device):
    from transformers import AutoProcessor
    # La tarjeta de SmolVLM usa AutoModelForMultimodalLM en versiones recientes.
    try:
        from transformers import AutoModelForMultimodalLM as Auto
    except ImportError:
        try:
            from transformers import AutoModelForImageTextToText as Auto
        except ImportError:
            from transformers import AutoModelForVision2Seq as Auto
    proc = AutoProcessor.from_pretrained(MODEL)
    tipo = torch.float16 if device == "cuda" else torch.float32
    try:
        model = Auto.from_pretrained(MODEL, dtype=tipo)
    except TypeError:
        model = Auto.from_pretrained(MODEL, torch_dtype=tipo)
    return proc, model.to(device).eval()


def _prompt(cond: str, pregunta: str, contexto: str) -> str:
    base = "Answer the question using the image."
    if cond == "imagen":
        return f"{base} Question: {pregunta}. Answer briefly."
    return f"{base} OCR evidence (possibly imperfect): {contexto}. Question: {pregunta}. Answer briefly."


def _meta(modo, condiciones, ocr, top_k, n):
    import transformers
    import torch
    return {"modo": modo, "modelo": MODEL, "condiciones": list(condiciones), "ocr": ocr, "top_k": top_k, "n_objetivo": n,
            "source_manifest_sha256": _sha256(MANIFEST),
            "ocr_version": tesseract_version() if ocr == "tesseract" else "campo_dataset",
            "python": platform.python_version(), "torch": torch.__version__, "transformers": transformers.__version__,
            "dispositivo": "cuda" if torch.cuda.is_available() else "cpu",
            "generacion": {"do_sample": False, "max_new_tokens": 32}}


def run(piloto: int = 0, muestra: int = 0, semilla: int = SEMILLA, condiciones=CONDICIONES_DEFECTO,
        ocr: str = "tesseract", top_k: int | None = None) -> Path:
    rows = check()
    if "imagen" not in condiciones or any(c not in CONDICIONES for c in condiciones):
        raise ValueError(f"Condiciones validas {CONDICIONES}; 'imagen' es obligatoria")
    if ocr == "tesseract" and not shutil.which("tesseract"):
        raise RuntimeError("Falta el ejecutable tesseract en Docker. Instalar tesseract-ocr antes del laboratorio; no generar OCR simulado.")
    if ocr == "oficial" and any(r.get("ocr_tokens") is None for r in rows):
        raise RuntimeError("facebook/textvqa no incluye ocr_tokens. Usar --ocr tesseract con binario real.")
    top_k = top_k or (10 if ocr == "oficial" else 4)
    if muestra:
        elegidas = sorted(random.Random(semilla).sample(range(len(rows)), min(muestra, len(rows))))
        modo = f"muestra{len(elegidas)}_semilla{semilla}"
    elif piloto:
        elegidas, modo = list(range(min(piloto, len(rows)))), f"PILOTO{piloto}_no_reportar"
    else:
        elegidas, modo = list(range(len(rows))), "completo"
    try:
        import torch
        from PIL import Image
    except ImportError as e:
        raise RuntimeError("Falta torch/transformers/pillow. No hay fallback ficticio.") from e
    RES.mkdir(exist_ok=True)
    path, meta_path = RES / f"textvqa_{modo}.jsonl", RES / f"textvqa_{modo}.meta.json"
    meta = _meta(modo, condiciones, ocr, top_k, len(elegidas))
    if meta_path.exists():
        previa = json.loads(meta_path.read_text(encoding="utf-8"))
        if any(previa.get(k) != meta.get(k) for k in ("modelo", "condiciones", "ocr", "top_k", "n_objetivo", "source_manifest_sha256", "ocr_version")):
            raise ValueError(f"Ya existe {meta_path.name} con otra configuracion. Borrar los resultados o cambiar de modo.")
    hechas = {json.loads(l)["question_id"] for l in path.read_text(encoding="utf-8").splitlines()} if path.exists() else set()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    proc, model = _cargar_modelo(torch, device)
    revision = str(getattr(model.config, "_commit_hash", None) or "NO_DECLARADA")
    meta["model_revision"] = revision
    if meta_path.exists():
        anterior = json.loads(meta_path.read_text(encoding="utf-8"))
        if anterior.get("model_revision") != revision:
            raise ValueError("Revision del modelo distinta respecto de una corrida anterior")
    # Solo tras cargar el modelo se registra el manifiesto de una corrida nueva.
    if not meta_path.exists():
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    with path.open("a", encoding="utf-8") as fp:
        for n, ix in enumerate(elegidas, 1):
            row = rows[ix]
            if row["question_id"] in hechas:
                continue
            unidades = unidades_ocr(row, ocr)
            evid, fallback = recuperar_evidencia(row["question"], unidades, top_k)
            ctx_rec = "; ".join(e["texto"] for e in evid)
            ctx_all = "; ".join(unidades[:60])
            salida = {"question_id": row["question_id"], "image_id": row["image_id"], "ocr_fuente": ocr,
                      "n_unidades_ocr": len(unidades), "fallback_recuperacion": fallback,
                      "ocr_contiene_respuesta": ocr_contiene_respuesta(unidades, row["answers"]),
                      "evidencia": evid}
            with Image.open(IMAGE_DIR / row["image_file"]) as im:
                image = im.convert("RGB")
            for cond in condiciones:
                ctx = ctx_rec if cond == "ocr_recuperado" else ctx_all
                msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": _prompt(cond, row["question"], ctx)}]}]
                # API documentada en la tarjeta actual de SmolVLM.
                msgs[0]["content"][0] = {"type": "image", "image": image}
                inp = proc.apply_chat_template(msgs, add_generation_prompt=True,
                                               tokenize=True, return_dict=True,
                                               return_tensors="pt").to(device)
                with torch.inference_mode():
                    gen = model.generate(**inp, max_new_tokens=32, do_sample=False)
                pred = proc.decode(gen[0][inp["input_ids"].shape[1]:], skip_special_tokens=True).strip()
                salida[f"pred_{cond}"] = pred
                salida[f"acc_{cond}"] = vqa_accuracy(pred, row["answers"])
            fp.write(json.dumps(salida, ensure_ascii=False) + "\n")
            fp.flush()
            if n % 50 == 0:
                print("Procesadas", n, "de", len(elegidas))
    print("Archivo:", path, "| modo:", modo)
    return path


# ----------------------------------------------------------------------------
# Resumen con incertidumbre (bootstrap por imagen)
# ----------------------------------------------------------------------------
def _ic_por_imagen(valores, imagenes, draws: int = 2000, seed: int = SEMILLA) -> dict:
    import numpy as np
    v = np.asarray(valores, dtype=float)
    _, g = np.unique(np.asarray(imagenes), return_inverse=True)
    n = g.max() + 1
    s = np.bincount(g, weights=v, minlength=n)
    c = np.bincount(g, minlength=n).astype(float)
    rng = np.random.default_rng(seed)
    est = np.empty(draws)
    for a in range(0, draws, 250):
        m = min(250, draws - a)
        idx = rng.integers(0, n, size=(m, n))
        est[a:a + m] = s[idx].sum(axis=1) / c[idx].sum(axis=1)
    lo, hi = np.quantile(est, [0.025, 0.975])
    return {"media": float(v.mean()), "ic95": [float(lo), float(hi)]}


def resumir(path) -> dict:
    import pandas as pd
    path = Path(path)
    if "PILOTO" in path.name:
        raise ValueError("Un PILOTO es diagnostico y no se reporta como resultado.")
    meta_path = path.with_name(path.name.replace(".jsonl", ".meta.json"))
    if not meta_path.exists():
        raise ValueError("Falta el manifiesto de la corrida. No se publican resultados sin configuracion.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    df = pd.read_json(path, lines=True)
    if df.empty or "question_id" not in df:
        raise ValueError("No hay resultados por pregunta evaluables")
    if len(df) != meta["n_objetivo"] or df["question_id"].astype(str).nunique() != len(df):
        raise ValueError("Corrida incompleta o con IDs repetidos: no se calcula el resumen.")
    conds = [c[4:] for c in df.columns if c.startswith("acc_")]
    if set(conds) != set(meta["condiciones"]):
        raise ValueError("Condiciones de salida distintas al manifiesto.")
    img = df["image_id"].astype(str)
    out = {"archivo": path.name, "n": int(len(df)), "n_imagenes": int(img.nunique()),
           "completo": bool(len(df) == N_PREGUNTAS), "condiciones": {}, "pareado_contra_imagen": {}}
    for c in conds:
        out["condiciones"][c] = _ic_por_imagen(df[f"acc_{c}"], img)
    for c in conds:
        if c == "imagen":
            continue
        d = df[f"acc_{c}"] - df["acc_imagen"]
        out["pareado_contra_imagen"][c] = {**_ic_por_imagen(d, img), "mejoran": int((d > 0).sum()),
                                           "empeoran": int((d < 0).sum()), "igual": int((d == 0).sum())}
    if "ocr_recuperado" in conds:
        out["fallback_recuperacion"] = float(df["fallback_recuperacion"].mean())
        for flag, etiqueta in ((True, "ocr_contiene_respuesta"), (False, "ocr_no_contiene_respuesta")):
            sub = df[df["ocr_contiene_respuesta"] == flag]
            if len(sub):
                out[etiqueta] = {"n": int(len(sub)), **{c: float(sub[f"acc_{c}"].mean()) for c in conds}}
    RES.mkdir(exist_ok=True)
    (RES / f"resumen_{path.stem}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def archivo_resultados() -> Path:
    """Prefiere la evaluacion completa; si no, la muestra aleatoria declarada mas grande. Nunca un PILOTO."""
    c = RES / "textvqa_completo.jsonl"
    if c.exists():
        return c
    ms = sorted(RES.glob("textvqa_muestra*_semilla*.jsonl"), key=lambda p: int(re.search(r"muestra(\d+)", p.name).group(1)))
    if ms:
        return ms[-1]
    raise FileNotFoundError("No hay evaluacion completa ni muestra declarada. El docente debe ejecutar --evaluar. Un PILOTO no vale.")


def abrir_foto(image_file: str, ancho: int = 420):
    from IPython.display import display
    from PIL import Image
    with Image.open(IMAGE_DIR / image_file) as im:
        display(im.convert("RGB").resize((ancho, int(im.height * ancho / im.width))))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--preparar", action="store_true")
    g.add_argument("--comprobar", action="store_true")
    g.add_argument("--evaluar", action="store_true")
    g.add_argument("--resumir", nargs="?", const="auto", metavar="ARCHIVO")
    p.add_argument("--profundo", action="store_true")
    p.add_argument("--piloto", type=int, default=0, help="primeras N preguntas; diagnostico, no reportar")
    p.add_argument("--muestra", type=int, default=0, help="muestra aleatoria reproducible de N preguntas (declarada)")
    p.add_argument("--semilla", type=int, default=SEMILLA)
    p.add_argument("--condiciones", default=",".join(CONDICIONES_DEFECTO))
    p.add_argument("--ocr", choices=["oficial", "tesseract"], default="tesseract")
    p.add_argument("--top-k", type=int, default=None)
    a = p.parse_args()
    if a.preparar:
        prepare()
        print("TextVQA real listo")
    elif a.comprobar:
        print("Preguntas verificadas:", len(check(deep=a.profundo)))
    elif a.evaluar:
        run(a.piloto, a.muestra, a.semilla, tuple(a.condiciones.split(",")), a.ocr, a.top_k)
    else:
        ruta = archivo_resultados() if a.resumir == "auto" else a.resumir
        print(json.dumps(resumir(ruta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
