### Semana 10: Memoria de agentes, persistencia y recuperación sobre QMSum

**Dos horas de teoría y cuatro de laboratorio.**

Los recursos centrales de la semana son:

- [Lectura10-CC-0F4.md](Lectura10-CC-0F4.md): fundamentos teóricos.
- [Cuaderno10-CC-0F4.ipynb](Cuaderno10-CC-0F4.ipynb): explicación y experimentación guiada.
- [Laboratorio10-CC-0F4.ipynb](Laboratorio10-CC-0F4.ipynb): experimentación práctica.

Los módulos de Python proporcionan implementaciones reutilizables para evitar duplicar código en los cuadernos.

#### Datos y alcance

Benchmark: [QMSum](https://github.com/Yale-LILY/QMSum), dominios **Academic + Committee**, con las particiones oficiales completas `train/val/test`.

Se utilizan transcripciones y consultas humanas originales, sin datos ni preguntas generados artificialmente. Se excluye el dominio Product, correspondiente a reuniones de producto escenificadas.

Los seis archivos originales JSONL están disponibles en el directorio `datos/` del repositorio. El commit de origen, los tamaños y los hashes de integridad se encuentran fijados en `memoria_real.py`.

| Partición | Reuniones Academic | Reuniones Committee | Consultas humanas |
|---|---:|---:|---:|
| train | 41 | 24 | 502 |
| val | 9 | 6 | 112 |
| test | 9 | 6 | 115 |
| **Total** | **59** | **36** | **729** |

El conjunto comprende **95 reuniones y 729 consultas específicas humanas**.

Las anotaciones humanas `relevant_text_span` se utilizan exclusivamente para evaluar la recuperación, nunca como características del recuperador.

**Qué se compara:**

- Ventana de los 48 turnos recientes (`working_recent`).
- Memoria episódica persistente mediante SQLite y recuperación BM25 top-48 (`episodic_bm25`).

Ambas políticas utilizan el mismo presupuesto de turnos. Se reportan las métricas Recall por turnos y AnyHit, tanto por consulta como de forma agregada.

**No se evalúa la calidad de respuestas de un LLM, el resumen generativo ni la memoria semántica neuronal.**

#### 1. Actualización del repositorio

Los materiales se encuentran disponibles directamente en el repositorio oficial del curso:

https://github.com/kapumota/CC-0F4

No se requiere descargar archivos ZIP adicionales ni ejecutar instaladores independientes.

Si ya tienes el repositorio local, abre Git Bash desde su directorio raíz y ejecuta:

```bash
git status --short
git pull --ff-only origin main
```

Si todavía no tienes el repositorio:

```bash
git clone https://github.com/kapumota/CC-0F4.git
cd CC-0F4
```

Antes de actualizar, revisa las modificaciones locales y conserva tu trabajo. No fuerces la actualización si Git informa de conflictos.

#### 2. Ejecución desde Docker Desktop y JupyterLab

Utiliza el entorno Docker configurado para el curso.

El repositorio debe estar montado en:

```text
/workspace/CC-0F4
```

Abre JupyterLab y selecciona `File > New > Terminal`.

Ejecuta los siguientes comandos dentro del contenedor:

```bash
cd /workspace/CC-0F4
pwd
ls Semana10/
```

No es necesario reconstruir la imagen Docker únicamente para actualizar los materiales del curso.

#### 3. Verificación de los datos originales

Los seis archivos originales de QMSum están incluidos en el repositorio.

Comprueba su disponibilidad:

```bash
ls -lh Semana10/datos/
```

Verifica su integridad:

```bash
python -m Semana10.memoria_real --verificar
```

La verificación debe informar:

- 6 archivos JSONL originales.
- 95 reuniones.
- 729 consultas específicas humanas.
- Hashes SHA-256 de los archivos.
- Commit de procedencia del conjunto de datos.

Si falta alguno de los archivos, ejecuta:

```bash
python -m Semana10.memoria_real --preparar
python -m Semana10.memoria_real --verificar
```

La preparación descarga únicamente los archivos faltantes desde la fuente original de QMSum y verifica los archivos existentes.

Si un archivo existe, pero su contenido ha sido modificado, el programa rechazará su utilización. Conserva una copia del archivo afectado fuera del directorio de datos antes de retirarlo y ejecuta nuevamente la preparación.

No desactives las comprobaciones de integridad ni sustituyas QMSum por datos sintéticos.

Una vez verificados los datos, la experimentación puede realizarse sin conexión a Internet.

#### 4. Pruebas unitarias

Desde la raíz del repositorio, dentro del contenedor:

```bash
python -m unittest discover -s Semana10/tests -t . -p 'test_*.py' -v
```

Las pruebas unitarias deben finalizar con `OK`.

Estas pruebas verifican propiedades de ingeniería del sistema, como la persistencia, la integridad de los datos y el comportamiento de las operaciones de memoria.

No constituyen resultados experimentales sobre QMSum.

#### 5. Ejecución del cuaderno y laboratorio

Desde el explorador de JupyterLab, abre:

- `Semana10/Cuaderno10-CC-0F4.ipynb`.
- `Semana10/Laboratorio10-CC-0F4.ipynb`.

Ejecuta las celdas en orden.

El laboratorio es autónomo respecto del cuaderno, pero ambos requieren los seis archivos originales previamente verificados.

Si JupyterLab muestra una versión anterior, conserva por separado los cambios personales, cierra la pestaña, actualiza el explorador y vuelve a abrir el archivo.

#### 6. Evaluación experimental

Desde el terminal de JupyterLab:

```bash
cd /workspace/CC-0F4

# Evaluación sobre la partición de validación
python -m Semana10.memoria_real --evaluar val

# Evaluación sobre la partición de prueba
python -m Semana10.memoria_real --evaluar test
```

La capacidad predeterminada de memoria es de 48 turnos.

Las modificaciones de capacidad deben explorarse únicamente sobre las particiones de entrenamiento o validación. La evaluación de prueba utiliza la configuración establecida de 48 turnos.

Los resultados deben obtenerse mediante la ejecución real de los algoritmos sobre los datos originales.

Los resultados de ejecuciones anteriores no sustituyen la experimentación propia.

#### 7. Archivos de datos y resultados

| Archivo | Descripción |
|---|---|
| `datos/Academic_train.jsonl` | Reuniones académicas de entrenamiento. |
| `datos/Academic_val.jsonl` | Reuniones académicas de validación. |
| `datos/Academic_test.jsonl` | Reuniones académicas de prueba. |
| `datos/Committee_train.jsonl` | Reuniones de comités de entrenamiento. |
| `datos/Committee_val.jsonl` | Reuniones de comités de validación. |
| `datos/Committee_test.jsonl` | Reuniones de comités de prueba. |
| `datos/qmsum_episodic.sqlite3` | Base de datos de memoria episódica persistente. |
| `resultados/qmsum_val_resumen.json` | Resumen de la evaluación de validación. |
| `resultados/qmsum_test_resumen.json` | Resumen de la evaluación de prueba. |
| `resultados/qmsum_*_por_consulta.jsonl` | Trazabilidad de resultados por consulta. |

Los seis archivos originales JSONL no deben modificarse.

La base de datos SQLite se genera localmente durante la experimentación. No necesita descargarse ni publicarse en GitHub.

El archivo `.gitignore` de la raíz del repositorio excluye la base SQLite y sus archivos auxiliares.

#### 8. Mantenimiento del entorno

Para eliminar exclusivamente cachés regenerables:

```bash
python scripts/limpiar_caches.py
```

Después de revisar los archivos identificados:

```bash
python scripts/limpiar_caches.py --apply
```

El limpiador conserva los datos, resultados, bases SQLite, notebooks y modelos.

No utilices `make clean` si deseas conservar `.build`, que puede contener notebooks ejecutados.

Evita ejecutar `git add .`, `git clean -fd` o `git reset --hard` cuando existan modificaciones pendientes en otras semanas.

#### 9. Conceptos desarrollados

- Estado transitorio de un agente.
- Memoria de trabajo.
- Memoria episódica persistente.
- Representación de episodios.
- Persistencia mediante SQLite.
- Idempotencia y conflictos de escritura.
- Recuperación léxica mediante BM25.
- Presupuesto de memoria.
- Recencia frente a vigencia de la información.
- Recuperación de evidencia.
- Contratos de integridad.
- Métricas Recall y AnyHit.
- Análisis de errores recuperativos.
- Reproducibilidad experimental.

#### 10. Limitaciones experimentales

Las anotaciones humanas de QMSum no constituyen juicios exhaustivos de relevancia.

La partición oficial de prueba es pública y no corresponde a un conjunto de evaluación oculto.

La recuperación léxica mediante BM25 no equivale a recuperación semántica neuronal.

Los experimentos no evalúan la vigencia factual de la información ni la calidad de las respuestas generadas por agentes basados en LLM.

La capacidad de abstención no puede validarse adecuadamente sin ejemplos negativos apropiados.

#### 11. Fuente y procedencia

- Repositorio original: https://github.com/Yale-LILY/QMSum
- Commit de referencia: `83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e`.
- Dominios: Academic y Committee.
- Particiones: train, val y test.

Se debe conservar la atribución a QMSum y a las fuentes originales de las transcripciones, respetando sus respectivas condiciones de utilización.
