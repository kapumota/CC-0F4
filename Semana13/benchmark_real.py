"""CC-0F4 Semana 13. HotpotQA real (dev-distractor).

Funciones
  * verificacion de integridad del benchmark oficial (SHA256, 7.405 preguntas),
  * controles deterministas de recuperacion A0/A1/B (NO son agentes LLM),
  * umbral de B elegido solo con una mitad de desarrollo y reporte en la otra mitad,
  * intervalos de confianza con bootstrap por pregunta,
  * auditoria de trazas de un agente real con metricas oficiales (EM/F1, soporte, joint).

No contiene datos, trazas ni resultados precalculados aquí.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import random
import re
import shutil
import string
import urllib.request
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "datos" / "hotpot_dev_distractor_v1.json"
DATA_S11 = BASE.parent / "Semana11" / "datos" / "hotpot_dev_distractor_v1.json"

def ruta_datos():
    """Reutiliza el archivo completo ya verificado por Semana 11 sin copiarlo."""
    return DATA_S11 if DATA_S11.is_file() else DATA

RES = BASE / "resultados"
URLS = [
    "https://curtis.ml.cmu.edu/datasets/hotpot/hotpot_dev_distractor_v1.json",
    "http://curtis.ml.cmu.edu/datasets/hotpot/hotpot_dev_distractor_v1.json",
]
# SHA256 declarado por el material. El docente debe contrastarlo una vez con la fuente oficial.
SHA = "4e9ecb5c8d3b719f624d66b60f8d56bf227f03914f5f0753d6fa1b359d7104ea"
N_OFICIAL = 7405
SEMILLA = 2026
LAMBDA_COSTO = 0.02          # costo declarado por oracion citada (utilidad = cobertura - LAMBDA*k)
K_AMPLIADO = 5
POLITICAS = ("A0", "A1", "B")
TOKEN = re.compile(r"[a-z0-9]+")


# ----------------------------------------------------------------------------
# Integridad
# ----------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_sha(path: Path) -> None:
    digest = sha256_file(path)
    if digest != SHA:
        raise ValueError(
            "SHA256 distinto del declarado. Se rechaza el archivo, sin fallback.\n"
            f"  obtenido : {digest}\n  esperado : {SHA}\n"
            "Contrastar con la fuente oficial https://hotpotqa.github.io/ antes de continuar."
        )


@lru_cache(maxsize=1)
def validate() -> list:
    path = ruta_datos()
    if not path.exists():
        raise FileNotFoundError("Falta HotpotQA oficial. Preparar Semana11 o usar --descargar / --desde-archivo.")
    _check_sha(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if len(data) != N_OFICIAL:
        raise ValueError(f"Se exigen {N_OFICIAL} preguntas oficiales, llegaron {len(data)}")
    ids = {x["_id"] for x in data}
    if len(ids) != len(data) or any(not x.get("supporting_facts") or not x.get("context") for x in data):
        raise ValueError("Benchmark inconsistente")
    return data


def download() -> list:
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if ruta_datos().exists():
        return validate()
    part = DATA.with_suffix(".part")
    for url in URLS:
        try:
            with urllib.request.urlopen(url, timeout=60) as src, part.open("wb") as dest:
                shutil.copyfileobj(src, dest, 1 << 20)
            _check_sha(part)
            part.replace(DATA)
            return validate()
        except Exception as e:  # red, host caido o hash incorrecto
            part.unlink(missing_ok=True)
            print("Origen no disponible o invalido:", url, type(e).__name__, str(e)[:120])
    raise RuntimeError(
        "No se obtuvo el benchmark autentico. Descargar de https://hotpotqa.github.io/ "
        "y ejecutar --desde-archivo RUTA (se verifica el SHA256)."
    )


def adopt(path: str) -> list:
    """Instala una copia local del archivo oficial tras verificar su SHA256."""
    src = Path(path).expanduser()
    _check_sha(src)
    DATA.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, DATA)
    validate.cache_clear()
    return validate()


# ----------------------------------------------------------------------------
# Recuperacion (control determinista)
# ----------------------------------------------------------------------------
def words(s) -> list:
    return TOKEN.findall(str(s).lower())


def ranked_sentences(ex: dict):
    """BM25 sobre las oraciones de los 10 parrafos candidatos de la pregunta.

    Devuelve (oraciones, ranking) con oraciones=(titulo, indice, texto) y
    ranking=[(puntaje, posicion_en_oraciones)] en orden descendente (empates por posicion).
    """
    sentences = [(t, i, s) for t, ss in ex["context"] for i, s in enumerate(ss)]
    docs = [words(s) for _, _, s in sentences]
    q = words(ex["question"])
    df = collections.Counter()
    for d in docs:
        df.update(set(d))
    n = len(docs)
    meanlen = sum(map(len, docs)) / max(n, 1)
    k1, b = 1.2, 0.75
    ranked = []
    for j, d in enumerate(docs):
        tf = collections.Counter(d)
        sc = 0.0
        for term in set(q):
            if term not in tf:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            sc += idf * tf[term] * (k1 + 1) / (tf[term] + k1 * (1 - b + b * len(d) / max(meanlen, 1)))
        ranked.append((sc, j))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    return sentences, ranked


def _stats(sentences, ranked, gold: set, k: int) -> dict:
    sel = {(sentences[j][0], sentences[j][1]) for _, j in ranked[:k]}
    tp = len(sel & gold)
    return {"tp": tp, "gold": len(gold), "support_recall": tp / len(gold), "all_gold": int(tp == len(gold))}


def particion(data) -> tuple:
    """Mitad de desarrollo (elegir umbral) y mitad de evaluacion (reportar). Semilla fija."""
    ids = sorted(x["_id"] for x in data)
    random.Random(SEMILLA).shuffle(ids)
    h = len(ids) // 2
    return set(ids[:h]), set(ids[h:])


def utilidad_B(rows, tau: float) -> dict:
    """Utilidad de la politica B con umbral tau sobre filas base (k1 y k5 ya calculados)."""
    cov, ks = [], []
    for r in rows:
        usa5 = r["top"] < tau
        cov.append(r["k5"]["all_gold"] if usa5 else r["k1"]["all_gold"])
        ks.append(K_AMPLIADO if usa5 else 1)
    c, k = sum(cov) / len(cov), sum(ks) / len(ks)
    return {"tau": tau, "cobertura_completa": c, "k_medio": k, "utilidad": c - LAMBDA_COSTO * k}


def elegir_umbral(dev_rows) -> tuple:
    """Rejilla = deciles del puntaje top-1 en desarrollo. Maximiza utilidad; empate, menor tau."""
    tops = sorted(r["top"] for r in dev_rows)
    grid = sorted({round(tops[min(len(tops) - 1, int(q * len(tops)))], 6) for q in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)})
    curve = [utilidad_B(dev_rows, t) for t in grid]
    best = sorted(curve, key=lambda x: (-x["utilidad"], x["tau"]))[0]
    return best, curve


# ----------------------------------------------------------------------------
# Estadistica
# ----------------------------------------------------------------------------
def boot_means(values, draws: int = 2000, seed: int = SEMILLA):
    import numpy as np

    a = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    out = np.empty(draws)
    for s in range(0, draws, 250):
        m = min(250, draws - s)
        out[s:s + m] = a[rng.integers(0, len(a), size=(m, len(a)))].mean(axis=1)
    return out


def media_ic(values, seed: int = SEMILLA) -> dict:
    import numpy as np

    a = np.asarray(values, dtype=float)
    lo, hi = np.quantile(boot_means(a, seed=seed), [0.025, 0.975])
    return {"media": float(a.mean()), "ic95": [float(lo), float(hi)], "n": int(len(a))}


# ----------------------------------------------------------------------------
# Controles A0 / A1 / B
# ----------------------------------------------------------------------------
def controls(data=None, out=None) -> dict:
    out = Path(out) if out else RES
    data = validate() if data is None else data
    dev_ids, eval_ids = particion(data)
    base = []
    for ex in data:
        sentences, ranked = ranked_sentences(ex)
        gold = {tuple(x) for x in ex["supporting_facts"]}
        base.append({
            "id": ex["_id"], "type": ex.get("type"), "level": ex.get("level"), "n_gold": len(gold),
            "split": "desarrollo" if ex["_id"] in dev_ids else "evaluacion",
            "top": ranked[0][0] if ranked else 0.0,
            "k1": _stats(sentences, ranked, gold, 1), "k5": _stats(sentences, ranked, gold, K_AMPLIADO),
        })
    dev = [r for r in base if r["split"] == "desarrollo"]
    ev = [r for r in base if r["split"] == "evaluacion"]
    best, curve = elegir_umbral(dev)
    tau = best["tau"]

    flat = []
    for r in base:
        usa5 = r["top"] < tau
        sel = {"A0": ("k1", 1), "A1": ("k5", K_AMPLIADO), "B": (("k5", K_AMPLIADO) if usa5 else ("k1", 1))}
        row = {k: r[k] for k in ("id", "type", "level", "n_gold", "split")}
        row["top_score"] = r["top"]
        for p, (key, k) in sel.items():
            s = r[key]
            row.update({f"{p}_k": k, f"{p}_tp": s["tp"], f"{p}_recall": s["support_recall"], f"{p}_all_gold": s["all_gold"]})
        flat.append(row)
    for row in flat:  # control de coherencia: A0 <= B <= A1 por pregunta (mismo ranking)
        assert row["A0_tp"] <= row["B_tp"] <= row["A1_tp"], "Inconsistencia de politicas"

    out.mkdir(parents=True, exist_ok=True)
    with (out / "controles_por_pregunta.jsonl").open("w", encoding="utf-8") as fp:
        for row in flat:
            fp.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (out / "umbral_desarrollo.csv").open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=["tau", "cobertura_completa", "k_medio", "utilidad"])
        w.writeheader()
        w.writerows(curve)

    evf = [r for r in flat if r["split"] == "evaluacion"]

    def resume(rows):
        res = {}
        for p in POLITICAS:
            res[p] = {"k_medio": sum(r[f"{p}_k"] for r in rows) / len(rows),
                      "support_recall": media_ic([r[f"{p}_recall"] for r in rows]),
                      "cobertura_completa": media_ic([r[f"{p}_all_gold"] for r in rows])}
        return res

    def pareado(a, b, name):
        d = [r[f"{a}_all_gold"] - r[f"{b}_all_gold"] for r in evf]
        e = [r[f"{a}_recall"] - r[f"{b}_recall"] for r in evf]
        return {name: {"cobertura_completa": media_ic(d), "support_recall": media_ic(e)}}

    por_tipo = {}
    for t in sorted({r["type"] for r in evf if r["type"]}):
        sub = [r for r in evf if r["type"] == t]
        por_tipo[t] = {"n": len(sub), **resume(sub)}
    summary = {
        "benchmark": {"nombre": "HotpotQA dev-distractor", "sha256": SHA, "preguntas": len(data)},
        "protocolo": {"semilla": SEMILLA, "desarrollo": len(dev), "evaluacion": len(ev),
                      "costo_lambda": LAMBDA_COSTO, "umbral_B": tau, "k_ampliado": K_AMPLIADO,
                      "criterio_umbral": "maximiza cobertura_completa - lambda*k_medio en desarrollo",
                      "umbral_en_borde_de_rejilla": tau in (curve[0]["tau"], curve[-1]["tau"]),
                      "unidad_bootstrap": "pregunta"},
        "evaluacion": resume(evf),
        "pareado": {**pareado("B", "A0", "B_menos_A0"), **pareado("A1", "B", "A1_menos_B")},
        "por_tipo": por_tipo,
        "no_medido": ["calidad de respuestas de un agente", "LLM-as-Judge", "pass@k", "pass^k"],
        "limitaciones": [
            "A0/A1/B son politicas deterministas de recuperacion BM25 sobre oraciones, no agentes LLM.",
            "El escenario distractor entrega 10 parrafos por pregunta, no es busqueda abierta.",
            "El umbral de B solo decide entre k=1 y k=5; no modela reformulacion de consultas.",
        ],
    }
    (out / "controles_resumen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def explicar_pregunta(qid: str, k: int = 5, data=None) -> dict:
    """Para analisis de errores: pregunta, hechos de apoyo y top-k oraciones con marca de acierto."""
    data = validate() if data is None else data
    ex = next(x for x in data if x["_id"] == qid)
    sentences, ranked = ranked_sentences(ex)
    gold = {tuple(x) for x in ex["supporting_facts"]}
    top = [{"puntaje": round(sc, 3), "titulo": sentences[j][0], "indice": sentences[j][1],
            "es_gold": (sentences[j][0], sentences[j][1]) in gold, "texto": sentences[j][2][:160]}
           for sc, j in ranked[:k]]
    return {"id": qid, "pregunta": ex["question"], "respuesta": ex["answer"], "tipo": ex.get("type"),
            "gold": sorted(gold), "top": top}


# ----------------------------------------------------------------------------
# Evaluacion de trazas de un agente real (metricas al estilo del evaluador oficial)
# ----------------------------------------------------------------------------
def norm(s) -> str:
    s = str(s).lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


def f1_prf(pred, gold) -> tuple:
    np_, ng = norm(pred), norm(gold)
    if np_ in ("yes", "no", "noanswer") and np_ != ng:
        return 0.0, 0.0, 0.0
    if ng in ("yes", "no", "noanswer") and np_ != ng:
        return 0.0, 0.0, 0.0
    cp, cg = collections.Counter(np_.split()), collections.Counter(ng.split())
    common = sum((cp & cg).values())
    if common == 0:
        return 0.0, 0.0, 0.0
    p, r = common / sum(cp.values()), common / sum(cg.values())
    return 2 * p * r / (p + r), p, r


def f1(a, b) -> float:
    return f1_prf(a, b)[0]


def soporte_prf(pred: set, gold: set) -> tuple:
    tp = len(pred & gold)
    fp, fn = len(pred - gold), len(gold - pred)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if tp > 0 else 0.0
    return f, p, r, float(fp + fn == 0)


def _trace_ok(t: dict, dataset: dict, seen: set):
    for key in ("question_id", "answer", "observed_facts", "cited_facts"):
        if key not in t:
            return False, f"falta {key}"
    if t["question_id"] not in dataset:
        return False, "question_id desconocido"
    if t["question_id"] in seen:
        return False, "question_id repetido"
    try:
        obs = {tuple(x) for x in t["observed_facts"]}
        cit = {tuple(x) for x in t["cited_facts"]}
    except TypeError:
        return False, "hechos mal formados"
    if not cit <= obs:
        return False, "cita no observada"
    return True, ""


def grade(path, data=None, out=None) -> dict:
    out = Path(out) if out else RES
    data = validate() if data is None else data
    dataset = {ex["_id"]: ex for ex in data}
    seen, rows = set(), []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        t = json.loads(line)
        ok, why = _trace_ok(t, dataset, seen)
        qid = t.get("question_id")
        if not ok:
            rows.append({"id": qid, "valida": False, "motivo": why, "answer_em": 0, "answer_f1": 0.0,
                         "support_em": 0, "support_f1": 0.0, "joint_em": 0, "joint_f1": 0.0,
                         "stop_reason": t.get("stop_reason", "NO_DECLARADA")})
            continue
        seen.add(qid)
        ex = dataset[qid]
        gold = {tuple(x) for x in ex["supporting_facts"]}
        cit = {tuple(x) for x in t["cited_facts"]}
        af, ap, ar = f1_prf(t["answer"], ex["answer"])
        aem = int(norm(t["answer"]) == norm(ex["answer"]))
        sf, sp, sr, sem = soporte_prf(cit, gold)
        jp, jr = ap * sp, ar * sr
        jf = 2 * jp * jr / (jp + jr) if jp + jr > 0 else 0.0
        rows.append({"id": qid, "valida": True, "motivo": "", "answer_em": aem, "answer_f1": af,
                     "support_em": int(sem), "support_f1": sf, "joint_em": int(aem * sem), "joint_f1": jf,
                     "stop_reason": t.get("stop_reason", "NO_DECLARADA")})
    out.mkdir(parents=True, exist_ok=True)
    (out / "trazas_evaluadas.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
    validas = [r for r in rows if r["valida"]]
    total = len(dataset)
    metrics = ("answer_em", "answer_f1", "support_em", "support_f1", "joint_em", "joint_f1")

    def avg(rs, d):
        return {m: (sum(r[m] for r in rs) / d if d else None) for m in metrics}

    summary = {"n_trazas": len(rows), "n_validas": len(validas), "n_invalidas": len(rows) - len(validas),
               "n_total_benchmark": total, "cobertura": len(validas) / total, "completo": len(validas) == total,
               "sobre_total_benchmark": avg(validas, total), "sobre_respondidas_validas": avg(validas, len(validas)),
               "motivos_invalidez": dict(collections.Counter(r["motivo"] for r in rows if not r["valida"])),
               "nota": "Solo 'sobre_total_benchmark' es comparable con el evaluador oficial; preguntas sin traza valen 0."}
    (out / "trazas_resumen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--descargar", action="store_true")
    g.add_argument("--desde-archivo", type=str, metavar="RUTA")
    g.add_argument("--verificar", action="store_true")
    g.add_argument("--evaluar-controles", action="store_true")
    g.add_argument("--evaluar-trazas", type=str, metavar="RUTA")
    a = p.parse_args()
    if a.descargar:
        download()
        print("Integridad OK")
    elif a.desde_archivo:
        adopt(a.desde_archivo)
        print("Archivo adoptado, integridad OK")
    elif a.verificar:
        print("Benchmark valido, preguntas:", len(validate()))
    elif a.evaluar_controles:
        s = controls()
        print(json.dumps(s["evaluacion"], ensure_ascii=False, indent=2))
        print("Umbral B:", s["protocolo"]["umbral_B"], "| no son resultados de agentes LLM")
        if s["protocolo"]["umbral_en_borde_de_rejilla"]:
            print("AVISO: el umbral seleccionado esta en un extremo de la rejilla. Esto no implica necesariamente equivalencia con A0 o A1.")
    else:
        print(json.dumps(grade(a.evaluar_trazas), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
