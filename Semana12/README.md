### Semana 12: Optimización y presupuesto de contexto

**Dos horas de teoría y cuatro horas de laboratorio.** Se utilizan preguntas humanas del conjunto completo SQuAD v1.1 dev. No se requieren GPU, tokens de acceso, API de pago ni entrenamiento de modelos. La versión v2 amplía los análisis anteriores sin cambiar el ranking TF-IDF ni la política adaptativa.

#### Recursos

- [Lectura12-CC-0F4.md](Lectura12-CC-0F4.md): fundamentos teóricos.
- [Cuaderno12-CC-0F4.ipynb](Cuaderno12-CC-0F4.ipynb): experimentación guiada.
- [Laboratorio12-CC-0F4.ipynb](Laboratorio12-CC-0F4.ipynb): actividades de análisis.
- [retrieval_real.py](retrieval_real.py): implementación del benchmark y verificación de evidencias.

#### 1. Objetivos

Comparar políticas de contexto fijo y adaptativo, estudiar el compromiso calidad-costo, calibrar sin etiquetas de prueba, calcular incertidumbre por conglomerados y analizar errores reales. Distinguir recuperación, generación, adaptación de pesos y test-time compute.

#### 2. Entorno de ejecución

Utiliza el contenedor Docker y JupyterLab proporcionados para el curso. Los materiales están disponibles en el repositorio oficial: https://github.com/kapumota/CC-0F4.

No se requiere ningún ZIP adicional ni instalador independiente. Si el repositorio está montado desde el equipo anfitrión, actualízalo mediante Git desde ese equipo, preservando los cambios personales. Si los materiales forman parte de la imagen Docker, utiliza la versión actualizada proporcionada para el curso.

Dependencias comunes: Python, NumPy, pandas, scikit-learn, matplotlib y Jupyter.

Abre JupyterLab y selecciona `File > New > Terminal`. Todos los comandos siguientes se ejecutan dentro del contenedor, desde la raíz del repositorio:

```bash
cd /workspace/CC-0F4
```

#### 3. Datos originales y verificación

Fuente original: [SQuAD](https://rajpurkar.github.io/SQuAD-explorer/). Espejo oficial del proyecto: [dev-v1.1.json](https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/dev-v1.1.json).

| Característica | Valor |
|---|---:|
| Artículos | 48 |
| Párrafos | 2067 |
| Preguntas humanas | 10570 |
| Tamaño en bytes | 4854279 |

Archivo esperado: `Semana12/datos/dev-v1.1.json`.

SHA-256 esperado:

```text
95aa6a52d5d6a735563366753ca50492a658031da74f301ac5238b03966972c9
```

Antes de abrir los cuadernos, verifica los datos:

```bash
python -m Semana12.retrieval_real --check
```

Si el archivo falta, ejecuta:

```bash
python -m Semana12.retrieval_real --prepare
python -m Semana12.retrieval_real --check
```

También puedes importar una copia original previamente descargada mediante `--prepare --origen RUTA_AL_ARCHIVO`. No utilices los JSONL derivados de la Semana 9: no son el archivo original exigido. El módulo comprueba tamaño y SHA-256 antes de aceptar los datos. Si existe un archivo incorrecto, conserva una copia fuera del directorio de datos antes de retirarlo y preparar nuevamente el original. No existe un modo reducido ni se admiten sustitutos sintéticos.

La descarga requiere Internet; con las dependencias y los datos instalados, la evaluación puede realizarse sin conexión.

#### 4. Pruebas y ejecución experimental

```bash
python -m unittest discover -s Semana12/tests -t . -p 'test_*.py' -v
python -m Semana12.retrieval_real --check
python -m Semana12.retrieval_real --run
python -m Semana12.retrieval_real --check-results
```

Las pruebas unitarias verifican propiedades de ingeniería; no constituyen resultados experimentales sobre SQuAD. La prueba de integración con el dataset requiere el original instalado.

La primera ejecución v2 calcula TF-IDF y el ranking una sola vez para las 10570 preguntas frente a 2067 párrafos. Las políticas, remuestreos y semillas reutilizan ese ranking. Los resultados se guardan en `Semana12/resultados/v2/`, sin modificar las evidencias de la versión anterior.

Si las salidas v2 ya existen y sus huellas son válidas, `--run` las reutiliza sin repetir el ranking. El comando `--check-results` verifica los artefactos almacenados y la huella del código, sin ejecutar un nuevo ranking; no reemplaza `--check`, que verifica el dataset local. Si el código o los artefactos han cambiado, el programa rechaza la reutilización. Conserva la carpeta v2 antes de regenerar deliberadamente una nueva ejecución.

#### 5. Diseño experimental

- Partición principal por artículo, semilla 2026: 24 artículos para desarrollo y 24 para prueba. El índice incluye todos los párrafos y no usa etiquetas. El conjunto de prueba es interno al dev público, no el test oculto de SQuAD.
- A0 (top-1), F2 (top-2), F3 (top-3), F4 (top-4), A1 (top-5). B utiliza top-1 o top-5 según el margen entre las primeras dos similitudes. Se conservan los ocho umbrales candidatos. Para lambda = 0.025, el umbral y el mejor baseline fijo se eligen exclusivamente en desarrollo; los empates prefieren el menor umbral o k.
- Utilidad por pregunta = acierto - lambda x párrafos. Los promedios principales ponderan cada pregunta por igual. El IC95 percentil utiliza 2000 remuestreos de artículos completos, con denominador de preguntas recalculado en cada réplica; se informa además el estimando macro por artículo, sin confundirlo con el micro.
- Comparación a presupuesto medio igual: interpolación de tasas top-k adyacentes con peso determinado por el costo medio de B, sin utilizar etiquetas para escoger el peso. Es el acierto esperado de una mezcla aleatoria independiente de la pregunta, no una ejecución aleatoria ni una comparación contra el mejor algoritmo posible. En cada réplica bootstrap se iguala de nuevo el costo. La diferencia de utilidad coincide con la diferencia de acierto a igual costo.
- Sensibilidad de lambda: malla de 0 a 0.100 en pasos 0.001, tanto B congelada como B recalibrada en desarrollo para cada lambda. La frontera exacta de políticas congeladas se calcula por cruces de rectas (los extremos pueden ser empates). No seleccionar la política usando el test. Las ocho semillas 2026 a 2033 son un análisis de sensibilidad, no ocho pruebas independientes ni una búsqueda de la mejor semilla.

#### 6. Archivos de resultados

| Archivo dentro de resultados/v2 | Contenido |
|---|---|
| resumen.json | Configuración, métricas, IC, frontera, hashes, versiones |
| calibracion_solo_desarrollo.csv | Utilidades y umbrales de desarrollo |
| resultados_todas_las_consultas_test.csv | Predicciones, costos y aciertos de cada política |
| ranking_todas_las_consultas.csv | Ranking y resultados de ambas particiones |
| errores_top5_test.csv | Todos los fallos top-5 |
| muestra_errores_test.csv | Hasta tres errores reproducibles de artículos distintos cuando sea posible |
| sensibilidad_lambda.csv | Políticas congeladas y B recalibrada por lambda |
| sensibilidad_semillas.csv | Umbral, diferencia entre mejores candidatos y métricas por semilla |
| desglose_articulo.csv | Métricas y errores por artículo |
| desglose_tipo_pregunta.csv | Métricas por palabra interrogativa inicial |
| particion_articulos.csv | Asignación de artículos |

Las cifras v2 deben proceder de ejecuciones reales y verificables. Los resultados de la primera versión reportados por el docente motivan los análisis adicionales. Distingue una ejecución nueva de la reutilización de artefactos previamente verificados.

#### 7. Uso del cuaderno y laboratorio

Después de verificar los datos y los resultados, abre desde JupyterLab:

- `Semana12/Cuaderno12-CC-0F4.ipynb`: teoría (120 minutos).
- `Semana12/Laboratorio12-CC-0F4.ipynb`: actividades (240 minutos).

Los cuadernos reutilizan las salidas verificadas y no descargan datos. La primera ejecución del benchmark debe realizarse desde la terminal. El laboratorio requiere programar celdas de análisis y defender decisiones con evidencia real.

#### 8. Límites de interpretación

Las preguntas fueron redactadas por personas que tenían acceso al párrafo fuente, lo que puede favorecer la recuperación léxica. Solo hay una referencia de párrafo por pregunta; otros pasajes pueden ser válidos. El análisis secundario se diseñó después de observar resultados de la primera versión.

No se evalúan respuestas LLM, tokens, costo de API, razonamiento ni LoRA. Un párrafo no tiene longitud constante, la utilidad usa un costo convencional, no un costo físico. Las bandas bootstrap son exploratorias, condicionales a las políticas ajustadas y no ajustadas por comparaciones múltiples.

#### 9. Procedencia y conservación de los datos

El archivo `datos/dev-v1.1.json` debe conservar sus bytes originales. Las copias auxiliares en `datos/importacion/`, los archivos `.tmp` y `.part` no forman parte de los materiales necesarios para el estudiante.

Referencia: Rajpurkar et al. (2016), SQuAD: 100,000+ Questions for Machine Comprehension of Text. https://arxiv.org/abs/1606.05250

Fuente: https://rajpurkar.github.io/SQuAD-explorer/

Licencia del dataset: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Conserva la atribución a SQuAD y a los artículos originales de Wikipedia.
