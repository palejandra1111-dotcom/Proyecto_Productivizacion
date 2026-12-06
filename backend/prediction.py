
import joblib
import numpy as np
from pathlib import Path
import pandas as pd



ruta_modelo = Path(__file__).parent / "models" / "artvalue_model.joblib"

variables = [
    "ARTIST",
    "TECHNIQUE",
    "SIGNATURE",
    "CONDITION",
    "TOTAL DIMENSIONS",
    "YEAR"
]



_modelo = None


def cargar_modelo():

    global _modelo

    if _modelo is None:
        _modelo = joblib.load(ruta_modelo)

    return _modelo


def predict(datos):

    modelo = cargar_modelo()

    # DataFrame con las columnas en el orden del modelo; cada una conserva su tipo
    fila = {nombre: datos[nombre] for nombre in variables}
    datos_modelo = pd.DataFrame([fila], columns=variables)

    prediccion = modelo.predict(datos_modelo)

    resultado = prediccion[0]

    if isinstance(resultado, np.generic):
        resultado = resultado.item()

    return  f'{round(resultado, 2)}€'  