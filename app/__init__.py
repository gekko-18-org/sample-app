from flask import Flask
from app.models import equipment_database


def create_app():
    app = Flask(__name__)

    from app.routes import equipment_bp
    app.register_blueprint(equipment_bp)

    return app
