import unittest
from Semana14 import coco_ligero as cl


class TestModoLigero(unittest.TestCase):
    def setUp(self):
        self.info = {'images': [{'id': i, 'file_name': f'{i:012}.jpg'} for i in range(5000)],
                     'annotations': [{'id': i * 10 + j, 'image_id': i, 'caption': f'original {i} {j}'}
                                     for i in range(5000) for j in range(5)]}

    def test_seleccion_determinista_y_todas_las_captions(self):
        a, caps = cl.seleccionar(self.info, 48, 5)
        b, caps2 = cl.seleccionar(self.info, 48, 5)
        self.assertEqual(a, b)
        self.assertEqual(caps, caps2)
        self.assertEqual(len(a), 48)
        self.assertEqual(len(caps), 240)
        self.assertEqual(len(set(x['id'] for x in a)), 48)

    def test_seleccion_24_y_una_caption(self):
        a, caps = cl.seleccionar(self.info, 24, 1)
        self.assertEqual((len(a),len(caps)), (24,24))

    def test_rechaza_tamanos_invalidos(self):
        for n in (0, 1, 5001):
            with self.assertRaises(ValueError):
                cl.seleccionar(self.info, n, 5)
        for c in (0, 6):
            with self.assertRaises(ValueError):
                cl.seleccionar(self.info, 48, c)
