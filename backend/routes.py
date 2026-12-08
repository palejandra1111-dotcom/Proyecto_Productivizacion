from pathlib import Path

import pandas as pd
from flask import jsonify, request
from prediction import predict


RUTA_CSV = Path(__file__).resolve().parents[1] / "data" / "processed" / "art_auction_clean.csv"
obras = pd.read_csv(RUTA_CSV)


def register_routes(app):
    @app.errorhandler(404)
    def no_encontrado(error):
        return jsonify({"error": "Ruta no encontrada"}), 404

    @app.errorhandler(405)
    def metodo_invalido(error):
        respuesta = jsonify({"error": "Metodo no permitido"})
        respuesta.headers["Allow"] = ", ".join(error.valid_methods)
        return respuesta, 405

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "message": "Funcionando"
        }), 200

    @app.get("/artwork/<int:artwork_id>")
    def consultar_obra(artwork_id):
        filas = obras.loc[obras["artwork_id"] == artwork_id]
        if filas.empty:
            return jsonify({"error": "Obra no encontrada"}), 404
        return jsonify(filas.to_dict(orient="records")[0])

    @app.get("/artworks")
    def filtrar_obras():
        tecnica = request.args.get("technique", type=int)
        if tecnica not in range(10):
            return jsonify({"error": "technique debe ser un entero del 0 al 9"}), 400

        filas = obras.loc[obras["TECHNIQUE"] == tecnica]
        return jsonify({
            "technique": tecnica,
            "total": len(filas),
            "artworks": filas.head(10).to_dict(orient="records")
        })

    # Recibir datos y hacer prediccion
    @app.route("/predict", methods=["POST"])
    def prediction():

        datos = request.get_json(silent=True)

        # Comprobar que llegan datos en formato JSON
        if not isinstance(datos, dict):
            return jsonify({
                "error": "La peticion debe contener un JSON valido"
            }), 400

        # Variables que necesita el modelo
        variables = [
            "ARTIST",
            "TECHNIQUE",
            "SIGNATURE",
            "CONDITION",
            "TOTAL DIMENSIONS",
            "YEAR"
        ]

        # Comprobar que no falta ninguna variable
        faltan = [
            variable for variable in variables
            if variable not in datos
        ]

        if faltan:
            return jsonify({
                "error": "Faltan variables",
                "variables": faltan
            }), 400

        # Comprobar los tipos de datos
        variables_enteras = [
            "ARTIST",
            "TECHNIQUE",
            "SIGNATURE",
            "CONDITION",
            "YEAR"
        ]

        tipos_incorrectos = [
            variable for variable in variables_enteras
            if type(datos[variable]) is not int
        ]

        if type(datos["TOTAL DIMENSIONS"]) not in (int, float):
            tipos_incorrectos.append("TOTAL DIMENSIONS")

        if tipos_incorrectos:
            return jsonify({
                "error": "Hay variables con tipos incorrectos",
                "variables": tipos_incorrectos
            }), 400

        # Comprobar los valores permitidos
        rangos = {
            "ARTIST": (0, 394),
            "TECHNIQUE": (0, 9),
            "SIGNATURE": (0, 2),
            "CONDITION": (0, 2),
            "TOTAL DIMENSIONS": (10.64, 10000),
            "YEAR": (1900, 2023)
        }

        valores_incorrectos = []

        for variable, (minimo, maximo) in rangos.items():

            valor = datos[variable]

            if not minimo <= valor <= maximo:
                valores_incorrectos.append(variable)

        if valores_incorrectos:
            return jsonify({
                "error": "Hay valores fuera del rango permitido",
                "variables": valores_incorrectos
            }), 400

        # Hacer la prediccion
        try:

            resultado = predict(datos)

            return jsonify({
                "prediction": resultado
            }), 200

        except Exception:

            app.logger.exception("Error al realizar la prediccion")

            return jsonify({
                "error": "No se ha podido realizar la prediccion"
            }), 500
