### Datos originales de la Semana 12

Archivo requerido: `dev-v1.1.json`, correspondiente al conjunto completo SQuAD v1.1 dev.

- Artículos: 48.
- Párrafos: 2067.
- Preguntas humanas: 10570.
- Tamaño exacto: 4854279 bytes.
- SHA-256: `95aa6a52d5d6a735563366753ca50492a658031da74f301ac5238b03966972c9`.

Desde el terminal del contenedor Docker:

```bash
cd /workspace/CC-0F4
python -m Semana12.retrieval_real --check
```

Si falta el archivo:

```bash
python -m Semana12.retrieval_real --prepare
python -m Semana12.retrieval_real --check
```

No modifiques el original ni lo sustituyas por archivos derivados de la Semana 9 o datos sintéticos. La carpeta `importacion/` es auxiliar y no se publica.

Fuente: https://rajpurkar.github.io/SQuAD-explorer/

Archivo original: https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/dev-v1.1.json

Referencia: Rajpurkar et al. (2016), SQuAD: 100,000+ Questions for Machine Comprehension of Text. https://arxiv.org/abs/1606.05250

Licencia: https://creativecommons.org/licenses/by-sa/4.0/ (CC BY-SA 4.0). Conserva la atribución al proyecto SQuAD y a los artículos de Wikipedia.
