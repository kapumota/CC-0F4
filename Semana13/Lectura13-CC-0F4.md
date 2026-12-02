### Lectura 13. Evaluación experimental de agentes, graders y trazas

#### Propósito y resultados de aprendizaje

Esta semana cierra la unidad de agentes y prepara la unidad multimodal. Un agente no se evalua por la cantidad de pasos que ejecuta, sino por el resultado verificable de sus acciones. Al finalizar, el estudiante debe distinguir exactitud de respuesta, calidad de evidencia, cumplimiento de contratos, costo y estabilidad; implementar graders deterministas; interpretar un juez LLM con controles humanos; y explicar las condiciones de uso de `pass@k` y `pass^k`.

La sesión de teoría dura dos horas. El laboratorio de cuatro horas reutiliza HotpotQA y, cuando estan disponibles, las trazas reales de la Semana 11. No vuelve a entrenar un modelo ni a ejecutar todo el piloto. En el curso se observaron 7.405 preguntas de recuperación y un piloto exploratorio de 16 preguntas con Qwen. Un piloto de 16 preguntas sirve para estudiar fallos concretos, no para establecer superioridad estadística.

#### 1. Unidad experimental y sistema evaluado

Antes de medir debemos fijar la unidad: pregunta, intento, documento, paso de herramienta o ejecucion completa. Si dos sistemas reciben el mismo conjunto de preguntas, tenemos un experimento pareado por pregunta. Si una pregunta contiene diez parrafos candidatos, los resultados corresponden a recuperación dentro del conjunto entregado y no a busqueda abierta por toda Wikipedia.

Definimos la ejecucion de un agente como una secuencia ordenada de observaciones y acciones:

\[
\tau_i = (q_i, e_{i,0}, a_{i,1}, e_{i,1}, \ldots, a_{i,T}, y_i, c_i),
\]

donde \(q_i\) es la consulta, \(e\) la evidencia visible, \(a\) una acción, \(y_i\) la respuesta final y \(c_i\) los costos. No basta guardar la respuesta: sin la evidencia observada ni la causa de terminacion no podemos distinguir un acierto razonado de un acierto accidental.

Un protocolo experimental declara por adelantado los modelos, revisiones, prompts, semillas, particiones, maximo de llamadas, presupuestos de contexto, normas de finalizacion y métricas. Cambiar cualquiera de estos valores despues de mirar los resultados exige documentar una nueva corrida.

#### 2. Cinco planos de evaluación

Un evaluador completo separa al menos cinco planos:

- Calidad de respuesta. Se compara la respuesta con referencias humanas o con un oráculo ejecutable.
- Recuperación de evidencia. Se comprueba que las oraciones necesarias se encuentren entre las observadas.
- Uso correcto de herramientas. Se verifica que los argumentos y permisos cumplan contratos.
- Coherencia de citacion. Una cita debe pertenecer a una observación efectivamente recibida. Su existencia no demuestra que respalde la respuesta.
- Eficiencia y estabilidad. Se reportan llamadas, tokens, tiempo, paradas y variacion entre intentos.

Estas magnitudes no son intercambiables. Un agente puede obtener EM alto con citas incorrectas; otro puede recuperar todos los hechos necesarios y producir una respuesta equivocada. Una llamada adicional puede mejorar la respuesta o solo encarecerla.

#### 3. Respuestas: EM, precisión, recall y F1

En HotpotQA se normalizan mayusculas, signos de puntuacion y articulos ingleses. `Exact Match` (EM) vale 1 cuando las respuestas normalizadas son identicas. Para respuestas como nombres compuestos, F1 por tokens ofrece una medida de superposicion:

\[
P = \frac{|P_{tokens}\cap G_{tokens}|}{|P_{tokens}|}, \qquad
R = \frac{|P_{tokens}\cap G_{tokens}|}{|G_{tokens}|},
\]

\[
F_1=\frac{2PR}{P+R}\quad \text{si }P+R>0; \qquad F_1=0\text{ en otro caso}.
\]

La interseccion de tokens se calcula como multiconjunto, no como conjunto: si una palabra aparece dos veces, el conteo importa. Las respuestas especiales `yes`, `no` y `noanswer` se tratan con cuidado para evitar coincidencias parciales engañosas.

Ejemplo: la referencia es `Del Amitri`, pero el sistema responde `Amitri`. El EM es cero; los tokens compartidos permiten F1 parcial. Ninguna de las dos métricas prueba que las citas sean correctas.

#### 4. Evidencia y condiciones de citacion

HotpotQA identifica hechos de apoyo mediante pares \((título, índice\ de\ oracion)\). Definimos \(G_i\) como el conjunto de hechos de apoyo, \(O_i\) como los hechos que el agente observo y \(C_i\) como los que finalmente cito.

Una primera propiedad estructural obligatoria es

\[
C_i \subseteq O_i.
\]

Si una cita no fue observada, la traza es invalida aunque por coincidencia el texto de la respuesta coincida con la referencia. De igual manera, verificar \(C_i\subseteq O_i\) no garantiza soporte semantico: puede citarse un hecho observado pero irrelevante.

Para comparar citas con la anotacion, definimos \(TP=|C_i\cap G_i|\), \(FP=|C_i-G_i|\), \(FN=|G_i-C_i|\). Calculamos precisión, recall y F1 de soporte. El evaluador debe conservar la lista de citas y sus identificadores, no solo el promedio final.

Hay dos razones para no interpretar el F1 de soporte como verdad absoluta. Primero, la anotacion humana puede ser incompleta. Segundo, una cita puede contener una inferencia apoyada por varias frases y no corresponder exactamente con el índice anotado. Por eso una auditoria manual de errores sigue siendo necesaria.

#### 5. Métricas conjuntas

La evaluación conjunta combina respuesta y soporte. Una forma empleada en HotpotQA combina la precisión y el recall de ambos componentes:

\[
P_{joint}=P_{answer}P_{support}, \qquad
R_{joint}=R_{answer}R_{support},
\]

\[
F_{1,joint}=\frac{2P_{joint}R_{joint}}{P_{joint}+R_{joint}}
\]

cuando el denominador es positivo. Un agente que responde bien pero no cita los hechos pertinentes debe recibir un puntaje conjunto inferior al de otro que cumple ambos aspectos. Hay que indicar si la métrica se calcula para todas las preguntas o solo para intentos validos.

#### 6. Trazas invalidas y denominadores

Un error frecuente consiste en descartar filas con JSON malformado y luego reportar el promedio solo sobre respuestas exitosas. Esto introduce sesgo de supervivencia. Debemos distinguir tres denominadores:

- Total de preguntas del benchmark.
- Total de preguntas intentadas por una arquitectura.
- Total de intentos estructuralmente validos.

Para un piloto de 16 preguntas, la comparación principal entre dos arquitecturas puede tomar esas 16 como denominador comun y asignar cero a una terminacion invalida. La tasa de finalizacion valida se reporta por separado. Un puntaje calculado sobre solo tres respuestas validas de un agente no es comparable sin ajuste con el promedio sobre quince respuestas validas del competidor.

Adicionalmente se debe conservar `stop_reason`, el número de llamadas al modelo y los tokens realmente consumidos. No se reemplaza silenciosamente JSON invalido por una respuesta conjeturada.

#### 7. Graders deterministas, programaticos y modelos juez

Un `grader` es una función de evaluación que recibe un artefacto y produce una decisión o puntuacion. Los graders deterministas son ideales cuando existe una condición precisa, como `JSON Schema`, pertenencia de citas a un conjunto observado, calculo EM o validación de una llamada. Son auditables, repetibles y baratos.

Un `LLM-as-Judge` puede valorar criterios semánticamente más complejos, pero su resultado no es automáticamente una referencia fiable. Un juez puede favorecer respuestas más largas, nombres de modelos, posiciones del orden de presentacion o estilos similares al suyo. Para usarlo es necesario definir rubrica, criterio de abstencion, conjunto calibrado de ejemplos con anotacion humana, cegamiento de identidades y auditoria de desacuerdos.

Una pregunta práctica es: ¿el juez debe ver la respuesta gold? Si la ve, puede evaluar cercania a una referencia, pero no es una medida independiente de veracidad. Si también ve la traza, se debe evitar que el texto producido por el agente contenga instrucciones maliciosas dirigidas al juez.

Un protocolo docente minimo compara tres salidas por la misma pregunta: verificacion de esquema, puntuacion EM/F1 y juicio cualitativo de soporte. Si no existe anotacion humana independiente del juicio cualitativo, reportar `evaluacion exploratoria` y no `acuerdo con humanos`.

#### 8. Repetibilidad: pass@k y pass^k

Una sola llamada determinista no permite medir variabilidad. Con \(n\) intentos independientes bajo un protocolo congelado y \(c\) aciertos, el estimador no sesgado del exito de al menos una de \(k\) muestras sin reemplazo es

\[
\widehat{pass@k}=1-\frac{\binom{n-c}{k}}{\binom{n}{k}}, \qquad 1\leq k\leq n.
\]

Para exigir que todas las \(k\) muestras seleccionadas sean correctas se puede calcular

\[
\widehat{pass^k}=\frac{\binom{c}{k}}{\binom{n}{k}}.
\]

Este segundo calculo exige definir explicitamente el muestreo sin reemplazo; bajo intentos Bernoulli independientes con tasa de acierto \(p\), la probabilidad teórica de \(k\) aciertos consecutivos es \(p^k\). No se deben mezclar ambas interpretaciones sin explicar el supuesto. La fórmula de combinaciones vale cero cuando el numerador no admite la selección.

Ejemplo con \(n=5\), \(c=3\), \(k=2\): \(pass@2=1-\binom{2}{2}/\binom{5}{2}=0.9\), mientras \(pass^2=\binom{3}{2}/\binom{5}{2}=0.3\). Que las dos cifras difieran no es un error: contestan preguntas distintas.

Si solo tenemos una corrida de las 16 preguntas del piloto Qwen, NO podemos estimar `pass@2` ni `pass^2` por pregunta. El laboratorio explicara estas fórmulas con combinatoria y dejara constancia de `NO MEDIDO`, en lugar de fabricar intentos.

#### 9. Incertidumbre, comparación pareada y sesgo

Para comparar sistemas sobre las mismas preguntas se calcula \(d_i=m(A,i)-m(B,i)\). La estimacion principal es \(\bar d\), no la diferencia de dos promedios obtenidos sobre muestras distintas. El bootstrap remuestrea preguntas y calcula la distribucion de \(\bar d\). Si varias preguntas provienen de una misma fuente, conviene remuestrear unidades agrupadas, por ejemplo documentos o reuniones.

Con solo 16 preguntas, los intervalos son inestables y los resultados son exploratorios. No basta que la diferencia observada sea grande para concluir superioridad poblacional. Un análisis de fallos por categoria suele ser más productivo que un contraste de hipótesis poco potente.

También importa el presupuesto. Un supervisor con dos trabajadores puede consumir más llamadas y tokens que un agente simple. Si el presupuesto difiere, se esta comparando la configuracion completa y no el efecto aislado de la arquitectura.

#### 10. Integración con las Semanas 11 y 12

La Semana 11 produjo una traza por pregunta y arquitectura con campos como `architecture`, `trace.valid`, `trace.observed`, `trace.cited_ids`, `trace.answer` y `metrics`. El evaluador de la Semana 13 debe leer esta estructura original. Antes de calificar, resuelve cada identificador de cita a su `(title, sent_id)` y comprueba que el texto observado coincide con el contexto de la pregunta. De lo contrario se mezclarian metadatos del agente con datos de referencia.

La Semana 12 estudio presupuestos de contexto y selección adaptativa. En esta semana las métricas se organizan por calidades y costos, pero no se repite el experimento completo de SQuAD. Una inferencia incorrecta en la Semana 11 puede tener tres causas: evidencia no recuperada, evidencia recuperada pero mal utilizada, o error de generación a pesar de evidencia suficiente.

**Interpretación del piloto real de la Semana 11.**

El piloto contiene 32 ejecuciones sobre 16 preguntas
pareadas. La arquitectura single registra 15 de 16
finalizaciones estructuralmente válidas (93,75 %),
mientras supervisor_workers registra 3 de 16 (18,75 %).

De las 14 ejecuciones inválidas, 13 corresponden a
WORKER_JSON_INVALIDO en supervisor_workers y una a
JSON_INVALIDO en single.

La diferencia observada está fuertemente condicionada
por el incumplimiento de los contratos JSON. Por tanto,
los resultados caracterizan la confiabilidad operacional
de las implementaciones evaluadas, pero no permiten
aislar la capacidad de razonamiento de las arquitecturas.

La evaluación principal debe conservar todos los intentos
y asignar cero a las ejecuciones inválidas. Las métricas
calculadas únicamente sobre ejecuciones válidas son
descriptivas y no constituyen una comparación equivalente
entre arquitecturas.

Estos resultados proceden del piloto original de la
Semana 11. No representan nuevas inferencias ni permiten
establecer superioridad estadística.

#### 11. Invariantes y amenazas a la validez

Un evaluador confiable debe cumplir:

1. Los identificadores de consulta son unicos por arquitectura e intento.
2. Cada referencia citada esta en la lista observada por el agente.
3. Los pares título e índice existen en la pregunta original.
4. Una traza marcada invalida nunca recibe puntos positivos por respuesta o soporte.
5. Los resultados agregados indican su denominador y las preguntas sin traza.
6. Los parámetros de calibración no dependen de etiquetas de la partición de prueba.
7. Se distingue el benchmark completo de cualquier piloto reducido.

Estos invariantes permiten probar código sin presentar el test unitario como evidencia de que el agente resuelve HotpotQA.

#### 12. Preguntas de cierre

1. ¿Que cambia si el agente devuelve la respuesta correcta pero cita un parrafo equivocado?
2. ¿Por que una traza invalida debe contar en el denominador de la muestra intentada?
3. ¿Cuando es apropiado usar un juez LLM y cuando un grader programatico?
4. ¿Que supuesto falta para calcular `pass@k` a partir del piloto de la Semana 11?
5. ¿Como se compara una arquitectura con una llamada frente a otra que puede usar dos?
6. ¿Que evidencia adicional permitiria afirmar que las citas realmente sustentan la respuesta?

#### Fuentes tecnicas

- HotpotQA: https://hotpotqa.github.io/
- Yang et al., HotpotQA: A Dataset for Diverse, Explainable Multi-hop Question Answering: https://arxiv.org/abs/1809.09600
- Chen et al., Evaluating Large Language Models Trained on Code, pass@k: https://arxiv.org/abs/2107.03374
- OpenAI, Evals: https://github.com/openai/evals
- Repositorio del curso, Semana 11: https://github.com/kapumota/CC-0F4/tree/main/Semana11

Las referencias bibliograficas describen los metodos originales. Los resultados concretos de clase se obtienen solo de los archivos experimentales ejecutados y conservados en el repositorio.
