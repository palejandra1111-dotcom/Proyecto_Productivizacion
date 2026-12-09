# Ejemplos de peticiones y respuestas

Todas las respuestas de este documento se obtuvieron ejecutando la API del proyecto (`backend/app.py`) con el modelo `artvalue_model.joblib`. Los precios son predicciones reales del modelo.

En los ejemplos, `$API` es la URL base:

```bash
# API en local (python backend/app.py)
export API=http://127.0.0.1:5000

# API desplegada en Render (sustituir por la URL real)
export API=https://<NOMBRE-DEL-SERVICIO>.onrender.com
```

En Windows PowerShell: `$API = "http://127.0.0.1:5000"`. Los ejemplos con `curl` están pensados para macOS, Linux o Git Bash; al final hay equivalentes para PowerShell y Python.

> La primera petición a Render puede tardar entre 30 y 60 segundos si el servicio estaba dormido.

## Resumen de rutas

| Método | Ruta | Entrada | Respuesta correcta | Errores |
|---|---|---|---|---|
| GET | `/health` | — | 200 | 405 |
| POST | `/predict` | Cuerpo JSON con 6 variables | 200 | 400, 405, 500 |

## Variables de entrada de `/predict`

| Variable | Tipo JSON | Rango válido | Significado |
|---|---|---|---|
| `ARTIST` | entero | 0 – 394 | Código de artista |
| `TECHNIQUE` | entero | 0 – 9 | Código de técnica gráfica |
| `SIGNATURE` | entero | 0 – 2 | Tipo de firma |
| `CONDITION` | entero | 0 – 2 | Estado de conservación |
| `TOTAL DIMENSIONS` | número (entero o decimal) | 10,64 – 10.000 | Área en cm² |
| `YEAR` | entero | 1900 – 2023 | Año de creación |

Las seis son obligatorias y el orden de las claves es libre. Los campos extra se ignoran.

---

## 1. `GET /health` · estado del servicio

```bash
curl $API/health
```

**200 OK**

```json
{
  "message": "Funcionando",
  "status": "ok"
}
```

**Método no permitido**

```bash
curl -X POST $API/health
```

**405 Method Not Allowed** (página HTML de error de Flask).

---

## 2. `POST /predict` · predicciones correctas

### 2.1. Obra real del dataset

Obra con `artwork_id = 1`, vendida en subasta por 150 €:

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

**200 OK**

```json
{
  "prediction": "156.86€"
}
```

La predicción se devuelve como texto, redondeada a dos decimales y con el símbolo €.

### 2.2. Más obras reales

| `artwork_id` | Cuerpo de la petición | Precio real | Respuesta |
|---|---|---:|---|
| 1 | `{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}` | 150 € | `{"prediction": "156.86€"}` |
| 2 | `{"ARTIST": 101, "TECHNIQUE": 3, "SIGNATURE": 2, "CONDITION": 2, "TOTAL DIMENSIONS": 1518.0, "YEAR": 1961}` | 270 € | `{"prediction": "52.75€"}` |
| 3 | `{"ARTIST": 274, "TECHNIQUE": 3, "SIGNATURE": 2, "CONDITION": 2, "TOTAL DIMENSIONS": 2700.0, "YEAR": 1960}` | 360 € | `{"prediction": "159.23€"}` |
| 4 | `{"ARTIST": 354, "TECHNIQUE": 9, "SIGNATURE": 0, "CONDITION": 2, "TOTAL DIMENSIONS": 874.5, "YEAR": 1963}` | 343 € | `{"prediction": "404.24€"}` |
| 5 | `{"ARTIST": 354, "TECHNIQUE": 3, "SIGNATURE": 2, "CONDITION": 2, "TOTAL DIMENSIONS": 2016.0, "YEAR": 1983}` | 150 € | `{"prediction": "205.53€"}` |
| 100 | `{"ARTIST": 306, "TECHNIQUE": 1, "SIGNATURE": 0, "CONDITION": 1, "TOTAL DIMENSIONS": 1908.0, "YEAR": 1930}` | 135 € | `{"prediction": "155.48€"}` |

Las obras 2, 3 y 4 muestran que el modelo puede equivocarse en más de 100 €: su error medio en test es de 130,87 €.

### 2.3. Obra hipotética para la demo

Artista más frecuente del dataset (354), técnica 4, firmada, buen estado, 3.000 cm², de 1975:

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 354, "TECHNIQUE": 4, "SIGNATURE": 2, "CONDITION": 2, "TOTAL DIMENSIONS": 3000.0, "YEAR": 1975}'
```

**200 OK**

```json
{
  "prediction": "993.92€"
}
```

### 2.4. Área como número entero

`TOTAL DIMENSIONS` admite enteros y decimales: `1995` y `1995.0` dan el mismo resultado.

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995, "YEAR": 1951}'
```

**200 OK** · `{"prediction": "156.86€"}`

---

## 3. `POST /predict` · errores

La API comprueba la petición en este orden y se detiene en el primer control que falla. Todos los errores de validación responden **400 Bad Request** con un JSON.

| Orden | Control | Mensaje de `error` |
|---|---|---|
| 1 | El cuerpo es un objeto JSON | `La peticion debe contener un JSON valido` |
| 2 | Están las 6 variables | `Faltan variables` |
| 3 | Los tipos son correctos | `Hay variables con tipos incorrectos` |
| 4 | Los valores están dentro del rango | `Hay valores fuera del rango permitido` |

En los controles 2, 3 y 4, la lista `variables` indica **todas** las variables con problema.

### 3.1. El cuerpo no es JSON

```bash
curl -X POST $API/predict -d 'hola'
```

**400 Bad Request**

```json
{
  "error": "La peticion debe contener un JSON valido"
}
```

Lo mismo ocurre si falta la cabecera `Content-Type: application/json`, si el JSON está mal escrito o si es una lista en lugar de un objeto.

### 3.2. Faltan variables

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 1}'
```

**400 Bad Request**

```json
{
  "error": "Faltan variables",
  "variables": ["SIGNATURE", "CONDITION", "TOTAL DIMENSIONS", "YEAR"]
}
```

### 3.3. Tipo incorrecto

El año enviado como texto:

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": "1951"}'
```

**400 Bad Request**

```json
{
  "error": "Hay variables con tipos incorrectos",
  "variables": ["YEAR"]
}
```

Se rechazan como tipo incorrecto: números escritos como texto, `true`/`false`, `null`, listas y decimales en las variables enteras (`1951.5` o `218.0`).

### 3.4. Valores fuera de rango

```bash
curl -X POST $API/predict \
  -H "Content-Type: application/json" \
  -d '{"ARTIST": 218, "TECHNIQUE": 12, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 5.0, "YEAR": 1951}'
```

**400 Bad Request**

```json
{
  "error": "Hay valores fuera del rango permitido",
  "variables": ["TECHNIQUE", "TOTAL DIMENSIONS"]
}
```

### 3.5. Método no permitido

```bash
curl $API/predict
```

**405 Method Not Allowed**: `/predict` solo acepta `POST`.

### 3.6. Error interno

Si el modelo fallara al predecir, la API registra el error en el log y responde:

**500 Internal Server Error**

```json
{
  "error": "No se ha podido realizar la prediccion"
}
```

---

## 4. Las mismas peticiones en Windows PowerShell

```bash
Invoke-RestMethod -Uri "$API/health"
```

```bash
Invoke-RestMethod -Method Post -Uri "$API/predict" -ContentType "application/json" -Body '{"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2, "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}'
```

`Invoke-RestMethod` lanza una excepción con las respuestas 400. Para ver el cuerpo del error, usa Python o Postman.

## 5. Las mismas peticiones en Python

```python
import requests

API = "http://127.0.0.1:5000"   # o la URL de Render

print(requests.get(f"{API}/health", timeout=90).json())
# {'message': 'Funcionando', 'status': 'ok'}

obra = {"ARTIST": 218, "TECHNIQUE": 1, "SIGNATURE": 1, "CONDITION": 2,
        "TOTAL DIMENSIONS": 1995.0, "YEAR": 1951}
r = requests.post(f"{API}/predict", json=obra, timeout=30)
print(r.status_code, r.json())
# 200 {'prediction': '156.86€'}

precio = float(r.json()["prediction"].replace("€", ""))
print(precio)
# 156.86

r = requests.post(f"{API}/predict", json={"ARTIST": 218}, timeout=30)
print(r.status_code, r.json())
# 400 {'error': 'Faltan variables', 'variables': ['TECHNIQUE', 'SIGNATURE', 'CONDITION', 'TOTAL DIMENSIONS', 'YEAR']}
```

## 6. Desde el frontend de Streamlit

Con la API arrancada:

```bash
streamlit run front/streamlit_app.py
```

1. Deja `http://127.0.0.1:5000` (o pon la URL de Render) en **URL de la API**.
2. **Comprobar conexión** → "Conexión con la API establecida".
3. Artist 218, Technique 1, Signature 1, Condition 2, Total dimensions 1995, Year 1951.
4. **Realizar predicción** → **156.86€**.

## 7. Colección para Postman

| Nombre | Método | URL | Body (raw, JSON) | Respuesta |
|---|---|---|---|---|
| Health | GET | `{{API}}/health` | — | 200 |
| Predecir obra 1 | POST | `{{API}}/predict` | JSON del apartado 2.1 | 200 · `156.86€` |
| Predecir demo | POST | `{{API}}/predict` | JSON del apartado 2.3 | 200 · `993.92€` |
| Faltan variables | POST | `{{API}}/predict` | `{"ARTIST": 218, "TECHNIQUE": 1}` | 400 |
| Tipo incorrecto | POST | `{{API}}/predict` | JSON del apartado 3.3 | 400 |
| Fuera de rango | POST | `{{API}}/predict` | JSON del apartado 3.4 | 400 |
| Método incorrecto | GET | `{{API}}/predict` | — | 405 |

Define la variable `API` en un *Environment* de Postman para cambiar entre local y Render sin editar cada petición.
