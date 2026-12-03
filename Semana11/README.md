### Semana 11: Coordinación de agentes y evaluación con HotpotQA

**Dos horas de teoría y cuatro horas de laboratorio.**

Los recursos centrales de la semana son:

- [Lectura11-CC-0F4.md](Lectura11-CC-0F4.md): fundamentos teóricos.
- [Cuaderno11-CC-0F4.ipynb](Cuaderno11-CC-0F4.ipynb): explicación y experimentación guiada.
- [Laboratorio11-CC-0F4.ipynb](Laboratorio11-CC-0F4.ipynb): experimentación práctica.

Los módulos de Python proporcionan implementaciones reutilizables para evitar duplicar código en los cuadernos.

#### 1. Objetivos y separación de evidencias

Se distinguen tres componentes experimentales:

- Recuperación BM25 de oraciones sobre las 7.405 preguntas originales de HotpotQA dev distractor.
- Contratos de comunicación y coordinación de agentes mediante una pizarra compartida de solo adición.
- Piloto opcional con agentes basados en un LLM real, comparando un agente único y una arquitectura de supervisor con dos trabajadores.

La recuperación utiliza el contexto proporcionado con cada pregunta. No se realiza una búsqueda sobre toda Wikipedia.

Las pruebas de corrupción de mensajes y validación de contratos son pruebas unitarias de ingeniería, no resultados experimentales sobre HotpotQA.

El supervisor es determinista. Los trabajadores seleccionan evidencia y generan respuestas mediante inferencias reales del modelo Qwen.

La comparación entre arquitecturas no iguala el número de llamadas ni el presupuesto de inferencia. Su propósito es analizar calidad, costos y fallos en un piloto exploratorio, sin afirmar superioridad científica.

#### 2. Datos originales

Se utiliza el conjunto de datos [HotpotQA](https://hotpotqa.github.io/), partición pública dev distractor.

| Característica | Valor |
|---|---|
| Archivo | `hotpot_dev_distractor_v1.json` |
| Preguntas originales | 7.405 |
| Preguntas Bridge | 5.918 |
| Preguntas Comparison | 1.487 |
| Tamaño | 46.320.117 bytes |
| Licencia | CC BY-SA 4.0 |
| Presupuesto de recuperación | 14 oraciones |

El archivo original se encuentra en:

`Semana11/datos/hotpot_dev_distractor_v1.json`

Su hash SHA-256 esperado es:

```text
4e9ecb5c8d3b719f624d66b60f8d56bf227f03914f5f0753d6fa1b359d7104ea
```

Las respuestas humanas y las anotaciones `supporting_facts` se utilizan exclusivamente durante la evaluación, después de obtener las predicciones.

No se generan preguntas, respuestas ni documentos sintéticos para sustituir los datos originales.

#### 3. Actualización del repositorio

Los materiales se encuentran disponibles en el repositorio oficial:

https://github.com/kapumota/CC-0F4

Se utiliza exclusivamente el entorno Docker y JupyterLab configurado para el curso. No se requiere un ZIP adicional ni un instalador independiente.

Si el repositorio está montado desde el equipo anfitrión, puede actualizarse mediante Git Bash desde su directorio raíz:

```bash
git status --short
git pull --ff-only origin main
```

Antes de actualizar, conserva los cambios personales. Si Git informa de conflictos o modificaciones incompatibles, no fuerces la actualización.

No es necesario reconstruir la imagen Docker únicamente para actualizar los materiales del curso.

#### 4. Ejecución desde Docker y JupyterLab

Abre el entorno JupyterLab y selecciona `File > New > Terminal`.

Desde el terminal del contenedor:

```bash
cd /workspace/CC-0F4
pwd
ls Semana11/
```

Comprueba la disponibilidad del conjunto de datos:

```bash
ls -lh Semana11/datos/
```

Verifica su integridad:

```bash
python -m Semana11.multiagente_real --verificar
```

El resultado debe indicar 7.405 preguntas originales, el hash SHA-256 esperado y el estado `VERIFICADO`.

Si falta el archivo original, ejecuta:

```bash
python -m Semana11.multiagente_real --preparar
python -m Semana11.multiagente_real --verificar
```

La preparación descarga el archivo desde la fuente original de HotpotQA.

Si el archivo existe, pero no supera la validación de integridad, conserva una copia fuera del directorio de datos antes de retirarlo y repite la preparación.

También puede utilizarse una copia original previamente descargada en la Semana 13, si está disponible:

```bash
python -m Semana11.multiagente_real --preparar --origen Semana13/datos/hotpot_dev_distractor_v1.json
```

Esta alternativa evita una descarga duplicada.

No se admiten archivos modificados ni datos sintéticos como sustitutos.

Una vez verificado el dataset, la evaluación de recuperación puede realizarse sin conexión a Internet.

#### 5. Pruebas unitarias

Desde la raíz del repositorio:

```bash
python -m unittest discover -s Semana11/tests -t . -p 'test_*.py' -v
```

Las 25 pruebas unitarias de referencia comprueban el comportamiento funcional del módulo, los contratos de comunicación y las operaciones de coordinación.

La ejecución debe finalizar con `OK`.

Estas pruebas son independientes de los resultados experimentales obtenidos sobre HotpotQA.

#### 6. Ejecución del cuaderno y laboratorio

Desde el explorador de JupyterLab, abre:

- `Semana11/Cuaderno11-CC-0F4.ipynb`.
- `Semana11/Laboratorio11-CC-0F4.ipynb`.

Ejecuta las celdas en orden.

Ambos recursos utilizan los módulos Python del repositorio y trabajan con preguntas originales de HotpotQA.

#### 7. Evaluación experimental de recuperación

Ejecuta desde el terminal de JupyterLab:

```bash
python -m Semana11.multiagente_real --evaluar-recuperacion
```

El benchmark procesa las 7.405 preguntas originales.

La recuperación BM25 selecciona hasta 14 oraciones del contexto proporcionado para cada pregunta.

Las métricas principales son:

- Recall de oraciones de apoyo.
- AnyHit: recuperación de al menos una oración relevante.
- AllHit: recuperación de todas las oraciones de apoyo anotadas.

Los resultados se presentan de forma agregada y desglosados por tipo y dificultad de las preguntas.

#### 8. Resultados experimentales de referencia

| Tipo de pregunta | Consultas | Recall medio | AnyHit | AllHit |
|---|---:|---:|---:|---:|
| Global | 7405 | 0.8190 | 0.9818 | 0.6188 |
| Bridge | 5918 | 0.8055 | 0.9816 | 0.5874 |
| Comparison | 1487 | 0.8726 | 0.9825 | 0.7438 |

En el entorno docente se realizaron dos ejecuciones completas con métricas agregadas idénticas.

La segunda ejecución registró una duración de 6,1 segundos. El tiempo puede variar según el hardware y la configuración del contenedor.

Los estudiantes deben ejecutar nuevamente los experimentos y contrastar sus resultados con los valores de referencia.

Un resultado elevado de AnyHit no garantiza que se haya recuperado toda la evidencia necesaria para responder una pregunta.

#### 9. Piloto opcional con Qwen real

El modelo de referencia es:

`Qwen/Qwen2.5-1.5B-Instruct`

Antes de ejecutar el piloto, comprueba que el entorno Docker dispone de recursos suficientes de memoria RAM o GPU.

```bash
python -m Semana11.multiagente_real --piloto-llm 16 --modelo Qwen/Qwen2.5-1.5B-Instruct
```

Los pesos del modelo deben estar disponibles localmente o descargarse durante la primera ejecución.

El piloto compara:

- Agente único.
- Supervisor determinista con dos trabajadores basados en LLM.

Las 16 preguntas se seleccionan mediante una regla de hash fijada antes de observar los resultados.

Se registran las siguientes métricas:

- Exact Match (EM).
- F1 de respuesta.
- F1 de citas.
- Tasa de finalizaciones válidas.
- Número de llamadas al modelo.
- Tokens procesados y generados.
- Tiempo de ejecución.
- Motivos de finalización.

Una respuesta JSON inválida se registra como fallo. No se sustituye por una respuesta artificial.

El piloto tiene carácter exploratorio y no permite establecer conclusiones generalizables sobre la superioridad de una arquitectura multiagente.

Si el modelo no puede ejecutarse, se debe declarar explícitamente que el piloto LLM no fue realizado.

#### 10. Archivos de datos y resultados

| Archivo | Descripción |
|---|---|
| `datos/hotpot_dev_distractor_v1.json` | Dataset original completo. |
| `resultados/hotpot_recuperacion_resumen.json` | Métricas agregadas de recuperación. |
| `resultados/hotpot_recuperacion_7405_por_consulta.jsonl` | Resultados individuales de las 7.405 preguntas. |
| `resultados/hotpot_piloto_N_trazas.jsonl` | Trazas del piloto LLM, si se ejecutó. |
| `resultados/hotpot_piloto_N_resumen.json` | Métricas agregadas del piloto LLM. |

El archivo original de HotpotQA no debe modificarse.

Los resultados de ejecuciones anteriores no sustituyen la experimentación propia.

#### 11. Entregables del laboratorio

El estudiante debe presentar:

- Tabla de métricas de recuperación de las 7.405 preguntas.
- Análisis de las diferencias entre preguntas Bridge y Comparison.
- Análisis de trazas reales.
- Evidencia de ejecución de las pruebas unitarias.
- Verificación de los contratos de coordinación.
- Diagnóstico de fallos recuperativos y de coordinación.
- Interpretación de las limitaciones experimentales.

Si ejecutó el piloto con Qwen, debe presentar sus resultados por separado.

Si no realizó la inferencia LLM, debe indicar explícitamente esta condición, sin inventar resultados.

#### 12. Mantenimiento del entorno

Para identificar cachés regenerables:

```bash
python scripts/limpiar_caches.py
```

Después de revisar los archivos identificados:

```bash
python scripts/limpiar_caches.py --apply
```

El limpiador conserva los datos, resultados, notebooks y modelos.

Evita utilizar `git add .`, `git clean -fd` o `git reset --hard` cuando tengas modificaciones pendientes que deban conservarse.

#### 13. Limitaciones experimentales

- El benchmark de recuperación evalúa localización de evidencia, no generación de respuestas.
- Cada pregunta contiene su propio conjunto de párrafos distractores.
- No se realiza recuperación sobre un corpus documental abierto.
- Las evidencias humanas no se utilizan para seleccionar las oraciones recuperadas.
- La verificación de citas asegura su procedencia, pero no demuestra apoyo factual.
- Las arquitecturas de agentes no utilizan necesariamente el mismo presupuesto de inferencia.
- El piloto LLM no posee alcance suficiente para establecer superioridad científica.
- No se presentan resultados de inferencia que no hayan sido obtenidos mediante ejecuciones reales.

#### 14. Fuentes y referencias

- Yang et al. (2018). HotpotQA: A Dataset for Diverse, Explainable Multi-hop Question Answering. https://arxiv.org/abs/1809.09600
- Wu et al. (2023). AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. https://arxiv.org/abs/2308.08155
- Anthropic. Building Effective Agents. https://www.anthropic.com/research/building-effective-agents
- Why Do Multi-Agent LLM Systems Fail? (2025). https://arxiv.org/abs/2503.13657

Fuente original de los datos: https://hotpotqa.github.io/

Repositorio original: https://github.com/hotpotqa/hotpot

Licencia del dataset: https://creativecommons.org/licenses/by-sa/4.0/

Se debe conservar la atribución a los autores de HotpotQA y a las fuentes originales de Wikipedia, respetando las condiciones de la licencia CC BY-SA 4.0.
