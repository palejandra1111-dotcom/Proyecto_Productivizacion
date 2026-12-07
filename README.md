# ArtValue · Bloque de Machine Learning

ArtValue estima el precio final de subasta de obras gráficas en euros. Este bloque prepara los datos, compara modelos y deja disponible el archivo que Flask cargará al iniciar.

## Datos y estructura

Usamos la versión sin imágenes de *Art auction result of prints*, publicada por Patryk Mauer en RepOD bajo ODbL 1.0. Conservamos sus 25.408 ventas y usamos sus códigos de categoría. [DOI 10.18150/AEQF8C](https://doi.org/10.18150/AEQF8C).

| Ruta | Contenido |
|---|---|
| `data/raw/` | CSV original y descarga tabular de RepOD |
| `data/processed/art_auction_clean.csv` | Ventas validadas e identificador de fila |
| `notebooks/01_artvalue_model.ipynb` | Limpieza, gráficos, entrenamiento y exportación |
| `models/artvalue_model.joblib` | Modelo entrenado |
| `docs/` | Fuente, resultados y contrato de predicción |

## Ejecución local

Se comprobó con Python 3.14.7 en macOS. El notebook usa Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, CatBoost y Joblib. Desde la raíz del proyecto:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=300 notebooks/01_artvalue_model.ipynb
```

Al ejecutarlo se actualizan el CSV procesado y el modelo exportado. Los resultados y el formato de la entrada están en [resumen_modelo.md](docs/resumen_modelo.md) e [integracion_modelo.md](docs/integracion_modelo.md). Los datos y las condiciones de uso están en [fuente_datos.md](docs/fuente_datos.md).

## Resultado

Se eligió CatBoost por su menor MAE en validación. En test obtuvo **MAE de 130,87 EUR**, **RMSE de 390,16 EUR** y **R² de 0,401**.
