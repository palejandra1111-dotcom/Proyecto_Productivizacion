# Guía de instalación, ejecución y despliegue

Esta guía explica, paso a paso y desde cero, cómo poner en marcha **ArtValue** en un ordenador (API Flask + frontend Streamlit) y cómo desplegar la API en **Render** para que quede accesible desde una URL pública. Está pensada para alguien que no conoce el proyecto: no da nada por supuesto.

**Índice**

1. [Qué vamos a montar](#1-qué-vamos-a-montar)
2. [Requisitos previos](#2-requisitos-previos)
3. [Obtener el código](#3-obtener-el-código)
4. [Crear el entorno virtual](#4-crear-el-entorno-virtual)
5. [Instalar las dependencias](#5-instalar-las-dependencias)
6. [Comprobar que el modelo carga](#6-comprobar-que-el-modelo-carga)
7. [Arrancar la API Flask](#7-arrancar-la-api-flask)
8. [Probar la API](#8-probar-la-api)
9. [Arrancar el frontend de Streamlit](#9-arrancar-el-frontend-de-streamlit)
10. [Ejecutar los tests](#10-ejecutar-los-tests)
11. [Preparar el proyecto para el despliegue](#11-preparar-el-proyecto-para-el-despliegue)
12. [Desplegar en Render](#12-desplegar-en-render)
13. [Comprobar el despliegue](#13-comprobar-el-despliegue)
14. [Actualizar la aplicación desplegada](#14-actualizar-la-aplicación-desplegada)
15. [Preparación para el día de la presentación](#15-preparación-para-el-día-de-la-presentación)
16. [Solución de problemas](#16-solución-de-problemas)

---

## 1. Qué vamos a montar

```
 Usuario
   │  formulario web
   ▼
 Streamlit  (front/streamlit_app.py)                 ← en local o en otro servicio
   │  POST /predict  ·  JSON
   ▼
 ┌──────────────────────── Render (plan gratuito) ────────────────────────┐
 │  gunicorn ──► Flask  backend/app.py                                    │
 │                 └─ backend/routes.py     GET /health · POST /predict   │
 │                        │ validación: JSON, campos, tipos, rangos       │
 │                        ▼                                               │
 │                 backend/prediction.py ──► models/artvalue_model.joblib │
 │                                           (CatBoost)                   │
 └────────────────────────────────────────────────────────────────────────┘
```

- **Flask** recibe las peticiones HTTP y responde en JSON.
- **CatBoost** es el modelo de Machine Learning que estima el precio. Se entrenó en el notebook del equipo y se guardó con `joblib`.
- **Streamlit** es una página web con un formulario que llama a la API.
- **gunicorn** es el servidor de producción que usa Render (el servidor que trae Flask solo sirve para desarrollo).
- **Render** es la plataforma gratuita donde se publica la API.

Estructura del repositorio:

```
Proyecto_Productivizacion/
├── backend/
│   ├── app.py                 # crea la app Flask y registra las rutas
│   ├── routes.py              # /health y /predict, con la validación
│   ├── prediction.py          # carga el modelo y hace la predicción
│   └── models/
│       └── artvalue_model.joblib
├── front/
│   └── streamlit_app.py       # interfaz web
├── tests/                     # pytest + notebook de pruebas
├── docs/                      # esta documentación
├── requirements.txt
└── README.md
```

## 2. Requisitos previos

### 2.1. Python

El modelo se entrenó y probó con **Python 3.14** (también funciona con 3.13). Comprueba qué versión tienes:

```bash
python --version
```

En Windows también puedes usar:

```bash
py --version
```

Si no tienes Python o la versión es anterior a 3.12:

- **Windows:** descarga el instalador desde <https://www.python.org/downloads/>. Durante la instalación, **marca la casilla "Add python.exe to PATH"**.
- **macOS:** descarga el instalador desde <https://www.python.org/downloads/> o usa `brew install python@3.14`.
- **Linux (Ubuntu/Debian):** `sudo apt update && sudo apt install python3 python3-venv python3-pip`.

Cierra y vuelve a abrir la terminal después de instalar y repite `python --version`.

> En macOS y Linux el comando suele ser `python3` en lugar de `python` hasta que actives el entorno virtual.

### 2.2. Git

Comprueba si lo tienes:

```bash
git --version
```

Si no, instálalo desde <https://git-scm.com/downloads>. La primera vez, configura tu nombre y correo (el de tu cuenta de GitHub):

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo@ejemplo.com"
```

### 2.3. Cuentas

- **GitHub** (<https://github.com>): aloja el repositorio. Todos los integrantes son colaboradores.
- **Render** (<https://render.com>): aloja la API. Se puede entrar con la cuenta de GitHub. No hace falta tarjeta para el plan gratuito.

### 2.4. Editor y herramientas (recomendado)

- **VS Code** con las extensiones *Python* y *Jupyter*.
- `curl`, que ya viene en Windows 10/11, macOS y Linux, o **Postman** si prefieres una interfaz gráfica.

## 3. Obtener el código

Abre una terminal, ve a la carpeta donde quieras guardar el proyecto y clona el repositorio:

```bash
cd Documents
git clone https://github.com/<USUARIO>/Proyecto_Productivizacion.git
cd Proyecto_Productivizacion
```

Sustituye `<USUARIO>` por el usuario u organización de GitHub del repositorio.

Asegúrate de estar en `main` y con la última versión:

```bash
git checkout main
git pull origin main
```

Comprueba que ves las carpetas `backend`, `front`, `tests` y `docs`:

```bash
dir
```

(en macOS/Linux: `ls`).

> **Importante:** todos los comandos de esta guía se ejecutan desde la **raíz del proyecto**, la carpeta `Proyecto_Productivizacion` que contiene `backend/`. Si se descarga el proyecto como zip, comprueba que al descomprimir no queda una carpeta extra por medio (por ejemplo `Proyecto_Productivizacion\Proyecto_Productivizacion\backend`).

## 4. Crear el entorno virtual

Un **entorno virtual** es una carpeta (`.venv`) con un Python aislado para este proyecto. Así las librerías del proyecto no se mezclan con las de otros proyectos y todos usamos las mismas versiones.

Desde la raíz del proyecto:

**Windows (PowerShell)**

```bash
py -m venv .venv
.venv\Scripts\Activate.ps1
```

> Si aparece un error de "ejecución de scripts deshabilitada", ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a activar.

**Windows (CMD)**

```bash
py -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Con el entorno activo, la línea de la terminal empieza por `(.venv)`. Compruébalo:

```bash
python --version
pip --version
```

La ruta que muestra `pip --version` debe contener `.venv`.

> **Cada vez que abras una terminal nueva** tienes que volver a activar el entorno. Para salir: `deactivate`.
>
> **En VS Code**, pulsa `Ctrl+Shift+P` → *Python: Select Interpreter* → elige el que está dentro de `.venv`. Haz lo mismo con el kernel de los notebooks (botón *Select Kernel* arriba a la derecha).

La carpeta `.venv` no se sube a GitHub (está en `.gitignore`).

## 5. Instalar las dependencias

Con el entorno activo:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` debe contener, como mínimo, estas librerías con su versión fija (son las versiones con las que se ha probado el proyecto):

```text
flask==3.1.3
gunicorn==27.0.1
catboost==1.2.10
joblib==1.6.0
pandas==3.0.6
numpy==2.5.3
scipy==1.18.1
requests==2.34.2
streamlit==1.68.0
pytest==9.2.0
```

| Librería | Para qué se usa |
|---|---|
| `flask` | Framework de la API |
| `gunicorn` | Servidor de producción en Render (no funciona en Windows, pero hay que tenerlo en el archivo para Render) |
| `catboost`, `joblib` | Cargar y usar el modelo |
| `pandas`, `numpy`, `scipy` | Preparar la entrada del modelo (`scipy` lo usa CatBoost) |
| `requests`, `streamlit` | Frontend |
| `pytest` | Tests |

Comprueba la instalación:

```bash
python -c "import flask, catboost, pandas, joblib, streamlit; print('OK')"
```

La instalación tarda unos minutos, sobre todo CatBoost y Streamlit.

> **Cómo se genera `requirements.txt`.** Con el entorno activo y todo instalado: `pip freeze > requirements.txt`, y después se dejan solo las librerías del proyecto. Quien añada una librería nueva debe instalarla con `pip install <librería>` y añadirla a `requirements.txt` en el mismo commit.

## 6. Comprobar que el modelo carga

El modelo está en `backend/models/artvalue_model.joblib` (unos 340 KiB). Comprueba que carga y predice (debe imprimir `156.86`):

```bash
python -c "import joblib, pandas as pd; m = joblib.load('backend/models/artvalue_model.joblib'); cols = ['ARTIST','TECHNIQUE','SIGNATURE','CONDITION','TOTAL DIMENSIONS','YEAR']; print(round(float(m.predict(pd.DataFrame([[218,1,1,2,1995.0,1951]], columns=cols))[0]), 2))"
```

156,86 € es la predicción para la obra con `artwork_id = 1` del dataset, que se vendió por 150 €.

## 7. Arrancar la API Flask

Desde la raíz del proyecto y con el entorno activo:

```bash
python backend/app.py
```

Verás algo parecido a:

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

La API queda escuchando en `http://127.0.0.1:5000`. Deja esta terminal abierta; para pararla, `Ctrl + C`.

`backend/app.py` importa las rutas con `from routes import register_routes`. Funciona porque, al ejecutar `python backend/app.py`, Python añade la carpeta `backend/` a la ruta de búsqueda de módulos. Por eso se ejecuta así y no con `python -m backend.app`.

> **Puerto 5000 ocupado** (en macOS lo usa a veces el Receptor AirPlay): para el proceso que lo usa o arranca Flask en otro puerto con `flask --app backend/app.py run --port 5001`, y usa ese puerto en las pruebas y en Streamlit.

## 8. Probar la API

Abre **otra** terminal (la primera está ocupada por el servidor) y activa el entorno.

### 8.1. Desde el navegador

<http://127.0.0.1:5000/health> debe mostrar:

```json
{"message": "Funcionando", "status": "ok"}
```

### 8.2. Con curl

**macOS / Linux / Git Bash**

```bash
curl http://127.0.0.1:5000/health
```

```bash
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

Respuesta esperada:

```json
{"prediction": "156.86€"}
```

**Windows PowerShell**: `curl` es un alias de otro comando. Usa `Invoke-RestMethod`:

```bash
Invoke-RestMethod -Uri http://127.0.0.1:5000/health
```

```bash
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/predict -ContentType "application/json" -Body '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

### 8.3. Con Python

```python
import requests

r = requests.post(
    "http://127.0.0.1:5000/predict",
    json={"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2,
          "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951},
)
print(r.status_code, r.json())   # 200 {'prediction': '156.86€'}
```

En [api_examples.md](api_examples.md) están todas las peticiones, incluidas las que provocan errores.

## 9. Arrancar el frontend de Streamlit

Con la API arrancada (sección 7), abre una **tercera** terminal, activa el entorno y, desde la raíz del proyecto:

```bash
streamlit run front/streamlit_app.py
```

Se abre el navegador en <http://localhost:8501>. En la página:

1. El campo **URL de la API** viene con `http://127.0.0.1:5000`. Para usar la API de Render, cambia ese valor por la URL pública (sin `/` al final).
2. Pulsa **Comprobar conexión**: debe aparecer "Conexión con la API establecida".
3. Rellena las seis variables. Por ejemplo: Artist 218, Technique 1, Signature 1, Condition 2, Total dimensions 1995, Year 1951.
4. Pulsa **Realizar predicción**. Debe aparecer **156.86€**.

Si la API rechaza los datos, Streamlit muestra el mensaje de error y las variables con problema.

## 10. Ejecutar los tests

Los tests usan **pytest** y el cliente de pruebas de Flask, así que **no hace falta tener la API arrancada**. Desde la raíz del proyecto:

```bash
python -m pytest -v
```

Para ejecutar un solo archivo o un grupo de tests:

```bash
python -m pytest tests/test_predict.py -v
python -m pytest -k "rango" -v
```

| Archivo | Tests | Qué comprueba |
|---|---:|---|
| `tests/conftest.py` | — | Busca `backend/app.py`, importa la app y prepara el cliente de pruebas |
| `tests/test_health.py` | 7 | `/health`, 404, 405 y que el modelo se cargue al iniciar la app |
| `tests/test_predict.py` | 69 | Predicción de 156,86 € para la obra 1, límites de rango, campos que faltan, tipos y rangos incorrectos, JSON no válido |
| `tests/test_examples.py` | 12 | Obras reales del dataset, ejemplo de la demo y peticiones del frontend |

Resultado esperado: `88 passed`.

> Se usa `python -m pytest` (y no solo `pytest`) para que Python use el entorno virtual activo y encuentre los módulos del proyecto.

### 10.1. Tests en Jupyter Notebook

Las mismas pruebas están en `tests/test_api.ipynb`, con un ✅ o ❌ por comprobación y un resumen final.

1. Abre `tests/test_api.ipynb` en VS Code o Jupyter (`pip install notebook` y `jupyter notebook`).
2. Selecciona el kernel del entorno `.venv`.
3. Pulsa **Run All**.

Cada celda empieza con `from ayuda_notebook import *`, así que funcionan solas y en cualquier orden. `ayuda_notebook.py` tiene que estar en la misma carpeta que el notebook (`tests/`).

Para probar la API desplegada en lugar de la local, en la primera celda cambia a:

```python
configurar(modo="url", url="https://<servicio>.onrender.com")
```

## 11. Preparar el proyecto para el despliegue

### 11.1. `requirements.txt` en la raíz

Render instala lo que hay en `requirements.txt`. Comprueba que están `flask`, `gunicorn` y `catboost` (sección 5):

```bash
python -c "print(open('requirements.txt').read())"
```

### 11.2. Rutas relativas al propio archivo

Render ejecuta el código en otra carpeta (`/opt/render/project/src/`). Por eso `prediction.py` busca el modelo con:

```python
ruta_modelo = Path(__file__).parent / "models" / "artvalue_model.joblib"
```

que funciona igual en cualquier ordenador. Nunca hay que usar rutas fijas como `C:\Users\...`.

### 11.3. Comando de arranque

gunicorn tiene que saber dónde está el objeto Flask. Como `app.py` está en `backend/` y hace `from routes import ...`, se le indica que trabaje dentro de esa carpeta:

```bash
gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT
```

- `--chdir backend`: entra en `backend/` antes de importar, para que funcionen `from routes import ...` y `from prediction import ...`.
- `app:app`: en el módulo `app.py`, usa la variable `app`.
- `--bind 0.0.0.0:$PORT`: escucha en el puerto que asigna Render.

Se puede probar en local en macOS/Linux (gunicorn no funciona en Windows):

```bash
gunicorn --chdir backend app:app --bind 127.0.0.1:8000
```

### 11.4. Subir los cambios a GitHub

Render despliega lo que hay en GitHub, no lo que hay en tu ordenador:

```bash
git status
git add requirements.txt
git commit -m "Añadir dependencias para el despliegue"
git push origin <tu-rama>
```

Abre una pull request a `main`, que la revise un compañero y fusiónala ([git_workflow.md](git_workflow.md)).

## 12. Desplegar en Render

> Esta sección la ha llevado **Dan**. Si en el despliegue real se usó otra configuración, prevalece la suya.

1. Entra en <https://dashboard.render.com> e inicia sesión con GitHub.
2. Pulsa **New +** → **Web Service**.
3. Elige **Build and deploy from a Git repository**. La primera vez, pulsa **Connect GitHub** y autoriza a Render a ver el repositorio `Proyecto_Productivizacion`.
4. Selecciona el repositorio y rellena el formulario:

   | Campo | Valor |
   |---|---|
   | Name | `artvalue-api` (forma parte de la URL) |
   | Region | Frankfurt (EU Central) |
   | Branch | `main` |
   | Root Directory | *(vacío)* |
   | Runtime / Language | `Python 3` |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT` |
   | Instance Type | **Free** |

5. En **Advanced** → **Add Environment Variable**: `PYTHON_VERSION` = `3.14.7` (la versión con la que se entrenó el modelo).
6. En **Health Check Path**: `/health`.
7. Pulsa **Create Web Service**.

En la pestaña **Logs** se ve el proceso:

1. `==> Cloning from https://github.com/...`
2. `==> Running build command 'pip install -r requirements.txt'...` (varios minutos).
3. `==> Running 'gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT'`
4. `[INFO] Listening at: http://0.0.0.0:10000` y `==> Your service is live 🎉`

Cuando el estado pasa a **Live**, la URL pública aparece arriba, con la forma `https://artvalue-api.onrender.com` (si el nombre está ocupado, Render añade un sufijo). **Apuntadla en el README y en la presentación.**

## 13. Comprobar el despliegue

Sustituye la URL por la vuestra.

```bash
curl https://artvalue-api.onrender.com/health
```

```bash
curl -X POST https://artvalue-api.onrender.com/predict -H "Content-Type: application/json" -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

Las respuestas deben ser iguales que en local. Para una comprobación completa:

- Streamlit en local con la URL de Render en el campo **URL de la API**.
- `tests/test_api.ipynb` con `configurar(modo="url", url="https://...")`.

## 14. Actualizar la aplicación desplegada

Render tiene **Auto-Deploy**: cada vez que se fusiona una pull request en `main`, vuelve a construir y desplegar la API.

1. Trabajar en una rama, hacer commits y `git push`.
2. Abrir una pull request, revisarla y fusionarla en `main`.
3. Render detecta el commit nuevo y despliega (se ve en **Events**).

Para forzar un despliegue: **Manual Deploy** → **Deploy latest commit**. Si un despliegue sale mal, en **Events** se puede hacer **Rollback** a uno anterior.

## 15. Preparación para el día de la presentación

El plan gratuito de Render **apaga el servicio tras 15 minutos sin peticiones**; la siguiente petición lo despierta, pero tarda entre 30 y 60 segundos.

1. **Grabad un vídeo** de la demo antes del día.
2. **10 minutos antes**, abrid `https://<servicio>.onrender.com/health` y esperad a ver `{"status": "ok", ...}`.
3. Tened Streamlit abierto con la URL de Render ya puesta.
4. Plan B si falla la red: API y Streamlit en local (secciones 7 y 9) o el vídeo.

## 16. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `'python' no se reconoce` | Python no está en el PATH | Reinstalar marcando "Add to PATH" o usar `py` |
| `ModuleNotFoundError: No module named 'flask'` (u otro) | Entorno virtual sin activar o kernel equivocado | Activar `.venv` y `pip install -r requirements.txt`; en VS Code elegir el intérprete/kernel de `.venv` |
| `ModuleNotFoundError: No module named 'routes'` | Se ejecutó `app.py` de otra forma | Usar `python backend/app.py` desde la raíz; en gunicorn, `--chdir backend` |
| `FileNotFoundError: ... artvalue_model.joblib` | Falta el modelo | Comprobar `backend/models/artvalue_model.joblib` |
| Los tests o el notebook no encuentran `backend/app.py` | `tests/` no está al lado de `backend/` | Mover `tests/` a la raíz del proyecto |
| `NameError` en el notebook | Kernel reiniciado | Volver a ejecutar la celda; todas empiezan con `from ayuda_notebook import *` |
| Puerto 5000 ocupado | Otro proceso lo usa | `flask --app backend/app.py run --port 5001` |
| Streamlit: "No se ha podido conectar con la API" | La API no está arrancada o la URL está mal | Arrancar `python backend/app.py`; revisar el campo URL (sin `/` final) |
| `400 La peticion debe contener un JSON valido` | Falta la cabecera JSON o el cuerpo no es JSON | Añadir `-H "Content-Type: application/json"` |
| `400 Hay variables con tipos incorrectos` | Números enviados como texto (`"1951"`) o decimales en campos enteros | Enviar números JSON; solo `TOTAL DIMENSIONS` admite decimales |
| Render: `Build failed` | Falta una librería o la versión de Python no coincide | Revisar **Logs**, `requirements.txt` y `PYTHON_VERSION` |
| Render: `gunicorn: command not found` | No está en `requirements.txt` | Añadirlo y hacer push |
| Render: `No module named 'routes'` | Start command sin `--chdir backend` | Usar el comando de la sección 11.3 |
| Render: `No open ports detected` | No escucha en `$PORT` | Añadir `--bind 0.0.0.0:$PORT` |
| La URL pública tarda ~1 minuto | El servicio estaba dormido | Normal en el plan gratuito; despertarlo con `/health` |
