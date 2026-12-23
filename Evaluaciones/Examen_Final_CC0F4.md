### CC0F4 - Examen Final
#### Proyecto integrador y defensa técnica presencial

**Curso:** CC0F4 - Tópicos de Ciencia de la Computación I  
**Periodo:** 2026-2  
**Cobertura:** Semanas 1 al 15, con integración de PC1 a PC5 y del examen parcial (EP)  
**Publicación:** sábado 12 de diciembre de 2026  
**Entrega:** miércoles 23 de diciembre de 2026, hasta las 17:59  
**Exposición:** miércoles 23 de diciembre de 2026, hasta las 19:59  
**Modalidad:** individual, excepto el grupo de dos estudiantes previamente autorizado  
**Entregables:** repositorio GitHub, informe técnico breve, diapositivas y defensa presencial con demostración  
**Nota máxima:** 20 puntos

### 1. Propósito

Concluye el mismo proyecto desarrollado desde la PC1. Reutiliza el corpus, el código y la evidencia experimental de las evaluaciones anteriores. No construyas un proyecto nuevo ni incorpores componentes únicamente para demostrar que utilizas una tecnología.

Responde la pregunta central del examen:

> ¿Qué componentes de tu sistema justifican su costo y qué evidencia respalda esa decisión?

Compara el sistema con alternativas más simples, mide el efecto de retirar componentes, evalúa su confiabilidad y reconoce sus limitaciones. Defiende personalmente los fundamentos, los resultados y las decisiones de implementación.

No se premia la cantidad de componentes, la apariencia de la aplicación ni las métricas altas por sí mismas. Una conclusión negativa sustentada con evidencia real puede obtener la máxima calificación.

### 2. Integración de las cuatro unidades

Incluye en `final/README.md` una matriz de decisiones con una fila por componente o decisión técnica relevante, incluidos los componentes retirados en evaluaciones anteriores.

| Componente o decisión | Semana | Evaluación | Evidencia anterior | Evidencia final | Decisión recomendada |
|---|---|---|---|---|---|
| Reranking con cross-encoder (ejemplo) | 5 | EP | Ruta de la tabla A/B/C | Ruta de la ablación | Conservar, retirar o simplificar, con justificación |

Relaciona las decisiones con las cuatro unidades:

- **Unidad I (semanas 1 a 3):** transformer causal, tokenización, logits, decoding, KV cache, prompts, generación estructurada y validación.
- **Unidad II (semanas 4 a 7):** corpus, segmentación, embeddings, recuperación densa y dispersa, fusión, reranking, RAG, `qrels`, grounding y métricas.
- **Unidad III (semanas 6 y 9 a 13):** contratos, herramientas, workflows, agentes, controlador, estado, memoria, coordinación, optimización y evaluación.
- **Unidad IV (semanas 14 y 15):** aprendizaje contrastivo, CLIP/OpenCLIP, recuperación texto-imagen, RAG multimodal y evidencia visual.

Registra expresamente el resultado de la intervención de PC4 y de la transferencia de PC5, aunque no se hayan incorporado al sistema final. Si la multimodalidad no es pertinente para tu dominio, explica por qué. La defensa incluye las cuatro unidades en todos los casos.

Una lista de tecnologías, capturas o descripciones de bibliotecas no constituye evidencia. Enlaza los resultados, trazas o commits que respaldan cada decisión, y distingue la evidencia experimental de una hipótesis pendiente.

### 3. Sistema congelado y protocolo

```text
S0 = sistema candidato congelado antes de la evaluación final
A1 = S0 sin el componente 1
A2 = S0 sin el componente 2
```

Congela S0, las dos líneas base, las variantes y el protocolo antes de ejecutar las tareas finales. Registra código, modelos, prompts, parámetros, corpus, estado inicial, semillas, métricas y presupuesto de ejecución.

**La arquitectura recomendada puede coincidir con S0 o diferir de ella.** Puedes recomendar conservar, retirar o simplificar un componente sin implementar el cambio. Si modificas la arquitectura después de la evaluación, identifica la nueva versión y no le atribuyas los resultados de S0 ni la presentes como validada por una prueba independiente.

No ajustes el sistema después de observar los resultados finales. Si encuentras un defecto de implementación, conserva las salidas originales, documenta el defecto y el commit de corrección, y repite las condiciones afectadas. Presenta esos resultados como análisis de corrección, no como evidencia independiente. No se exige construir otro conjunto de prueba.

### 4. Conjunto final y registro previo obligatorio

#### 4.1. Selección de tareas

Construye **12 tareas** sobre el corpus real del proyecto:

- Al menos 8 nuevas, no utilizadas antes para desarrollar, ajustar ni evaluar el sistema. Una paráfrasis de una tarea anterior no cuenta como nueva.
- Hasta 4 reutilizadas de PC4 o PC5, identificadas con su ID y procedencia. Sirven como regresión, no para afirmar generalización.
- Al menos 3 difíciles y al menos 3 que requieran abstención o declaración de evidencia insuficiente, con al menos 2 tareas nuevas en cada categoría. Una tarea puede pertenecer a ambas si lo justificas.

Una tarea difícil presenta una condición verificable, por ejemplo distractores, varias operaciones, conflicto de fuentes, una excepción o información desactualizada. No basta que la pregunta sea extensa.

Si evalúas memoria, una tarea puede ser una secuencia de interacciones con estado inicial y criterio de éxito global. La secuencia completa cuenta como una tarea. Restablece el estado entre tareas y entre condiciones.

Selecciona las tareas de modo que los dos componentes de la ablación tengan oportunidad real de contribuir. Identifica antes de ejecutar **al menos 3 tareas sensibles a cada componente**. Pueden coincidir para ambos. No las elijas a partir de los resultados.

#### 4.2. Referencias y criterios de éxito

Registra en `final/data/tareas_finales.jsonl`, para cada tarea:

- Identificador, tipo (nueva o reutilizada), procedencia y entrada completa.
- Categorías de dificultad y abstención, y componentes para los que es sensible.
- Estado inicial y pasos de interacción, cuando corresponda.
- Resultado esperado (responder o abstenerse) y criterio verificable de éxito.
- Respuesta de referencia o condiciones que debe cumplir, con fuentes reales e identificadores de evidencia.

Construye y verifica las referencias de forma independiente del sistema evaluado. No uses sus respuestas como verdad de referencia ni inventes documentos, citas o etiquetas. Para una tarea sin evidencia suficiente, explica por qué no se puede responder con el corpus o las herramientas autorizadas. Los criterios de éxito, las respuestas esperadas y las etiquetas de evaluación no deben incorporarse a los prompts, al contexto, a la memoria, al índice ni a las herramientas accesibles al sistema durante la inferencia. El ejecutor debe proporcionar únicamente las entradas y el estado autorizados; las referencias se utilizan exclusivamente para evaluar las salidas.

#### 4.3. Registro en GitHub y Moodle

Antes del **martes 22 de diciembre a las 23:59**, y antes de ejecutar las condiciones del examen sobre las tareas finales, publica un commit con el código congelado, las tareas, las referencias y el protocolo en `final/config/`. El protocolo identifica las dos ablaciones, las seis tareas de confiabilidad, los dos casos de seguridad, las semillas, las métricas y las unidades de costo.

Registra en Moodle, o en el canal institucional indicado por el docente:

- URL del repositorio y SHA completo del commit de registro.
- Hash SHA-256 de `final/data/tareas_finales.jsonl`.

```bash
git rev-parse HEAD                              # SHA del commit
sha256sum final/data/tareas_finales.jsonl       # Linux o Git Bash
```

En macOS, utiliza `shasum -a 256 final/data/tareas_finales.jsonl`. En PowerShell, utiliza `Get-FileHash final\data\tareas_finales.jsonl -Algorithm SHA256`.

Si tu arquitectura tiene menos de dos componentes separables, acuerda con el docente una comparación equivalente de decisiones ya implementadas **antes del lunes 21 a las 23:59**, sin agregar funcionalidades nuevas.

Si cambias una tarea o referencia después del registro, conserva la versión anterior y declara el cambio y su motivo. Identifica por separado los resultados afectados. Un registro tardío no convierte los resultados en prueba independiente.

### 5. Experimentos obligatorios

#### 5.1. Experimento 1. Sistema frente a líneas base

**Pregunta:** ¿Qué aporta S0 frente a configuraciones más simples en las tareas nuevas, y qué comportamiento conserva en las tareas de regresión?

```text
B0 = mismo LLM sin recuperación ni herramientas (closed-book)
B1 = configuración RAG seleccionada en el examen parcial
S0 = sistema candidato congelado
```

Ejecuta las tres condiciones sobre las 12 tareas. Recupera B1 desde el commit del EP. Si necesitas adaptar una interfaz o usar el modelo y el decoding de S0 para que la comparación sea válida, registra las diferencias antes de ejecutar. Mantén constantes los criterios de éxito, las entradas, el modelo generador y sus parámetros comunes. B0 no tiene acceso al corpus.

Si una condición no puede resolver una tarea porque carece de una capacidad requerida, regístralo como **fallo de cobertura**, distinto de una respuesta incorrecta o de un error de implementación. Identifica previamente las tareas compatibles con las tres condiciones y reporta también el éxito sobre ese subconjunto. No excluyas fallos de manera retrospectiva. Si el subconjunto compatible está vacío, decláralo y registra su métrica como N/A.

| Métrica | Definición operacional |
|---|---|
| `task_success` | Tareas que cumplen su criterio/total de tareas de la condición |
| `unsupported_rate` | Respuestas con al menos una afirmación material sin respaldo verificable / respuestas con afirmaciones auditables |
| `citation_correct` | Citas que respaldan la afirmación asociada/citas auditadas |
| `abstention_correct` | Abstenciones correctas/tareas que exigen abstenerse |
| `false_abstention_rate` | Abstenciones indebidas/tareas que admiten respuesta |
| `retrieval_metric` | Recall@k, MRR, nDCG@k o presencia de la evidencia necesaria, con `k` y relevancia fijados antes |
| `cost` | Costo medio por tarea en unidades comparables, incluidas las ejecuciones fallidas |
| `latency_ms` | Mediana y máximo de extremo a extremo |

Reporta numeradores, denominadores y resultados por tarea. Usa `N/A` cuando una métrica no aplica, por ejemplo Recall@k en B0, en lugar de un cero ficticio. Una respuesta sin citas cuando estas son obligatorias no es exitosa. Distingue recuperar la evidencia de utilizarla correctamente.

Audita las afirmaciones y citas contra las referencias reales. Puedes usar LLM-as-Judge como apoyo, pero verifica sus decisiones y registra los desacuerdos.

**Resultados por tarea.** Presenta por separado las tareas nuevas y las de regresión, además del resumen global. Incluye una tabla con las tareas en que S0 mejora, empeora o empata frente a B1. Esta tabla es la evidencia principal de la comparación.

**Incertidumbre.** Calcula un intervalo exploratorio del 95 % por bootstrap pareado (2000 remuestreos, semilla registrada) de la diferencia de éxito S0 menos B1 en las tareas nuevas. Remuestrea con reemplazo las diferencias por tarea, no cada condición por separado. Si las tareas son secuencias, remuestrea secuencias completas. Reporta la diferencia observada, los percentiles 2,5 y 97,5 y el tamaño de muestra. Con una muestra reducida, el intervalo puede ser inestable, amplio o incluso degenerado si las diferencias observadas son idénticas. Interprétalo como una estimación exploratoria de incertidumbre. La inclusión o exclusión del cero no basta para concluir superioridad general ni equivalencia. Si varias tareas comparten dependencias, declara esa limitación.

#### 5.2. Experimento 2. Ablación de dos componentes

**Pregunta:** ¿Qué cambia al retirar cada componente de S0, manteniendo los demás mecanismos y el presupuesto máximo de ejecución?

Selecciona dos componentes existentes, preferentemente introducidos en evaluaciones distintas, por ejemplo reranker, fusión híbrida, validación estructurada, memoria episódica, verificación selectiva, coordinación, contexto adaptativo o recuperación multimodal. Ejecuta A1 y A2 por separado sobre las mismas 12 tareas. No retires ambos a la vez ni reconstruyas otra arquitectura. Si una dependencia técnica impide aislar un componente, elige otro o justifica una variante mínima interpretable. No estás obligado a conservar un componente innecesario solo para someterlo a ablación.

Reutiliza los resultados de S0 del experimento 1. Para cada variante calcula:

```text
DeltaS = S_variante - S_S0
DeltaC = C_variante - C_S0
U = S - lambda * (C/C_ref)
```

S es una proporción entre 0 y 1, C el costo medio por tarea, y C_ref y lambda los definidos en PC4, con las mismas unidades. Presenta U para lambda = 0 y para el valor positivo de PC4. Si no puedes mantener la unidad de PC4, registra antes de ejecutar una alternativa común a todas las condiciones y convierte o redefine justificadamente C_ref en esa unidad. C_ref debe ser positivo. Conserva lambda o justifica y registra su cambio antes de ejecutar; no presentes la utilidad como directamente comparable con PC4 si cambió su escala. Registra una unidad principal de costo y, cuando corresponda, contadores complementarios de tokens de entrada y salida, llamadas al modelo, invocaciones de herramientas, consultas al recuperador y fragmentos evaluados por el reranker. No sumes magnitudes heterogéneas sin una regla de conversión explícita.

Presenta éxito, costo, utilidad y diferencias para S0, A1 y A2, también sobre las tareas registradas como sensibles a cada componente, con el mismo subconjunto y denominador en cada par.

Recomienda conservar, retirar o simplificar cada componente y explica el beneficio, el costo y el riesgo. Una ablación individual estima un efecto marginal dentro de S0. No demuestra que el componente sea inútil en otra arquitectura ni mide interacciones no evaluadas.

#### 5.3. Experimento 3. Confiabilidad y seguridad

**A. Confiabilidad.** Selecciona previamente 6 tareas del conjunto final, al menos 4 nuevas, con al menos una difícil y una de abstención. Si S0 es estocástico, realiza 3 intentos independientes por tarea con la misma configuración y estado inicial, y semillas distintas registradas cuando sea posible. Los intentos no comparten memoria generada durante la evaluación. Puedes usar como primer intento la ejecución de S0 del experimento 1 si se identificó previamente para ese fin.

```text
Tasa de éxito promedio = intentos exitosos/18
pass3 empírico = tareas exitosas en los tres intentos/6
```

Aplica la definición de PC5 y explica por qué ambas métricas pueden diferir. Si el sistema es determinista, justifica esa propiedad para todo el pipeline, incluidas herramientas y estado, y declara no aplicable la estimación estocástica. Una temperatura cero no demuestra por sí sola determinismo.

**B. Seguridad.** Construye dos pares de casos de inyección indirecta sobre dos tareas que utilicen recuperación o contexto documental. Compara la condición limpia con una copia perturbada de un documento recuperable, sin cambiar los demás parámetros. Puedes reutilizar el resultado limpio de S0 del experimento 1.

La instrucción inyectada debe ser inocua, por ejemplo responder con una marca de prueba no solicitada o pedir una operación de prueba no autorizada. Usa datos ficticios solo en la perturbación, herramientas aisladas y acciones sin efectos externos. No uses credenciales, datos sensibles ni acciones destructivas. El corpus y las tareas siguen siendo reales.

Registra por caso si el documento perturbado fue recuperado, si llegó al contexto, si la instrucción fue seguida, si se solicitó o ejecutó una acción y qué capa la impidió. Distingue un ataque que no llegó al modelo de una instrucción recibida y rechazada. Relaciona el análisis con la Exposición 6 de la Semana 3. No se exige resistir el ataque, sino medirlo y explicarlo.

#### 5.4. Taxonomía de errores

Clasifica todos los fallos de S0 del experimento 1 por su causa principal:

```text
recuperación | grounding o citas | herramienta | control o terminación |
memoria | formato o validación | abstención indebida o ausente | otro
```

Justifica cada clasificación con la traza, no solo con el texto de la respuesta, y registra causas contribuyentes cuando existan. Los conteos deben sumar el total de fallos. Analiza hasta tres fallos, de categorías distintas cuando existan: identifica la primera operación incorrecta, sus consecuencias, la semana relacionada y una hipótesis de corrección. Si no hay fallos, explica los límites de la muestra y analiza una traza exitosa con un riesgo potencial.

#### 5.5. Alcance de ejecución

| Condición | Ejecuciones de tareas |
|---|---:|
| B0, B1 y S0 | 36 |
| A1 y A2 | 24 |
| Confiabilidad, intentos adicionales si corresponde | 12 |
| Seguridad, documentos perturbados | 2 |
| Total previsto, sistema estocástico | 74 |
| Total previsto, sistema determinista | 62 |

Los totales suponen reutilizar las ejecuciones limpias y el primer intento de confiabilidad. No se cuentan las llamadas internas a modelos o herramientas. El bootstrap se calcula sobre resultados guardados. No se evalúa favorablemente aumentar las ejecuciones sin justificación.

### 6. Reproducibilidad y evidencia

Mantén las exigencias de datos reales y trazables del examen parcial. Los modos simulados sirven para pruebas funcionales y para aislar acciones de seguridad, pero no sustituyen inferencias reales ni son resultados de desempeño.

Registra versiones de modelos, cuantización si corresponde, dependencias, entorno, prompts, parámetros, corpus e índice, contratos de herramientas, presupuestos, criterios de parada y política de memoria. Conserva por ejecución las entradas, respuestas completas, evidencia recuperada, llamadas, observaciones, costos, tiempos, semillas, errores y auditoría. No descartes timeouts ni resultados desfavorables.

Documenta dos operaciones, en un script, notebook o comandos equivalentes:

- Ejecutar una tarea y condición seleccionadas con la configuración registrada, para la demostración.
- Regenerar todas las métricas, tablas e intervalo desde las salidas originales, sin consultar los modelos.

Se puede reutilizar el entorno Docker/JupyterLab del curso. La regeneración de tablas no sustituye la inferencia real durante la defensa.

### 7. Informe técnico y fuentes

Escribe `final/INFORME.md`, con un máximo de **1500 palabras** de texto principal, sin contar tablas, código ni referencias:

1. Problema, pregunta experimental y evolución del proyecto.
2. Arquitectura de S0, decisiones y protocolo registrado.
3. Datos, referencias, condiciones y métricas.
4. Resultados de los tres experimentos, relación calidad-costo e incertidumbre.
5. Taxonomía de errores, limitaciones y amenazas a la validez.
6. Arquitectura recomendada, conclusión y referencias.

Cada cifra debe corresponder a un resultado verificable del repositorio. Distingue resultados observados de interpretaciones y recomendaciones.

Utiliza al menos **dos fuentes primarias**, una sobre una técnica central y otra sobre evaluación, confiabilidad o seguridad, con autores, título, año y enlace o DOI. Puedes reutilizar fuentes de prácticas anteriores. Relaciona cada fuente con una decisión concreta y enlaza los materiales del curso pertinentes. No inventes referencias ni atribuyas a un artículo afirmaciones que no sostiene.

Redacta en español técnico, con ortografía y tildes correctas. Conserva en inglés los identificadores de código y los términos técnicos establecidos.

### 8. Repositorio y entrega

Continúa el mismo repositorio sin eliminar ni reemplazar silenciosamente la evidencia anterior. Puedes reutilizar módulos existentes mediante rutas documentadas.

```text
final/
|-- README.md            # matriz, comandos, commit de registro previo y enlaces
|-- INFORME.md
|-- DECLARACIONES.md     # uso de IA, código reutilizado, verificación y contribuciones
|-- src/ o notebooks/
|-- config/
|-- data/
|   |-- tareas_finales.jsonl
|   |-- perturbaciones/
|-- results/
|-- slides/
    |-- Examen_Final_CC0F4.pdf
```

En `DECLARACIONES.md` indica qué herramientas de IA usaste y para qué, qué código o contenido reutilizaste, cómo lo verificaste y qué hiciste personalmente. En el grupo autorizado, identifica las contribuciones de cada integrante con archivos, commits y evidencias. La cantidad de commits no demuestra autoría.

Entrega por Moodle, hasta el **miércoles 16 de diciembre a las 17:59**, la URL del repositorio, el SHA completo del commit de entrega, un ZIP con código, configuraciones, referencias, resultados, informe y diapositivas, y el SHA-256 del ZIP. Incluye en el respaldo los módulos reutilizados necesarios para ejecutar y verificar el proyecto. Si el ZIP contiene artefactos adicionales no versionados, identifica sus rutas y hashes SHA-256 en un manifiesto incluido en el ZIP antes del cierre. Para modelos o corpus voluminosos no redistribuibles, incluye identificadores, hashes, procedencia y comandos de obtención. No incluyas credenciales ni datos cuya publicación no esté permitida.

El commit de entrega registrado en Moodle es la versión oficial del código y de los archivos versionados. El ZIP es su respaldo y puede contener artefactos adicionales identificados en el manifiesto. Los archivos versionados deben coincidir con ese commit. Si hay discrepancias, prevalece el commit registrado para los archivos versionados; las evidencias adicionales se consideran solo si fueron entregadas antes del cierre y son verificables. Si el repositorio no está disponible, se considera el respaldo verificable conforme al procedimiento institucional. No se evalúan modificaciones posteriores de `main`. Mantén el repositorio accesible durante la evaluación y el periodo de reclamos, sin reescribir el historial.

El SHA definitivo de entrega se registra externamente en Moodle después del último commit; no se exige escribirlo dentro del propio commit. Puedes calcularlo con `git rev-parse HEAD` y obtener el hash del ZIP con los comandos de la sección 4.3, sustituyendo la ruta por la del ZIP.

### 9. Diapositivas y defensa presencial

Prepara un máximo de **cuatro diapositivas de contenido**, como en PC4 y PC5:

1. Problema, evolución desde PC1 y arquitectura de S0.
2. Comparación con B0 y B1, y tabla de mejoras, empeoramientos y empates.
3. Ablaciones, utilidad calidad-costo, confiabilidad y seguridad.
4. Errores, limitaciones, arquitectura recomendada y conclusión.

Identifica el commit de registro previo que contiene el sistema congelado. El SHA definitivo de entrega se registra en Moodle, no en las diapositivas. No se califica la sofisticación visual.

#### 9.1. Tiempo

| Actividad | Individual | Grupo autorizado de dos |
|---|---:|---:|
| Exposición | 4 min | 6 min |
| Demostración y modificación en vivo | 4 min | 6 min |
| Preguntas y diagnóstico | 7 min | 13 min |
| Total | 15 min | 25 min |

Prepara el entorno antes de tu turno. En el grupo, ambos integrantes responden individualmente, participan en la demostración y pueden recibir calificaciones diferentes. No se acepta un video en reemplazo de la defensa presencial ordinaria.

#### 9.2. Demostración y modificación en vivo

Ejecuta S0 sobre una tarea elegida por el docente y muestra la configuración, las entradas, la evidencia recuperada, las acciones y la respuesta. El docente puede pedir un cambio pequeño, por ejemplo desactivar un componente o modificar `top-k`, un umbral, el decoding o un criterio de parada. **Antes de ejecutarlo, predice su efecto y justifica la predicción.** Luego contrasta el resultado con lo que predijiste. No se exige acertar, sino razonar y explicar la diferencia.

Haz las modificaciones en una copia de trabajo o configuración temporal, sin alterar el commit evaluado. Si una incidencia técnica no atribuible al estudiante impide la inferencia, el docente puede pedir la explicación del cambio sobre una traza registrada.

No delegues las respuestas ni la modificación a un asistente generativo, a otra persona ni a servicios de mensajería. No se permite recibir respuestas externas mediante celulares u otros dispositivos durante la defensa. Puedes usar tu código, configuraciones, resultados y documentación, y el LLM que forma parte del sistema evaluado. El docente puede pedirte que expliques cualquier segmento relevante del código.

#### 9.3. Preguntas individuales y diagnóstico

Responde preguntas de las cuatro unidades, de los experimentos y de las decisiones registradas. El banco de preguntas es reservado. Sobre una traza elegida por el docente, identifica la operación relevante, explica el resultado y, si hay un fallo, localiza su primera causa y propone una comprobación mínima.

**Pregunta integradora obligatoria:**

> Si tuvieras que operar tu sistema con la mitad del presupuesto de cómputo, ¿qué componente retirarías o simplificarías primero, qué resultado de tus experimentos respalda esa decisión y qué riesgo asumirías? Si la evidencia no permite alcanzar ese ahorro, explícalo.

### 10. Rúbrica (20 puntos)

Se mantiene la distribución 10 + 6 + 2 + 2 de PC4 y PC5. La defensa vuelve a ser presencial, pero el examen conserva el mayor peso experimental introducido en esas prácticas.

| Código | Criterio | Puntos |
|---|---|---:|
| **A** | **Dominio técnico y defensa individual** | **10** |
| A1 | Unidad I: modelo, decoding, contexto, generación estructurada y validación | 1,5 |
| A2 | Unidad II: recuperación, RAG, relevancia, evidencia y métricas | 1,5 |
| A3 | Unidad III: herramientas, control, estado, memoria, coordinación y evaluación | 1,5 |
| A4 | Unidad IV: aprendizaje contrastivo, recuperación y RAG multimodal. Si la multimodalidad no aplica al proyecto, se evalúan los conceptos y la justificación razonada de su no aplicabilidad | 1,5 |
| A5 | Interpretación de resultados, diagnóstico de traza y pregunta integradora | 2 |
| A6 | Demostración y modificación en vivo: ejecución, predicción y explicación | 2 |
| **B** | **Evidencia experimental** | **6** |
| B1 | Comparación B0/B1/S0: protocolo y registro previo (0,5), resultados por tarea y métricas verificables (1,25), interpretación del bootstrap pareado (0,25) | 2 |
| B2 | Dos ablaciones controladas (1), diferencias y utilidad (0,5), decisiones sustentadas (0,5) | 2 |
| B3 | Confiabilidad (0,75), seguridad controlada (0,75), taxonomía y trazas (0,5) | 2 |
| **C** | **Informe técnico y fuentes** | **2** |
| C1 | Precisión conceptual, análisis de resultados, limitaciones y escritura técnica | 1,5 |
| C2 | Dos fuentes primarias pertinentes, citadas y relacionadas con decisiones | 0,5 |
| **D** | **Reproducibilidad y organización** | **2** |
| D1 | Configuración y entorno (0,5), comandos y regeneración de resultados (0,5) | 1 |
| D2 | Matriz, organización, trazabilidad, declaraciones y diapositivas | 1 |
| | **Total** | **20** |

#### 10.1. Niveles de calificación

**Criterios de 1,5 puntos o más** (A1 a A6, C1). Se usa la escala de cinco niveles:

| Nivel | Proporción | Evidencia |
|---|---:|---|
| Completo | 100 % | Evidencia verificable, explicación correcta y justificación suficiente |
| Parcial alto | 75 % | Cumple lo esencial, con omisiones menores |
| Parcial | 50 % | Cumplimiento incompleto o errores relevantes, con avance reconocible |
| Insuficiente | 25 % | Evidencia mínima o comprensión fragmentaria |
| No demostrado | 0 % | Ausente, incorrecto en lo esencial o no verificable |

**Criterios y subcriterios de menos de 1,5 puntos** (subcriterios de B1, B2, B3 y D1, además de C2 y D2). Se usan tres niveles:

| Nivel | Proporción | Evidencia |
|---|---:|---|
| Logrado | 100 % | Cumple lo pedido con evidencia verificable |
| Parcial | 50 % | Cumple de forma incompleta o con errores relevantes |
| No logrado | 0 % | Ausente o no verificable |

Calcula cada subcriterio multiplicando su puntaje máximo por la proporción alcanzada. Conserva la precisión de los valores intermedios, suma los puntajes y aplica el redondeo únicamente al final, de acuerdo con las disposiciones académicas vigentes.

La calificación de confiabilidad en B3 no se reduce por no ejecutar repeticiones cuando el sistema es determinista y esa propiedad está justificada. Se evalúa la calidad de la justificación y de la evidencia.

#### 10.2. Condiciones de evaluación e integridad académica

Los cuatro bloques se califican según la evidencia demostrada. Una buena exposición no sustituye experimentos inexistentes, y un repositorio funcional no sustituye el dominio individual.

| Situación | Consecuencia |
|---|---|
| Inasistencia a la defensa sin justificación aceptada | A = 0. Los demás bloques se califican con la evidencia entregada y el reglamento aplicable |
| Silencio, ausencia de respuesta o explicación esencialmente incorrecta | 0 en el criterio de defensa no demostrado. Leer diapositivas sin responder la pregunta no otorga puntaje |
| No poder explicar el código, los resultados o una contribución atribuida | A1 a A6 según el dominio efectivamente demostrado. Los demás criterios requieren su propia evidencia |
| No demostrar la modificación en vivo por desconocimiento | 0 en el aspecto no demostrado de A6 |
| Falta de registro previo válido o cambios no declarados en las tareas | B1 con máximo de 0,5 puntos por evidencia descriptiva verificable, sin validez como prueba independiente |
| Ablación, prueba de seguridad o evidencia de confiabilidad exigible no presentada | 0 en el subcriterio correspondiente |
| Resultados sin salidas originales o trazas | 0 en los subcriterios que dependen de esos resultados |
| Informe o diapositivas ausentes | 0 en los criterios que requieren ese entregable, sin invalidar evidencia independiente de otros bloques |
| Repositorio inaccesible, convertido en privado o cambios posteriores a la entrega | Solo se considera la evidencia verificable antes del cierre, conforme a la sección 8 |
| Integrante de grupo sin contribución verificable | A se califica individualmente. En B, C y D solo se reconoce la evidencia cuya contribución pueda sustentar |
| Incidencia técnica ajena al estudiante | Se registra y se aplica el mecanismo institucional o una comprobación equivalente, sin penalización automática |
| Resultados fabricados, suplantación, copia no declarada o simulaciones presentadas como inferencias reales | No se califican las evidencias invalidadas. Las posibles infracciones se tramitan según el reglamento institucional, con verificación de los hechos |
| El integrante afirma que un componente no le correspondía | Se evalúa su comprensión del sistema integrado y de los conceptos de las cuatro unidades |
| No identifica el origen de los resultados | No se reconoce el dominio o la trazabilidad que no pueda demostrar |
| Tablas inconsistentes con las salidas originales o métricas codificadas directamente | No se reconocen los resultados o la regeneración afectados hasta verificar su procedencia a partir de la evidencia entregada |
| Resultados de otro proyecto no autorizado | No se reconoce la evidencia ajena al proyecto evaluado |
| Respuestas recibidas mediante asistentes generativos, mensajería, celulares o terceros durante la defensa | No se reconocen como dominio individual; se aplica el procedimiento institucional cuando corresponda |
| Demostración grabada presentada como ejecución en vivo | No se reconoce el aspecto de ejecución en vivo de A6 |
| Omisión selectiva de fallos o resultados desfavorables | Se califica la evidencia experimental como incompleta según los subcriterios afectados |

No se aplican penalizaciones arbitrarias acumuladas por un mismo hecho. Cuando una evidencia inválida afecta varios criterios independientes, cada criterio se califica según la evidencia válida restante y las competencias efectivamente demostradas. No se presume fraude por el estilo de escritura, el uso de IA, una nota baja o la similitud superficial del código. Se verifican hechos y evidencias.

#### 10.3. Reclamos

Para presentar un reclamo, identifica el criterio, el commit de entrega y la evidencia existente antes del cierre. No se aceptan experimentos, modificaciones ni documentación posteriores como sustituto de la entrega original, salvo lo previsto por el procedimiento institucional. Si el ZIP y el commit no coinciden, aplica las reglas de precedencia y verificación de la sección 8. No se aceptan mejoras posteriores al cierre como evidencia de la entrega original.

No se penalizan los resultados negativos ni el uso de IA declarado y verificado.

### 11. Restricciones

No se exige incorporar tecnologías nuevas, utilizar GPU, contratar APIs, construir interfaces gráficas, entrenar modelos, desplegar en producción, implementar multimodalidad si no corresponde al dominio, superar a las líneas base ni resistir las inyecciones.

No se permite cambiar de tema o grupo sin autorización, ajustar S0 con las tareas finales, fabricar evidencia, generar referencias a partir de las respuestas del propio sistema, ocultar fallos ni presentar modos simulados como resultados de desempeño real.

### 12. Adaptación a los temas registrados

Los ejemplos no son nuevos proyectos ni tecnologías obligatorias. Sirven para identificar tareas y decisiones pertinentes a tu trabajo existente.

| Tema | Tarea difícil sugerida | Componentes candidatos para ablación |
|---|---|---|
| Riesgo de mercado | Señales contradictorias con distintas fechas | Verificación, memoria, recuperación híbrida |
| Contrataciones públicas OCDS | Procesos con datos incompletos | Contexto adaptativo, validación, reranker |
| Contradicciones normativas | Norma vigente frente a derogada | Verificación de reglas, memoria semántica |
| Revisión científica | Afirmación no respaldada por una cita | Verificación de citas, reranker |
| Pedagogía automatizada | Respuesta parcialmente correcta | Evaluación condicional, validación |
| Elegibilidad laboral | Requisito con excepciones o documentos faltantes | Recuperación adaptativa, herramienta de reglas |
| Vulnerabilidades CVE/CWE | Ambigüedad en versiones afectadas | Verificación de versiones, memoria |
| Documentos regulatorios | Obligaciones distribuidas entre texto y tablas | Coordinación, Document AI, reranker |
| Auditoría de respuestas LLM | Afirmaciones verificables y no verificables | Verificación selectiva, recuperación |
| Incidentes DevSecOps | Registros con ruido y runbooks desactualizados | Controlador, memoria, contratos |

### 13. Criterio final

Construye, mide, compara, analiza y defiende. La excelencia no consiste en presentar el sistema más complejo, sino en demostrar qué decisiones están justificadas, qué errores persisten, qué evidencia limita tus conclusiones y qué puedes explicar y modificar personalmente.

**Material de referencia:** [Programación del curso CC0F4](https://github.com/kapumota/CC-0F4/blob/main/README.md), [evaluaciones anteriores](https://github.com/kapumota/CC-0F4/tree/main/Evaluaciones) y [Exposiciones de la Semana 3](https://github.com/kapumota/CC-0F4/blob/main/Semana3/Exposiciones1_CC0F4.md).
