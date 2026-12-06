
import streamlit as st
import requests


# ---------------------------------
# CONFIGURACIÓN DE LA APLICACIÓN
# ---------------------------------

st.set_page_config(
    page_title="Auction value",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Machine Learning Predictor")
st.write("Introduce los parámetros para obtener una predicción.")




API_URL = st.text_input(
    "URL de la API",
    value="http://127.0.0.1:5000"
).rstrip("/")


# Comprobar conexión con Flask
if st.button("Comprobar conexión"):

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        if response.ok:
            st.success("Conexión con la API establecida")
        else:
            st.error("La API ha respondido con un error")

    except requests.exceptions.RequestException:
        st.error("No se ha podido conectar con la API")


st.divider()



st.subheader("Parámetros de entrada")

with st.form("prediction_form"):

    col1, col2 = st.columns(2)

    with col1:
        ARTIST = st.number_input(
            "id Artist (0-394)", min_value=0, max_value=394, value=0, step=1
        )
        TECHNIQUE = st.number_input(
            "id Technique (0-9)", min_value=0, max_value=9, value=0, step=1
        )
        SIGNATURE = st.number_input(
            "id Signature (0-2)", min_value=0, max_value=2, value=0, step=1
        )

    with col2:
        CONDITION = st.number_input(
            "id Condition (0-2)", min_value=0, max_value=2, value=0, step=1
        )
        DIMENSIONS = st.number_input(
            "Total dimensions (10.64-10000)",
            min_value=10.64, max_value=10000.0, value=10.64, step=0.01
        )
        YEAR = st.number_input(
            "Year (1900-2023)", min_value=1900, max_value=2023, value=1900, step=1
        )

    submitted = st.form_submit_button("Realizar predicción", use_container_width=True)

if submitted:

    data = {
        "ARTIST": int(ARTIST),
        "TECHNIQUE": int(TECHNIQUE),
        "SIGNATURE": int(SIGNATURE),
        "CONDITION": int(CONDITION),
        "TOTAL DIMENSIONS": float(DIMENSIONS),   # <- nombre corregido y float
        "YEAR": int(YEAR),
    }

    try:

        response = requests.post(
            f"{API_URL}/predict",
            json=data,
            timeout=30
        )

        result = response.json()

        if response.ok:

            st.success("Predicción realizada correctamente")

            st.subheader("Resultado")

            st.metric(
                label="Predicción del modelo",
                value=str(result["prediction"])
            )

        else:

            st.error(
                result.get("error", "Error en la predicción")
            )

            if "variables" in result:
                st.write("Variables con problema:", result["variables"])

            st.error(
                result.get("error", "Error en la predicción")
            )

    except requests.exceptions.ConnectionError:

        st.error("No se ha podido conectar con Flask.")

    except requests.exceptions.Timeout:

        st.error("La API ha tardado demasiado en responder.")

    except requests.exceptions.RequestException as error:

        st.error(f"Error en la petición: {error}")

    except ValueError:

        st.error("La API no ha devuelto una respuesta JSON válida.")
