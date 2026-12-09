# Documentación técnica (resumen)

## 1. Objetivo

ArtValue es una API REST en Flask que estima el **precio final de subasta en euros** de una obra gráfica (grabado, litografía, serigrafía…) a partir de seis características. Incluye un frontend en Streamlit, tests automáticos y el despliegue de la API en Render. Recorre el ciclo completo de un servicio de ML: datos → modelo → API → frontend → tests → despliegue.

## 2. Stack

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.14 |
| Modelo | CatBoost Regressor, serializado con joblib |
| API | Flask |
| Servidor de producción | gunicorn |
| Frontend | Streamlit + requests |
| Tests | pytest y Jupyter Notebook |
| Despliegue | Render, plan gratuito |
| Control de versiones | Git + GitHub (ramas y pull requests) |

## 3. Estructura

```
Proyecto_Productivizacion/
├── backend/
│   ├── app.py              # crea la app Flask y registra las rutas
│   ├── routes.py           # GET /health y POST /predict con su validación
│   ├── prediction.py       # carga el modelo y predice
│   └── models/artvalue_model.joblib
├── front/streamlit_app.py  # formulario web que llama a la API
├── tests/                  # pytest + notebook de pruebas
├── docs/                   # documentación
├── requirements.txt
└── README.md
```

## 4. Arquitectura y flujo de una petición

```
Streamlit ──POST /predict (JSON)──► Flask (routes.py) ──► prediction.py ──► CatBoost
    ▲                                    │ valida                               │
    └────────── {"prediction": "156.86€"} ◄─────────────────────────────────────┘
```

1. El usuario rellena el formulario de Streamlit y pulsa **Realizar predicción**.
2. Streamlit envía las seis variables en JSON a `POST /predict`.
3. `routes.py` valida la petición en cuatro pasos: JSON válido, variables presentes, tipos y rangos.
4. `prediction.py` construye un `DataFrame` de una fila con las columnas en el orden del entrenamiento y llama a `modelo.predict`.
5. La API devuelve el precio redondeado a dos decimales con el símbolo €. Streamlit lo muestra.

**Decisiones de diseño**

- **Separación en módulos:** `app.py` solo crea la app; `routes.py` gestiona HTTP y validación; `prediction.py` es el único que conoce el modelo. Se puede cambiar el modelo sin tocar las rutas.
- **Ruta del modelo relativa al archivo** (`Path(__file__).parent / "models" / ...`): funciona igual en Windows, en macOS y en Render.
- **Validación antes del modelo:** el modelo nunca recibe valores que no vio al entrenar. Si algo falla, el usuario sabe qué variable corregir.
- **Frontend separado de la API:** Streamlit solo hace peticiones HTTP, así que puede apuntar a la API local o a la de Render cambiando un campo.

## 5. Datos y modelo

- **Fuente:** *Art auction result of prints*, Patryk Mauer (2024), RepOD, licencia ODbL 1.0, [DOI 10.18150/AEQF8C](https://doi.org/10.18150/AEQF8C). 25.408 ventas, sin datos personales: artistas y técnicas aparecen como códigos.
- **Variables:** `ARTIST`, `TECHNIQUE`, `SIGNATURE`, `CONDITION` (códigos categóricos), `TOTAL DIMENSIONS` (cm²) y `YEAR` (año de creación). Objetivo: `PRICE` en euros.
- **Limpieza:** validación de rangos; no se eliminó ninguna fila.
- **Partición:** 79 % entrenamiento y 21 % test, agrupando perfiles idénticos para que no queden repartidos entre los dos conjuntos.
- **Selección:** validación cruzada agrupada de 4 particiones, con el error absoluto medio (MAE) como criterio.

| Modelo | MAE validación (EUR) | R² validación |
|---|---:|---:|
| Dummy (mediana) | 178,38 | −0,066 |
| Regresión lineal | 198,22 | 0,276 |
| Random Forest | 158,18 | 0,357 |
| **CatBoost** | **145,67** | **0,392** |

- **Modelo final:** CatBoost (`iterations=400`, `depth=6`), que trata internamente las variables categóricas. Archivo de 339 KiB; unos 0,3 ms por predicción.
- **Resultado en test:** MAE **130,87 EUR**, RMSE 390,16 EUR, R² 0,401.
- **Limitaciones:** subestima las ventas de más de 1.000 € (unos 1.018 € de media); con artistas que no vio al entrenar el MAE sube a 220 €; los códigos no tienen equivalencia verificada con nombres reales.

## 6. Endpoints

| Método | Ruta | Entrada | Respuesta 200 |
|---|---|---|---|
| GET | `/health` | — | `{"status": "ok", "message": "Funcionando"}` |
| POST | `/predict` | JSON con las 6 variables | `{"prediction": "156.86€"}` |

Rangos de entrada: `ARTIST` 0–394, `TECHNIQUE` 0–9, `SIGNATURE` 0–2, `CONDITION` 0–2, `TOTAL DIMENSIONS` 10,64–10.000 y `YEAR` 1900–2023. Ejemplos completos en [api_examples.md](api_examples.md).

## 7. Manejo de errores

| Código | Cuándo | Respuesta |
|---|---|---|
| 400 | El cuerpo no es un objeto JSON | `{"error": "La peticion debe contener un JSON valido"}` |
| 400 | Faltan variables | `{"error": "Faltan variables", "variables": [...]}` |
| 400 | Tipos incorrectos (texto, booleanos, nulos, decimales en enteros) | `{"error": "Hay variables con tipos incorrectos", "variables": [...]}` |
| 400 | Valores fuera de rango | `{"error": "Hay valores fuera del rango permitido", "variables": [...]}` |
| 404 | Ruta inexistente | Página de error de Flask |
| 405 | Método incorrecto (p. ej. `GET /predict`) | Página de error de Flask |
| 500 | Fallo al predecir | `{"error": "No se ha podido realizar la prediccion"}` y registro en el log |

La lista `variables` incluye todas las variables con problema, no solo la primera. Streamlit muestra el mensaje y esa lista.

## 8. Tests

**88 tests con pytest** (`python -m pytest -v`). Usan el cliente de pruebas de Flask, así que no hace falta arrancar el servidor.

| Archivo | Tests | Qué comprueba |
|---|---:|---|
| `test_health.py` | 7 | `/health`, 404, 405 y que el modelo se cargue al iniciar la app |
| `test_predict.py` | 69 | Valor del notebook (156,86 €), formato en euros, determinismo, límites de cada variable, campos que faltan, tipos y rangos incorrectos, JSON no válido, 405 |
| `test_examples.py` | 12 | Seis obras reales, el ejemplo de la demo (993,92 €), las peticiones del frontend y las respuestas documentadas |

Comparan las respuestas con las predicciones del notebook de ML, así que detectan tanto errores de la API como un modelo cambiado por error.

**Notebook `tests/test_api.ipynb`:** las mismas pruebas con ✅/❌ y un resumen final. Puede probar la app en memoria o la API desplegada (`configurar(modo="url", url=...)`). Cada celda funciona por sí sola gracias a `tests/ayuda_notebook.py`.

## 9. Despliegue

- **Plataforma:** Render, *Web Service* en el plan gratuito.
- **Build command:** `pip install -r requirements.txt`.
- **Start command:** `gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT`.
- **Health check:** `/health`.
- **Auto-deploy** en cada merge a `main`.
- **Limitación del plan gratuito:** el servicio se duerme tras 15 minutos sin tráfico y la primera petición tarda entre 30 y 60 segundos.

Pasos detallados en [instalacion.md](instalacion.md), sección 12.

## 10. Trabajo en equipo

Repositorio en GitHub con una rama por parte (modelo, backend y frontend, despliegue, tests y documentación), commits con mensajes descriptivos y pull requests revisadas antes de fusionar en `main`. Detalle en [git_workflow.md](git_workflow.md).

## 11. Posibles mejoras

- Cargar el modelo al arrancar la app en lugar de en la primera petición (`cargar_modelo()` en `app.py`).
- Rutas de consulta con parámetros en el path (`/artwork/<id>`) y en la query (`/artworks?technique=4`).
- Devolver el precio también como número (`"price": 156.86`) además del texto con €.
- Errores 404 y 405 en JSON, igual que los 400.
- Publicar una tabla de equivalencias código → nombre de artista y técnica.
- Entrenar sobre `log(PRICE)` para reducir el error en obras caras y devolver un intervalo de confianza.
- Ejecutar los tests automáticamente en cada pull request con GitHub Actions.
