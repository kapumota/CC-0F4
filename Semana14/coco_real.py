"""CC-0F4 Semana 14. Recuperacion texto-imagen con OpenCLIP sobre MS COCO val2017 (oficial).

  * 5.000 imagenes y todas sus captions humanas (alrededor de 25.000).
  * Positivos definidos por image_id, nunca por similitud de texto.
  * Embeddings en cache con huella (imagenes + modelo + checkpoint).
  * R@1/R@5/R@10/MRR en ambas direcciones con IC95 por bootstrap sobre imagenes.
  * CSV de errores por consulta con caption, imagen y URL original.
  * Demostracion de busqueda (consulta -> top-k imagenes) con embeddings en cache.
  * Negativos dificiles T2I: mejor negativo por consulta y margen frente al positivo.

No incluye datos ni resultados precalculados.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
DATA = BASE / "datos"
IMAGES = DATA / "val2017"
ANNOT = DATA / "annotations" / "captions_val2017.json"
MANIFEST = DATA / "manifest_val2017.json"
RES = BASE / "resultados"
MODEL = "ViT-B-32"
PRETRAINED = "laion2b_s34b_b79k"
N_IMAGES = 5000
SEMILLA = 2026
URLS = {
    "val2017.zip": "https://images.cocodataset.org/zips/val2017.zip",
    "annotations_trainval2017.zip": "https://images.cocodataset.org/annotations/annotations_trainval2017.zip",
}

# Datos

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url: str, out: Path) -> None:
    if out.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(out.suffix + ".part")
    try:
        with urllib.request.urlopen(url, timeout=90) as resp, part.open("wb") as fp:
            while True:
                block = resp.read(1 << 20)
                if not block:
                    break
                fp.write(block)
        part.replace(out)
    except Exception:
        part.unlink(missing_ok=True)
        raise


def _safe_members(zf: zipfile.ZipFile, prefix: str) -> list:
    out = []
    for n in zf.namelist():
        if n.startswith("/") or ".." in Path(n).parts:
            raise ValueError("ZIP inesperado: ruta insegura")
        if n.startswith(prefix) and not n.endswith("/"):
            out.append(n)
    return out


def prepare() -> dict:
    """Descarga, extrae solo lo necesario y congela un manifiesto con SHA256. Una sola vez."""
    DATA.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        _download(url, DATA / name)
    with zipfile.ZipFile(DATA / "val2017.zip") as zf:
        for n in _safe_members(zf, "val2017/"):
            if not (DATA / n).exists():
                zf.extract(n, DATA)
    with zipfile.ZipFile(DATA / "annotations_trainval2017.zip") as zf:
        if not ANNOT.exists():
            zf.extract("annotations/captions_val2017.json", DATA)
    info = json.loads(ANNOT.read_text(encoding="utf-8"))
    imgs = sorted(info["images"], key=lambda x: int(x["id"]))
    if len(imgs) != N_IMAGES:
        raise ValueError(f"Se requieren exactamente {N_IMAGES} imagenes oficiales, hay {len(imgs)}")
    rows = []
    for x in imgs:
        p = IMAGES / x["file_name"]
        if not p.is_file():
            raise FileNotFoundError(f"Falta {p}. No se admite ningun sustituto.")
        rows.append({"image_id": int(x["id"]), "file": x["file_name"], "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    man = {"dataset": "MS COCO val2017", "n_images": len(rows), "annotations_sha256": sha256_file(ANNOT), "images": rows}
    if MANIFEST.exists() and json.loads(MANIFEST.read_text(encoding="utf-8")) != man:
        raise ValueError("Los datos difieren del manifiesto congelado. No se aceptan cambios silenciosos.")
    MANIFEST.write_text(json.dumps(man), encoding="utf-8")
    return check()


def check(deep: bool = False) -> dict:
    """Verificacion rapida (existencia y tamaño) o profunda (SHA256 de todas las imagenes)."""
    if not ANNOT.exists() or not MANIFEST.exists():
        raise FileNotFoundError("Datos sin preparar. Ejecutar: python -m Semana14.coco_real --preparar")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if sha256_file(ANNOT) != man["annotations_sha256"]:
        raise ValueError("Anotaciones alteradas respecto del manifiesto")
    info = json.loads(ANNOT.read_text(encoding="utf-8"))
    return corpus_from(info, man, deep)


def corpus_from(info: dict, man: dict, deep: bool = False) -> dict:
    meta = {int(x["id"]): x for x in info["images"]}
    if len(meta) != N_IMAGES or len(man["images"]) != N_IMAGES:
        raise ValueError("Se requieren las 5.000 imagenes oficiales")
    order = [r["image_id"] for r in man["images"]]
    idx = {iid: i for i, iid in enumerate(order)}
    paths = []
    for r in man["images"]:
        p = IMAGES / r["file"]
        if not p.is_file() or p.stat().st_size != r["bytes"]:
            raise ValueError(f"Imagen ausente o alterada: {r['file']}")
        if deep and sha256_file(p) != r["sha256"]:
            raise ValueError(f"SHA256 distinto: {r['file']}")
        paths.append(p)
    anns = sorted(info["annotations"], key=lambda a: (idx[int(a["image_id"])], int(a["id"])))
    cap_img = np.array([idx[int(a["image_id"])] for a in anns], dtype=np.int64)
    counts = np.bincount(cap_img, minlength=N_IMAGES)
    if counts.min() < 1:
        raise ValueError("Hay imagenes sin captions")
    return {"image_ids": order, "paths": paths, "meta": [meta[i] for i in order],
            "texts": [a["caption"].strip() for a in anns], "caption_ids": [int(a["id"]) for a in anns],
            "cap_img": cap_img, "starts": np.searchsorted(cap_img, np.arange(N_IMAGES)),
            "manifest_sha256": hashlib.sha256(json.dumps(man, sort_keys=True).encode()).hexdigest()}


# Metricas (funciones puras, sin torch)

def ranks_i2t(I: np.ndarray, T: np.ndarray, cap_img: np.ndarray, block: int = 256):
    """Rango pesimista de primera caption positiva. Los negativos empatados preceden a los positivos."""
    n = len(I)
    starts = np.searchsorted(cap_img, np.arange(n))
    ends = np.append(starts[1:], len(cap_img))
    ranks = np.empty(n, dtype=np.int64)
    top1 = np.empty(n, dtype=np.int64)
    for i0 in range(0, n, block):
        sims = I[i0:i0 + block] @ T.T
        for j in range(len(sims)):
            i = i0 + j
            best = sims[j, starts[i]:ends[i]].max()
            positivos_empatados = int((sims[j, starts[i]:ends[i]] == best).sum())
            ranks[i] = 1 + int((sims[j] >= best).sum()) - positivos_empatados
            # El ejemplo mostrado como top-1 debe obedecer el mismo criterio
            # pesimista de empates utilizado para calcular el rango.
            mejor = float(sims[j].max())
            neg_empatados = np.flatnonzero(sims[j] == mejor)
            neg_empatados = neg_empatados[(neg_empatados < starts[i]) |
                                          (neg_empatados >= ends[i])]
            top1[i] = int(neg_empatados[0]) if len(neg_empatados) else int(sims[j].argmax())
    return ranks, top1


def ranks_t2i(T: np.ndarray, I: np.ndarray, cap_img: np.ndarray, block: int = 512):
    ranks = np.empty(len(T), dtype=np.int64)
    top1 = np.empty(len(T), dtype=np.int64)
    for c0 in range(0, len(T), block):
        sims = T[c0:c0 + block] @ I.T
        own = sims[np.arange(len(sims)), cap_img[c0:c0 + block]]
        # Empates de imagenes distintas preceden pesimistamente al positivo.
        ranks[c0:c0 + block] = 1 + (sims >= own[:, None]).sum(axis=1) - 1
        candidatos = sims.argmax(axis=1)
        # Si el positivo gana solo por orden del indice en un empate,
        # se muestra primero un negativo empatado, coherente con el rango.
        for j, idx in enumerate(candidatos):
            best = sims[j, idx]
            if best == own[j] and idx == cap_img[c0 + j]:
                otros = np.flatnonzero(sims[j] == best)
                otros = otros[otros != cap_img[c0 + j]]
                if len(otros):
                    candidatos[j] = int(otros[0])
        top1[c0:c0 + block] = candidatos
    return ranks, top1


# Busqueda y negativos difíciles (funciones puras, sin torch)

def top_k_imagenes(q: np.ndarray, I: np.ndarray, k: int = 5):
    """Indices y puntuaciones de las k imagenes mas cercanas a un vector de consulta unitario.

    Orden estable: ante empate exacto gana el indice menor (con embeddings reales los empates
    exactos son practicamente inexistentes; la regla pesimista solo se usa al calcular rangos).
    """
    sims = I @ np.asarray(q, dtype=I.dtype)
    orden = np.argsort(-sims, kind="stable")[:k]
    return orden, sims[orden]


def margenes_t2i(T: np.ndarray, I: np.ndarray, cap_img: np.ndarray, block: int = 512) -> dict:
    """Para cada caption: puntuacion del positivo, mejor negativo (negativo difícil) y margen.

    margen = s(positivo) - s(mejor negativo). Con la regla pesimista de empates, la consulta falla
    (rango > 1) si y solo si margen <= 0. Un margen cercano a 0 indica un acierto fragil.
    """
    n = len(T)
    pos = np.empty(n, dtype=np.float32)
    dur_idx = np.empty(n, dtype=np.int64)
    dur_score = np.empty(n, dtype=np.float32)
    for c0 in range(0, n, block):
        sims = T[c0:c0 + block] @ I.T
        filas = np.arange(len(sims))
        propio = cap_img[c0:c0 + block]
        pos[c0:c0 + block] = sims[filas, propio]
        neg = sims.copy()
        neg[filas, propio] = -np.inf
        dur_idx[c0:c0 + block] = neg.argmax(axis=1)
        dur_score[c0:c0 + block] = neg[filas, dur_idx[c0:c0 + block]]
    return {"positivo": pos, "negativo_dificil_idx": dur_idx, "negativo_dificil": dur_score,
            "margen": (pos - dur_score).astype(np.float32)}


def summarize(ranks) -> dict:
    a = np.asarray(ranks)
    return {"n": int(len(a)), "R@1": float((a <= 1).mean()), "R@5": float((a <= 5).mean()),
            "R@10": float((a <= 10).mean()), "MRR": float((1.0 / a).mean()),
            "rango_mediano": float(np.median(a)), "rango_p90": float(np.quantile(a, 0.9))}


def _por_imagen(values: np.ndarray, cap_img: np.ndarray | None, n_images: int):
    if cap_img is None:
        return values.astype(float), np.ones(n_images)
    s = np.bincount(cap_img, weights=values, minlength=n_images)
    c = np.bincount(cap_img, minlength=n_images).astype(float)
    return s, c


def bootstrap_por_imagen(ranks, cap_img=None, draws: int = 1000, seed: int = SEMILLA) -> dict:
    """IC95 remuestreando IMAGENES completas (las captions de una imagen estan correlacionadas)."""
    a = np.asarray(ranks)
    n_images = int(cap_img.max()) + 1 if cap_img is not None else len(a)
    medidas = {"R@1": (a <= 1).astype(float), "R@5": (a <= 5).astype(float),
               "R@10": (a <= 10).astype(float), "MRR": 1.0 / a}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_images, size=(draws, n_images))
    out = {}
    for name, v in medidas.items():
        s, c = _por_imagen(v, cap_img, n_images)
        est = s[idx].sum(axis=1) / c[idx].sum(axis=1)
        lo, hi = np.quantile(est, [0.025, 0.975])
        out[name] = [float(lo), float(hi)]
    return out



# Embeddings y evaluacion

def _fingerprint(corpus: dict, model: str, ckpt: str) -> str:
    return hashlib.sha256(json.dumps({"corpus": corpus["manifest_sha256"], "n_captions": len(corpus["texts"]),
                                      "model": model, "pretrained": ckpt}, sort_keys=True).encode()).hexdigest()


def _environment() -> dict:
    import torch
    try:
        import open_clip  # noqa: F401
        from importlib.metadata import version
        oc = version("open-clip-torch")
    except Exception:
        oc = "desconocida"
    return {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
            "open_clip_torch": oc, "cuda": torch.cuda.is_available(),
            "dispositivo": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"}


def resolver_dispositivo(device: str = "auto") -> str:
    """Selecciona CPU/CUDA explicitamente y rechaza GPU no disponible."""
    if device not in ("auto", "cpu", "cuda"):
        raise ValueError("Dispositivo invalido: usar auto, cpu o cuda")
    if device == "cpu":
        return "cpu"
    import torch
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Se solicito CUDA, pero no hay GPU visible para PyTorch dentro de este entorno")
    return "cuda" if torch.cuda.is_available() else "cpu"


def _encode(corpus: dict, batch_size: int, device: str = "auto"):
    try:
        import open_clip
        import torch
        from PIL import Image
    except ImportError as e:
        raise RuntimeError("Instalar open-clip-torch, torch y pillow en el Docker. No hay fallback simulado.") from e
    dev = resolver_dispositivo(device)
    print(f"Inferencia real OpenCLIP en: {dev}", flush=True)
    try:
        model, _, pre = open_clip.create_model_and_transforms(MODEL, pretrained=PRETRAINED)
    except Exception as e:
        raise RuntimeError("No se pudo cargar el checkpoint OpenCLIP. Descargar los pesos antes de la clase.") from e
    model = model.to(dev).eval()
    tok = open_clip.get_tokenizer(MODEL)
    I, T = [], []
    with torch.inference_mode():
        paths = corpus["paths"]
        for s in range(0, len(paths), batch_size):
            batch = []
            for p in paths[s:s + batch_size]:
                with Image.open(p) as im:
                    batch.append(pre(im.convert("RGB")))
            v = model.encode_image(torch.stack(batch).to(dev)).float()
            I.append((v / v.norm(dim=-1, keepdim=True).clamp_min(1e-9)).cpu().numpy())
        texts = corpus["texts"]
        for s in range(0, len(texts), 256):
            v = model.encode_text(tok(texts[s:s + 256]).to(dev)).float()
            T.append((v / v.norm(dim=-1, keepdim=True).clamp_min(1e-9)).cpu().numpy())
    return np.concatenate(I).astype("float32"), np.concatenate(T).astype("float32")


def _cache_validar(corpus: dict, z) -> tuple[np.ndarray, np.ndarray]:
    """Impide consumir embeddings corruptos, no finitos o incompatibles."""
    if str(z["fingerprint"]) != _fingerprint(corpus, MODEL, PRETRAINED):
        raise ValueError("Huella de cache incompatible con el corpus y checkpoint")
    I = z["image_features"]
    T = z["text_features"]
    if (I.ndim != 2 or T.ndim != 2 or I.shape[0] != N_IMAGES or
            T.shape[0] != len(corpus["texts"]) or I.shape[1] != T.shape[1] or
            I.shape[1] <= 0 or not np.isfinite(I).all() or not np.isfinite(T).all()):
        raise ValueError("Dimensiones o valores de cache de embeddings incorrectos")
    return I, T


def get_embeddings(corpus: dict, batch_size: int = 16, device: str = "auto", recalcular: bool = False):
    RES.mkdir(exist_ok=True)
    fp = _fingerprint(corpus, MODEL, PRETRAINED)
    cache = RES / "openclip_embeddings.npz"
    if cache.is_file() and not recalcular:
        try:
            with np.load(cache, allow_pickle=False) as z:
                I, T = _cache_validar(corpus, z)
            return I, T, True
        except (ValueError, OSError, KeyError, EOFError, zipfile.BadZipFile):
            # Una cache incompatible no se usa como evidencia: se recalcula con el modelo real.
            pass
    I, T = _encode(corpus, batch_size, device=device)
    if I.shape[0] != N_IMAGES or T.shape[0] != len(corpus["texts"]) or I.shape[1] != T.shape[1]:
        raise ValueError("Dimensiones de embeddings incorrectas")
    if not (np.isfinite(I).all() and np.isfinite(T).all()):
        raise ValueError("Embeddings no finitos")
    temporal = RES / "openclip_embeddings.tmp.npz"
    np.savez_compressed(temporal, fingerprint=fp, image_features=I, text_features=T)
    temporal.replace(cache)
    return I, T, False


def cargar_embeddings_cache(corpus: dict):
    """Lee solo una cache valida de OpenCLIP y del corpus declarado, sin simular inferencia."""
    cache = RES / "openclip_embeddings.npz"
    if not cache.is_file():
        raise FileNotFoundError("No hay cache de embeddings. Ejecutar --evaluar antes de clase.")
    with np.load(cache, allow_pickle=False) as z:
        return _cache_validar(corpus, z)


def codificar_textos(textos: list) -> np.ndarray:
    """Codifica consultas libres con el mismo OpenCLIP (requiere pesos). Devuelve vectores unitarios."""
    try:
        import open_clip
        import torch
    except ImportError as e:
        raise RuntimeError("Instalar open-clip-torch y torch. No hay fallback simulado.") from e
    model, _, _ = open_clip.create_model_and_transforms(MODEL, pretrained=PRETRAINED)
    model = model.eval()
    tok = open_clip.get_tokenizer(MODEL)
    with torch.inference_mode():
        v = model.encode_text(tok(list(textos))).float()
        return (v / v.norm(dim=-1, keepdim=True).clamp_min(1e-9)).numpy().astype("float32")


def urls_por_id(corpus: dict) -> dict:
    return {int(m["id"]): m.get("coco_url", "") for m in corpus["meta"]}


def analyze(corpus: dict, I: np.ndarray, T: np.ndarray, cache_hit: bool = False, t0: float | None = None, dispositivo_solicitado: str = "auto", dispositivo_inferencia: str | None = None) -> dict:
    import pandas as pd

    cap_img = corpus["cap_img"]
    ri, ti_top = ranks_i2t(I, T, cap_img)
    rt, tt_top = ranks_t2i(T, I, cap_img)
    ids = np.array(corpus["image_ids"])
    rows_i = pd.DataFrame({"direction": "image_to_text", "query_index": np.arange(len(ri)), "image_id": ids,
                           "caption_id": "", "query": "", "rank": ri,
                           "top1_text": [corpus["texts"][k] for k in ti_top], "top1_image_id": ids[cap_img[ti_top]]})
    rows_t = pd.DataFrame({"direction": "text_to_image", "query_index": np.arange(len(rt)), "image_id": ids[cap_img],
                           "caption_id": corpus["caption_ids"], "query": corpus["texts"], "rank": rt,
                           "top1_text": "", "top1_image_id": ids[tt_top]})
    allr = pd.concat([rows_i, rows_t], ignore_index=True)
    urls = urls_por_id(corpus)
    allr["coco_url"] = allr["image_id"].map(urls)
    RES.mkdir(exist_ok=True)
    allr.to_csv(RES / "ranks_por_consulta.csv", index=False)
    mg = margenes_t2i(T, I, cap_img)
    primeras = {i: " | ".join(corpus["texts"][int(corpus["starts"][i]):int(corpus["starts"][i]) + 2])
                for i in np.unique(mg["negativo_dificil_idx"])}
    hard = pd.DataFrame({"caption_id": corpus["caption_ids"], "query": corpus["texts"],
                         "image_id": ids[cap_img], "negativo_dificil_image_id": ids[mg["negativo_dificil_idx"]],
                         "score_positivo": mg["positivo"], "score_negativo_dificil": mg["negativo_dificil"],
                         "margen": mg["margen"], "rank": rt,
                         "captions_negativo_dificil": [primeras[i] for i in mg["negativo_dificil_idx"]]})
    hard["coco_url_negativo_dificil"] = hard["negativo_dificil_image_id"].map(urls_por_id(corpus))
    hard.sort_values("margen").to_csv(RES / "negativos_dificiles_t2i.csv", index=False)
    err = allr[allr["rank"] > 1].sort_values(["direction", "rank"], ascending=[True, False])
    err.groupby("direction").head(500).to_csv(RES / "errores_recuperacion.csv", index=False)
    summary = {
        "dataset": "MS COCO val2017", "n_images": N_IMAGES, "n_captions": len(corpus["texts"]),
        "modelo": MODEL, "checkpoint": PRETRAINED, "huella": _fingerprint(corpus, MODEL, PRETRAINED),
        "cache_embeddings": cache_hit, "dispositivo_solicitado": dispositivo_solicitado,
        "dispositivo_inferencia": dispositivo_inferencia if not cache_hit else "cache_preexistente_no_verificada",
        "entorno": _environment(),
        "segundos": round(time.perf_counter() - t0, 1) if t0 else None,
        "imagen_a_texto": {**summarize(ri), "ic95": bootstrap_por_imagen(ri)},
        "texto_a_imagen": {**summarize(rt), "ic95": bootstrap_por_imagen(rt, cap_img)},
        "negativos_dificiles_t2i": {
            "fallos_margen_no_positivo": int((mg["margen"] <= 0).sum()),
            "margen_mediano_aciertos": float(np.median(mg["margen"][mg["margen"] > 0])) if (mg["margen"] > 0).any() else None,
            "margen_mediano_fallos": float(np.median(mg["margen"][mg["margen"] <= 0])) if (mg["margen"] <= 0).any() else None,
            "aciertos_fragiles_margen_menor_0.01": int(((mg["margen"] > 0) & (mg["margen"] < 0.01)).sum())},
        "convenciones": ["i2t: rango de la mejor caption propia entre todas las captions",
                         "t2i: rango de la imagen propia entre las 5.000",
                         "empates pesimistas: negativos con puntuacion mayor o igual preceden al positivo",
                         "IC95: bootstrap sobre imagenes, 1.000 remuestreos, semilla fija"],
        "amenazas": ["Posible contaminacion: el preentrenamiento (LAION-2B) pudo incluir imagenes de COCO.",
                     "val2017 no es el split Karpathy 5K; no comparar sin aclararlo con cifras publicadas.",
                     "Los qrels no son exhaustivos: otras imagenes pueden ser semanticamente validas."],
    }
    (RES / "resumen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def evaluate(batch_size: int = 16, device: str = "auto", recalcular: bool = False) -> dict:
    if batch_size < 1:
        raise ValueError("batch-size debe ser positivo")
    # CUDA solicitada se valida aun cuando haya cache previa: evita exitos falsos.
    dev = resolver_dispositivo(device)
    t0 = time.perf_counter()
    corpus = check()
    I, T, hit = get_embeddings(corpus, batch_size, device=dev, recalcular=recalcular)
    return analyze(corpus, I, T, hit, t0, dispositivo_solicitado=device,
                   dispositivo_inferencia=dev if not hit else None)


def load_results():
    import pandas as pd

    p, c = RES / "resumen.json", RES / "ranks_por_consulta.csv"
    if not p.exists() or not c.exists():
        raise FileNotFoundError("No hay resultados reales. Ejecutar Cuaderno14 completo tras preparar datos y pesos.")
    s = json.loads(p.read_text(encoding="utf-8"))
    df = pd.read_csv(c)
    if len(df) != s["n_images"] + s["n_captions"]:
        raise ValueError("Resultados incompletos")
    return s, df


def cargar_negativos_dificiles():
    import pandas as pd

    p = RES / "negativos_dificiles_t2i.csv"
    if not p.exists():
        raise FileNotFoundError("Falta negativos_dificiles_t2i.csv. Ejecutar --evaluar con esta version del codigo.")
    return pd.read_csv(p)


def galeria(corpus: dict, indices, titulos=None, ancho: int = 3, resaltar=None):
    """Muestra imagenes del corpus en una fila. `indices` son posiciones en corpus['paths'].

    `resaltar` es el indice (o conjunto de indices) que se marca como positivo con borde verde.
    """
    import matplotlib.pyplot as plt
    from PIL import Image

    indices = [int(i) for i in indices]
    marca = {int(resaltar)} if isinstance(resaltar, (int, np.integer)) else {int(i) for i in (resaltar or [])}
    fig, axes = plt.subplots(1, len(indices), figsize=(ancho * len(indices), ancho + 0.8), squeeze=False)
    for ax, i, n in zip(axes[0], indices, range(len(indices))):
        with Image.open(corpus["paths"][i]) as im:
            ax.imshow(im.convert("RGB"))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title((titulos[n] if titulos else str(corpus["image_ids"][i])), fontsize=8)
        if i in marca:
            for sp in ax.spines.values():
                sp.set_edgecolor("green"); sp.set_linewidth(4)
    plt.tight_layout()
    plt.show()


def abrir_imagen(image_id: int, ancho: int = 420):
    """Muestra la foto desde disco o, si falta, desde su URL oficial de COCO."""
    from IPython.display import Image as IPImage, display
    from PIL import Image

    p = IMAGES / f"{int(image_id):012d}.jpg"
    if p.is_file():
        with Image.open(p) as im:
            display(im.convert("RGB").resize((ancho, int(im.height * ancho / im.width))))
    else:
        info = json.loads(ANNOT.read_text(encoding="utf-8")) if ANNOT.exists() else {"images": []}
        url = next((x.get("coco_url") for x in info["images"] if int(x["id"]) == int(image_id)), None)
        if not url:
            raise FileNotFoundError("Sin imagen local ni URL; ejecutar --preparar")
        display(IPImage(url=url, width=ancho))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--preparar", action="store_true")
    g.add_argument("--comprobar", action="store_true")
    g.add_argument("--evaluar", action="store_true")
    p.add_argument("--profundo", action="store_true", help="con --comprobar, recalcula SHA256 de todas las imagenes")
    p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto",
                   help="dispositivo de inferencia; cuda falla si no esta disponible")
    p.add_argument("--recalcular", action="store_true",
                   help="ignora cache y ejecuta inferencia real; usar al probar CPU y GPU")
    p.add_argument("--directorio-resultados", type=Path,
                   help="directorio alternativo, p. ej. Semana14/resultados/cpu (sin mezclar escenarios)")
    a = p.parse_args()
    global RES
    if a.directorio_resultados is not None:
        RES = a.directorio_resultados.resolve()
    if a.preparar:
        prepare()
        print("COCO val2017 listo: 5.000 imagenes, manifiesto congelado")
    elif a.comprobar:
        c = check(deep=a.profundo)
        print(len(c["paths"]), "imagenes verificadas;", len(c["texts"]), "captions", "(profundo)" if a.profundo else "")
    else:
        print(json.dumps(evaluate(a.batch_size, device=a.device, recalcular=a.recalcular), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
