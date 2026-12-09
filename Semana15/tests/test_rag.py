"""Pruebas de contrato del CODIGO del RAG multimodal. No son datos del curso ni evidencia experimental.

Los vectores y el 'scorer' de este archivo estan construidos a mano solo para comprobar el contrato
de trazas, el grader y las metricas.
El cuaderno 15 y el laboratorio 15 nunca los usan.
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from Semana15 import rag_multimodal as rm


def mini_corpus(n=6, caps=2):
    cap_img = np.repeat(np.arange(n), caps)
    return {"image_ids": [500 + i for i in range(n)], "cap_img": cap_img,
            "starts": np.searchsorted(cap_img, np.arange(n)),
            "texts": [f"caption {k}" for k in range(n * caps)],
            "caption_ids": list(range(9000, 9000 + n * caps)), "paths": [Path(f"{i}.jpg") for i in range(n)]}


def vectores(corpus, ruido, semilla=0):
    rng = np.random.default_rng(semilla)
    n = len(corpus["image_ids"])
    I = rng.normal(size=(n, 12)).astype("float32")
    I /= np.linalg.norm(I, axis=1, keepdims=True)
    T = I[corpus["cap_img"]] + ruido * rng.normal(size=(len(corpus["texts"]), 12)).astype("float32")
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return I, T


class TestsRAG(unittest.TestCase):
    def test_muestreo_reproducible_una_caption_por_imagen(self):
        c = mini_corpus(20, 5)
        a = rm.muestrear_consultas(c, 8, 7)
        b = rm.muestrear_consultas(c, 8, 7)
        self.assertEqual(a, b)
        self.assertEqual(len({x["image_idx"] for x in a}), 8)
        for x in a:  # la caption pertenece a su imagen
            self.assertEqual(int(c["cap_img"][x["caption_index"]]), x["image_idx"])
        self.assertNotEqual(a, rm.muestrear_consultas(c, 8, 8))

    def test_trazas_validas_y_a0_es_top1(self):
        c = mini_corpus()
        I, T = vectores(c, 0.2)
        q = rm.muestrear_consultas(c, 6, 1)
        tr = rm.generar_trazas(q, c, I, T, 3, scorer=lambda texto, j: 0.0)
        coleccion = {str(i) for i in c["image_ids"]}
        vistos = set()
        for t in tr:
            ok, why = rm.validar_traza(t, coleccion, vistos)
            self.assertTrue(ok, why)
            vistos.add((t["architecture"], t["question_id"]))
        a0 = [t for t in tr if t["architecture"] == "A0_recuperacion"]
        for t, x in zip(a0, q):
            idx, _ = rm.recuperar(T[x["caption_index"]], I, 1)
            self.assertEqual(t["trace"]["answer"], str(c["image_ids"][int(idx[0])]))
            self.assertEqual(t["trace"]["model_calls"], 0)

    def test_validador_rechaza_cada_violacion(self):
        coleccion = {"1", "2", "3"}
        base = {"question_id": "q", "architecture": "A0_recuperacion",
                "trace": {"answer": "1", "cited_ids": ["1"], "observed": [{"id": "1"}, {"id": "2"}]}}
        self.assertEqual(rm.validar_traza(base, coleccion, set()), (True, ""))
        casos = {
            "CITA_NO_OBSERVADA": {"cited_ids": ["3"], "answer": "3"},
            "RESPUESTA_NO_CITADA": {"answer": "2"},
            "SIN_CITA": {"cited_ids": []},
            "OBSERVADO_FUERA_DE_COLECCION": {"observed": [{"id": "1"}, {"id": "99"}]},
        }
        for motivo, cambio in casos.items():
            t = json.loads(json.dumps(base))
            t["trace"].update(cambio)
            self.assertEqual(rm.validar_traza(t, coleccion, set())[1], motivo)
        self.assertEqual(rm.validar_traza(base, coleccion, {("A0_recuperacion", "q")})[1], "QUESTION_ID_REPETIDO")
        self.assertEqual(rm.validar_traza({"question_id": "q"}, coleccion, set())[1], "ESQUEMA_INVALIDO")
        otra = dict(base, architecture="X")
        self.assertEqual(rm.validar_traza(otra, coleccion, set())[1], "ARQUITECTURA_DESCONOCIDA")

    def _evaluar(self, scorer, ruido=0.9, k=4):
        c = mini_corpus(40, 2)
        I, T = vectores(c, ruido, 3)
        q = rm.muestrear_consultas(c, 40, 5)
        tr = rm.generar_trazas(q, c, I, T, k, scorer)
        qrels = {str(x["caption_id"]): str(x["image_id"]) for x in q}
        res, filas = rm.evaluar_trazas(tr, qrels, {str(i) for i in c["image_ids"]})
        return c, q, tr, res, filas

    def test_oraculo_rerank_no_empeora_y_rescata(self):
        c = mini_corpus(40, 2)
        gold = {x["caption_index"]: x["image_idx"] for x in rm.muestrear_consultas(c, 40, 5)}
        textos = {c["texts"][k]: j for k, j in gold.items()}
        oraculo = lambda texto, j: 10.0 if j == textos[texto] else -10.0  # prueba de contrato
        _, _, _, res, _ = self._evaluar(oraculo)
        a0, a1 = res["arquitecturas"]["A0_recuperacion"], res["arquitecturas"]["A1_rerank_vlm"]
        # Con oraculo, A1 acierta todo lo que este en el top-k: es exactamente gold_en_observados.
        self.assertAlmostEqual(a1["acierto"]["media"], a1["gold_en_observados"]["media"])
        self.assertGreaterEqual(a1["acierto"]["media"], a0["acierto"]["media"])
        p = res["pareado_A1_menos_A0"]
        self.assertEqual(p["rotas"], 0)
        self.assertEqual(p["rescatadas"] + p["rotas"] + p["igual"], p["n"])
        self.assertGreater(p["rescatadas"], 0)

    def test_verificador_adverso_puede_romper(self):
        # Un scorer que prefiere la peor candidata debe producir consultas 'rotas'.
        anti = lambda texto, j: -float(j)
        _, _, _, res, filas = self._evaluar(anti, ruido=0.2)
        self.assertGreater(res["pareado_A1_menos_A0"]["rotas"] + res["pareado_A1_menos_A0"]["igual"], 0)
        t = rm.tabla_pareada(filas)
        self.assertEqual(set(t.estado), set(t.estado) & {"rescatada", "rota", "igual"})
        self.assertEqual(len(t), 40)

    def test_traza_invalida_vale_cero_y_se_registra(self):
        c = mini_corpus()
        I, T = vectores(c, 0.2)
        q = rm.muestrear_consultas(c, 6, 1)
        tr = rm.generar_trazas(q, c, I, T, 3, scorer=lambda t, j: 0.0)
        tr[0]["trace"]["cited_ids"] = ["99999"]  # cita algo no observado
        qrels = {str(x["caption_id"]): str(x["image_id"]) for x in q}
        res, filas = rm.evaluar_trazas(tr, qrels, {str(i) for i in c["image_ids"]})
        self.assertFalse(filas[0]["valida"])
        self.assertEqual(filas[0]["acierto"], 0)
        self.assertEqual(res["arquitecturas"]["A0_recuperacion"]["motivos_invalidez"], {"CITA_NO_OBSERVADA": 1})

    def test_sin_qrels_es_invalida(self):
        c = mini_corpus()
        I, T = vectores(c, 0.2)
        tr = rm.generar_trazas(rm.muestrear_consultas(c, 2, 1), c, I, T, 2)
        _, filas = rm.evaluar_trazas(tr, {}, {str(i) for i in c["image_ids"]})
        self.assertTrue(all(f["motivo"] == "QUESTION_ID_SIN_QRELS" for f in filas))

    def test_resumir_extremo_a_extremo_y_galeria(self):
        import matplotlib
        matplotlib.use("Agg")
        import pandas as pd
        from PIL import Image
        from Semana14 import coco_real as cr
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            c = mini_corpus(30, 2)
            c["paths"] = []
            for i in range(30):  # imagenes minimas solo para ejercitar la galeria
                f = tmp / f"{i}.jpg"
                Image.new("RGB", (8, 8), (i * 8 % 255, 0, 0)).save(f)
                c["paths"].append(f)
            I, T = vectores(c, 0.9, 4)
            q = rm.muestrear_consultas(c, 30, 9)
            gold = {c["texts"][x["caption_index"]]: x["image_idx"] for x in q}
            scorer = lambda texto, j: 5.0 if j == gold[texto] else -5.0
            trazas = []
            for x in q:
                trazas += rm.generar_trazas([x], c, I, T, 4, scorer)
            ruta = tmp / "rag_muestra30_k4_semilla9.jsonl"
            ruta.write_text("\n".join(json.dumps(t) for t in trazas) + "\n", encoding="utf-8")
            ruta.with_name("rag_muestra30_k4_semilla9.meta.json").write_text(
                json.dumps({"n_objetivo": 30, "k": 4, "semilla": 9}), encoding="utf-8")
            with mock.patch.object(rm, "RES", tmp), mock.patch.object(rm, "cargar_base_ligera", return_value=(c, I, T, "huella", tmp / "cache.npz")):
                rep = rm.resumir(ruta)
                self.assertEqual(rm.archivo_resultados(), ruta)
            self.assertEqual(rep["n_consultas"], 30)
            self.assertEqual(rep["arquitecturas"]["A0_recuperacion"]["validas"], 30)
            # Mismo flujo que la Etapa 4 y 5 del laboratorio (lectura del CSV con dtype str)
            fc = pd.read_csv(tmp / f"trazas_evaluadas_{ruta.stem}.csv", dtype={"question_id": str, "gold": str})
            pares = rm.tabla_pareada(fc.to_dict("records"))
            self.assertEqual(len(pares), 30)
            a1 = fc[(fc.architecture == "A1_rerank_vlm") & (fc.acierto == 0)]
            self.assertTrue((a1.gold_en_observados == 0).all())  # con oraculo solo fallan los no recuperados
            idx = {(t["architecture"], str(t["question_id"])): t for t in trazas}
            f = pares.iloc[0]
            rm.mostrar_consulta(c, idx[("A1_rerank_vlm", f.question_id)], f.gold)

    def test_piloto_y_corrida_sin_datos_no_se_reportan(self):
        with self.assertRaises(ValueError):
            rm.resumir(Path("rag_PILOTO8_no_reportar.jsonl"))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "rag_muestra5_k3_semilla1.jsonl")
            p.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):  # sin manifiesto
                rm.resumir(p)
            p.with_name("rag_muestra5_k3_semilla1.meta.json").write_text(json.dumps({"n_objetivo": 5, "k": 3, "semilla": 1}))
            with self.assertRaises(ValueError):  # corrida incompleta
                rm.resumir(p)

    def test_sin_resultados_no_hay_archivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = rm.RES
            rm.RES = Path(tmp)
            try:
                with self.assertRaises(FileNotFoundError):
                    rm.archivo_resultados()
            finally:
                rm.RES = original

    def test_demostracion_exige_cita_observada_y_resultado_real(self):
        c = mini_corpus(48, 5)
        I, T = vectores(c, 0.3)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with mock.patch.object(rm, "RES", tmp), \
                 mock.patch.object(rm, "cargar_base_ligera", return_value=(c, I, T, "huella", tmp / "cache.npz")), \
                 mock.patch.object(rm, "crear_verificador", return_value=(lambda texto, j: float(j), "rev-test")):
                ruta = rm.run(muestra=4, k=2)
                def generacion(corpus, texto, image_id, device):
                    self.assertIn(str(image_id), [str(x) for x in c["image_ids"]])
                    return {"respuesta_generada": "respuesta de prueba", "image_id": image_id, "cited_ids": [image_id]}
                with mock.patch.object(rm, "generar_respuesta", side_effect=generacion):
                    demo = rm.demostrar(ruta)
                info = json.loads(demo.read_text(encoding="utf-8"))
                self.assertEqual(info["respuesta_generada"], "respuesta de prueba")
                self.assertEqual(info["corrida"], ruta.name)
                # A0 solo no genera texto: no se debe falsificar un VLM.
                ruta_a0 = rm.run(muestra=4, k=2, solo_a0=True)
                with self.assertRaisesRegex(ValueError, "requiere una corrida A1"):
                    rm.demostrar(ruta_a0)

    def test_evaluar_sin_cache_no_inventa(self):
        with mock.patch.object(rm, "cargar_base_ligera", side_effect=FileNotFoundError("cache 14 ausente")):
            with self.assertRaisesRegex(FileNotFoundError, "cache 14 ausente"):
                rm.run(muestra=2)

    def test_muestreo_no_recorta_muestra_sin_aviso(self):
        with self.assertRaises(ValueError):
            rm.muestrear_consultas(mini_corpus(6, 2), 200)

    def test_run_ligero_reanuda_a1_faltante_sin_duplicados(self):
        c = mini_corpus(48, 5)
        I, T = vectores(c, 0.4)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with mock.patch.object(rm, "RES", tmp), \
                 mock.patch.object(rm, "cargar_base_ligera", return_value=(c, I, T, "huella-14", tmp / "cache.npz")), \
                 mock.patch.object(rm, "crear_verificador", return_value=(lambda texto, j: float(j), "revision-test")):
                ruta = rm.run(muestra=8, k=2)
                lineas = ruta.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(lineas), 16)
                # Interrupcion despues de la primera A0 y ANTES de escribir A1.
                ruta.write_text(lineas[0] + "\n", encoding="utf-8")
                ruta2 = rm.run(muestra=8, k=2)
                self.assertEqual(ruta2, ruta)
                trazas = rm._leer_trazas(ruta2)
                self.assertEqual(len(trazas), 16)
                self.assertEqual(len({(t["question_id"], t["architecture"]) for t in trazas}), 16)
                r = rm.resumir(ruta)
                self.assertEqual(r["n_consultas"], 8)
                # Modo A0: no llama a SmolVLM.
                with mock.patch.object(rm, "crear_verificador", side_effect=AssertionError("no descargar VLM")):
                    ruta_a0 = rm.run(muestra=8, k=2, solo_a0=True)
                self.assertEqual(len(rm._leer_trazas(ruta_a0)), 8)
                self.assertEqual(set(rm.resumir(ruta_a0)["arquitecturas"]), {"A0_recuperacion"})

    def test_validacion_estricta_de_cache_ligera(self):
        import sys
        import types
        from Semana14 import coco_real as cr
        c = mini_corpus(48, 5)
        c["manifest_sha256"] = "manifiesto-real"
        I, T = vectores(c, 0.01)
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            ruta = base / "resultados" / "ligero" / "n48_c5" / "cpu" / "openclip_embeddings.npz"
            ruta.parent.mkdir(parents=True)
            fp = cr._fingerprint(c, cr.MODEL, cr.PRETRAINED)
            np.savez_compressed(ruta, fingerprint=fp, image_features=I, text_features=T)
            stub = types.ModuleType("Semana14.coco_ligero")
            stub.preparar = lambda n, caps, descargas: c
            stub.RESULTS = base / "resultados" / "ligero"
            with mock.patch.dict(sys.modules, {"Semana14.coco_ligero": stub}):
                corpus, i, t, huella, r = rm.cargar_base_ligera()
                self.assertEqual((len(corpus["image_ids"]), len(t)), (48, 240))
                self.assertEqual((huella, r), (fp, ruta))
                np.savez_compressed(ruta, fingerprint="otro", image_features=I, text_features=T)
                with self.assertRaisesRegex(ValueError, "Huella"):
                    rm.cargar_base_ligera()


if __name__ == "__main__":
    unittest.main()
