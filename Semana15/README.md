### Semana 15. Recuperacion, verificacion y generacion multimodal con evidencia

#### Objetivo y continuidad

Cierre técnico previo al proyecto final: Semana 13 aporta el contrato de trazas y citas; Semana 14 aporta la galeria real de **48 imagenes COCO val2017**, 240 captions originales y embeddings OpenCLIP ya calculados; Semana 15 agrega un verificador VLM pequeno, una demostracion de generacion y el analisis A0 frente a A1. No se descarga COCO completo ni se recalculan los embeddings.

La práctica principal tiene **8 consultas reales, k=2 y semilla 2026**. A1 realiza hasta **16 evaluaciones** de imagen con `HuggingFaceTB/SmolVLM-256M-Instruct`; A0 no ejecuta el VLM. Una respuesta generada en lenguaje natural se obtiene con `--demostrar` sobre **una sola imagen observada**, como demostración separada. El tamano reducido no permite concluir superioridad estadistica; las medidas son descriptivas.

La Parte B (TextVQA/OCR) es una ampliacion **opcional y no requerida para cerrar la semana**. Para acreditar la verificacion VLM de la Parte A hay que completar A1 con resultados reales; A0 solo sirve como recorrido inicial o alternativa cuando falta el VLM. No instales Tesseract ni requisitos adicionales en la imagen Docker existente para completar la Parte A.

#### Entorno existente: Windows, Git Bash y Docker Desktop

Se reutiliza el contenedor `cc0f4`, imagen `cc0f4:2026-2`, con JupyterLab en `localhost:8888`. No ejecutes `make setup`, `make docker-build`, `make docker-run-cpu`, ni crees otra imagen. El paquete esta pensado para copiar `Semana15/` a la raiz del repositorio ya montado en `/workspace/CC-0F4`.

En el **terminal de JupyterLab** (dentro de Docker):

```bash
cd /workspace/CC-0F4
python -m unittest discover -s Semana15/tests -t . -v
python -m Semana15.rag_multimodal --evaluar --solo-a0 --muestra 8 --k 2 --semilla 2026
python -m Semana15.rag_multimodal --resumir
```

Este primer recorrido realiza recuperacion y citas sobre datos autenticos sin descargar el modelo VLM. Su salida A0 no debe presentarse como comparacion A0/A1.

#### Experimento multimodal real, ligero y opcionalmente reanudable

Si se dispone de Internet para descargar SmolVLM y el equipo puede cargar sus pesos, desde el **mismo terminal de JupyterLab**:

```bash
python -m Semana15.rag_multimodal --evaluar --piloto 2 --k 2 --device cpu
python -m Semana15.rag_multimodal --evaluar --muestra 8 --k 2 --semilla 2026 --device cpu
python -m Semana15.rag_multimodal --resumir
python -m Semana15.rag_multimodal --demostrar --device cpu
```

El piloto hace hasta cuatro llamadas al VLM y **no es reportable**. La corrida de 8 consultas hace 16 llamadas. `--demostrar` ejecuta una generacion real sobre una imagen ya recuperada y escribe la respuesta junto al `image_id` citado; no forma parte del indicador A0/A1. **No inventes respuestas si la descarga del VLM o la ejecucion falla.**

Si el modelo no puede ejecutarse, conserva el resultado A0 y documenta el bloqueo. Los resultados de A1 solo se publican si proceden de una ejecucion real concluida. No se usan servicios externos de inferencia ni se crean datos sinteticos.

#### Alternativa: Git Bash en Windows (sin entrar en JupyterLab)

Comprueba `docker ps`, inicia el contenedor si esta detenido con `docker start cc0f4` y ejecuta el programa en el mismo contenedor:

```bash
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana15.rag_multimodal --evaluar --solo-a0 --muestra 8 --k 2 --semilla 2026
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana15.rag_multimodal --evaluar --piloto 2 --k 2 --device cpu
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana15.rag_multimodal --evaluar --muestra 8 --k 2 --semilla 2026 --device cpu
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana15.rag_multimodal --resumir
```

Se puede utilizar **una** de las dos interfaces (terminal JupyterLab o Git Bash). Los comandos son de una linea para evitar que el shell interprete un `--` aislado.

#### Prerrequisitos reales, sin descargar datos nuevos

Antes de Semana 15, deben existir en el contenedor los archivos descargados y generados por Semana 14:

```text
Semana14/datos/ligero/captions_val2017.json
Semana14/datos/ligero/val2017/*.jpg
Semana14/resultados/ligero/n48_c5/cpu/openclip_embeddings.npz
```

Compruebalos con:

```bash
find Semana14/datos/ligero/val2017 -name '*.jpg' -type f | wc -l
ls -lh Semana14/resultados/ligero/n48_c5/cpu/openclip_embeddings.npz
```

La primera orden debe devolver `48`. Si un estudiante acaba de clonar el repositorio y todavía no dispone de las imágenes/embeddings, debe preparar **una sola vez** la Semana 14 (los pesos y las imágenes se obtienen de sus fuentes originales):

```bash
python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4
```

Cuando esos archivos ya existen y la caché es válida, **no repitas** dichos comandos. `cargar_base_ligera()` carga exactamente esas imagenes y embeddings; comprueba la huella, dimensiones y normalizacion y **no ejecuta OpenCLIP otra vez**. Si no aparecen en el contenedor, verifica el montaje de `/workspace/CC-0F4`. No utilices los resultados de 5.000 imagenes como sustitutos.

#### Interpretacion y evidencia

`Semana15/resultados/` contiene las trazas `rag_*.jsonl`, sus manifiestos `.meta.json`, `resumen_*.json` y `trazas_evaluadas_*.csv`. Solo `--demostrar` produce `demostracion_*.json`. `--resumir` rechaza pilotos, trazas incompletas o duplicadas, seleccion incompatible, huella no correspondiente y cambios silenciosos de configuracion. El modo A0 genera resultados sin A1 ni diferencia pareada.

Se mantienen los siguientes criterios de la Semana 13: las citas deben corresponder a IDs observados y la respuesta debe estar citada; una traza invalida vale cero. A0 = top-1 OpenCLIP; A1 = recuperacion top-2 y verificacion con SmolVLM. `gold_en_observados` es el techo de A1. Citar correctamente **no demuestra** que el VLM haya utilizado la evidencia de forma causal. La generacion de una frase ilustrativa requiere inspeccion humana de la imagen y del texto.

**Las muestras pequenas, sus IC95 y los casos rescatados o rotos son exploratorios.** Si aparecen cero casos rescatados o cero rotos, se registra cero; no se fuerzan ejemplos. El analisis usa los casos realmente observados, hasta tres por categoria.

#### Materiales de la semana

- `Lectura15-CC-0F4.md`: fundamentos, limitaciones, relacion entre recuperacion, citas y generacion.
- `Cuaderno15-CC-0F4.ipynb`: fundamentos y lectura de resultados reales, sin recomputar modelos.
- `Laboratorio15-CC-0F4.ipynb`: analisis de trazas, errores y defensa, con salidas verificables.
- `rag_multimodal.py`: carga la cache de Semana 14, genera trazas, resume y produce una demostracion real.
- `tests/`: contratos matematicos y de estructura, no resultados empiricos.
- `textvqa_real.py`: extension opcional TextVQA, fuera de los requisitos de la practica principal.

#### Publicacion en GitHub sin archivos pesados

Versiona el codigo, lectura, cuadernos y pruebas. Si generaste resultados reales y deseas compartirlos, examina su configuración y publica solo JSON/CSV de las corridas elegidas; no fotografias, pesos del VLM, caches de modelos ni NPZ. Los datos de Semana 14 permanecen en sus carpetas originales.

Desde Git Bash, revisa `git status --short`, agrega solo `Semana15/` (sin `datos/` ni `resultados/` generados) y verifica `git diff --cached --check` antes de confirmar. **No uses `git add .`**: puede haber modificaciones pendientes de otras semanas.

#### Parte B. TextVQA, extension opcional

La fuente `facebook/textvqa`, las imagenes de TextVQA y Tesseract no forman parte de la ejecucion ligera. `requirements_semana15.txt` es exclusivamente una referencia de dependencias de esta extension, no un segundo entorno. No es necesario completar ni entregar esta parte para finalizar el curso.

#### Cierre del curso y continuidad al proyecto final

No se exige una campaña adicional de benchmarking. La presentación final puede resumir en una tabla el origen de datos, la recuperación OpenCLIP (Semana 14), las citas verificadas (Semana 13), la comparación descriptiva A0/A1 (Semana 15), una demostración generativa si existe, y los límites del experimento. Se defiende el sistema y sus trazas, no la cantidad de GPUs ni de descargas. La Semana 16 se dedica al proyecto final según la programación general del curso, sin imponer un nuevo dataset.

#### Fuentes

- CLIP/OpenCLIP: https://arxiv.org/abs/2103.00020 y https://github.com/mlfoundations/open_clip
- SmolVLM-256M: https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct
- MS COCO: https://cocodataset.org/
- RAG: https://arxiv.org/abs/2005.11401
