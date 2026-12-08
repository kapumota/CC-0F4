"""Semana14: experimento OpenCLIP real con subconjunto reproducible de COCO val2017.

No modifica el benchmark completo de coco_real.py. No genera datos sintéticos como ejemplo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import numpy as np

from . import coco_real as cr

BASE = Path(__file__).resolve().parent
ROOT = BASE / 'datos' / 'ligero'
ANNOT = ROOT / 'captions_val2017.json'
ANNOT_URL = 'https://huggingface.co/datasets/merve/coco/resolve/main/annotations/captions_val2017.json'
IMAGE_URL = 'https://s3.amazonaws.com/images.cocodataset.org/val2017/'
RESULTS = BASE / 'resultados' / 'ligero'


def descargar(url: str, destino: Path) -> None:
    if destino.is_file() and destino.stat().st_size:
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = destino.with_name(destino.name + '.part')
    try:
        with urllib.request.urlopen(url, timeout=90) as respuesta, temporal.open('wb') as f:
            while True:
                bloque = respuesta.read(1 << 18)
                if not bloque:
                    break
                f.write(bloque)
        temporal.replace(destino)
    except Exception:
        temporal.unlink(missing_ok=True)
        raise


def seleccionar(info: dict, cantidad: int, captions: int) -> tuple[list, list]:
    if not 2 <= cantidad <= 5000:
        raise ValueError('imagenes debe estar entre 2 y 5000')
    if not 1 <= captions <= 5:
        raise ValueError('captions-por-imagen debe estar entre 1 y 5')
    # La seleccion no depende del orden de descarga ni de la semilla global de NumPy.
    images = sorted(info['images'], key=lambda r: int(r['id']))
    if len(images) != 5000:
        raise ValueError('Las anotaciones no corresponden a COCO val2017 completo')
    elegidas = sorted(images, key=lambda x: hashlib.sha256(f"CC0F4-2026:{x['id']}".encode()).digest())[:cantidad]
    elegidas.sort(key=lambda x: int(x['id']))
    ids = {int(x['id']) for x in elegidas}
    agrupadas = {i: [] for i in ids}
    for a in sorted(info['annotations'], key=lambda a: int(a['id'])):
        i = int(a['image_id'])
        if i in agrupadas and len(agrupadas[i]) < captions:
            agrupadas[i].append(a)
    if any(not grupo for grupo in agrupadas.values()):
        raise ValueError('Una imagen seleccionada carece de captions originales')
    return elegidas, [a for im in elegidas for a in agrupadas[int(im['id'])]]


def preparar(cantidad: int, captions: int, descargas: bool = True) -> dict:
    if descargas:
        descargar(ANNOT_URL, ANNOT)
    if not ANNOT.is_file():
        raise FileNotFoundError(f'Faltan anotaciones reales: {ANNOT}')
    info = json.loads(ANNOT.read_text(encoding='utf-8'))
    imgs, anns = seleccionar(info, cantidad, captions)
    paths = []
    for im in imgs:
        p = ROOT / 'val2017' / im['file_name']
        if descargas:
            descargar(IMAGE_URL + im['file_name'], p)
        if not p.is_file() or p.stat().st_size == 0:
            raise FileNotFoundError(f'Falta imagen real: {p}')
        paths.append(p)
    idx = {int(im['id']): i for i, im in enumerate(imgs)}
    cap_img = np.array([idx[int(a['image_id'])] for a in anns], dtype=np.int64)
    man = {
        'origen': 'MS COCO val2017; captions oficiales (copia alojada en Hugging Face)',
        'fuente_anotaciones': ANNOT_URL,
        'sha256_anotaciones': cr.sha256_file(ANNOT),
        'seleccion': 'SHA256(CC0F4-2026:image_id), primeros N; orden por image_id',
        'n_images': cantidad,
        'captions_por_imagen': captions,
        'imagenes': [{'id': int(im['id']), 'archivo': im['file_name'],
                     'sha256': cr.sha256_file(p)} for im, p in zip(imgs, paths)],
        'caption_ids': [int(a['id']) for a in anns],
    }
    fp = hashlib.sha256(json.dumps(man, sort_keys=True).encode()).hexdigest()
    return {'image_ids': [int(im['id']) for im in imgs], 'paths': paths, 'meta': imgs,
            'texts': [a['caption'].strip() for a in anns],
            'caption_ids': [int(a['id']) for a in anns], 'cap_img': cap_img,
            'starts': np.searchsorted(cap_img, np.arange(cantidad)),
            'manifest_sha256': fp, 'manifest': man}


def evaluar(cantidad: int, captions: int, batch: int, device: str, recalcular: bool) -> dict:
    if batch < 1:
        raise ValueError('batch-size debe ser positivo')
    # Incluso con cache, una solicitud explicita de CUDA debe comprobar el dispositivo.
    dev = cr.resolver_dispositivo(device)
    t0 = time.perf_counter()
    corpus = preparar(cantidad, captions)
    dest = RESULTS / f'n{cantidad}_c{captions}' / dev
    dest.mkdir(parents=True, exist_ok=True)
    (dest / 'manifiesto.json').write_text(json.dumps(corpus['manifest'], ensure_ascii=False, indent=2), encoding='utf-8')
    cache = dest / 'openclip_embeddings.npz'
    fp = cr._fingerprint(corpus, cr.MODEL, cr.PRETRAINED)
    hit = False
    if cache.is_file() and not recalcular:
        try:
            with np.load(cache, allow_pickle=False) as z:
                I, T = z['image_features'], z['text_features']
                hit = (str(z['fingerprint']) == fp and I.ndim == T.ndim == 2 and
                       I.shape[0] == cantidad and T.shape[0] == len(corpus['texts']) and
                       I.shape[1] == T.shape[1] and np.isfinite(I).all() and np.isfinite(T).all())
        except (OSError, ValueError, KeyError, EOFError):
            hit = False
    if not hit:
        I, T = cr._encode(corpus, batch, device=dev)
        if I.shape[0] != cantidad or T.shape[0] != len(corpus['texts']):
            raise ValueError('El modelo devolvio dimensiones incorrectas')
        np.savez_compressed(cache, fingerprint=fp, image_features=I, text_features=T)
    # Reutiliza exactamente el analizador y las convenciones del benchmark completo.
    original_res, original_n = cr.RES, cr.N_IMAGES
    try:
        cr.RES, cr.N_IMAGES = dest, cantidad
        resumen = cr.analyze(corpus, I, T, cache_hit=hit, t0=t0,
                             dispositivo_solicitado=device,
                             dispositivo_inferencia=dev if not hit else None)
    finally:
        cr.RES, cr.N_IMAGES = original_res, original_n
    resumen['modalidad'] = 'laboratorio_reducido_no_benchmark_coco5k'
    resumen['fuente_anotaciones'] = ANNOT_URL
    resumen['n_images'] = cantidad
    resumen['n_captions'] = len(corpus['texts'])
    resumen['advertencia'] = 'R@k y MRR dependen del tamano de la galeria; NO comparar con COCO 5K.'
    resumen['convenciones'] = [v.replace('5.000', str(cantidad)) for v in resumen['convenciones']]
    (dest / 'resumen.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding='utf-8')
    return {'carpeta': str(dest), 'n_images': cantidad, 'n_captions': len(corpus['texts']),
            'dispositivo': dev, 'cache': hit, 't2i': resumen['texto_a_imagen'],
            'i2t': resumen['imagen_a_texto']}


def main():
    p = argparse.ArgumentParser(description='OpenCLIP real y ligero en COCO val2017')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--preparar', action='store_true')
    g.add_argument('--evaluar', action='store_true')
    p.add_argument('--imagenes', type=int, default=48, help='Por defecto 48 imagenes reales')
    p.add_argument('--captions-por-imagen', type=int, default=5)
    p.add_argument('--device', choices=('cpu', 'cuda', 'auto'), default='cpu')
    p.add_argument('--batch-size', type=int, default=4)
    p.add_argument('--recalcular', action='store_true')
    args = p.parse_args()
    if args.preparar:
        co = preparar(args.imagenes, args.captions_por_imagen)
        print(json.dumps({'imagenes': len(co['paths']), 'captions': len(co['texts']),
                          'sha256_manifiesto': co['manifest_sha256']}, indent=2))
    else:
        print(json.dumps(evaluar(args.imagenes, args.captions_por_imagen,
                                args.batch_size, args.device, args.recalcular),
                         ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
