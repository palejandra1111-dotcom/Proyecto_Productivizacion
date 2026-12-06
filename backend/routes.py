
from flask import jsonify, request
from prediction import predict


def register_routes(app):

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "message": "Funcionando"
        }), 200

    
        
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
