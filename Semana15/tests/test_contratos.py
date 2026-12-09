"""Pruebas de contrato del CODIGO. No son datos del curso ni evidencia experimental.

Los casos de este archivo son minimos y escritos a mano para comprobar formulas y flujo.
El cuaderno1 5 y el laboratorio 15 nunca los usan.
"""
import ast
import json
import tempfile
import unittest
from pathlib import Path

import nbformat

from Semana15 import textvqa_real as tv

ROOT = Path(__file__).resolve().parents[1]


class TestsCodigo(unittest.TestCase):
    def test_notebooks_validos(self):
        for name in ("Cuaderno15-CC-0F4.ipynb", "Laboratorio15-CC-0F4.ipynb"):
            nb = nbformat.read(ROOT / name, as_version=4)
            nbformat.validate(nb)
            for c in nb.cells:
                if c.cell_type == "code":
                    ast.parse(c.source)

    def test_normalizacion(self):
        self.assertEqual(tv.normaliza("The  Coca-Cola!"), "coca cola")
        self.assertEqual(tv.normaliza("Two"), "2")

    def test_precision_vqa_leave_one_out(self):
        resp = ["coca cola"] * 2 + ["pepsi"] * 8
        self.assertAlmostEqual(tv.vqa_accuracy("Coca Cola", resp), (2 * (1 / 3) + 8 * (2 / 3)) / 10)
        self.assertEqual(tv.vqa_accuracy("coca cola", ["coca cola"] * 10), 1.0)
        self.assertEqual(tv.vqa_accuracy("fanta", ["coca cola"] * 10), 0.0)

    def test_recuperacion_marca_fallback(self):
        ev, fb = tv.recuperar_evidencia("What brand is written?", ["NIKE", "AIR", "MAX"], 2)
        self.assertTrue(fb)
        self.assertEqual([e["texto"] for e in ev], ["NIKE", "AIR"])
        ev, fb = tv.recuperar_evidencia("What does the nike sign say?", ["NIKE", "AIR"], 2)
        self.assertFalse(fb)
        self.assertEqual(ev[0]["texto"], "NIKE")

    def test_ocr_contiene_respuesta(self):
        self.assertTrue(tv.ocr_contiene_respuesta(["COCA", "COLA"], ["coca cola"]))
        self.assertFalse(tv.ocr_contiene_respuesta(["COCA"], ["pepsi"]))

    def test_resumen_con_ic_y_pareado(self):
        filas = [{"question_id": str(i), "image_id": str(i // 2), "fallback_recuperacion": i % 2 == 0,
                  "ocr_contiene_respuesta": i % 3 == 0, "acc_imagen": 0.0, "acc_ocr_recuperado": 1.0 if i % 2 else 0.0}
                 for i in range(20)]
        with tempfile.TemporaryDirectory() as tmp:
            tv.RES = Path(tmp)
            p = Path(tmp, "textvqa_muestra20_semilla1.jsonl")
            p.write_text("\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
            p.with_name("textvqa_muestra20_semilla1.meta.json").write_text(
                json.dumps({"n_objetivo": 20, "condiciones": ["imagen", "ocr_recuperado"]}), encoding="utf-8")
            r = tv.resumir(p)
        self.assertEqual(r["pareado_contra_imagen"]["ocr_recuperado"]["mejoran"], 10)
        c = r["condiciones"]["ocr_recuperado"]
        self.assertLessEqual(c["ic95"][0], c["media"])
        self.assertLessEqual(c["media"], c["ic95"][1])

    def test_corrida_incompleta_rechazada(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "textvqa_muestra3_semilla0.jsonl")
            p.write_text(json.dumps({"question_id": 1, "image_id": "i", "acc_imagen": 0}) + "\n")
            p.with_name("textvqa_muestra3_semilla0.meta.json").write_text(
                json.dumps({"n_objetivo": 3, "condiciones": ["imagen"]}))
            with self.assertRaises(ValueError):
                tv.resumir(p)

    def test_piloto_no_se_reporta(self):
        with self.assertRaises(ValueError):
            tv.resumir(Path("textvqa_PILOTO20_no_reportar.jsonl"))


if __name__ == "__main__":
    unittest.main()
