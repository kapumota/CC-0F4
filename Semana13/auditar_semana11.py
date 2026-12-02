"""Semana 13: adapta y recalifica trazas REALES de la Semana 11.

Se leen exclusivamente trazas JSONL producidas por el piloto de Semana 11.
Las etiquetas de HotpotQA se usan SOLO en el evaluador, no en el agente.
No se fabrican preguntas, respuestas ni puntajes cuando falta un archivo.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

from .benchmark_real import f1_prf, norm, soporte_prf, validate, SHA

ROOT = Path(__file__).resolve().parent
ARCHS = ("single", "supervisor_workers")
ORIGEN = ROOT.parent / "Semana11" / "resultados" / "hotpot_piloto_16_trazas.jsonl"
DEST = ROOT / "resultados"


def pass_at_k(n: int, c: int, k: int) -> float:
    """Estimador de al menos un exito en k selecciones sin reemplazo."""
    from math import comb
    if not (isinstance(n, int) and isinstance(c, int) and isinstance(k, int)):
        raise TypeError("n, c y k deben ser enteros")
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("Se requiere 0<=c<=n y 1<=k<=n")
    return 1.0 - (comb(n - c, k) / comb(n, k) if n - c >= k else 0.0)


def pass_all_k(n: int, c: int, k: int) -> float:
    """Probabilidad de k aciertos al seleccionar sin reemplazo."""
    from math import comb
    if not (isinstance(n, int) and isinstance(c, int) and isinstance(k, int)):
        raise TypeError("n, c y k deben ser enteros")
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("Se requiere 0<=c<=n y 1<=k<=n")
    return comb(c, k) / comb(n, k) if c >= k else 0.0


def _observados_verificados(ex: dict, observados: list) -> dict:
    """Comprueba que cada unidad de evidencia corresponde exactamente al contexto original."""
    context = {(str(title), int(j)): sentence for title, sentences in ex["context"]
               for j, sentence in enumerate(sentences)}
    indices = {}
    for e in observados:
        if not isinstance(e, dict):
            raise ValueError("Unidad observada mal formada")
        key = (str(e["title"]), int(e["sent_id"]))
        eid = str(e["id"])
        if key not in context or str(e["text"]) != str(context[key]):
            raise ValueError("Texto o indice observado distinto de HotpotQA")
        if eid in indices:
            raise ValueError("Identificador de evidencia repetido")
        indices[eid] = key
    return indices


def calificar_fila(row: dict, datos: dict) -> dict:
    qid = str(row.get("question_id", ""))
    arch = str(row.get("architecture", ""))
    trace = row.get("trace")
    out = {"question_id": qid, "architecture": arch, "valid": False,
           "stop_reason": "DESCONOCIDA", "motivo": "", "answer_em": 0,
           "answer_f1": 0.0, "support_em": 0, "support_f1": 0.0,
           "joint_em": 0, "joint_f1": 0.0, "model_calls": 0,
           "prompt_tokens": 0, "generated_tokens": 0}
    if arch not in ARCHS:
        raise ValueError("Arquitectura inesperada: " + arch)
    if qid not in datos:
        raise ValueError("ID fuera del dataset: " + qid)
    if not isinstance(trace, dict):
        out["motivo"] = "traza no es un objeto"
        return out
    out["stop_reason"] = str(trace.get("stop_reason", "NO_DECLARADA"))
    for key in ("model_calls", "prompt_tokens", "generated_tokens"):
        v = trace.get(key, 0)
        if type(v) is int and v >= 0:
            out[key] = v
    try:
        observed = trace["observed"]
        index = _observados_verificados(datos[qid], observed)
        cites = trace["cited_ids"]
        if not isinstance(cites, list) or len(cites) != len(set(cites)) or not set(cites) <= set(index):
            raise ValueError("Citas repetidas o fuera de las evidencias observadas")
        if trace.get("valid") is not True:
            raise ValueError("Finalizacion invalida: " + out["stop_reason"])
        if not isinstance(trace.get("answer"), str) or not trace["answer"].strip():
            raise ValueError("Respuesta vacia o no textual")
        gold = datos[qid]
        sf, sp, sr, sem = soporte_prf({index[c] for c in cites}, {tuple(x) for x in gold["supporting_facts"]})
        af, ap, ar = f1_prf(trace["answer"], gold["answer"])
        aem = int(norm(trace["answer"]) == norm(gold["answer"]))
        jp, jr = ap * sp, ar * sr
        jf = 2 * jp * jr / (jp + jr) if jp + jr else 0.0
        out.update(valid=True, answer_em=aem, answer_f1=af, support_em=int(sem),
                   support_f1=sf, joint_em=int(aem * sem), joint_f1=jf)
    except (KeyError, TypeError, ValueError) as exc:
        out["motivo"] = str(exc)
    return out


def evaluar(origen=ORIGEN, data=None, salida=DEST) -> dict:
    origin = Path(origen)
    if not origin.is_file():
        raise FileNotFoundError(f"Faltan trazas reales: {origin}. Ejecutar primero Semana 11; no se generan simulaciones.")
    dataset = {x["_id"]: x for x in (validate() if data is None else data)}
    # El parser rechaza filas incompletas o duplicadas antes del resumen.
    filas = []
    seen = set()
    for nro, line in enumerate(origin.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"Fila JSONL {nro} no es objeto")
        key = (row.get("question_id"), row.get("architecture"))
        if key in seen:
            raise ValueError(f"Duplicado en trazas: {key}")
        seen.add(key)
        filas.append(calificar_fila(row, dataset))
    if not filas:
        raise ValueError("No existen trazas para evaluar")
    ids = sorted({r["question_id"] for r in filas})
    met = ("answer_em", "answer_f1", "support_em", "support_f1", "joint_em", "joint_f1")
    by = {(r["question_id"], r["architecture"]): r for r in filas}
    resumen = {"procedencia": str(origin), "fuente_sha256": hashlib.sha256(
                   origin.read_bytes()).hexdigest(),
               "dataset_sha256_declarado": SHA,
               "alcance": "piloto de agentes de Semana 11; no es benchmark completo",
               "n_preguntas_pareadas": len(ids), "arquitecturas": {}, "diferencias_pareadas": {},
               "repetibilidad": "NO MEDIDA: una sola ejecucion por pregunta y arquitectura",
               "advertencia": "Sin potencia suficiente para afirmar superioridad; se recuentan fallos JSON como cero"}
    for arch in ARCHS:
        rr = [by.get((qid, arch)) for qid in ids]
        valid = [x for x in rr if x is not None and x["valid"]]
        resumen["arquitecturas"][arch] = {
            "n_intentos": sum(x is not None for x in rr),
            "n_validas": len(valid), "n_invalidas_o_ausentes": len(ids) - len(valid),
            "tasas_sobre_preguntas_pareadas": {k: sum(x[k] if x else 0 for x in rr) / len(ids) for k in met},
            "paradas": dict(collections.Counter(x["stop_reason"] if x else "SIN_TRAZA" for x in rr)),
            "media_llamadas": sum(x["model_calls"] if x else 0 for x in rr) / len(ids),
        }
    for k in met:
        resumen["diferencias_pareadas"][f"single_menos_supervisor_{k}"] = (
            sum((by.get((qid,"single")) or {}).get(k,0) -
                (by.get((qid,"supervisor_workers")) or {}).get(k,0) for qid in ids) / len(ids)
        )
    dest = Path(salida)
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "auditoria_s11_por_traza.jsonl").open("w", encoding="utf-8") as fp:
        for row in filas:
            fp.write(json.dumps(row, ensure_ascii=False) + "\n")
    (dest / "auditoria_s11_resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trazas", default=str(ORIGEN), help="JSONL original del piloto de Semana 11")
    args = parser.parse_args()
    print(json.dumps(evaluar(origen=args.trazas), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
