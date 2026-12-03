### Semana 13: Evaluación de agentes y graders

#### Objetivo y alcance

La lectura desarrolla EM, F1, métricas de soporte, joint F1, validación de citas, errores de contrato, graders deterministas, sesgos de LLM-as-Judge, `pass@k`, `pass^k` y comparación pareada. El cuaderno distingue las demostraciones matemáticas de los resultados obtenidos sobre evidencia real.

Se estudian tres componentes independientes:

- Auditoría de las trazas reales del piloto de agentes de la Semana 11, mediante `auditar_semana11.py`.
- Controles deterministas de recuperación BM25 A0, A1 y B mediante `benchmark_real.py`. Estos controles no son agentes generativos.
- Piloto opcional de LLM-as-Judge mediante `juez_llm.py`. Su comparación con EM no constituye una validación mediante jueces humanos independientes.

#### Materiales de la semana

- [Lectura](Lectura13-CC-0F4.md).
- [Cuaderno de teoría](Cuaderno13-CC-0F4.ipynb).
- [Laboratorio](Laboratorio13-CC-0F4.ipynb).
- [Resultados experimentales](resultados/).

#### Datos originales y reutilización de la Semana 11

Se utiliza HotpotQA dev distractor, con las 7.405 preguntas originales y sus anotaciones humanas. El archivo principal ya se encuentra publicado en el repositorio:

[`Semana11/datos/hotpot_dev_distractor_v1.json`](../Semana11/datos/hotpot_dev_distractor_v1.json).

El tamaño del archivo publicado es 46.320.117 bytes. El SHA-256 exigido por el código es:

```text
4e9ecb5c8d3b719f624d66b60f8d56bf227f03914f5f0753d6fa1b359d7104ea
```

`benchmark_real.py` selecciona primero el archivo de Semana11 y comprueba su integridad. Si no existe, busca `Semana13/datos/hotpot_dev_distractor_v1.json` como alternativa local. Un archivo principal presente pero inválido se rechaza; no se cambia silenciosamente a otra copia.

La carpeta [datos/](datos/) es una ubicación alternativa para instalaciones independientes de Semana13. No es necesario copiar ni descargar nuevamente HotpotQA si el archivo de Semana11 está disponible y es válido. El `.gitignore` general excluye la copia alternativa y los archivos temporales de Semana13.

La segunda fuente es el archivo de trazas reales del piloto de Semana11:

[`Semana11/resultados/hotpot_piloto_16_trazas.jsonl`](../Semana11/resultados/hotpot_piloto_16_trazas.jsonl).

La auditoría verifica que la evidencia citada procede de texto observado y coincide con el contexto original. Las ejecuciones inválidas puntúan cero; no se generan preguntas, trazas ni resultados sintéticos para suplir fuentes ausentes.

#### Entorno de trabajo

Se utiliza el entorno Docker y JupyterLab configurado para el curso, con el repositorio CC-0F4 montado en `/workspace/CC-0F4`. No se requiere un ZIP adicional ni un instalador independiente.

La auditoría determinista y los controles BM25 pueden ejecutarse con CPU y sin conexión a Internet cuando las fuentes están disponibles. No requieren cargar un LLM ni reconstruir la imagen Docker. El juez LLM opcional requiere los pesos del modelo y recursos de memoria suficientes.

#### Verificación y auditoría en Docker

Desde JupyterLab, seleccionar `File > New > Terminal` y ejecutar:

```bash
cd /workspace/CC-0F4
python -m unittest discover -s Semana13/tests -t . -p 'test_*.py' -v
python -m Semana13.benchmark_real --verificar
python -m Semana13.auditar_semana11
```

Las pruebas unitarias comprueban el código y deben finalizar con `OK`. No constituyen resultados experimentales. La verificación del benchmark debe informar 7.405 preguntas. La auditoría reutiliza las trazas publicadas de Semana11, sin realizar nuevas inferencias del agente.

Si falta HotpotQA, comprobar primero que el repositorio está actualizado. Si no se puede recuperar el archivo del repositorio, se puede preparar el original mediante:

```bash
python -m Semana11.multiagente_real --preparar
python -m Semana13.benchmark_real --verificar
```

Si el archivo existente no supera la verificación, conservarlo fuera de la ruta de datos antes de restaurar una copia original. No desactivar la validación de integridad. Si faltan las trazas, recuperar las publicadas en Semana11; no inventar ejecuciones. No es necesario repetir el piloto para auditar las trazas existentes.

#### Interpretación del piloto real de la Semana 11

El piloto publicado contiene 32 ejecuciones correspondientes a 16 preguntas pareadas. El [resumen de auditoría](resultados/auditoria_s11_resumen.json) registra:

| Arquitectura | Intentos | Válidos | Inválidos | Tasa válida |
| --- | ---: | ---: | ---: | ---: |
| single | 16 | 15 | 1 | 93,75 % |
| supervisor_workers | 16 | 3 | 13 | 18,75 % |

De las 14 ejecuciones inválidas, 13 corresponden a `WORKER_JSON_INVALIDO` y una a `JSON_INVALIDO`.

La diferencia observada está fuertemente condicionada por el incumplimiento de los contratos JSON. Los resultados caracterizan la confiabilidad operacional de las implementaciones evaluadas, pero no permiten aislar la capacidad de razonamiento de las arquitecturas ni demostrar superioridad estadística.

La evaluación principal conserva todos los intentos y asigna cero a ejecuciones inválidas. Las métricas calculadas únicamente sobre ejecuciones válidas son descriptivas y no constituyen una comparación equivalente. Una ejecución por pregunta y arquitectura no permite estimar `pass@k` o `pass^k` para k mayor que 1 en este piloto.

#### Controles deterministas opcionales

```bash
python -m Semana13.benchmark_real --evaluar-controles
```

Este comando reproduce los controles BM25 A0, A1 y B sobre el conjunto completo. Se elige el umbral de B en desarrollo y se reporta la evaluación por separado. No se deben confundir estas métricas de recuperación con las del piloto de agentes LLM.

#### Juez LLM opcional

```bash
python -m Semana13.juez_llm --n 4 --modelo Qwen/Qwen2.5-0.5B-Instruct
```

El comando explicita el modelo utilizado. Requiere disponer de sus pesos localmente o descargarlos si fuera necesario. Si el entorno no dispone de los recursos suficientes, registrar `NO EJECUTADO` sin fabricar respuestas. Las salidas JSON inválidas se conservan y contabilizan como tales.

La comparación del juicio de equivalencia con EM es exploratoria; no mide acuerdo con humanos ni fidelidad semántica validada.

#### Uso del cuaderno y laboratorio

Desde el explorador de JupyterLab, abrir `Semana13/Cuaderno13-CC-0F4.ipynb` y `Semana13/Laboratorio13-CC-0F4.ipynb`. Ejecutar las celdas en orden. Los cuadernos distinguen ejemplos matemáticos, resultados reales y componentes no ejecutados. La práctica evaluable requiere datos verificados.

#### Resultados y límites experimentales

| Archivo dentro de `resultados/` | Contenido |
| --- | --- |
| `auditoria_s11_resumen.json` | Medias con denominador pareado y motivos de fallo. |
| `auditoria_s11_por_traza.jsonl` | Auditoría individual por pregunta y arquitectura. |
| `controles_resumen.json` | Resumen de los controles deterministas BM25. |
| `controles_por_pregunta.jsonl` | Métricas por pregunta y partición. |
| `umbral_desarrollo.csv` | Evidencia de la selección del umbral en desarrollo. |
| `juez_llm_*.jsonl`, `juez_llm_*.meta.json`, `juez_llm_*.resumen.json` | Salidas, metadatos y resúmenes del juez opcional, si se ejecuta. |

Los resultados publicados son referencias de ejecuciones anteriores, no sustituyen la experimentación propia. La auditoría y los controles son operaciones diferentes del piloto generativo. La coincidencia de títulos e índices con anotaciones de HotpotQA no equivale a verificar soporte semántico completo. No se presentan resultados de inferencia ni estimaciones de repetibilidad que no hayan sido obtenidos mediante ejecuciones reales.

#### Referencias

- HotpotQA: https://hotpotqa.github.io/
- Yang et al. (2018), HotpotQA: A Dataset for Diverse, Explainable Multi-hop Question Answering: https://arxiv.org/abs/1809.09600
- Código y trazas de la Semana 11: https://github.com/kapumota/CC-0F4/tree/main/Semana11
- Chen et al. (2021), Evaluating Large Language Models Trained on Code, `pass@k`: https://arxiv.org/abs/2107.03374
