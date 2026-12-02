"""Pruebas del contrato del juez sin ejecutar ningun modelo."""

import unittest
from Semana13.juez_llm import parse_judge_json

class TestJuez(unittest.TestCase):
    def test_acepta_estricto(self):
        self.assertEqual(parse_judge_json('{"equivalente":true,"respaldada":false}'),
                         {'equivalente':True,'respaldada':False})
    def test_rechaza_markdown(self):
        with self.assertRaises(ValueError):
            parse_judge_json('```json\n{"equivalente":true,"respaldada":false}\n```')
    def test_rechaza_campos_ajenos(self):
        with self.assertRaises(ValueError):
            parse_judge_json('{"equivalente":true,"respaldada":false,"score":1}')
    def test_rechaza_booleano_textual(self):
        with self.assertRaises(ValueError):
            parse_judge_json('{"equivalente":"si","respaldada":false}')
