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

#### Ejecuta el experimento ligero con el contenedor existente

No crees otra imagen ni otro contenedor si `cc0f4` ya funciona con JupyterLab. Desde **File > New > Terminal** de JupyterLab, ejecuta estas instrucciones en líneas completas:

```bash
cd /workspace/CC-0F4
python -m unittest discover -s Semana14/tests -t . -v
python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

El primer uso descarga las anotaciones, las 48 imágenes originales seleccionadas de COCO y los pesos de OpenCLIP. El programa guarda los resultados en `Semana14/resultados/ligero/n48_c5/cpu/`.

Si prefieres **Git Bash en Windows con Docker Desktop**, ejecuta los mismos pasos en el contenedor ya existente. Si `cc0f4` está detenido, puedes iniciarlo con `docker start cc0f4`:

```bash
docker ps -a --filter "name=cc0f4"
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

Para GPU es necesario que el contenedor haya sido creado con acceso a la GPU. Compruébalo dentro de ese contenedor con `python -c "import torch; print(torch.cuda.is_available())"` y, solo si devuelve `True`, utiliza `--device cuda --batch-size 8 --recalcular`. Una imagen PyTorch compilada con CUDA no garantiza por sí sola acceso a la GPU.

Si hay poca memoria, puedes usar `--imagenes 24 --batch-size 2`, pero debes ajustar el tamaño y la ruta del conjunto en ambos cuadernos. No compares directamente las métricas de galerías con tamaños diferentes. Para comprobaciones, fuentes y limitaciones, consulta [EJECUCION_LIGERA.md](EJECUCION_LIGERA.md).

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
