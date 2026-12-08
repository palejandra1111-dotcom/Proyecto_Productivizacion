import joblib
import numpy as np
from pathlib import Path
import pandas as pd



ruta_modelo = Path(__file__).resolve().parents[1] / "models" / "artvalue_model.joblib"

variables = [
    "ARTIST",
    "TECHNIQUE",
    "SIGNATURE",
    "CONDITION",
    "TOTAL DIMENSIONS",
    "YEAR"
]



modelo = joblib.load(ruta_modelo)


def predict(datos):
    # DataFrame con las columnas en el orden del modelo; cada una conserva su tipo
    fila = {nombre: datos[nombre] for nombre in variables}
    datos_modelo = pd.DataFrame([fila], columns=variables)

    prediccion = modelo.predict(datos_modelo)

    resultado = prediccion[0]

    if isinstance(resultado, np.generic):
        resultado = resultado.item()

    return  f'{round(resultado, 2)}€'
