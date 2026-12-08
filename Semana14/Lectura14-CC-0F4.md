### Lectura 14. Aprendizaje contrastivo, CLIP y recuperación multimodal

#### Propósito y resultados de aprendizaje

Esta semana abre la unidad multimodal. El objetivo no es aprender una biblioteca de memoria, sino comprender por que dos codificadores entrenados conjuntamente permiten comparar imágenes y textos en un mismo espacio vectorial. 

Al finalizar, el estudiante debe derivar la pérdida contrastiva, explicar la temperatura y la normalización, construir un protocolo de recuperación bidireccional, interpretar R@k y MRR y auditar errores reales sobre MS COCO.

El curso reserva la lectura y el laboratorio. La exposición E5 (aprendizaje contrastivo, VLM, CLIP/OpenCLIP o recuperación multimodal) es un entregable aparte,  el laboratorio ofrece resultados medidos que pueden servir de mini-experimento. La carga experimental del modelo se prepara fuera del horario de clase cuando los equipos solo disponen de CPU.

#### 1. Del retrieval textual a las modalidades distintas

En recuperación textual se comparan consultas y documentos del mismo medio de representacion. En recuperación cruzada, la consulta puedes ser una frase y el candidato una imagen, o viceversa. Esto plantea una dificultad: una secuencia de tokens y una matriz de pixeles no tienen la misma forma ni comparten escala.

Un modelo dual encoder aprende dos funciones:

\[
f_{img}: \mathcal{I} \to \mathbb{R}^d, \qquad
f_{txt}: \mathcal{T} \to \mathbb{R}^d.
\]

Para una imagen \(x\) y un texto \(t\), se calculan vectores \(u=f_{img}(x)\) y \(v=f_{txt}(t)\). Los vectores se normalizan y se comparan con producto punto:

\[
\hat u = \frac{u}{\|u\|_2},\quad
\hat v = \frac{v}{\|v\|_2},\quad
s(x,t)=\hat u^{\mathsf T}\hat v.
\]

Cuando los vectores son unitarios, el producto punto coincide con la similitud coseno y queda en el intervalo [-1,1]. Esto facilita comparar imágenes y textos con magnitudes de activacion distintas.

#### 2. Por qué la normalización cambia el ranking

Sin normalizar, el producto \(u^{\mathsf T}v\) depende de la longitud de ambos vectores. Una imagen cuyo embedding tenga norma grande puedes recibir puntuaciones altas aún si no esta bien alineada semánticamente. Con normalización, la puntuacion depende del angulo. Esto no soluciona por si solo los sesgos del entrenamiento, pero evita que la norma explique arbitrariamente la similitud.

En una práctica, compara dos vectores con direcciones parecidas y normas diferentes. calcula producto punto y coseno. indica cuando el orden cambia. El ejemplo debe ser una demostracion matemática, no una supuesta evaluación con COCO.

#### 3. Arquitectura CLIP y dos codificadores

CLIP utiliza un codificador visual y uno textual. El visual puedes ser una red convolucional o un Vision Transformer; el textual transforma tokens en un vector de la frase. Las proyecciones finales llevan ambos vectores a un espacio comun de dimension \(d\).

La salida no es una respuesta en lenguaje natural. CLIP produce representaciones adecuadas para comparar pares. No responde una pregunta causal ni verifica que una caption sea verdadera en todos sus detalles. En OpenCLIP pueden utilizarse arquitecturas y checkpoints abiertos, pero se deben registrar ambos nombres. Cambiar los pesos cambia el sistema experimental.

#### 4. Construcción de una matriz de similitud

Considere un minibatch de \(B\) pares positivos \((x_i,t_i)\). Despues de codificar y normalizar se construye la matriz \(S\) con

\[
S_{ij}=\frac{\hat u_i^{\mathsf T}\hat v_j}{\tau}, \qquad i,j\in\{1,\ldots,B\}.
\]

La diagonal representa los pares positivos del minibatch. Los elementos no diagonales sirven como negativos dentro del batch. La temperatura positiva \(\tau\) controla la concentracion de la distribución softmax. Cuando \(\tau\) es pequena, las diferencias entre puntuaciones se amplifican; cuando aumenta, las probabilidades se distribuyen de manera más uniforme.

La temperatura no debe interpretarse como una constante puramente estetica. Modifica gradientes y la dificultad efectiva del entrenamiento. En varias implementaciones se aprende una escala logaritmica inversa de la temperatura.

#### 5. Derivación de InfoNCE simétrica

Para cada imagen \(i\), queremos aumentar la probabilidad del texto correcto \(i\) frente a los otros textos del batch:

\[
p(t_i\mid x_i)=\frac{\exp(S_{ii})}{\sum_{j=1}^{B}\exp(S_{ij})}.
\]

La pérdida imagen a texto es

\[
\mathcal L_{I\to T}=-\frac{1}{B}\sum_{i=1}^{B}\log p(t_i\mid x_i).
\]

Analogamente, tomando cada texto como consulta y todas las imágenes como candidatos:

\[
\mathcal L_{T\to I}=-\frac{1}{B}\sum_{i=1}^{B}
\log\frac{\exp(S_{ii})}{\sum_{j=1}^{B}\exp(S_{ji})}.
\]

La pérdida simétrica usual es

\[
\mathcal L=\tfrac12\left(\mathcal L_{I\to T}+\mathcal L_{T\to I}\right).
\]

La simetria entrena ambos sentidos. No significa que sus resultados en un benchmark vayan a ser iguales, porque las poblaciones de consultas y los conjuntos relevantes son distintos.

#### 6. Negativos dentro del batch y falsos negativos

Un negativo es un candidato que el entrenamiento trata como no correspondiente al ejemplo de consulta. En datos reales puedes haber dos fotos casi identicas o dos captions que describen correctamente la misma escena. Si el objetivo solo reconoce una pareja, otros pares semánticamente validos pueden quedar mal etiquetados como negativos.

En COCO cada imagen tiene varias captions humanas. Por eso una evaluación imagen a texto no debe suponer que solo una caption es positiva. El protocolo de laboratorio considera relevantes todas las captions asociadas al identificador de la imagen. Para texto a imagen se reconoce la imagen asociada a cada caption en las anotaciónes, aunque otras imágenes puedan ser semánticamente apropiadas y no esten etiquetadas.

#### 7. MS COCO val2017 como benchmark

La partición val2017 contiene 5.000 imágenes y anotaciónes de captions redactadas por personas. En la versión utilizada por el curso, la unidad de agrupamiento es la imagen. Se conservan las captions originales y sus IDs, no se generan descripciones artificiales con un modelo para completar huecos.

La preparación verifica la cantidad de imágenes, sus archivos y el manifiesto de procedencia. El laboratorio no debe empezar descargando aproximadamente un gigabyte de datos: el docente prepara fuentes y pesos previamente o distribuye las rutas y resultados verificables. Una descarga sin red no se sustituye por muestras sinteticas.

No se debe confundir val2017 con el conjunto denominado Karpathy 5K en muchos articulos. La aparicion del número 5.000 en ambos nombres no garantiza que contengan exactamente las mismas imágenes. Tampoco se puedes descartar solapamiento entre datos de entrenamiento a gran escala y COCO sin una auditoria especifica.

#### 8. Dos tareas de recuperación

En imagen a texto (I2T), cada consulta es una imagen y el sistema ordena todas las captions. Su conjunto de positivos contiene todas las captions de esa imagen. El rango es el de la mejor caption positiva segun la regla declarada.

En texto a imagen (T2I), cada consulta es una caption y el sistema ordena las 5.000 imágenes. La imagen anotada se considera positiva. Si existen aproximadamente cinco captions por imagen, T2I tiene unas cinco veces más consultas que I2T. Promediar todas las captions como si fueran imágenes independientes subestimaria la incertidumbre.

#### 9. Regla de empates definida antes de evaluar

La definicion del rango importa cuando dos candidatos tienen igual puntuacion. Una regla que cuenta solo los candidatos con puntuacion estrictamente mayor favorece al positivo en caso de empate. Para ser conservadores, utilizaremos rango pesimista:

\[
r=1+\#\{\text{negativos con puntuacion mayor o igual que la mejor positiva}\}.
\]

Para una consulta imagen, si hay varias captions positivas con puntuacion maxima, no se penalizan entre si: el conteo de empates incluye solamente los candidatos negativos. Para una consulta texto, solo la imagen anotada es positiva, por lo que todos los otros empates cuentan antes que ella.

Ejemplo: una consulta tiene cuatro candidatos con puntuaciones 0.8, 0.8, 0.6 y 0.4; el segundo es el único positivo. Si se cuentan solo puntuaciones mayores, el rango seria 1; con empate pesimista el rango es 2. La diferencia afecta R@1. Los tests deben incluir este caso.

#### 10. Métricas R@k, MRR y distribución de rangos

Para cada consulta \(i\), sea \(r_i\) el rango del primer positivo. Entonces

\[
R@k=\frac{1}{N}\sum_{i=1}^{N}\mathbf1[r_i\le k], \qquad
MRR=\frac{1}{N}\sum_{i=1}^{N}\frac{1}{r_i}.
\]

R@1 mide la fraccion de consultas cuyo primer candidato es positivo. R@5 o R@10 permiten más candidatos; no equivalen a precisión por caption ni a exactitud generativa. MRR pondera más fuertemente los primeros lugares, pero aún conserva información de los rangos mayores a k.

Se recomienda informar mediana y percentil 90 del rango para entender la cola de fallos. Un promedio global puedes ocultar un subgrupo de consultas sistematicamente mal recuperadas, como escenas densas, texto de baja frecuencia, conteos o relaciones espaciales complejas.

#### 11. Negativos duros y margen

Para una consulta de texto con imagen positiva \(x^+\), el **negativo duro** es la imagen no anotada con mayor puntuación, \(x^-=\arg\max_{x\ne x^+}s(x,t)\). El **margen** es

\[
m(t)=s(x^+,t)-s(x^-,t).
\]

Con la regla de empates pesimista, el rango del positivo es mayor que 1 si y solo si \(m(t)\le 0\). El margen aporta más que R@1: distingue un acierto holgado de uno frágil (\(0<m\ll 1\)) y un fallo por poco de uno rotundo. Su distribución también indica qué tan cerca está el modelo de confundirse.

El negativo duro tiene un segundo papel. Como los qrels de COCO no son exhaustivos, el mejor negativo suele ser el mejor candidato a **falso negativo**: una imagen que también describe la caption. Antes de atribuir un error al modelo conviene leer las captions de ese negativo. En entrenamiento ocurre lo mismo: los negativos duros aportan gradiente, pero si algunos son falsos negativos empujan al modelo en la dirección equivocada.

#### 12. Ver una consulta funcionando

Las métricas agregadas ocultan lo esencial: entra una caption y salen imágenes. Con los embeddings en cache, `top_k_imagenes` ordena las 5.000 imágenes por similitud y devuelve las cinco primeras. Es la misma operación que la Semana 15 usa como recuperador de un sistema de generación con evidencia.

#### 13. Incertidumbre por imagen

Las captions asociadas a una misma imagen no son independientes. Un intervalo calculado remuestreando cada caption sin considerar su imagen puede resultar demasiado estrecho. En el laboratorio se utiliza bootstrap por imagen: se muestrean imágenes con reemplazo y se incorporan todas las captions de cada imagen seleccionada.

Para I2T, la propia consulta ya es una imagen. Para T2I, se remuestrean grupos de captions por `image_id`. La estadística se recalcula con el número total de captions de la muestra. El intervalo percentil 95 por ciento no reemplaza un estudio de replicacion independiente, pero ayuda a cuantificar incertidumbre interna.

#### 14. Riesgos de contaminación y controles

Las imágenes de COCO son públicas y ampliamente reutilizadas. Un checkpoint entrenado con grandes conjuntos web podria haber visto algunas imágenes o captions. Se debe indicar esta amenaza de contaminación y abstenerse de afirmar generalizacion a imágenes nunca vistas sin evidencia adicional.

Otros riesgos son el preprocesamiento inconsistente de las imágenes, la traduccion o modificacion accidental de captions, distintas versiones de tokenizador, pesos descargados sin fijar, y diferencias en la precisión numerica CPU/GPU.

En la práctica se mantiene un mismo checkpoint, un mismo conjunto de candidatos y una misma regla de empates. Solo asi una comparación de recuperación es interpretable.

#### 15. Arquitectura computacional y costo

Con \(N_I\) imágenes, \(N_T\) captions y embeddings de dimension \(d\), calcular todas las similitudes tiene costo \(O(N_IN_Td)\). Guardar la matriz completa requiere \(O(N_IN_T)\) memoria. Para COCO esto puedes ser voluminoso; el código procesa bloques para evitar reservar toda la matriz simultaneamente.

La codificación visual se ejecuta por lotes, la textual en lotes propios y ambos resultados se almacenan con una huella del modelo y los datos. Si el peso o los datos cambian, no debe reutilizarse la cache anterior como si perteneciera a la misma corrida.

#### 16. Laboratorio y exposición E5

En el laboratorio, los estudiantes muestran las cinco imágenes más cercanas para tres fallos, clasifican a mano los 20 negativos duros de menor margen (error genuino, falso negativo plausible o ambiguo) y justifican un caso de fallo en cada dirección usando los IDs oficiales y las captions, comparan R@1, R@5, R@10 y MRR, y explican por que el bootstrap se agrupa por imagen. Deben defender que la pérdida contrastiva se optimiza sobre pares, mientras que las métricas finales se calculan sobre listas ordenadas de candidatos.

E5 es una exposición con fuente primaria (por ejemplo, Radford et al. 2021 o la documentación de OpenCLIP) y un mini experimento propio. Los resultados de este laboratorio (efecto de la regla de empates, distribución de márgenes, clasificación de negativos duros) son candidatos a ese mini experimento, pero no lo sustituyen. Quien exponga debe poder explicar InfoNCE, la temperatura, la normalización, los falsos negativos, el significado de los rangos y al menos dos amenazas a la validez.

#### 17. Preguntas de cierra

1. ¿Que cambia si no normalizamos embeddings antes de calcular su producto punto?
2. ¿Por qué InfoNCE se calcula en ambos sentidos?
3. ¿Que problema causan las captions multiples en la interpretación de negativos?
4. ¿Por qué R@1 puedes cambiar si se modifica la regla de empates?
5. ¿Por qué un bootstrap por caption puedes ser optimista?
6. ¿Que resultados podriamos afirmar sin inferir nunca con el modelo, y cuales no?
7. ¿Por qué un margen positivo pequeño no es lo mismo que un acierto seguro?
8. ¿Por qué el negativo duro puedes ser un falso negativo, y que harías para decidirlo?

#### Referencias y fuentes

- Radford et al., Learning Transferable Visual Models From Natural Language Supervision: https://arxiv.org/abs/2103.00020
- OpenCLIP, implementación y ejemplos: https://github.com/mlfoundations/open_clip
- MS COCO, sitio oficial: https://cocodataset.org/
- LAION, modelo ViT-B/32 del experimento: https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K
- Repositorio del curso: https://github.com/kapumota/CC-0F4
