### Semana 13:  Evaluación de agentes y graders

#### Objetivo y alcance

Dos horas de teoría y cuatro de laboratorio. La lectura desarrolla EM, F1, soporte, joint F1, validación de citas, errores de contrato, grader determinista, sesgos de LLM-as-Judge, `pass@k`, `pass^k` y comparación pareada. El cuaderno utiliza demostraciones matemáticas claramente identificadas y evidencia real solo cuando existe.

La fuente principal es el archivo **HotpotQA dev-distractor original**, con 7.405 preguntas. Se reutiliza el archivo verificado de `Semana11/datos/hotpot_dev_distractor_v1.json` cuando esta presente. No se duplica la descarga ni se introducen preguntas creadas con IA.

El modulo `auditar_semana11.py` lee las trazas reales `Semana11/resultados/hotpot_piloto_16_trazas.jsonl`. Recalcula la calidad de respuesta y soporte comprobando que las citas proceden de texto observado y que este texto coincide con el contexto original. Las trazas invalidas puntuan cero. El piloto de 16 preguntas **no** permite afirmar superioridad estadística ni calcular `pass@k` de la arquitectura con una única ejecucion por pregunta.

`benchmark_real.py` conserva controles BM25 A0, A1 y B sobre HotpotQA. **Los controles no son agentes generativos** y se ejecutan solo como comparación didactica adicional, sin confundirlos con los resultados de Semana 11.

**Interpretación del piloto real de la Semana 11.**

El piloto contiene 32 ejecuciones sobre 16 preguntas pareadas. La arquitectura single registra 15 de 16 finalizaciones estructuralmente válidas (93,75 %), mientras supervisor_workers registra 3 de 16 (18,75 %).

De las 14 ejecuciones inválidas, 13 corresponden a WORKER_JSON_INVALIDO en supervisor_workers y una a JSON_INVALIDO en single.

La diferencia observada está fuertemente condicionada por el incumplimiento de los contratos JSON. Por tanto, los resultados caracterizan la confiabilidad operacional de las implementaciones evaluadas, pero no permiten aislar la capacidad de razonamiento de las arquitecturas.

La evaluación principal debe conservar todos los intentos y asignar cero a las ejecuciones inválidas. Las métricas
calculadas únicamente sobre ejecuciones válidas son descriptivas y no constituyen una comparación equivalente entre arquitecturas.

Estos resultados proceden del piloto original de la Semana 11. No representan nuevas inferencias ni permiten establecer superioridad estadística.

#### Materiales de la semana

- [Lectura](Lectura13-CC-0F4.md)
- [Cuaderno de teoria](Cuaderno13-CC-0F4.ipynb)
- [Laboratorio](Laboratorio13-CC-0F4.ipynb)
- [Resultados experimentales](resultados/)

#### Entorno de trabajo

Se utiliza la imagen Docker oficial del curso.

La Semana 13 puede ejecutarse exclusivamente con CPU. No requiere reconstruir la imagen ni disponer de GPU.

Los datos de HotpotQA se reutilizan desde la Semana 11 cuando estan disponibles.

#### Ejecucion en Docker Desktop y JupyterLab

En el terminal de JupyterLab, no en Git Bash:

```bash
cd /workspace/CC-0F4
python -m unittest discover -s Semana13/tests -t . -p "test_*.py" -v
python -m Semana13.benchmark_real --verificar
python -m Semana13.auditar_semana11
```

El primer comando prueba código sin consultar Internet. Los otros requieren HotpotQA original y las trazas reales de Semana 11. Si falta una fuente, comprobar primero la preparación de Semana 11. El evaluador rechaza archivos inexistentes; nunca construye un dataset reducido para mostrar puntajes.

El juez LLM es **opcional** y requiere el modelo Qwen descargado. Se compara su juicio exploratorio con EM, pero esa comparación NO mide acuerdo con humanos ni fidelidad semántica validada:

```bash
python -m Semana13.juez_llm --n 4 --modelo Qwen/Qwen2.5-0.5B-Instruct
```

Si el modelo no esta disponible o el Docker no tiene recursos, registrar `NO EJECUTADO`; no fabricar respuestas de juez. Las salidas JSON estrictas invalidas se guardan y se cuentan como tales.

Para reproducir los controles deterministas del conjunto completo, opcionalmente:

```bash
python -m Semana13.benchmark_real --evaluar-controles
```

Abrir en JupyterLab:

- `Semana13/Cuaderno13-CC-0F4.ipynb`
- `Semana13/Laboratorio13-CC-0F4.ipynb`

Los notebooks se pueden abrir y recorrer sin datos, pero identifican explicitamente como NO EJECUTADA cualquier tabla para la que no existen fuentes reales. La práctica evaluable requiere datos verificados.

#### Salidas y límites experimentales

- `resultados/auditoria_s11_resumen.json`: medias con denominador pareado y motivos de fallo.
- `resultados/auditoria_s11_por_traza.jsonl`: auditable por pregunta y arquitectura.
- `resultados/controles_resumen.json`: BM25 determinista, no agentes.
- `resultados/controles_por_pregunta.jsonl`: métricas de controles y partición de desarrollo/evaluación.

No hay métricas fabricadas ni reportes de `pass@k` inventados. La calificacion de citas usa coincidencia exacta de título e índice con anotaciones de HotpotQA, lo cual es diferente de verificar soporte semantico completo.

#### Referencias

- HotpotQA: https://hotpotqa.github.io/
- Código del curso, Semana 11: https://github.com/kapumota/CC-0F4/tree/main/Semana11
- Codex pass@k: https://arxiv.org/abs/2107.03374
