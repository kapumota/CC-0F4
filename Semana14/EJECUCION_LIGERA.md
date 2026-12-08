### Semana 14: ejecución ligera reproducible con Docker existente

Esta modalidad utiliza **48 imágenes originales de MS COCO val2017** y hasta cinco descripciones humanas por imagen. Emplea OpenCLIP ViT-B/32 con los pesos `laion2b_s34b_b79k`, genera embeddings reales y calcula métricas de recuperación texto a imagen (T2I) e imagen a texto (I2T). No descarga el archivo `val2017.zip` completo ni crea datos sintéticos.

La selección de imágenes es determinista y utiliza identificadores originales de COCO. Los resultados corresponden a una galería reducida; **no se comparan directamente con el benchmark de 5.000 imágenes**. Esta práctica tampoco es el split Karpathy 5K.

#### Punto de partida: un solo entorno de curso

Se reutilizan el Dockerfile, el Makefile y la imagen global `cc0f4:2026-2`. **No ejecutes** `make setup`, `make install-cpu`, `make docker-build` ni `make docker-run-cpu` si ya existe un contenedor `cc0f4` funcional con JupyterLab en el puerto 8888.

`datos/` y `resultados/` pueden aparecer vacíos al clonar el repositorio. El programa descarga los archivos originales y crea las salidas en la primera ejecución. No confundas la presencia del código con la existencia de una inferencia ya ejecutada.

#### Opción A. Terminal de JupyterLab (recomendada si ya está abierto)

En JupyterLab abre `File > New > Terminal`. Los siguientes comandos se ejecutan **dentro del contenedor**, no en Git Bash de Windows.

```bash
cd /workspace/CC-0F4
python -c "import torch, open_clip; print('PyTorch:', torch.__version__); print('OpenCLIP: OK')"
python -m unittest discover -s Semana14/tests -t . -v
```

Primero prepara los datos, sin calcular aún los embeddings:

```bash
python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
```

Después ejecuta la inferencia y las métricas:

```bash
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

**Ejecuta los comandos de inferencia en una sola línea.** Si aparece `error: unrecognized arguments: --`, comprueba que no hayas introducido un argumento `--` aislado o un carácter extraño al pegar líneas partidas. Comprueba los argumentos admitidos con `python -m Semana14.coco_ligero --help`.

El primer uso necesita conexión a Internet para descargar las anotaciones, los JPG seleccionados y los pesos de OpenCLIP. Si la descarga falla, revisa el acceso a las fuentes antes de alterar el código.

#### Opción B. Git Bash de Windows y Docker Desktop

Esta opción envía los comandos desde Windows al **mismo contenedor**. No es necesario abrir otra imagen ni otro contenedor. En Git Bash:

```bash
docker ps -a --filter "name=cc0f4"
```

Si aparece detenido, ejecútalo con `docker start cc0f4`. Si está en marcha, no necesitas iniciarlo nuevamente. Comprueba que el código actualizado está disponible:

```bash
docker exec cc0f4 ls /workspace/CC-0F4/Semana14
```

Para descargar únicamente los datos:

```bash
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
```

Para evaluar utilizando CPU:

```bash
MSYS_NO_PATHCONV=1 docker exec -w /workspace/CC-0F4 cc0f4 python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

`MSYS_NO_PATHCONV=1` evita que Git Bash reescriba rutas Linux destinadas al contenedor. No mezcles las instrucciones para el terminal interno con comandos de administración de Docker de Windows.

Si `cc0f4` no contiene el código actualizado o no publica el repositorio del equipo anfitrión, inspecciona el montaje desde Git Bash:

```bash
docker inspect cc0f4 --format '{{json .Mounts}}'
```

El proyecto debe aparecer montado en `/workspace/CC-0F4`. Si no hay montaje persistente, **no elimines el contenedor** antes de respaldar los archivos generados: podrían perderse al eliminarlo.

#### Opción C. Entorno Python local, sin Docker

Úsala solo si ya tienes instalado y configurado el entorno del curso. En Linux o WSL, desde la raíz:

```bash
make doctor
.ccf04/bin/python -m Semana14.coco_ligero --preparar --imagenes 48
.ccf04/bin/python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

En un entorno virtual **nativo de Windows** la ruta a Python sería `.ccf04/Scripts/python.exe`, no `.ccf04/bin/python`. Para Windows con Docker Desktop se recomienda la opción A o B, sin instalar otro entorno.

#### CPU, GPU y tamaño del conjunto

La opción CPU funciona sin GPU dedicada. Para GPU, PyTorch necesita detectar CUDA **dentro de un contenedor creado con acceso GPU**; una imagen preparada para CUDA no garantiza que el contenedor existente tenga GPU disponible. Si el contenedor fue creado sin `--gpus all`, `docker start` o `docker exec` no le añaden acceso a GPU. No alteres el contenedor existente para completar la práctica básica.

Cuando ya haya un contenedor compatible con GPU, puedes usar `--device cuda --batch-size 8 --recalcular`. Antes, verifica `python -c "import torch; print(torch.cuda.is_available())"` dentro de ese contenedor. En los cuadernos cambia `DISPOSITIVO_RESULTADOS` de `"cpu"` a `"cuda"` cuando corresponda.

Si tienes poca memoria, la ejecución puede probarse con `--imagenes 24 --batch-size 2`. En ese caso los resultados se guardan bajo `n24_c5/cpu/`, y los cuadernos deben ajustarse tanto a **24 imágenes** como a esa ruta: por defecto están configurados para 48 imágenes en CPU. No compares métricas de galerías de tamaños diferentes.

#### Verificar datos descargados

Después de `--preparar`, desde la raíz del repositorio:

```bash
find Semana14/datos/ligero/val2017 -type f -name '*.jpg' | wc -l
ls -lh Semana14/datos/ligero/captions_val2017.json
```

Para `--imagenes 48`, la primera orden debe devolver `48`. El programa utiliza una copia de las anotaciones oficiales de COCO. Para las imágenes, se utiliza el dominio HTTPS normal de COCO o, tras verificarlo, la ruta S3 HTTPS del mismo conjunto de objetos.

#### Verificar resultados experimentales

Después de `--evaluar`, revisa:

```bash
ls -lh Semana14/resultados/ligero/n48_c5/cpu/
```

Archivos esperados:

- `manifiesto.json`: origen, identificadores originales y hashes de imágenes y anotaciones.
- `openclip_embeddings.npz`: embeddings reales; caché binaria regenerable.
- `resumen.json`: métricas, checkpoint, entorno y convenciones.
- `ranks_por_consulta.csv`: rangos por consulta en ambas direcciones.
- `errores_recuperacion.csv`: consultas con errores de ranking.
- `negativos_dificiles_t2i.csv`: candidatos negativos y sus márgenes.

**Nombre exacto:** `negativos_dificiles_t2i.csv`. El programa escribe las columnas `negativo_dificil_image_id` y `captions_negativo_dificil`, que son las que deben leer los cuadernos. No confundir nombres descriptivos con identificadores reales del CSV.

El directorio correspondiente a GPU es `Semana14/resultados/ligero/n48_c5/cuda/`. La caché CPU y la caché GPU son independientes. `--recalcular` fuerza una inferencia nueva; omitirlo permite utilizar una caché válida si existe.

#### Abrir el cuaderno y el laboratorio

En JupyterLab, abre primero `Semana14/Cuaderno14-CC-0F4.ipynb` y luego `Semana14/Laboratorio14-CC-0F4.ipynb`. Selecciona el kernel Python del contenedor. Ambos leen por defecto `resultados/ligero/n48_c5/cpu/`; no recalculan el benchmark por sí solos. Si los archivos no existen, las métricas reales no se deben reemplazar por resultados inventados.

#### Archivos del repositorio y resultados reproducibles

El código, los cuadernos y este documento se versionan en el repositorio `CC-0F4`. **No se crea ninguna carpeta adicional para las evidencias**. Los resultados pequeños pueden publicarse directamente en su ubicación original:

```text
Semana14/resultados/ligero/n48_c5/cpu/
```

Una ejecución completada produce `manifiesto.json`, `resumen.json`, `ranks_por_consulta.csv`, `errores_recuperacion.csv` y `negativos_dificiles_t2i.csv`. Estos cinco archivos pueden versionarse como referencia reproducible siempre que se hayan generado realmente, tengan el mismo corpus y el mismo checkpoint, y se hayan inspeccionado antes de publicarlos. No publiques resultados ficticios, parciales ni de ejecuciones fallidas.

La ruta `Semana14/datos/ligero/` contiene anotaciones y fotografías descargadas. Se mantiene fuera de Git para evitar duplicaciones y problemas con licencias de imágenes. Cada estudiante ejecuta `--preparar` para obtener las 48 imágenes reales a partir de los mismos identificadores y `--evaluar` para generar sus propias métricas. `openclip_embeddings.npz` es una caché binaria local y no se sube. El peso del modelo tampoco se versiona.

Si `.gitignore` excluye `Semana14/resultados/ligero/`, permite agregar **solo los cinco resultados de texto verificados**, desde Git Bash de Windows y desde la raíz del repositorio, mediante:

```bash
git add -f Semana14/resultados/ligero/n48_c5/cpu/manifiesto.json Semana14/resultados/ligero/n48_c5/cpu/resumen.json Semana14/resultados/ligero/n48_c5/cpu/ranks_por_consulta.csv Semana14/resultados/ligero/n48_c5/cpu/errores_recuperacion.csv Semana14/resultados/ligero/n48_c5/cpu/negativos_dificiles_t2i.csv
```

El uso de `-f` es deliberado y **solo para esos cinco archivos**; nunca utilices `git add -f .`. Tras agregarlos, revisa `git diff --cached --stat` y `git diff --cached --check` antes de confirmar el commit. Los archivos ignorados que no se agreguen expresamente seguirán siendo locales. Si no deseas publicar métricas de referencia, omite esa orden: la ejecución del laboratorio seguirá funcionando.

Para publicar el código y la documentación modificados, agrega sus rutas explícitamente y utiliza el flujo habitual de `git commit` y `git push`. No es necesario reconstruir Docker. La entrega individual se conserva en el repositorio correspondiente a cada estudiante; no se incorporan los resultados personales de toda la clase al repositorio común.

#### Derechos de los datos y alternativa sin conexión

Las **anotaciones de COCO** pertenecen al COCO Consortium y se distribuyen bajo **CC BY 4.0** (con atribución). Las **imágenes** tienen derechos de sus respectivos autores y deben seguir los términos de Flickr y sus licencias. Referencias: https://cocodataset.org/dataset/termsofuse.htm y https://cocodataset.org/ . La copia de anotaciones utilizada por el script se encuentra en https://huggingface.co/datasets/merve/coco/tree/main/annotations .

Si necesitas un paquete descargable para una clase sin conexión, prepara un archivo externo con las entradas permitidas, manifiesto, checksums y las licencias/atribuciones correspondientes; los pesos de OpenCLIP también deben estar disponibles localmente con su procedencia. Un GitHub Release puede distribuir artefactos **cuando tengas derecho a redistribuirlos**, pero no constituye una autorización de copyright. El laboratorio no es offline por defecto.

#### Alcance científico y relación con Semana 15

El código de COCO completo en `coco_real.py` se conserva y no se reemplaza por el modo reducido. La interfaz canónica de 5.000 imágenes puede ser requerida por la Semana 15: **no se deben tratar los resultados `n48_c5` como equivalentes** sin adaptar explícitamente sus lectores y declarar las diferencias en la evaluación. Una prueba unitaria correcta no certifica que los pesos se hayan descargado ni que la inferencia real se haya completado.

#### Normalización de nombres y solución de descarga HTTPS

El generador usa el archivo `negativos_dificiles_t2i.csv`, pero versiones anteriores de las pruebas y cuadernos nombraban `negativos_duros_t2i.csv` o columnas `negativo_duro_*`. La revisión unifica **identificadores de programación** con la grafía sin tilde `dificil`, y emplea **negativo difícil** en la prosa. No reemplaces indiscriminadamente palabras en otros módulos del curso.

Para aplicar la reparación proporcionada, sube `reparar_semana14.py` a `Semana14/` en JupyterLab. Ejecuta **desde la raíz del repositorio**, usando líneas completas:

```bash
cd /workspace/CC-0F4
python Semana14/reparar_semana14.py
python Semana14/reparar_semana14.py --probar-s3
```

El dominio oficial `https://images.cocodataset.org` puede presentar un certificado que no corresponde al nombre solicitado (`Hostname mismatch`). Se comprobó que la ruta de Google Cloud Storage propuesta anteriormente responde **404** en el entorno de la prueba. Por tanto, **no utilices** `--usar-gcs` ni `--probar-gcs` del script anterior.

La alternativa a comprobar es:

```text
https://s3.amazonaws.com/images.cocodataset.org/val2017/
```

Se trata de la ruta HTTPS de Amazon S3 utilizada en otras implementaciones para acceder a objetos de COCO. El nuevo script prueba primero la descarga de una muestra JPEG y la verificación normal del certificado. **No se puede asegurar que esté accesible en todas las redes.**

**Solo cuando `--probar-s3` termine correctamente**, aplica la reparación y cambia la URL:

```bash
python Semana14/reparar_semana14.py --aplicar --usar-s3
python -m unittest discover -s Semana14/tests -t . -v
```

En caso de error de la prueba S3, puedes corregir solamente los identificadores y la documentación:

```bash
python Semana14/reparar_semana14.py --aplicar
```

Pero las imágenes seguirán sin descargarse hasta resolver la red o proporcionar los JPG originales previamente obtenidos y verificados. El script **no** desactiva TLS, no sustituye imágenes por datos sintéticos y no informa de una ejecución empírica que no haya ocurrido.

Una vez resuelto el acceso HTTPS, descarga y evalúa usando comandos **de una sola línea**, sin escribir el `$` del prompt:

```bash
python -m Semana14.coco_ligero --preparar --imagenes 48 --captions-por-imagen 5
python -m Semana14.coco_ligero --evaluar --device cpu --imagenes 48 --batch-size 4 --recalcular
```

Si el programa ya guardó las anotaciones antes del fallo TLS, las reutiliza. Una descarga incompleta no equivale a un dataset validado. En caso de errores de red o certificados persistentes, identifica el proxy y los certificados del sistema, o realiza la descarga desde un entorno confiable, conservando los mismos identificadores de archivo. No desactives SSL ni cambies a un subconjunto diferente sin declararlo.

