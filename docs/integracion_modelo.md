# Integración del modelo

Carga `models/artvalue_model.joblib` una vez al iniciar Flask. El archivo contiene CatBoost y su tratamiento interno de las categorías. La predicción se devuelve en EUR y está en la escala original del precio final de subasta.

## Entorno

La ejecución se comprobó con Python 3.14.7. Para entrenar y repetir el notebook, instala `requirements.txt`. Para cargar y predecir se usan directamente `joblib==1.6.0`, `catboost==1.2.10` y `pandas==3.0.6`. Mantén también las versiones comprobadas de `numpy==2.5.3` y `scipy==1.18.1`, que usa CatBoost. El instalador resuelve las demás dependencias de esas librerías. La API puede cargar este archivo sin Scikit-learn ni Jupyter. Usa un archivo Joblib de confianza.

Se comprobó la disponibilidad de paquetes binarios para Linux x86-64 con Python 3.14.7. La ejecución y la predicción independiente se validaron en macOS.

## Entrada de `POST /predict`

| Campo exacto | Tipo JSON | Dominio |
|---|---|---|
| `ARTIST` | Entero | Códigos del 0 al 394. Los códigos 58 y 363 quedaron fuera de train |
| `TECHNIQUE` | Entero | Códigos del 0 al 9 |
| `SIGNATURE` | Entero | Códigos 0, 1 y 2 |
| `CONDITION` | Entero | Códigos 0, 1 y 2 |
| `TOTAL DIMENSIONS` | Número | Área en cm². Rango observado de 10,64 a 10.000 |
| `YEAR` | Entero | Año de creación. Rango observado de 1900 a 2023 |

Los seis campos son obligatorios. Valida tipos y rangos antes de llamar al modelo. Excluye valores nulos, infinitos, booleanos, números escritos como texto y nombres de artistas o técnicas. El orden de claves en JSON es libre. El ejemplo de Python construye el DataFrame en el mismo orden del entrenamiento. Usa `artwork_id` únicamente para consultar registros y `PRICE` como valor histórico.

Un código desconocido puede producir un número porque CatBoost aplica su tratamiento interno para categorías nuevas. En test, el MAE fue de 220,10 EUR en 25 ventas de artistas ausentes de train y de 130,45 EUR para artistas presentes. Para una respuesta clara, la validación de la API puede devolver un 422 para códigos fuera de dominio o artistas sin representación en train, con el campo y el motivo.

## Ejemplo real

Solicitud para la fila `artwork_id=1` del CSV procesado.

```json
{
  "ARTIST": 218,
  "TECHNIQUE": 1,
  "SIGNATURE": 1,
  "CONDITION": 2,
  "TOTAL DIMENSIONS": 1995.0,
  "YEAR": 1951
}
```

Respuesta calculada con el modelo guardado. La venta real fue de 150 EUR.

```json
{
  "predicted_price": 156.86,
  "currency": "EUR"
}
```

## Carga y predicción desde Python

Desde la raíz del proyecto, con el JSON de arriba ya leído como diccionario `payload`:

```python
from pathlib import Path

import joblib
import pandas as pd

model = joblib.load(Path("models") / "artvalue_model.joblib")
columns = ["ARTIST", "TECHNIQUE", "SIGNATURE", "CONDITION", "TOTAL DIMENSIONS", "YEAR"]
entrada = pd.DataFrame([payload], columns=columns)
precio = round(float(model.predict(entrada)[0]), 2)
respuesta = {"predicted_price": precio, "currency": "EUR"}
```

## Rutas del proyecto grupal

Las cuatro rutas cubren los cuatro tipos de entrada que enumera el enunciado original del Bootcamp.

| Método | Ruta | Uso |
|---|---|---|
| GET | `/health` | Estado del servicio y disponibilidad del modelo |
| GET | `/artwork/<id>` | Buscar el ID de fila `artwork_id` en el CSV procesado |
| GET | `/artworks?technique=3` | Filtrar el CSV procesado por el código `TECHNIQUE` |
| POST | `/predict` | Recibir las seis características en JSON y estimar el precio |

El CSV procesado se deriva de la base de RepOD. Conserva la atribución y las condiciones ODbL al publicarlo o al usarlo para un servicio público. Consulta [fuente_datos.md](fuente_datos.md).
