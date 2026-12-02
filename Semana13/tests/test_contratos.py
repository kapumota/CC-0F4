"""Pruebas de contrato del CODIGO. No son datos del curso ni evidencia experimental.

Los casos minimos de este archivo solo verifican formulas y flujo del modulo. 
Los cuadernos y el laboratorio nunca los usan. Las cifras de clase salen del benchmark oficial.
"""
import ast
import json
import tempfile
import unittest
from pathlib import Path

import nbformat

from Semana13 import benchmark_real as hb

ROOT = Path(__file__).resolve().parents[1]


def caso(i, tipo="bridge"):
    return {"_id": f"t{i}", "type": tipo, "level": "medium", "question": f"Which magazine started first, Alpha{i} or Beta{i}?",
            "answer": f"Alpha{i}", "supporting_facts": [[f"Alpha{i}", 0], [f"Beta{i}", 0]],
            "context": [[f"Alpha{i}", [f"Alpha{i} magazine began in 1844.", "It was printed in town."]],
                        [f"Beta{i}", [f"Beta{i} magazine began in 1989.", "Aimed at women."]],
                        [f"Gamma{i}", ["A radio station.", "Started in 1994."]]]}


class TestsCodigo(unittest.TestCase):
    def test_notebooks_validos(self):
        for name in ("Cuaderno13-CC-0F4.ipynb", "Laboratorio13-CC-0F4.ipynb"):
            nb = nbformat.read(ROOT / name, as_version=4)
            nbformat.validate(nb)
            for c in nb.cells:
                if c.cell_type == "code":
                    ast.parse(c.source)

    def test_metricas_oficiales(self):
        self.assertEqual(hb.norm("The Alpha, Magazine!"), "alpha magazine")
        self.assertEqual(hb.f1("yes", "no"), 0.0)
        self.assertEqual(hb.f1("Alpha magazine", "alpha"), 2 * 0.5 * 1 / 1.5)
        f, p, r, em = hb.soporte_prf({("a", 0)}, {("a", 0), ("b", 1)})
        self.assertAlmostEqual(f, 2 / 3)
        self.assertEqual(em, 0.0)

    def test_politicas_coherentes_y_particion(self):
        data = [caso(i, "bridge" if i % 2 else "comparison") for i in range(40)]
        d, e = hb.particion(data)
        self.assertFalse(d & e)
        self.assertEqual(len(d) + len(e), 40)
        with tempfile.TemporaryDirectory() as tmp:
            s = hb.controls(data, Path(tmp))
            self.assertEqual(s["protocolo"]["desarrollo"] + s["protocolo"]["evaluacion"], 40)
            self.assertTrue(Path(tmp, "controles_por_pregunta.jsonl").exists())

    def test_umbral_solo_usa_desarrollo(self):
        rows = [{"top": float(t), "k1": {"all_gold": 0}, "k5": {"all_gold": 1}} for t in range(10)]
        best, curve = hb.elegir_umbral(rows)
        self.assertIn(best, curve)

    def test_traza_invalida_no_aborta(self):
        data = [caso(0), caso(1)]
        buena = {"question_id": "t0", "answer": "Alpha0", "observed_facts": [["Alpha0", 0], ["Beta0", 0]],
                 "cited_facts": [["Alpha0", 0]], "stop_reason": "FINAL"}
        mala = dict(buena, question_id="t1", cited_facts=[["Otro", 0]])
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "t.jsonl")
            p.write_text(json.dumps(buena) + "\n" + json.dumps(mala) + "\n", encoding="utf-8")
            s = hb.grade(p, data, Path(tmp))
        self.assertEqual((s["n_validas"], s["n_invalidas"]), (1, 1))
        self.assertEqual(s["motivos_invalidez"], {"cita no observada": 1})

    def test_bootstrap_reproducible(self):
        self.assertEqual(hb.media_ic([0, 1, 1, 0, 1])["ic95"], hb.media_ic([0, 1, 1, 0, 1])["ic95"])


if __name__ == "__main__":
    unittest.main()
