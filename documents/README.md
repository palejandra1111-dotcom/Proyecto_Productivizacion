# ArtValue · Precio de subasta de obra gráfica con Flask y Machine Learning

ArtValue es una API REST en **Flask** que estima el **precio final de subasta (EUR)** de una obra gráfica (grabado, litografía, serigrafía…) a partir de seis características: artista, técnica, firma, estado de conservación, área y año de creación. La predicción la hace un modelo **CatBoost** entrenado por el equipo. Incluye un frontend en **Streamlit** y la API está desplegada en **Render**.

| | |
|---|---|
| **URL de la API** | `https://<NOMBRE-DEL-SERVICIO>.onrender.com` ← *sustituir por la URL real* |
| **Estado del servicio** | `GET /health` |
| **Repositorio** | `https://github.com/<USUARIO>/Proyecto_Productivizacion` ← *sustituir* |

> El plan gratuito de Render duerme el servicio tras 15 minutos sin tráfico. La primera petición después puede tardar entre 30 y 60 segundos.

## Equipo

| Integrante | Parte |
|---|---|
| `<Nombre Apellido>` | Datos y modelo de ML |
| Isaías `<Apellido>` | Backend Flask y frontend Streamlit |
| Dan `<Apellido>` | Despliegue en Render |
| Iván `<Apellido>` | Tests y documentación |

## Endpoints

| Método | Ruta | Entrada | Respuesta |
|---|---|---|---|
| GET | `/health` | — | `{"status": "ok", "message": "Funcionando"}` |
| POST | `/predict` | JSON con las 6 variables | `{"prediction": "156.86€"}` |

### Ejemplo

```bash
curl -X POST https://<NOMBRE-DEL-SERVICIO>.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

```json
{"prediction": "156.86€"}
```

Esa obra se vendió en subasta por 150 €. Más ejemplos, incluidos los errores, en [docs/api_examples.md](docs/api_examples.md).

### Variables de entrada

| Variable | Tipo | Valores válidos |
|---|---|---|
| `ARTIST` | entero | 0 – 394 (código de artista) |
| `TECHNIQUE` | entero | 0 – 9 (código de técnica) |
| `SIGNATURE` | entero | 0 – 2 (tipo de firma) |
| `CONDITION` | entero | 0 – 2 (estado de conservación) |
| `TOTAL DIMENSIONS` | número | 10,64 – 10.000 cm² |
| `YEAR` | entero | 1900 – 2023 (año de creación) |

Las seis son obligatorias. Si falta alguna, tiene un tipo incorrecto o está fuera de rango, la API responde `400` con el motivo y la lista de variables con problema:

```json
{"error": "Hay valores fuera del rango permitido", "variables": ["TECHNIQUE"]}
```

## Puesta en marcha en local (resumen)

```bash
git clone https://github.com/<USUARIO>/Proyecto_Productivizacion.git
cd Proyecto_Productivizacion
python -m venv .venv
.venv\Scripts\activate              # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

API (en una terminal):

```bash
python backend/app.py               # http://127.0.0.1:5000/health
```

Frontend (en otra terminal):

```bash
streamlit run front/streamlit_app.py
```

Tests:

```bash
python -m pytest -v
```

La guía completa, paso a paso, desde instalar Python hasta tener la API en Render: [docs/instalacion.md](docs/instalacion.md).

## Modelo

- **Datos:** *Art auction result of prints* (Patryk Mauer, RepOD, 2024), 25.408 ventas, licencia ODbL 1.0, [DOI 10.18150/AEQF8C](https://doi.org/10.18150/AEQF8C).
- **Modelos comparados** con validación cruzada agrupada: Dummy, Regresión lineal, Random Forest y CatBoost.
- **Elegido:** CatBoost, con el menor error en validación.
- **Resultado en test** (5.348 ventas): **MAE 130,87 €**, RMSE 390,16 €, R² 0,401.
- **Limitaciones:** subestima las obras de más de 1.000 € y es menos preciso con artistas que no vio al entrenar.

## Estructura

```
Proyecto_Productivizacion/
├── backend/
│   ├── app.py                      # crea la app Flask
│   ├── routes.py                   # /health y /predict con validación
│   ├── prediction.py               # carga el modelo y predice
│   └── models/artvalue_model.joblib
├── front/
│   └── streamlit_app.py            # interfaz web
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_predict.py
│   ├── test_examples.py
│   ├── test_api.ipynb              # las mismas pruebas en notebook
│   └── ayuda_notebook.py
├── docs/
├── requirements.txt
└── README.md
```

## Documentación

| Documento | Contenido |
|---|---|
| [docs/instalacion.md](docs/instalacion.md) | Guía detallada: de cero a la API desplegada |
| [docs/documentacion_tecnica.md](docs/documentacion_tecnica.md) | Resumen técnico: arquitectura, modelo, rutas, errores, tests y despliegue |
| [docs/api_examples.md](docs/api_examples.md) | Peticiones y respuestas reales de la API |
| [docs/git_workflow.md](docs/git_workflow.md) | Cómo hemos trabajado con ramas, commits y pull requests |

## Licencia de los datos

Los datos proceden de Patryk Mauer (2024), *Art auction result of prints*, RepOD, [DOI 10.18150/AEQF8C](https://doi.org/10.18150/AEQF8C), y se distribuyen bajo la **Open Database License (ODbL) 1.0**. No contienen datos personales: artistas y técnicas aparecen como códigos numéricos.
