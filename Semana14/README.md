### Semana 14:  Aprendizaje contrastivo, CLIP y recuperación multimodal

#### Objetivo y continuidad

Esta semana continúa la recuperación estudiada anteriormente y la evaluación reproducible de la Semana 13. La diferencia es que la consulta y la colección pueden pertenecer a modalidades distintas. La Semana 15 reutiliza los embeddings de esta semana.

En la lectura se estudian codificadores duales, similitud coseno, temperatura, InfoNCE simétrica, falsos negativos, recuperación bidireccional, ranking con empates, Recall@k, MRR, bootstrap agrupado por imagen, negativos difíciles y margen.

#### Materiales

- `Lectura14-CC-0F4.md`: fundamentos, métricas, alcance y referencias.
- `Cuaderno14-CC-0F4.ipynb`: explicación aplicada y consultas al corpus real.
- `Laboratorio14-CC-0F4.ipynb`: análisis y verificación de resultados.
- `coco_real.py`: descarga, verificación, inferencia y análisis; ejecutable desde la raíz del repositorio.
- `tests/test_contratos.py`: pruebas de contratos matemáticos y formato; no certifican la inferencia de OpenCLIP.
- `datos/` y `resultados/`: entradas y salidas locales, respectivamente. No contienen cifras inventadas.

#### Experimento

Práctica ligera: 48 imágenes originales de **MS COCO val2017** y hasta cinco captions humanas por imagen. El conjunto oficial completo contiene 5.000 imágenes. OpenCLIP `ViT-B-32`, checkpoint `laion2b_s34b_b79k`. La unidad positiva se define con los identificadores originales de COCO. **No es el split Karpathy 5K**.

Se evalúan texto a imagen (T2I) e imagen a texto (I2T). Los negativos empatados con el mejor positivo lo preceden en el cálculo de rango (convención pesimista). Se usan bloques de similitud para limitar memoria.

#### Ejecuta la práctica ligera en CPU o GPU

El curso utiliza el entorno existente de `CC-0F4`; no crees otro entorno ni modifiques el Dockerfile. Todos los comandos Python se ejecutan desde la raíz del repositorio.

**CPU, en el equipo anfitrión:**

```bash
cd CC-0F4
make docker-check-cpu
make docker-run-cpu
```

**Dentro de JupyterLab**, abre `File > New > Terminal` y ejecuta:

```bash
cd /workspace/CC-0F4
python -m unittest discover -s Semana14/tests -t . -v
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4
```

Si tu equipo tiene poca memoria, prueba `--imagenes 24 --batch-size 2`. El programa descarga las imágenes originales seleccionadas de COCO y los pesos de OpenCLIP en el primer uso. Consulta `EJECUCION_LIGERA.md` para conocer las fuentes, límites y archivos generados.

**GPU, en el anfitrión:** cierra primero el contenedor CPU, comprueba CUDA y abre JupyterLab en GPU:

```bash
cd CC-0F4
nvidia-smi
make docker-check-gpu
make docker-run-gpu
```

**Dentro del terminal de JupyterLab**, ejecuta:

```bash
cd /workspace/CC-0F4
python -m Semana14.coco_ligero --evaluar --device cuda --imagenes 48 --batch-size 8 --recalcular
```

Si utilizas el entorno local existente `.ccf04` en lugar de Docker, ejecuta `make doctor` y sustituye `python` por `.ccf04/bin/python` desde la raíz del repositorio. No vuelvas a crear el entorno si ya existe.

#### Abre los cuadernos

Abre `Semana14/Cuaderno14-CC-0F4.ipynb` y después `Semana14/Laboratorio14-CC-0F4.ipynb` en JupyterLab. Selecciona el kernel Python del contenedor y ejecuta las celdas en orden. Los cuadernos analizan los resultados obtenidos; no inventan métricas si faltan archivos.

#### Experimento completo opcional

El procesamiento de COCO val2017 completo se mantiene en `coco_real.py` para comparaciones avanzadas. **No es requisito para realizar la práctica ligera**. Si decides ejecutarlo, sigue sus instrucciones y conserva por separado los resultados. No compares las métricas de una galería de 48 imágenes con las de una galería de 5.000 como si fueran el mismo benchmark.

#### Archivos de salida y trazabilidad

El modo ligero guarda los resultados bajo `Semana14/resultados/ligero/`, separados por tamaño del conjunto y dispositivo. Comprueba `manifiesto.json`, `resumen.json`, `ranks_por_consulta.csv`, `errores_recuperacion.csv`, `negativos_dificiles_t2i.csv` y `openclip_embeddings.npz`. Registra identificadores de COCO, configuración y modelo; conserva los datos y resultados voluminosos fuera de Git.

#### Entrega académica

El laboratorio requiere identificar dataset y checkpoint, explicar ambas direcciones de recuperación, interpretar métricas reales, analizar ejemplos con sus IDs originales, discutir falsos negativos y límites de validez. La **exposición E5** corresponde a una evaluación oral distinta: fuente primaria, idea principal, método, experimento breve, limitaciones y defensa.

#### Limitaciones

Posible solapamiento del preentrenamiento de LAION con COCO, anotaciones no exhaustivas, correlación entre captions de una misma imagen,  resultado no directamente comparable con tablas basadas en el split Karpathy. 

Los ejemplos pequeños de álgebra en el cuaderno son comprobaciones didácticas y nunca se informan como métricas de COCO.

#### Fuentes

- CLIP: https://arxiv.org/abs/2103.00020
- OpenCLIP: https://github.com/mlfoundations/open_clip
- COCO: https://cocodataset.org/
