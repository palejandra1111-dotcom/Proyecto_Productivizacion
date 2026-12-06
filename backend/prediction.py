
import joblib
import numpy as np
from pathlib import Path


# Ruta del modelo entrenado
MODEL_PATH = Path(__file__).parent / "model.joblib"


# Nombres de los ocho parámetros
FEATURE_NAMES = [
    "feature_1",
    "feature_2",
    "feature_3",
    "feature_4",
    "feature_5",
    "feature_6",
    "feature_7",
    "feature_8"
]


# Variable donde almacenaremos el modelo
_model = None


def load_model():
    global _model

    if _model is None:
        _model = joblib.load(MODEL_PATH)

    return _model


def predict(data):

    # Cargar el modelo
    model = load_model()

    # Ordenar los parámetros según el orden esperado
    features = [
        data[name] for name in FEATURE_NAMES
    ]

    # Convertir los datos en una matriz
    input_data = np.array([features])

    # Ejecutar la predicción
    prediction = model.predict(input_data)

    # Convertir el resultado a un tipo compatible con JSON
    result = prediction[0]

    if isinstance(result, np.generic):
        result = result.item()

    return result
