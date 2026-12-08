"""Pruebas de contrato del CODIGO. No son datos del curso ni evidencia experimental.

Los vectores de este archivo son construidos a mano solo para comprobar formulas de ranking.
El cuaderno 14 y  el Laboratorio 14 nunca los usan.
"""
import ast
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import nbformat
import numpy as np

from Semana14 import coco_real as cr

ROOT = Path(__file__).resolve().parents[1]


class TestsCodigo(unittest.TestCase):
    def test_notebooks_validos(self):
        for name in ("Cuaderno14-CC-0F4.ipynb", "Laboratorio14-CC-0F4.ipynb"):
            nb = nbformat.read(ROOT / name, as_version=4)
            nbformat.validate(nb)
            for c in nb.cells:
                if c.cell_type == "code":
                    ast.parse(c.source)

    def test_dispositivo_cpu_es_explicito(self):
        self.assertEqual(cr.resolver_dispositivo("cpu"), "cpu")

    def test_gpu_no_disponible_falla(self):
        import torch
        with mock.patch.object(torch.cuda, "is_available", return_value=False):
            with self.assertRaises(RuntimeError):
                cr.resolver_dispositivo("cuda")

    def test_dispositivo_no_valido_falla(self):
        with self.assertRaises(ValueError):
            cr.resolver_dispositivo("tpu")

    def test_checkpoint_definido(self):
        self.assertEqual((cr.MODEL, cr.PRETRAINED), ("ViT-B-32", "laion2b_s34b_b79k"))

    def test_rangos_con_multiples_positivos_y_empates(self):
        # 3 imagenes, captions por imagen 2,1,2 (contiguas por imagen)
        cap_img = np.array([0, 0, 1, 2, 2])
        I = np.eye(3, dtype="float32")
        T = np.array([[1, 0, 0], [0.5, 0.5, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1]], dtype="float32")
        ri, _ = cr.ranks_i2t(I, T, cap_img)
        rt, _ = cr.ranks_t2i(T, I, cap_img)
        self.assertEqual(ri.tolist(), [1, 1, 1])
        self.assertEqual(int(rt[1]), 2)  # empate con un negativo, rango pesimista
        self.assertTrue((rt >= 1).all())
        # I2T: al empatar una caption positiva con una negativa, el rango se penaliza.
        I3 = np.array([[1.0, 0.0], [0.0, 1.0]], dtype="float32")
        T3 = np.array([[0.5, 0.5], [0.5, 0.5]], dtype="float32")
        a3, top_i3 = cr.ranks_i2t(I3, T3, np.array([0, 1]))
        self.assertEqual(a3.tolist(), [2, 2])
        self.assertEqual(top_i3.tolist(), [1, 0])
        b3, top_t3 = cr.ranks_t2i(T3, I3, np.array([0, 1]))
        self.assertEqual(b3.tolist(), [2, 2])
        self.assertEqual(top_t3.tolist(), [1, 0])
        # Un empate negativo precede al positivo
        T2 = np.array([[0.5, 0.5, 0]], dtype="float32")
        r, _ = cr.ranks_t2i(T2, I, np.array([0]))
        self.assertEqual(int(r[0]), 2)

    def test_resumen_y_bootstrap_reproducible(self):
        r = np.array([1, 2, 5, 11, 1])
        s = cr.summarize(r)
        self.assertAlmostEqual(s["R@1"], 0.4)
        self.assertAlmostEqual(s["R@10"], 0.8)
        cap = np.array([0, 0, 1, 1, 2])
        a = cr.bootstrap_por_imagen(r, cap, draws=200)
        b = cr.bootstrap_por_imagen(r, cap, draws=200)
        self.assertEqual(a, b)
        self.assertTrue(all(lo <= hi for lo, hi in a.values()))

    def test_huella_depende_del_modelo(self):
        corpus = {"manifest_sha256": "x", "texts": ["a"]}
        self.assertNotEqual(cr._fingerprint(corpus, "A", "p"), cr._fingerprint(corpus, "B", "p"))

    def test_top_k_imagenes_orden_y_empate_estable(self):
        I = np.array([[1, 0], [0, 1], [0.6, 0.8], [0.6, 0.8]], dtype="float32")
        idx, sc = cr.top_k_imagenes(np.array([0.6, 0.8], dtype="float32"), I, k=3)
        self.assertEqual(idx.tolist(), [2, 3, 1])  # empate 2 y 3: gana el indice menor
        self.assertTrue((np.diff(sc) <= 0).all())

    def test_margen_negativo_dificil_coincide_con_rango(self):
        # Vectores construidos a mano solo para comprobar la identidad: rango > 1  <=>  margen <= 0
        rng = np.random.default_rng(0)
        I = rng.normal(size=(30, 8)).astype("float32")
        I /= np.linalg.norm(I, axis=1, keepdims=True)
        cap_img = np.repeat(np.arange(30), 2)
        T = I[cap_img] + 0.9 * rng.normal(size=(60, 8)).astype("float32")
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        m = cr.margenes_t2i(T, I, cap_img, block=16)
        r, _ = cr.ranks_t2i(T, I, cap_img, block=16)
        self.assertEqual((r > 1).tolist(), (m["margen"] <= 0).tolist())
        self.assertTrue((m["negativo_dificil_idx"] != cap_img).all())
        self.assertTrue(0 < (r > 1).sum() < len(r))  # el caso cubre aciertos y fallos

    def test_margen_con_empate_es_cero(self):
        I = np.eye(2, dtype="float32")
        T = np.array([[0.5, 0.5]], dtype="float32")
        m = cr.margenes_t2i(T, I, np.array([0]))
        self.assertEqual(float(m["margen"][0]), 0.0)
        self.assertEqual(int(m["negativo_dificil_idx"][0]), 1)

    def test_cache_rechaza_dimensiones_y_valores_no_finitos(self):
        corpus = {"manifest_sha256": "control", "texts": ["una caption"]}
        huella = cr._fingerprint(corpus, cr.MODEL, cr.PRETRAINED)
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "openclip_embeddings.npz"
            np.savez_compressed(destino, fingerprint=huella,
                                image_features=np.zeros((2, 3), dtype="float32"),
                                text_features=np.ones((1, 3), dtype="float32"))
            with mock.patch.object(cr, "RES", Path(tmp)):
                with self.assertRaises(ValueError):
                    cr.cargar_embeddings_cache(corpus)

    def test_cache_ausente_no_se_inventa(self):
        if not (cr.RES / "openclip_embeddings.npz").exists():
            with self.assertRaises(FileNotFoundError):
                cr.cargar_embeddings_cache({"manifest_sha256": "x", "texts": ["a"]})

    def test_analyze_escribe_negativos_dificiles_coherentes(self):
        # Corpus minimo escrito a mano solo para ejercitar el flujo de analyze (sin torch ni COCO).
        rng = np.random.default_rng(1)
        n = 8
        I = rng.normal(size=(n, 6)).astype("float32")
        I /= np.linalg.norm(I, axis=1, keepdims=True)
        cap_img = np.repeat(np.arange(n), 2)
        T = I[cap_img] + 0.8 * rng.normal(size=(2 * n, 6)).astype("float32")
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        corpus = {"image_ids": [100 + i for i in range(n)], "cap_img": cap_img,
                  "starts": np.searchsorted(cap_img, np.arange(n)),
                  "texts": [f"caption {k}" for k in range(2 * n)], "caption_ids": list(range(1000, 1000 + 2 * n)),
                  "meta": [{"id": 100 + i, "coco_url": f"http://x/{i}.jpg"} for i in range(n)],
                  "manifest_sha256": "t"}
        import pandas as pd
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(cr, "RES", Path(tmp)), \
                mock.patch.object(cr, "_environment", return_value={}):
            res = cr.analyze(corpus, I, T)
            hd = pd.read_csv(Path(tmp) / "negativos_dificiles_t2i.csv")
            rk = pd.read_csv(Path(tmp) / "ranks_por_consulta.csv")
        rt = rk[rk.direction == "text_to_image"].set_index("caption_id")["rank"]
        self.assertEqual(len(hd), 2 * n)
        self.assertTrue((hd.margen.diff().dropna() >= 0).all())  # ordenado por margen
        for _, f in hd.iterrows():
            self.assertEqual(int(rt[f.caption_id] > 1), int(f.margen <= 0))
        self.assertEqual(res["negativos_dificiles_t2i"]["fallos_margen_no_positivo"], int((hd.margen <= 0).sum()))

    def test_sin_datos_no_hay_evidencia(self):
        if not cr.MANIFEST.exists():
            with self.assertRaises(FileNotFoundError):
                cr.check()


if __name__ == "__main__":
    unittest.main()
