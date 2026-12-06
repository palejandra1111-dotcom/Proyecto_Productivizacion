
from flask import jsonify, request
from prediction import predict, FEATURE_NAMES


def register_routes(app):

    # Comprobar el estado de la API
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "message": "API funcionando correctamente"
        }), 200

    # Devolver un ejemplo de entrada
    @app.route("/examples", methods=["GET"])
    def examples():

        example = {
            "feature_1": 1,
            "feature_2": 2,
            "feature_3": 3,
            "feature_4": 4,
            "feature_5": 5,
            "feature_6": 6,
            "feature_7": 7,
            "feature_8": 8
        }

        return jsonify(example), 200

    # Recibir datos y realizar una predicción
    @app.route("/predict", methods=["POST"])
    def prediction():

        # Recibir los datos JSON
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "La petición debe contener un objeto JSON"
            }), 400

        # Comprobar que están todos los parámetros
        missing = [
            name for name in FEATURE_NAMES
            if name not in data
        ]

        if missing:
            return jsonify({
                "error": "Faltan parámetros",
                "missing": missing
            }), 400

        # Comprobar que los ocho parámetros son enteros
        invalid = [
            name for name in FEATURE_NAMES
            if type(data[name]) is not int
        ]

        if invalid:
            return jsonify({
                "error": "Todos los parámetros deben ser enteros",
                "invalid": invalid
            }), 400

        try:
            result = predict(data)

            return jsonify({
                "prediction": result
            }), 200

        except Exception:
            app.logger.exception("Error durante la predicción")

            return jsonify({
                "error": "No se pudo realizar la predicción"
            }), 500
