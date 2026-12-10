### CC0F4 - Quinta Práctica Calificada
#### Robustez, evaluación y transferencia de sistemas de inteligencia artificial

**Curso:** CC0F4 - Tópicos de Ciencia de la Computación I  
**Periodo:** 2026-2  
**Cobertura:** Semanas 13 a 15 según la programación del curso, con integración de las entregas anteriores  
**Duración propuesta:** 5 días calendario  
**Modalidad:** individual, excepto el grupo de dos estudiantes previamente autorizado  
**Entregables:** repositorio GitHub y video individual de demostración técnica; máximo 4 diapositivas de contenido como apoyo opcional al video  
**Nota máxima:** 20 puntos

### 1. Propósito

Evalúa la configuración seleccionada en PC4 frente a condiciones distintas de las utilizadas para desarrollarla. Identifica sus límites de confiabilidad y realiza una pequeña prueba de transferencia hacia otra línea de IA pertinente a tu proyecto. No se exige reconstruir el sistema ni producir una aplicación multimodal completa.

### 2. Experimento obligatorio: robustez y confiabilidad

Congela la configuración y selecciona 6 casos nuevos del dominio con respuestas o criterios de éxito independientes del sistema. No utilices los casos para ajustar prompts, parámetros o reglas. Para cada caso construye una variante controlada que represente una dificultad realista:

- Dos casos con evidencia incompleta o ausente.
- Dos casos con distractores, conflicto entre fuentes o información desactualizada.
- Dos casos con variación de formato, paráfrasis o fallo de una herramienta.

Declara el resultado esperado de cada variante antes de ejecutar. Una alteración puede cambiar el resultado correcto (por ejemplo, de responder a abstenerse); no presupongas que todas deben conservar la misma salida. Los documentos reales no deben alterarse de forma encubierta: registra las perturbaciones por separado.

Evalúa los 6 casos originales y sus 6 variantes. Realiza 3 ejecuciones por caso en cada condición si el sistema es estocástico (36 ejecuciones en total); si es determinista, basta una ejecución por caso en cada condición y se declara no aplicable la estimación de confiabilidad estocástica. No ajustes el sistema entre ejecuciones.

Reporta:

- Tasa de éxito por condición y diferencia entre ambas.
- Tasa de respuestas sin respaldo, y tasa de abstención correcta sobre los casos que la requieren (con denominadores explícitos).
- Para ejecuciones estocásticas, proporción de tareas con tres éxitos de tres intentos (pass³ empírico). Calcula por separado para originales y variantes.
- Costo medio en las mismas unidades de PC4 y dos errores explicados mediante sus trazas, cuando existan.

#### Interpretación y cálculo de pass³ empírico

**pass³ empírico** es una métrica de confiabilidad que mide la proporción de tareas que un sistema resuelve correctamente en los tres intentos realizados bajo la misma condición experimental. A diferencia de la tasa de éxito promedio, permite evaluar la consistencia del sistema ante la variabilidad de sus ejecuciones.

Realiza los tres intentos de cada tarea de manera independiente, manteniendo fija la configuración y restaurando el estado inicial correspondiente a la tarea antes de cada intento. Si utilizas semillas aleatorias, registra una semilla distinta por intento. No permitas que las ejecuciones anteriores proporcionen información adicional a las siguientes.

Para calcular pass³ empírico, cuenta cuántas de las seis tareas se completaron correctamente en los tres intentos y divide ese número entre seis. Una tarea que falla en al menos un intento no cuenta como éxito repetido. Realiza el cálculo por separado para los casos originales y sus variantes.

La tasa de éxito promedio, en cambio, considera todas las ejecuciones individuales: divide el número de ejecuciones exitosas entre las 18 ejecuciones de cada condición estocástica. Para sistemas deterministas, calcula la tasa sobre las seis ejecuciones de cada condición.

**Ejemplo didáctico (no corresponde a resultados experimentales reales):**

| Tarea | Intento 1 | Intento 2 | Intento 3 | Éxito repetido |
|---|---|---|---|---|
| T1 | Éxito | Éxito | Éxito | Sí |
| T2 | Éxito | Fallo | Éxito | No |
| T3 | Éxito | Éxito | Éxito | Sí |
| T4 | Éxito | Éxito | Fallo | No |
| T5 | Éxito | Éxito | Éxito | Sí |
| T6 | Fallo | Éxito | Éxito | No |

- **Tasa de éxito promedio:** 15 de 18 ejecuciones (83,33 %).
- **pass³ empírico:** 3 de 6 tareas (50 %).
- **Interpretación:** aunque la tasa de éxito promedio es elevada, solamente la mitad de las tareas se resolvió correctamente en los tres intentos observados.

La métrica se denomina empírica porque se calcula a partir de ejecuciones observadas. No representa una garantía de éxito en futuros intentos. Tampoco debe confundirse con pass@k, que evalúa la probabilidad de obtener al menos un éxito entre k intentos; passᵏ exige que todos los intentos sean exitosos.

**Lectura obligatoria:** Yao et al. (2024), [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045). Consulta la definición matemática de passᵏ y su diferencia respecto de pass@k. Repositorio del benchmark: https://github.com/sierra-research/tau-bench.

Distingue éxito promedio de confiabilidad repetida. Si utilizas LLM-as-Judge, contrasta sus decisiones con las referencias humanas y registra desacuerdos; no utilices su juicio como única verdad de referencia. No afirmes generalización estadística a partir de seis casos. Para los fundamentos y limitaciones de LLM-as-Judge, consulta Zheng et al. (2023), [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).

### 3. Transferencia hacia otra línea de IA

Selecciona una extensión pequeña del proyecto hacia una de estas líneas: razonamiento sobre grafos, IA multimodal, IA neuro-simbólica, aprendizaje automático, incertidumbre y calibración, verificación automática o adaptación de modelos.

Formula una pregunta técnica, identifica los componentes reutilizables y los nuevos supuestos, e implementa una prueba mínima sobre 3 casos adicionales pertinentes. Compara el comportamiento de la configuración original con la extensión sobre los mismos casos cuando ambas admitan la entrada; si no, declara la incompatibilidad y utiliza un baseline simple pertinente. Registra una métrica, un fallo o limitación y la próxima hipótesis que investigaría. No se exige entrenar modelos ni demostrar superioridad con tres casos.

| Tema registrado | Posible transferencia |
|---|---|
| Riesgo de mercado | Incertidumbre predictiva o detección de cambios temporales. |
| Contrataciones públicas OCDS | Document AI: evidencia tabular o visual auténtica. |
| Contradicciones normativas | Razonamiento neuro-simbólico con reglas y excepciones. |
| Revisión científica | Grafos de citas y recuperación de evidencia relacionada. |
| Pedagogía automatizada | Modelado del conocimiento del estudiante o evaluación multimodal. |
| Elegibilidad laboral | Satisfacción de restricciones y explicación de decisiones. |
| Vulnerabilidades CVE/CWE | Grafos de conocimiento de relaciones públicas CVE/CWE. |
| Documentos regulatorios | Document AI: tablas, estructura o recuperación multimodal. |
| Auditoría de respuestas LLM | Verificación de afirmaciones e incertidumbre. |
| Incidentes DevSecOps | Detección de anomalías en registros autorizados u offline. |

Los ejemplos son orientativos. Para multimodalidad, justifica las modalidades y utiliza evidencia real; no basta convertir texto en imagen. Una prueba con tres casos es un piloto de factibilidad, no validación científica definitiva.

### 4. Entrega y video

Añade `pc5/` al mismo repositorio: README, código o notebook ejecutable, casos y referencias permitidas, resultados por ejecución, trazas, prueba de transferencia, instrucciones de reproducción y enlace al video individual (y diapositivas, si se utilizan). Incluye una fuente primaria relacionada con la extensión y declara uso de IA y aportes individuales cuando corresponda. Conserva los resultados desfavorables y el commit evaluado en PC4.

No habrá exposición presencial ni virtual en directo, ni ronda de preguntas. La evaluación del dominio técnico se realizará mediante un video de 8 a 10 minutos por estudiante. En el grupo de dos estudiantes previamente autorizado, el repositorio puede ser compartido, pero cada integrante debe entregar su propio video y explicar sus contribuciones individuales.

El video debe incluir:

- Identificación del estudiante, tema del proyecto y commit evaluado. Explicación de la configuración congelada y su relación con PC4.
- Explicación de los casos originales, las variantes, los resultados esperados y el protocolo de robustez, incluyendo la demostración de una ejecución real con código, entradas, salidas y trazas.
- Cálculo e interpretación de las métricas de éxito, confiabilidad, respuestas sin respaldo, abstención y costo cuando correspondan, utilizando los resultados registrados en el repositorio. Explica los errores observados, si existen, y los límites de la evidencia.
- Explicación y demostración de la prueba de transferencia, los componentes reutilizados, el baseline, la métrica y una limitación o fallo.
- Respuesta razonada a la pregunta obligatoria indicada a continuación.

La narración debe ser propia del estudiante. No basta leer diapositivas, mostrar capturas estáticas o presentar resultados sin explicar su procedencia. No se califica la edición audiovisual. El enlace debe estar en `pc5/README.md`, ser accesible al docente sin solicitar permisos adicionales y permanecer disponible durante la evaluación y el periodo de reclamos. El video y los resultados deben corresponder al mismo commit evaluado.

**Pregunta obligatoria que debe responderse en el video:** ¿Por qué un sistema con una tasa de éxito promedio superior al 80 % puede presentar un pass³ empírico de solamente el 50 %? ¿Qué implicaciones tendría este comportamiento en el dominio de tu proyecto?

### 5. Rúbrica

| Criterio | Puntos |
|---|---:|
| Video individual y dominio técnico: robustez y demostración (3), métricas, confiabilidad y límites, incluida la pregunta obligatoria (4), transferencia (3) | 10 |
| Evaluación reproducible de robustez (4) y piloto de transferencia reproducible (2) | 6 |
| Fundamentos y fuente primaria | 2 |
| Claridad, trazabilidad y organización | 2 |
| **Total** | **20** |

La ausencia de un video accesible y evaluable implica 0 de los 10 puntos correspondientes al video. La ausencia de evidencia en el repositorio se califica en los criterios correspondientes; el video no sustituye el código, los resultados ni las trazas. Los criterios se califican de manera independiente según la evidencia presentada. En el grupo autorizado, el puntaje del video es individual.

No se exige GPU, APIs de pago, interfaces gráficas ni entrenamiento de modelos. Las simulaciones solo sirven para pruebas funcionales; no sustituyen la inferencia real cuando se evalúa un LLM. No se premia ocultar errores ni obtener puntuaciones perfectas sin evidencia.

**Material de referencia:** [Programación del curso CC0F4](https://github.com/kapumota/CC-0F4/blob/main/README.md).
