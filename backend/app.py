
from flask import Flask
from routes import register_routes

# Crear la aplicación Flask
app = Flask(__name__)

# Registrar los endpoints
register_routes(app)


if __name__ == "__main__":
    app.run(debug=True)
