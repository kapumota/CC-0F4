### Lectura 15. RAG multimodal, generación con evidencia y OCR

#### Propósito y resultados de aprendizaje

Esta semana integra recuperación, modelos visuales y generación. El estudiante debe distinguir una respuesta producida a partir de una imagen, una respuesta aumentada con el OCR de esa misma imagen y un **RAG multimodal** que recupera evidencia de una colección externa y la **cita**. También debe evaluar la recuperación, la verificación y la validez de las citas por separado, y explicar qué demuestra una cita y qué no.

La **Parte A** (principal) usa 48 imágenes reales de MS COCO val2017 y los embeddings OpenCLIP ligeros de la Semana 14, un VLM local (`SmolVLM-256M-Instruct`) como verificador y un grader de trazas que reutiliza el principio de la Semana 13: lo citado debe estar entre lo observado. La **Parte B** (breve) conserva TextVQA, donde la evidencia es el OCR de la propia imagen, pero es una extension no obligatoria. No se inventan consultas, imágenes, respuestas ni OCR. Si falta cualquier pieza real (datos, pesos, Tesseract), el resultado se marca como no ejecutado.

#### 1. Tres problemas distintos

Vision-language question answering (VQA) recibe una imagen y una pregunta, y produce una respuesta. Su operación básica puede escribirse como `respuesta = modelo_visual(imagen, pregunta)`.

En VQA aumentado con OCR, primero se extrae texto de la propia imagen, después se seleccionan los fragmentos relevantes para la pregunta y se entregan al generador junto con la imagen. Es decir: `respuesta = modelo_visual(imagen, pregunta, texto_OCR_seleccionado)`.

En RAG multimodal sobre una colección externa, el recuperador compara la consulta con documentos, imágenes o ambos. Primero obtiene evidencia mediante `evidencia = recuperar(consulta, imagen_opcional, coleccion)`; después genera una respuesta condicionada por la pregunta, la imagen cuando corresponda y esa evidencia: `respuesta = modelo_visual(imagen, pregunta, evidencia)`.

Los tres sistemas pueden parecer similares en una interfaz, pero sus afirmaciones científicas son distintas. Seleccionar lineas OCR de una imagen NO demuestra recuperación sobre una base multimodal externa. La Parte A del laboratorio evalúa el tercer escenario sobre una colección externa (COCO val2017). La Parte B conserva el segundo (TextVQA) como contraste.

#### 2. Arquitectura de un sistema multimodal verificable

Un sistema fiable separa ingesta, indexacion, recuperación, selección, generación y evaluación. La ingesta conserva identificadores y procedencia. La extraccion visual produce texto o embeddings. El recuperador elige unidades relevantes para la consulta bajo un presupuesto de tokens. El generador responde. La evaluación analiza tanto la respuesta como la evidencia utilizada.

Es importante no confundir un modelo de representacion como CLIP con un VLM generativo. CLIP produce vectores que pueden servir para recuperar candidatos. Un VLM generativo recibe información visual y produce texto. Un OCR reconoce signos graficos. Ninguna de estas piezas reemplaza por completo a las otras.

### Parte A. RAG multimodal con citas sobre COCO

Esta edición de la práctica reutiliza la galería real de 48 imágenes y 240 captions de la Semana 14; no descarga 5.000 imágenes ni recalcula OpenCLIP. El protocolo ligero declara **8 consultas, k=2, semilla 2026**. La comparación A0/A1 requiere 16 verificaciones con el VLM, y un ejemplo independiente de generación muestra qué añade una respuesta en lenguaje natural. La cantidad reducida **no permite** atribuir superioridad estadística.

#### A1. El sistema y su pregunta experimental

Una consulta de texto (una caption humana) se compara con una colección de 48 imágenes. El recuperador devuelve las `k` imágenes con mayor similitud (`top-k`); en esta práctica, `k = 2`. En el experimento A0/A1 solo se **selecciona y cita** un identificador de imagen; una generación textual con esa evidencia se muestra separadamente en una sola consulta. Se comparan dos arquitecturas sobre las mismas consultas:

- **A0, recuperación:** responde con la imagen top-1 de OpenCLIP. No usa VLM.
- **A1, recuperación y verificación:** el VLM puntúa cada una de las `k` candidatas y se responde y se cita la mejor puntuada.

La pregunta no es si el sistema funciona, sino **si el VLM agrega algo que el recuperador no tenía**. Un resultado nulo o negativo es válido y esperable con un VLM de 256M parámetros.

#### A2. Colección, consultas y qrels

La colección es la de la Semana 14 (val2017, manifiesto con SHA256). Las consultas son captions de COCO y el positivo es la imagen anotada. La muestra toma un número predeterminado de imágenes distintas al azar y **una** caption por imagen, con semilla declarada antes de ver resultados. Una caption por imagen evita consultas correlacionadas dentro de la muestra.

Los qrels de COCO no son exhaustivos: otra imagen puede describir bien la caption. Esto produce *falsos fallos* y pone un límite a cualquier cifra absoluta. La Semana 14 ya ofrece la herramienta para detectarlos: los negativos difíciles.

#### A3. Recuperación y su techo

Con vectores normalizados a longitud uno, la similitud entre una imagen y una consulta se calcula mediante el producto escalar de sus embeddings. En este caso, el producto escalar equivale a la similitud coseno. Las imágenes se ordenan por esta puntuación, de mayor a menor. Los embeddings de la Semana 14 se leen de la caché; no se vuelve a ejecutar el modelo de imagen.

El **techo del reranking** es la fracción de consultas cuyo positivo está en el `top-k`: si no fue recuperado, ningún verificador puede elegirlo. Por eso `gold_en_observados` se reporta siempre junto a la exactitud de A1. Si el techo es bajo, el cuello de botella es la recuperación y cambiar de VLM no ayuda.

#### A4. El VLM como verificador

En lugar de pedir al VLM texto libre o JSON (poco fiable a esta escala), se le formula *¿esta imagen corresponde a la descripción «q»? Responde Yes o No* y se leen los logits del siguiente token para alternativas Yes/No validadas como tokens completos.

La puntuación de verificación se obtiene en tres pasos: primero se suman las probabilidades de los tokens admitidos como respuesta `Yes`; después se suman las de los tokens admitidos como `No`; finalmente se resta el logaritmo de la segunda suma al logaritmo de la primera. Esta diferencia se calcula para cada par de imagen y consulta y permite ordenar las candidatas.

Es determinista bajo la configuración fijada, no necesita analizar texto generado y deja una puntuación continua por candidata. Se elige la imagen con la **mayor puntuación de verificación**; ante empate, la de mejor rango de recuperación. El costo es de `k` llamadas al modelo por consulta; si A1 mejora poco y multiplica el costo de verificación, debe decirse.

Este diseño es exploratorio. No se ha validado frente a otros verificadores ni frente a juicios humanos, y la elección del texto del prompt influye en las puntuaciones.

#### A5. Trazas, citas y validez

Cada consulta produce una traza `{answer, cited_ids, observed, stop_reason, model_calls}`. `observed` lista lo que el sistema recuperó, con su rango y puntuación CLIP y (en A1) la puntuación del VLM. El grader exige:

1. `cited_ids ⊆ observed`;
2. la respuesta está en `cited_ids`;
3. todo observado pertenece a la colección;
4. el `question_id` no se repite por arquitectura.

Una traza inválida vale 0 y conserva el motivo (`CITA_NO_OBSERVADA`, `RESPUESTA_NO_CITADA`, `SIN_CITA`, `OBSERVADO_FUERA_DE_COLECCION`, `QUESTION_ID_REPETIDO`, `QUESTION_ID_SIN_QRELS`, `ESQUEMA_INVALIDO`). Es el mismo criterio que la Semana 13: una cita que no corresponde a lo observado es una invención del sistema.

#### A6. Qué mide cada número

- **acierto:** la imagen citada es el positivo. Para A0 coincide con R@1 sobre la muestra.
- **gold_en_observados:** el techo descrito en A3.
- **rescatadas y rotas:** pares donde A1 acierta y A0 falla, y al revés. La diferencia de medias oculta si el VLM corrige o rompe; las dos cuentas lo muestran.
- **IC95:** bootstrap con la imagen positiva como unidad. La diferencia A1−A0 es **pareada**: se calcula por consulta y se remuestrea el vector de diferencias.
- **validez y llamadas por consulta.**

Con ocho consultas, una aproximación normal para una proporción cercana a 0,5 tiene semiancho del orden de **±35 puntos porcentuales**; el bootstrap real puede diferir. Estos intervalos son muy imprecisos. Los recuentos de consultas rescatadas, rotas e iguales se interpretan descriptivamente, sin pruebas de superioridad. La configuración se declara antes de mirar los resultados.

#### A7. Qué no demuestra

**Una cita correcta no prueba fidelidad.** Que el VLM cite la imagen anotada no demuestra que la haya usado para decidir: pudo acertar por una vía visual que no depende de la comparación, o por coincidencia. Probar uso de la evidencia exige una intervención, por ejemplo ocultar la imagen citada o sustituirla por otra y comprobar si la decisión cambia. Esa ablación se propone en el laboratorio y no se declara realizada.

Otras limitaciones: qrels no exhaustivos, posible contaminación de OpenCLIP y del VLM con COCO, muestra pequeña y un verificador sin validar. El rendimiento no se compara con cifras publicadas.

#### A8. Generación real en una sola imagen

La evaluación A0/A1 termina con un `image_id` citado. Eso **no es una respuesta generativa**. Para completar la cadena, `rag_multimodal.py --demostrar` utiliza la imagen seleccionada y solicita a SmolVLM una frase breve, con generación determinista (máximo 40 tokens). Se guarda el texto generado, la consulta y el `image_id` observado. Esta demostración no modifica las métricas del reranking. La cita valida procedencia, no necesariamente veracidad: el estudiante debe confrontar la frase con los píxeles de la imagen.

#### A9. Diagnóstico de fallos

Cada fallo de A1 cae en uno de estos grupos, que conviene separar:

- **Falla de recuperación:** el positivo no está en el `top-k`. Solo se arregla con mejor recuperador, mayor `k` o mejores consultas.
- **Falla de verificación:** el positivo está, pero el VLM elige otra. Se arregla con un verificador mejor o con otra formulación.
- **Falso fallo:** la imagen elegida describe bien la caption y los qrels no la contemplan.
- **Falla de infraestructura:** pesos ausentes, caché de embeddings inconsistente, corrida interrumpida. La corrida registra la huella de los embeddings y rechaza reanudar con otra configuración.

### Parte B. TextVQA: evidencia OCR dentro de la imagen (extensión opcional)

La Parte B es un contraste breve. Aquí la evidencia procede de la **misma imagen** que la pregunta, por lo que no hay colección externa que recuperar ni citas que validar. Sirve para practicar una métrica con múltiples referencias humanas y un análisis pareado con bootstrap por imagen.

#### B1. TextVQA y la pregunta sobre texto visual

TextVQA reune preguntas humanas que suelen depender de leer numeros, marcas, carteles o documentos visibles en imágenes. El subconjunto de validación de `facebook/textvqa` contiene 5.000 preguntas con diez respuestas humanas por pregunta. Varias preguntas pueden compartir la misma imagen; por ello la unidad de remuestreo para incertidumbre debe ser la imagen y no cada pregunta de manera independiente.

El esquema publicado incluye campos como `image_id`, `question_id`, `question`, `image` y `answers`. **No se debe asumir la existencia de `ocr_tokens` en ese dataset**. Algunas distribuciones auxiliares del proyecto disponen de OCR en archivos separados, pero importarlo requiere verificar versión, identificadores y licencia. La extensión opcional utiliza Tesseract como fuente OCR real declarada, no crea tokens artificiales para completar un esquema faltante.

La preparación de TextVQA puede requerir una descarga grande de imágenes. Por ello la operacion se hace antes del laboratorio y se guarda un manifiesto con hashes locales de las imágenes preparadas. Los estudiantes no necesitan repetir la descarga cuando el Docker ya ve el volumen compartido.

#### B2. OCR como observación imperfecta

Un OCR convierte una imagen en una lista de secuencias de texto. Puede fallar por resolucion, desenfoque, tipografia, iluminacion, rotacion, oclusiones y lenguas distintas de la configurada. Su salida es una observación computacional, no una transcripcion humana certificada.

Para una imagen con varias unidades de texto reconocidas, la calidad del OCR se puede describir por cobertura de respuestas: fracción de preguntas para las que alguna respuesta humana aparece como secuencia de tokens en el OCR. Esta medida es diagnostica y usa respuestas gold solo durante la evaluación. **Nunca debe utilizarse para seleccionar evidencia durante la inferencia**.

Si la respuesta humana no aparece literalmente en OCR, el VLM aún podria inferirla desde la imagen o construirla mediante razonamiento. Si si aparece, el sistema no necesariamente la utilizara correctamente.

#### B3. Recuperación lexica dentro de la imagen

El recuperador del laboratorio normaliza la pregunta y cada unidad OCR. Aplica solapamiento de términos, filtrando palabras muy frecuentes. La similitud de Jaccard entre los tokens de la pregunta y los de una unidad OCR se calcula así: `Jaccard = tokens_compartidos / tokens_distintos_en_ambos_textos`. El numerador cuenta los términos presentes en los dos textos; el denominador cuenta cada término distinto una sola vez.

Solo se califican como evidencia recuperada las unidades con interseccion no vacia. Cuando no existe ninguna coincidencia, el código puede entregar las primeras unidades OCR como contexto de respaldo, pero registra `fallback_recuperacion = True` y puntuacion cero. **Ese caso no debe contabilizarse como un exito de recuperación**.

La recuperación es lexica y local a una imagen, no semántica ni sobre un índice externo. Una pregunta como `Que numero figura en el cartel?` puede compartir pocos tokens con el número mismo. Una ausencia de solapamiento puede reflejar un limite del metodo y no necesariamente un error del OCR.

#### B4. Tres condiciones experimentales

El sistema permite comparar tres condiciones sobre las mismas preguntas e imágenes:

- `imagen`: el VLM ve la imagen y la pregunta sin ayuda OCR textual.
- `ocr_recuperado`: recibe imagen, pregunta y solo un subconjunto de unidades OCR seleccionadas por la consulta.
- `ocr_completo`: recibe imagen, pregunta y una lista acotada de unidades OCR sin selección por consulta.

La primera condición es el baseline imprescindible. Comparar la segunda con la primera estima el efecto conjunto del OCR y del texto recuperado. Comparar la segunda con la tercera ayuda a distinguir el efecto de seleccionar evidencia frente a entregarla indiscriminadamente. Esta comparación no aísla por completo calidad de OCR, porque las tres condiciones no comparten el mismo presupuesto de tokens y el contexto textual adicional puede alterar el comportamiento del generador.

Solo si se dispone de recursos para la extensión TextVQA, se puede comenzar con un piloto no reportable de 8 preguntas para comprobar API y memoria. Para un estudio propio de TextVQA se fija después una muestra aleatoria reproducible de **al menos 300 preguntas** (con 100 el IC95 mide de ±8 a 9 puntos y casi nunca distingue condiciones), o se ejecutan todas las 5.000. La muestra debe determinarse antes de inspeccionar los aciertos. Si falta una condición o una pregunta, el resumen formal debe rechazar los datos incompletos.

#### B5. VLM generativo y presupuesto de inferencia

El modelo de referencia es `HuggingFaceTB/SmolVLM-256M-Instruct`. Su tamano permite ejercicios de laboratorio de alcance limitado, pero el procesamiento de imágenes sigue siendo costoso en CPU. La tarjeta del modelo muestra una interfaz con `AutoProcessor` y carga multimodal mediante la familia de clases de Transformers apropiada a la versión instalada.

La inferencia debe congelar configuracion de generación, pesos, revisión, temperatura, limite de tokens, tamaño de imagen, dispositivo y versiones de dependencias. El protocolo por defecto usa generación determinista con `do_sample=False`, pero reproducibilidad bit a bit entre GPU, CPU y versiones distintas no puede garantizarse sin más controles.

Cada prediccion debe guardarse inmediatamente con su identificador. Cuando una ejecucion se interrumpe, la reanudacion debe evitar repetir preguntas ya completas y rechazar cambios de modelo o configuracion respecto del manifiesto original.

#### B6. Métrica VQA y diez anotadores

TextVQA no tiene una sola cadena gold por pregunta; utiliza diez respuestas humanas. Una normalización estandar reduce diferencias superficiales de mayusculas, puntuacion y articulos. La puntuacion VQA evalua la coincidencia con las respuestas de varios anotadores.

Para cada uno de los diez anotadores, se omite su propia respuesta y se cuentan las coincidencias de la predicción con las otras nueve respuestas. Se divide ese recuento entre tres y se limita el resultado a un máximo de uno: `puntuacion_anotador = min(coincidencias_entre_los_otros_nueve / 3, 1)`.

La puntuación final es el **promedio de las diez puntuaciones individuales**, una por anotador. Una respuesta que coincide con diez anotadores obtiene 1. Una coincidencia con pocos anotadores produce un valor parcial. Es importante registrar la normalización exacta: una implementación simplificada puede no ser numericamente identica al evaluador oficial.

No debe utilizarse Exact Match contra el primer anotador como si fuera la métrica principal. Tampoco es valido adaptar los prompts para que copien respuestas gold, porque eso filtraria etiquetas al sistema evaluado.

#### B7. Análisis pareado y bootstrap agrupado

Para cada pregunta se calcula una diferencia pareada: `diferencia = puntuacion_VQA_con_OCR - puntuacion_VQA_solo_imagen`. Ambas puntuaciones utilizan las mismas respuestas humanas de referencia.

El promedio de estas diferencias responde si la condición OCR mejoró la puntuación de esas mismas preguntas. Como varias preguntas comparten imagen, el intervalo se construye remuestreando imágenes completas y reuniendo todas sus preguntas.

Un intervalo de confianza interno no elimina el posible sesgo del dataset ni el de seleccionar casos despues de observar el resultado. Por ello la muestra, la semilla, el número de imágenes distintas y el total efectivo de preguntas deben acompañar cualquier tabla.

#### B8. Grounding y fidelidad de evidencia

Mostrar un fragmento OCR junto a la respuesta no demuestra que la respuesta se derive de ese fragmento. Es posible que el modelo use información visual no textual, memorice una marca conocida o ignore la evidencia agregada. La fidelidad requiere una inspeccion adicional: ¿la evidencia contiene el dato afirmado?, ¿la pregunta exige ese dato?, ¿la prediccion cambia si ocultamos un fragmento clave?

Una prueba de ablacion retira la evidencia OCR y compara con `imagen`. Otra compara el OCR completo con el recuperado. En ambos casos, una diferencia de respuestas no permite determinar una relación causal única, porque se cambian varios factores del prompt. El informe debe distinguir observación de interpretación.

#### B9. Fallos caracteristicos y diagnostico

Conviene clasificar errores con ejemplos reales, no inventados:

- Falla del OCR: el texto relevante no fue reconocido.
- Falla de recuperación: el OCR contiene texto relevante, pero no se selecciono.
- Falla de generación: el contexto contiene el dato, pero el VLM responde mal.
- Falla de normalización: una respuesta semánticamente equivalente puntua bajo por reglas formales.
- Falla de grounding: la respuesta es correcta, pero las unidades citadas no la sustentan.
- Falla de infraestructura: faltan pesos, se pierde la conexión o el archivo esta alterado.

Esta taxonomia ayuda a decidir si conviene mejorar el OCR, el recuperador, el prompt o el modelo. No todo fallo se resuelve con un VLM más grande.

#### B10. Reproducibilidad, privacidad y límites

Las imágenes de TextVQA proceden de datos públicos y pueden contener personas, matriculas o documentos visibles. Las demostraciones deben seleccionar ejemplos apropiados y evitar publicar capturas con información sensible innecesaria. La licencia de los datos no sustituye las consideraciones de privacidad.

El README debe indicar los comandos de Docker, la necesidad del ejecutable Tesseract (solo Parte B), la instalación de Python y el orden de comandos. Un script que depende de `ocr_tokens` inexistentes no esta listo por el simple hecho de superar pruebas con cadenas construidas a mano.

Las métricas de muestra no equivalen a un leaderboard oficial. La evaluación puede utilizar una normalización simplificada y un modelo pequeno, por lo que los resultados deben describirse como una práctica exploratoria reproducible y no como un sistema de estado del arte.

#### Integración con las semanas anteriores

La Semana 9 enseñó a instrumentar agentes; la 10, persistencia y recuperación de memoria; la 11, coordinación y JSON inválido; la 12, presupuestos; la 13, por qué el evaluador importa y la regla *lo citado debe estar observado*. La 14 produjo embeddings texto-imagen y métricas de recuperación, además de los negativos difíciles. La 15 usa esos embeddings como recuperador, el principio del grader de la 13 como contrato de trazas y un VLM como verificador. No hay que volver a ejecutar las semanas anteriores; la defensa final exige relacionarlas y explicar dónde termina la evidencia medida.

#### Preguntas para la defensa

1. ¿En qué difiere un RAG multimodal de un VQA aumentado con OCR?
2. ¿Por qué `gold_en_observados` es el techo de A1?
3. ¿Qué significa que una consulta sea *rota* por el VLM, y por qué importa más que la diferencia de medias?
4. ¿Por qué una cita correcta no demuestra que el modelo usó la evidencia? ¿Qué intervención lo probaría?
5. ¿Qué cambia si el positivo está en el rango 3 de la recuperación y el VLM elige otra imagen que también describe la caption?
6. ¿Por qué se remuestrea por imagen y por qué la diferencia A1−A0 es pareada?
7. En TextVQA, ¿por qué `ocr_recuperado` no demuestra RAG sobre una colección externa?
8. ¿Qué información guardaría para reanudar una corrida interrumpida sin cambiar la configuración?

#### Fuentes y lecturas tecnicas

- Radford et al., CLIP: https://arxiv.org/abs/2103.00020
- OpenCLIP: https://github.com/mlfoundations/open_clip
- COCO: https://cocodataset.org/
- Singh et al., Towards VQA Models That Can Read: https://arxiv.org/abs/1904.08920
- TextVQA, sitio del benchmark: https://textvqa.org/
- Dataset TextVQA de Facebook en Hugging Face: https://huggingface.co/datasets/facebook/textvqa
- SmolVLM-256M-Instruct, tarjeta de modelo y API: https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct
- Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks: https://arxiv.org/abs/2005.11401
- Repositorio del curso: https://github.com/kapumota/CC-0F4
