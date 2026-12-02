"""Pruebas de auditoria con contratos minimos; NO son datos del benchmark."""
import json
import tempfile
import unittest
from pathlib import Path

from Semana13 import auditar_semana11 as a

EX = {"_id": "P0", "question": "Question?", "answer": "Paris",
      "context": [["France", ["Paris is the capital.", "France is in Europe."]]],
      "supporting_facts": [["France", 0]]}
OBS = [{"id": "E00", "title": "France", "sent_id": 0, "text": "Paris is the capital."}]


class PruebaAuditoria(unittest.TestCase):
    def test_passk_combinatoria(self):
        self.assertAlmostEqual(a.pass_at_k(5, 3, 2), 0.9)
        self.assertAlmostEqual(a.pass_all_k(5, 3, 2), 0.3)
        self.assertEqual(a.pass_all_k(3, 0, 2), 0.0)
        with self.assertRaises(ValueError):
            a.pass_at_k(1, 1, 2)

    def test_validacion_original(self):
        fila = {"question_id": "P0", "architecture": "single", "trace": {
            "valid": True, "stop_reason": "FINALIZACION_ESTRUCTURAL",
            "answer": "Paris", "cited_ids": ["E00"], "observed": OBS,
            "model_calls": 1}}
        v = a.calificar_fila(fila, {"P0": EX})
        self.assertTrue(v["valid"])
        self.assertEqual(v["answer_em"], 1)
        self.assertEqual(v["support_f1"], 1.0)

    def test_rechaza_observacion_alterada(self):
        wrong = [dict(OBS[0], text="Fake")]
        fila = {"question_id": "P0", "architecture": "single", "trace": {
            "valid": True, "answer": "Paris", "cited_ids": ["E00"], "observed": wrong}}
        v = a.calificar_fila(fila, {"P0": EX})
        self.assertFalse(v["valid"])
        self.assertEqual(v["answer_f1"], 0)

    def test_json_invalido_puntua_cero(self):
        fila = {"question_id": "P0", "architecture": "supervisor_workers", "trace": {
            "valid": False, "stop_reason": "WORKER_JSON_INVALIDO", "answer": "Paris",
            "cited_ids": [], "observed": OBS}}
        v = a.calificar_fila(fila, {"P0": EX})
        self.assertFalse(v["valid"])
        self.assertEqual(v["answer_em"], 0)

    def test_pareado_con_denominador_comun(self):
        a1 = {"question_id": "P0", "architecture": "single", "trace": {
            "valid": True, "stop_reason": "OK", "answer": "Paris", "cited_ids": ["E00"], "observed": OBS}}
        b1 = {"question_id": "P0", "architecture": "supervisor_workers", "trace": {
            "valid": False, "stop_reason": "JSON_INVALID", "answer": "", "cited_ids": [], "observed": OBS}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "trazas.jsonl"
            p.write_text("\n".join(json.dumps(x) for x in (a1, b1)) + "\n", encoding="utf-8")
            summary = a.evaluar(p, data=[EX], salida=Path(tmp) / "out")
        self.assertEqual(summary["n_preguntas_pareadas"], 1)
        self.assertEqual(summary["arquitecturas"]["single"]["tasas_sobre_preguntas_pareadas"]["answer_em"], 1)
        self.assertEqual(summary["arquitecturas"]["supervisor_workers"]["tasas_sobre_preguntas_pareadas"]["answer_em"], 0)

    def test_rechaza_duplicados(self):
        row = {"question_id": "P0", "architecture": "single", "trace": {
            "valid": True, "answer": "Paris", "cited_ids": [], "observed": OBS}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "dup.jsonl"
            p.write_text((json.dumps(row) + "\n") * 2)
            with self.assertRaises(ValueError):
                a.evaluar(p, data=[EX], salida=Path(tmp)/"out")


if __name__ == "__main__":
    unittest.main()
