### Semana 14. Ejecución estudiantil ligera (CPU o GPU)

Esta modalidad es la **recomendada para el laboratorio**. Usa el mismo OpenCLIP ViT-B/32, captions humanas originales y métricas del programa principal, pero con **48 imágenes reales** (240 captions si están todas disponibles). No descarga `val2017.zip` completo. Descarga el JSON de captions desde una copia de las anotaciones oficiales y únicamente los JPG seleccionados desde el servidor de COCO.

#### Desde la raíz del repositorio (entorno existente)

Si ya existe `.ccf04`, **No vuelvas a ejecutar `make setup` ni reinstale PyTorch**. comprueba el entorno con `make doctor`.

```bash
make doctor
make CHECK_WEEKS="14" check
.ccf04/bin/python -m unittest discover -s Semana14/tests -t . -v
.ccf04/bin/python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

Para GPU, cuando PyTorch ya tenga CUDA y haya una GPU NVIDIA disponible:

```bash
make doctor
.ccf04/bin/python -m Semana14.coco_ligero --evaluar --device cuda --imagenes 48 --batch-size 8 --recalcular
```

El primer uso descarga los pesos de OpenCLIP. **No se puedes garantizar duración ni memoria idénticas entre computadoras**. Con poca RAM se puedes comenzar con `--imagenes 24 --batch-size 2`. Las métricas dependen del tamaño de la galería; no se comparan como si fueran el benchmark completo.

#### Docker existente (sin crear imágenes nuevas)

Desde la raíz en el equipo anfitrión, si ya se dispone de la imagen Docker del curso:

```bash
make docker-check-cpu
make docker-run-cpu
```

En el terminal de JupyterLab:

```bash
cd /workspace/CC-0F4
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

Para GPU cierra el contenedor y en el anfitrión ejecuta:

```bash
make docker-check-gpu
make docker-run-gpu
```

Y en JupyterLab:

```bash
cd /workspace/CC-0F4
python -m Semana14.coco_ligero --evaluar --device cuda --imagenes 48 --batch-size 8 --recalcular
```

#### Evidencia generada

Se crean `Semana14/resultados/ligero/n48_c5/cpu/` y `.../gpu/` con `manifiesto.json`, `openclip_embeddings.npz`, `resumen.json`, `ranks_por_consulta.csv`, `errores_recuperacion.csv` y `negativos_duros_t2i.csv`. Las imágenes originales descargadas quedan en `Semana14/datos/ligero/val2017/`. **Los embeddings de CPU y GPU son independientes**. ejecuta con `--recalcular` para comparar inferencia real, no una caché anterior.

#### Alcance e integración

El contenido teórico y las funciones de COCO completo en `coco_real.py` se conservan. Las semanas que dependen de los resultados canónicos de 5.000 imágenes (incluida la interfaz existente de Semana 15) **no deben interpretar resultados reducidos como equivalentes**; requieren adaptación explícita del lector de resultados o ejecución canónica por el docente. El laboratorio reducido es una opción independiente y no modifica las interfaces publicadas.

El cuaderno y laboratorio 14 pueden interpretar los CSV y JSON anteriores. Cuando utilicen las rutas canónicas del experimento completo, no encontrarán automáticamente estos archivos: deben apuntar a `resultados/ligero/n48_c5/<dispositivo>/`.
