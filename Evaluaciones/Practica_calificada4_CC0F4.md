### CC0F4 - Cuarta Práctica Calificada
#### Optimización y coordinación de sistemas de inteligencia artificial

**Curso:** CC0F4 - Tópicos de Ciencia de la Computación I  
**Periodo:** 2026-2  
**Cobertura:** Semanas 11 y 12, con reutilización de las entregas anteriores  
**Duración propuesta:** 5 días calendario  
**Modalidad:** individual, excepto el grupo de dos estudiantes previamente autorizado  
**Entregables:** repositorio GitHub, máximo 4 diapositivas de contenido, demostración y defensa oral.  
**Nota máxima:** 20 puntos

### 1. Propósito

Continúa el mismo proyecto desarrollado en PC1, PC2, examen parcial y PC3. No construyas otro sistema. Selecciona un cuello de botella o un fallo observado y evalúa si una modificación concreta mejora la relación entre calidad, costo y complejidad.

### 2. Experimento obligatorio

Compara dos configuraciones sobre las mismas tareas:

- **A (baseline):** versión funcional de PC3, identificada mediante commit.
- **B (variante):** A con una única intervención, seleccionada entre las siguientes opciones:
  - Coordinación supervisor-worker: reemplazar la política de coordinación de un agente único por un supervisor y trabajadores con responsabilidades y contratos explícitos.
  - Contexto adaptativo: sustituir una política fija de recuperación o contexto por una que asigne recursos según una señal observable de dificultad o incertidumbre.
  - Verificación adaptativa: incorporar una revisión adicional únicamente cuando se cumpla una condición definida previamente.

No se requiere implementar las tres opciones. Explica qué variable cambia, qué componentes permanecen constantes y qué hipótesis podría resultar refutada. Si una intervención modifica varios costos internos, no atribuyas el efecto a uno solo de ellos.

### 3. Protocolo y análisis

- Utiliza el corpus real del proyecto. Define al menos 6 tareas de desarrollo y 10 tareas de prueba no utilizadas para ajustar la intervención, incluyendo 3 difíciles. Reutiliza casos reservados o incorpora casos nuevos sobre el corpus existente.
- Fija modelo, herramientas, datos, configuración, criterios de éxito y límites máximos de ejecución. Ajusta reglas o umbrales solo en desarrollo. Conserva las referencias de prueba fuera del contexto del sistema.
- Ejecuta A y B sobre las 10 tareas de prueba. Registra cada fallo, abstención, llamada, token y tiempo cuando corresponda. No descartes ejecuciones fallidas.
- Reporta éxito (criterio definido por tarea), tokens totales o llamadas como costo principal, y latencia. Conserva los conteos de aciertos y el denominador; una abstención correcta puede ser éxito si estaba prevista.

Calcula la tasa de éxito *S* y el costo medio *C*. Define antes de probar un costo de referencia positivo *C*<sub>ref</sub>, en las mismas unidades que *C*, y una penalización λ no negativa. Compara la utilidad:

**U = S − λ · (C / C<sub>ref</sub>)**

Muestra las diferencias B − A en éxito y costo. Examina la utilidad para λ = 0 y para el valor positivo predefinido. El valor de λ es una preferencia de diseño, no una constante universal. Analiza dos tareas: una favorable y una desfavorable para B, si existen; en caso contrario, explica la ausencia de ese tipo de resultado. Decide cuál configuración conservarías y por qué. El tamaño de prueba no autoriza conclusiones generales.

### 4. Adaptación al proyecto

| Tema registrado | Posible intervención (elegir una) |
|---|---|
| Riesgo de mercado | Verificación adicional de señales inciertas. |
| Contrataciones públicas OCDS | Contexto adaptativo ante cláusulas ambiguas. |
| Contradicciones normativas | Coordinación de búsqueda de reglas y excepciones. |
| Revisión científica | Verificación selectiva del respaldo de citas. |
| Pedagogía automatizada | Segunda evaluación solo ante criterios ambiguos. |
| Elegibilidad laboral | Recuperación adaptativa de requisitos y evidencia. |
| Vulnerabilidades CVE/CWE | Verificación de evidencia pública sobre versiones y mitigaciones. |
| Documentos regulatorios | Coordinación de búsqueda de obligaciones y excepciones. |
| Auditoría de respuestas LLM | Verificación selectiva de afirmaciones sin respaldo claro. |
| Incidentes DevSecOps | Coordinación de análisis de registros y runbooks, sin acciones externas. |

Los ejemplos no son nuevos proyectos. Se permite otra intervención equivalente, justificada en el dominio elegido.

### 5. Entrega y defensa

Añade `pc4/` al mismo repositorio: README con hipótesis, diseño y conclusión; código o notebook ejecutable; casos y referencias permitidas; configuración; resultados por tarea y trazas; instrucciones de reproducción; y diapositivas. Reutiliza módulos anteriores. Incluye una fuente primaria pertinente y relaciona la decisión con las semanas 11 y 12. Declara el uso de IA y las contribuciones individuales cuando corresponda.

Defensa propuesta: 5 minutos de exposición y demostración, y 5 minutos de preguntas por estudiante. Demuestra una ejecución y explica el origen de una métrica, el costo de la intervención y un fallo observado.

### 6. Rúbrica

| Criterio | Puntos |
|---|---:|
| Dominio técnico y defensa: arquitectura (4), diseño experimental (4), interpretación calidad-costo (4) | 12 |
| Experimento controlado y demostración reproducible | 4 |
| Fundamentos y fuente primaria | 2 |
| Claridad, trazabilidad y organización | 2 |
| **Total** | **20** |

No se exige GPU, fine-tuning, APIs de pago ni un framework específico. Los experimentos que evalúan un LLM requieren inferencias reales. Una mejora inexistente o negativa no reduce por sí misma la nota si el análisis es riguroso.

**Materiales del curso:** [Semana 11](https://github.com/kapumota/CC-0F4/tree/main/Semana11), [Semana 12](https://github.com/kapumota/CC-0F4/tree/main/Semana12).
