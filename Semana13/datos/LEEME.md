### Datos originales de la Semana 13

Esta carpeta es una ubicación alternativa para el archivo original de HotpotQA dev distractor. No necesita contener una copia del dataset en el repositorio completo CC-0F4.

La fuente principal es [`Semana11/datos/hotpot_dev_distractor_v1.json`](../../Semana11/datos/hotpot_dev_distractor_v1.json), con 7.405 preguntas originales. `benchmark_real.py` prioriza este archivo y verifica su SHA-256. Solo si no existe, busca una copia local en este directorio. Un archivo principal presente pero inválido se rechaza.

SHA-256 esperado:

```text
4e9ecb5c8d3b719f624d66b60f8d56bf227f03914f5f0753d6fa1b359d7104ea
```

Para verificar los datos desde la raíz del repositorio dentro de Docker:

```bash
python -m Semana13.benchmark_real --verificar
```

La auditoría utiliza además las [trazas reales de la Semana 11](../../Semana11/resultados/hotpot_piloto_16_trazas.jsonl). No se necesita repetir las inferencias para auditar las trazas publicadas.

Conservar `LEEME.md` en Git. No publicar una segunda copia de HotpotQA ni los archivos temporales. La copia alternativa permanece excluida por el `.gitignore` general. No sustituir los datos originales por ejemplos sintéticos.

Fuente: https://hotpotqa.github.io/
