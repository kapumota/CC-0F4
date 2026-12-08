### Lectura 14:  Aprendizaje contrastivo, CLIP y recuperación multimodal

#### 1. De la recuperación textual a la recuperación entre modalidades

En la recuperación textual, una consulta y los documentos candidatos pertenecen a la misma modalidad. En la recuperación multimodal, una frase puede servir para buscar una imagen y una imagen puede utilizarse para encontrar una descripción. El problema es que el texto llega como una secuencia de tokens, mientras que una imagen se representa mediante píxeles. Sus estructuras originales no se pueden comparar directamente.

Un modelo de dos codificadores, también llamado *dual encoder*, transforma cada modalidad por separado. El codificador visual produce una representación numérica de la imagen y el textual produce otra de la descripción. Ambos resultados tienen la misma cantidad de componentes y están entrenados para situar cerca las representaciones de pares relacionados. A estas representaciones se las denomina *embeddings*. Su utilidad no depende de que un componente aislado tenga una interpretación humana, sino de las relaciones que el entrenamiento ha aprendido entre representaciones.

#### 2. Normalización y similitud coseno

Dos embeddings pueden apuntar en direcciones parecidas y, sin embargo, tener magnitudes muy distintas. Si se comparan directamente mediante producto punto, un vector de magnitud grande podría recibir una puntuación elevada por su tamaño y no por su proximidad semántica. La normalización elimina ese efecto de escala al hacer que todas las representaciones tengan la misma longitud antes de compararlas.

Después de normalizar, el producto punto expresa la similitud coseno: dos representaciones orientadas en la misma dirección reciben mayor similitud que dos representaciones alejadas angularmente. Esta operación no corrige por sí sola los sesgos del modelo ni demuestra que una descripción sea verdadera. Su función es establecer un criterio de comparación coherente para ordenar candidatos. En el cuaderno, comprueba cómo un cambio en la magnitud de los embeddings puede alterar un ranking sin normalización y por qué la normalización evita ese problema.

#### 3. Arquitectura de CLIP y OpenCLIP

CLIP combina un codificador de imágenes y otro de textos. El primero puede basarse en una red convolucional o en un Vision Transformer, y el segundo convierte los tokens de una descripción en una representación global. Durante el entrenamiento, ambos aprenden a producir embeddings comparables para imágenes y textos asociados.

CLIP no es un modelo de generación de respuestas: su salida principal es una representación que permite calcular similitudes. Una imagen recuperada con puntuación alta no demuestra que todos los detalles de la descripción estén presentes. OpenCLIP proporciona implementaciones y checkpoints con distintas arquitecturas y datos de entrenamiento. Para reproducir un experimento, registra tanto la arquitectura como los pesos usados, cambiar cualquiera de ellos cambia el sistema evaluado.

#### 4. La matriz de similitud y la temperatura

Durante el entrenamiento se reúne un lote de pares imagen-descripción que se consideran correspondientes. Cada imagen se compara con todos los textos del lote y cada texto con todas las imágenes. Las comparaciones forman una matriz: su diagonal representa los pares asociados y las demás posiciones ofrecen candidatos alternativos contra los que aprende el modelo.

Antes de aplicar la función que transforma las puntuaciones en probabilidades relativas, el procedimiento ajusta su escala mediante una temperatura. Una temperatura baja hace que las diferencias entre candidatos tengan más peso y concentra la distribución en los mejor puntuados. Una temperatura alta suaviza esas diferencias. Por ello la temperatura afecta el aprendizaje y los gradientes, no es un simple parámetro de presentación. Algunas implementaciones aprenden internamente una escala relacionada con su inversa.

#### 5. Cómo funciona la pérdida contrastiva InfoNCE

La pérdida contrastiva enseña al modelo a distinguir el par correspondiente de los candidatos alternativos del lote. Si se toma una imagen como consulta, el entrenamiento favorece que su descripción asociada alcance una puntuación relativa mayor que las otras descripciones. Cuando la descripción correcta recibe poca probabilidad relativa, la penalización es mayor. Al mejorar su posición, la penalización disminuye.

El procedimiento se repite en sentido inverso: cada texto actúa como consulta y las imágenes del lote compiten por ocupar la posición correcta. La formulación simétrica de InfoNCE combina ambas direcciones para que el espacio compartido resulte útil tanto al buscar textos con imágenes como al buscar imágenes con textos. Esto no garantiza que las métricas de ambos sentidos sean iguales. Las consultas, los candidatos y la cantidad de respuestas consideradas relevantes son diferentes.

#### 6. Negativos del lote y falsos negativos

En el aprendizaje contrastivo se denomina *negativo* a un candidato tratado como no correspondiente a la consulta. Los ejemplos alternativos del mismo lote son útiles porque permiten entrenar sin crear manualmente una lista independiente de errores para cada par. Sin embargo, que dos elementos no formen el par registrado no significa que sean incompatibles en términos semánticos.

Una fotografía de un perro sobre césped puede coincidir con varias descripciones, y dos fotografías diferentes pueden satisfacer una misma frase. Cuando el entrenamiento trata uno de esos pares plausibles como incorrecto, aparece un *falso negativo*. Este problema es especialmente relevante en MS COCO, donde una imagen posee varias descripciones humanas. En la evaluación imagen a texto, todas las descripciones asociadas a una imagen deben reconocerse como relevantes, ignorarlas introduciría errores en las métricas.

#### 7. Datos reales: MS COCO y la modalidad ligera

MS COCO val2017 contiene 5.000 imágenes con anotaciones de descripciones elaboradas por personas. La versión ligera del laboratorio trabaja con una selección fija y documentada de imágenes originales, junto con sus descripciones e identificadores oficiales. No fabrica imágenes, captions ni resultados para completar el conjunto. Esa decisión permite practicar recuperación multimodal en computadoras menos potentes sin abandonar la procedencia real de los datos.

El tamaño del conjunto evaluado debe acompañar siempre a los resultados. Una recuperación sobre 48 imágenes no representa el rendimiento sobre 5.000: al reducir los candidatos, la tarea cambia y pueden variar las métricas. Tampoco debe confundirse la partición val2017 con el conjunto denominado Karpathy 5K por el solo hecho de compartir una cifra aproximada. La composición y el protocolo deben comprobarse antes de comparar resultados publicados.

#### 8. Recuperación de imagen a texto y de texto a imagen

En recuperación de imagen a texto, también denominada I2T, la entrada es una imagen y el sistema ordena las descripciones según su similitud. Se consideran relevantes todas las captions asociadas a la imagen consultada y se observa la posición de la primera descripción correcta.

En recuperación de texto a imagen, o T2I, la entrada es una descripción y los candidatos son imágenes. La anotación vincula esa descripción con una imagen positiva, aunque otras fotografías podrían describir la misma escena sin figurar como relevantes. Los dos sentidos comparten embeddings y una medida de similitud, pero no comparten necesariamente el mismo número de consultas ni la misma estructura de respuestas correctas.

#### 9. Empates y posición del primer resultado correcto

Las métricas dependen de cómo se ordenen los candidatos con puntuaciones idénticas. Si un candidato incorrecto empata con la respuesta correcta, una regla favorable podría colocar primero al positivo sin que la similitud permita distinguirlos. El laboratorio utiliza una regla pesimista: ante un empate, los candidatos incorrectos se sitúan por delante del primer positivo. Los positivos que empatan entre sí no se penalizan mutuamente.

Considera dos imágenes con igual puntuación, una de ellas asociada oficialmente a la descripción consultada. Con la regla pesimista, el positivo queda después de la incorrecta. Esta decisión puede cambiar el resultado de Recall@1, por lo que debe declararse antes de calcular las métricas y comprobarse mediante pruebas de código.

#### 10. Recall@k, MRR y distribución de posiciones

Recall@k expresa qué proporción de consultas encuentra al menos un resultado relevante entre los primeros k candidatos. Recall@1 exige que el primer candidato sea correcto, mientras que Recall@5 y Recall@10 admiten una lista más larga. Estas métricas miden recuperación, no la capacidad de un modelo para generar explicaciones ni la veracidad completa de las descripciones.

MRR, o rango recíproco medio, considera la posición del primer resultado relevante en todas las consultas. Concede mayor importancia a los aciertos situados al principio y reduce progresivamente la contribución de los que aparecen más abajo. Para no ocultar una acumulación de fallos detrás de un promedio, examina también la mediana y el percentil 90 de las posiciones. En la versión ligera, interpreta siempre las cifras dentro del tamaño y la selección de candidatos utilizados.

#### 11. Negativos difíciles, margen y errores de recuperación

Un **negativo difícil** (*hard negative*) es un candidato no marcado como relevante que el modelo considera muy similar a la consulta. En texto a imagen, se identifica buscando la fotografía incorrecta con mayor puntuación. La diferencia entre la puntuación de la imagen positiva y la de ese negativo difícil se llama **margen**.

Un margen claramente positivo indica que el modelo separa la respuesta anotada de su competidor más cercano. Un margen positivo pequeño describe un acierto frágil, uno nulo o negativo indica que, bajo la regla de empates establecida, al menos un candidato incorrecto empata o supera al positivo. El margen complementa las métricas de ranking porque distingue aciertos sólidos, aciertos ajustados y fallos.

No todos los negativos difíciles son errores semánticos. Como las anotaciones de COCO no describen exhaustivamente todas las relaciones posibles entre imágenes y textos, una fotografía marcada como incorrecta puede representar igualmente la frase. Antes de concluir que el modelo falla, examina la imagen recuperada y sus descripciones originales. Clasifica el caso como error claro, falso negativo plausible o ambiguo, y justifica tu decisión con evidencia.

#### 12. Observa una búsqueda real

Las métricas generales no muestran cómo se comporta el sistema ante una consulta concreta. En el laboratorio, escribe o selecciona una descripción real y observa las imágenes mejor puntuadas. Compara la imagen anotada con las alternativas, identifica qué elementos de la escena parecen influir en la recuperación y revisa los casos donde el orden no coincide con las anotaciones.

La función `top_k_imagenes` utiliza los embeddings ya obtenidos para ordenar candidatos. Esta misma capacidad se reutiliza en la Semana 15 como componente de recuperación de evidencia visual. La continuidad entre ambas semanas se basa en resultados e identificadores verificables, no en volver a generar ejemplos inventados.

#### 13. Incertidumbre y agrupación por imagen

Las descripciones de una misma imagen están relacionadas: comparten contenido visual y suelen repetir objetos, acciones o relaciones. Por eso no conviene tratarlas como observaciones totalmente independientes al calcular incertidumbre. Si se remuestrean captions una a una, los intervalos pueden aparentar mayor precisión de la que corresponde a la diversidad real de imágenes.

El laboratorio usa bootstrap agrupado por imagen. En cada repetición se seleccionan imágenes con reemplazo y se conservan juntas las descripciones asociadas a cada una. Con esas muestras se recalculan las estadísticas para observar cuánto varían. Los intervalos resultantes informan sobre la estabilidad dentro del conjunto evaluado, pero no prueban que el comportamiento se generalice a otra población. Con un subconjunto pequeño, interpreta esa incertidumbre con especial cautela.

#### 14. Contaminación y amenazas a la validez

Las imágenes y captions de COCO son públicas y podrían haber formado parte de grandes colecciones de entrenamiento. Sin una auditoría específica, no se puede asegurar que un checkpoint nunca haya visto imágenes o textos semejantes. A ello se suman diferencias en preprocesamiento, tokenización, versiones de pesos, precisión numérica y reglas de evaluación.

Para que una comparación entre CPU y GPU sea interpretable, conserva el mismo checkpoint, los mismos identificadores de imágenes, las mismas descripciones y el mismo criterio de empates. Registra también el dispositivo usado y distingue una inferencia nueva de la reutilización de embeddings guardados. Una diferencia numérica pequeña entre dispositivos no debe confundirse automáticamente con una mejora científica del modelo.

#### 15. Costo computacional y reutilización de embeddings

El costo de la recuperación depende de cuántas imágenes y descripciones deben compararse y del tamaño de sus embeddings. Evaluar todos los pares exige más operaciones conforme crecen ambos conjuntos. En sistemas grandes, conviene procesar las comparaciones por bloques para evitar reservar una matriz completa de similitudes en memoria.

La etapa más costosa en equipos modestos puede ser cargar y ejecutar el codificador visual. Para aliviarla, el laboratorio reduce la cantidad de imágenes reales, procesa entradas por lotes pequeños y permite reutilizar embeddings previamente calculados. La caché debe conservar información suficiente para identificar el modelo y los datos de origen. No utilices representaciones antiguas como si pertenecieran a un experimento nuevo si cambiaste el checkpoint, las imágenes o sus descripciones.

#### 16. Laboratorio y exposición E5

En el laboratorio, recupera imágenes a partir de captions reales e interpreta los primeros resultados. Identifica consultas que funcionen bien y otras donde aparezcan negativos difíciles. Examina las descripciones originales para distinguir errores genuinos de coincidencias plausibles no recogidas en las anotaciones. Compara Recall@1, Recall@5, Recall@10 y MRR, explica qué informa cada medida y por qué no es correcto extrapolar directamente las cifras del subconjunto ligero al conjunto completo.

La exposición E5 requiere una fuente primaria, como el artículo original de CLIP o la documentación técnica de OpenCLIP, y un miniexperimento propio. Puedes aprovechar el análisis de márgenes, el efecto de los empates o la clasificación de negativos difíciles, siempre que informes los datos usados y el procedimiento. La exposición debe conectar el aprendizaje contrastivo con los resultados observados y reconocer las principales amenazas a la validez.


#### Referencias y fuentes

- Radford et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision*. https://arxiv.org/abs/2103.00020
- OpenCLIP, implementación y documentación: https://github.com/mlfoundations/open_clip
- MS COCO, sitio oficial: https://cocodataset.org/
- LAION, checkpoint ViT-B/32 del experimento: https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K
- Repositorio del curso: https://github.com/kapumota/CC-0F4
