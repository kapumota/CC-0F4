### Actividad 9 - Control de workflows y agentes con evidencia experimental

**Semana 9 | CC-0F4 | 28 y 29 de octubre de 2026**

#### Problema

El área de soporte universitario recibe solicitudes sobre redes, VPN, repositorios, recursos y políticas institucionales. El sistema dispone de un corpus de documentos y debe recuperar evidencia sin ejecutar herramientas no autorizadas ni consumir recursos indefinidamente. Usted debe demostrar si conviene utilizar un workflow fijo, un controlador adaptativo o, cuando corresponda, un agente con decisión basada en un LLM.

El objetivo de la actividad es **defender una decisión de ingeniería mediante código, trazas y mediciones**, no obtener una respuesta bonita ni integrar el mayor número posible de frameworks.

#### Datos y condiciones

Utilice los 32 pasajes y 16 preguntas originales de SQuAD 1.1 preparados mediante `python -m Semana9.prepare_real_data`. No reescriba documentos, preguntas ni respuestas; los qrels identifican el pasaje de origen humano y no todas las evidencias posibles. No reetiquete relevancia después de observar el rendimiento. No cambie la implementación de BM25 entre A0/A1/B. El umbral 0.45 para B se utiliza como valor fijo del protocolo docente; si se desea estudiar sensibilidad a otros umbrales, preséntelo por separado, como exploración, no como evaluación confirmatoria.

#### Trabajo requerido

1. **Comprensión arquitectónica.** Explique en un párrafo argumentativo las diferencias entre pipeline, workflow con ramas, controlador heurístico y agente LLM. Identifique quién selecciona la siguiente acción y quién conserva la autoridad para ejecutarla.
2. **Comparación reproducible.** Ejecute A0, A1 y B sobre las mismas 16 preguntas. Conserve `runs.csv`, `traces.jsonl`, `summary.json` y los SHA-256 del corpus, consultas y qrels. Interprete `evidence_hit`, llamadas, pasos, latencia local y proxy de longitud de contexto.
3. **Interpretación crítica.** Verifique que `Hit(A0) <= Hit(B) <= Hit(A1)` por consulta. Discuta por qué B no puede mejorar la cobertura frente a A1 si solo amplía el mismo ranking y cuál es su posible ventaja operativa.
4. **Controlador.** Ejecute el bucle con tres acciones permitidas: `search_documents`, `read_passage` y `finish`. Identifique en el código la allowlist, la validación de citas, el presupuesto de pasos, el límite de llamadas y los motivos de terminación.
5. **Fallos y replanning.** Represente una acción no autorizada, una cita nunca recuperada y una acción repetida. Presente al menos cuatro trazas de casos relevantes, incluidas una terminación no exitosa y una comparación de decisiones de control.
6. **Agente LLM.** Si dispone de los recursos necesarios, active la política de modelo local y examine una tarea. Declare modelo y configuración, tokens medidos y salida de la ejecución. Si no lo ejecuta, **no** presente el replay como si fuera un agente LLM. En su lugar, explique exactamente qué parte del ciclo falta para acreditar selección de acciones por modelo.
7. **Defensa técnica.** Relacione los resultados con la arquitectura de su proyecto parcial. Justifique una elección de control y una restricción que adoptaría antes de permitir acciones externas.

#### Entrega

Se entrega el notebook ejecutable, las salidas del benchmark, evidencia de pruebas, cuatro trazas seleccionadas y un **análisis de hasta dos páginas** que contenga: pregunta, baseline, diferencia de políticas, variables controladas, tabla de métricas, al menos un fallo y una conclusión limitada por la evidencia. Las modificaciones al proyecto personal deben identificarse claramente y ser defendibles.

Los tres resultados de benchmark son artefactos derivados: no es necesario publicar datos de usuarios, claves ni prompts internos extensos. Las nuevas consultas adversariales deben estar etiquetadas como conjunto independiente, no incorporarse a las 16 preguntas después de observar resultados.

#### Rúbrica formativa (20 puntos)

| Criterio | Puntos | Evidencia mínima |
|---|---:|---|
| Arquitecturas y responsabilidades de control | 4 | Distingue claramente decisión programada, heurística y LLM |
| Implementación, permisos y condiciones de parada | 5 | Código ejecutable, contratos y al menos tres fallos comprobados |
| Validez de comparación y métricas | 5 | A0/A1/B reproducibles, qrels y limitaciones bien interpretadas |
| Trazas, replanning y análisis de errores | 4 | Cuatro trazas con diagnóstico y causa de parada |
| Defensa y procedencia | 2 | Explicación de decisiones y claridad sobre modelo real o replay |
| **Total** | **20** | |

**Importante:** esta actividad es formativa y no introduce una E3 adicional ni altera el esquema oficial de evaluación. El nivel avanzado de memoria, persistencia, aprendizaje de episodios y comunicación entre agentes se estudia en semanas posteriores.

#### Procedencia obligatoria

Incluya `manifest.json` y declare la seleccion docente de SQuAD 1.1.
No atribuya resultados a SQuAD completo ni considere errores de retrieval
las respuestas que aparezcan en un segundo pasaje sin anotacion positiva.
Se conserva el idioma original y se prohíbe construir documentos o qrels
ficticios como sustitutos de los archivos originales.
