### Diagnóstico exhaustivo del umbral adaptativo

Fecha: 2026-12-02.

Entorno: Docker Desktop, CPU, Python 3.12.3.

Fuente: controles_por_pregunta.jsonl.

#### Protocolo

- Preguntas de desarrollo: 3702.
- Puntuaciones BM25 distintas: 3702.
- Umbrales evaluados: 3703.
- Lambda: 0.02.
- Selección exclusiva sobre desarrollo.
- Complejidad temporal: O(n log n).
- No se recalcula el ranking BM25.
- No se modifica el benchmark original.

#### Resultados

| Indicador | Valor |
|---|---:|
| Mejor umbral | 52.26659422548626 |
| Cobertura completa | 0.2992976769313884 |
| Contexto medio | 5.0 |
| Utilidad máxima | 0.19929767693138845 |
| Política equivalente en desarrollo | A1 |

#### Interpretación

La búsqueda exhaustiva confirma que la política
óptima en desarrollo recupera cinco oraciones
para todas las preguntas de esa partición.

La política adaptativa no mejora la utilidad
del baseline fijo A1 en desarrollo.

Este resultado no permite generalizar a otras
señales, presupuestos o funciones objetivo.

El umbral finito no garantiza equivalencia con
A1 sobre consultas futuras.

El diagnóstico es exploratorio, posterior a la
primera evaluación. Se conservan íntegramente
los resultados experimentales originales.
