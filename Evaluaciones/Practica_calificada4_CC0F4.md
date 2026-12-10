### CC0F4 - Cuarta Práctica Calificada
#### Optimización y coordinación de sistemas de inteligencia artificial

**Curso:** CC0F4 - Tópicos de Ciencia de la Computación I  
**Periodo:** 2026-2  
**Cobertura:** Semanas 11 y 12, con reutilización de las entregas anteriores  
**Duración propuesta:** 5 días calendario  
**Modalidad:** individual, excepto el grupo de dos estudiantes previamente autorizado  
**Entregables:** repositorio GitHub y video individual de demostración técnica; máximo 4 diapositivas de contenido como apoyo opcional al video.  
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

### 5. Entrega y video

Añade `pc4/` al mismo repositorio: README con hipótesis, diseño y conclusión; código o notebook ejecutable; casos y referencias permitidas; configuración; resultados por tarea y trazas; instrucciones de reproducción; y enlace al video individual (y diapositivas, si se utilizan). Reutiliza módulos anteriores. Incluye una fuente primaria pertinente y relaciona la decisión con las semanas 11 y 12. Declara el uso de IA y las contribuciones individuales cuando corresponda.

No habrá exposición presencial ni virtual en directo, ni ronda de preguntas. La evaluación del dominio técnico se realizará mediante un video de 8 a 10 minutos por estudiante. En el grupo de dos estudiantes previamente autorizado, el repositorio puede ser compartido, pero cada integrante debe entregar su propio video y explicar sus contribuciones individuales.

El video debe incluir:

- Identificación del estudiante, tema del proyecto y commit evaluado. Explicación de la arquitectura, el código relevante y la diferencia concreta entre A y B.
- Justificación de la hipótesis, la intervención, las variables controladas y la separación entre desarrollo y prueba.
- Demostración de una ejecución real, mostrando el código, las entradas, las salidas y las trazas correspondientes.
- Explicación del cálculo de éxito, costo y utilidad para ambos valores de λ, utilizando los resultados registrados en el repositorio.
- Análisis de los casos favorable y desfavorable cuando existan, limitaciones y justificación de la configuración seleccionada.

La narración debe ser propia del estudiante. No basta leer diapositivas, mostrar capturas estáticas o presentar resultados sin explicar su procedencia. No se califica la edición audiovisual. El enlace debe estar en `pc4/README.md`, ser accesible al docente sin solicitar permisos adicionales y permanecer disponible durante la evaluación y el periodo de reclamos. El video y los resultados deben corresponder al mismo commit evaluado.

### 6. Rúbrica

| Criterio | Puntos |
|---|---:|
| Video individual y dominio técnico: arquitectura e intervención (3), diseño experimental y demostración (3), interpretación calidad-costo y limitaciones (4) | 10 |
| Experimento controlado y reproducible: implementación y control de variables (3), resultados completos, trazas y reproducción (3) | 6 |
| Fundamentos y fuente primaria | 2 |
| Claridad, trazabilidad y organización | 2 |
| **Total** | **20** |

La ausencia de un video accesible y evaluable implica 0 de los 10 puntos correspondientes al video. La ausencia de evidencia en el repositorio se califica en los criterios correspondientes; el video no sustituye el código, los resultados ni las trazas. Los criterios se califican de manera independiente según la evidencia presentada. En el grupo autorizado, el puntaje del video es individual.

No se exige GPU, fine-tuning, APIs de pago ni un framework específico. Los experimentos que evalúan un LLM requieren inferencias reales. Una mejora inexistente o negativa no reduce por sí misma la nota si el análisis es riguroso.

**Materiales del curso:** [Semana 11](https://github.com/kapumota/CC-0F4/tree/main/Semana11), [Semana 12](https://github.com/kapumota/CC-0F4/tree/main/Semana12).
