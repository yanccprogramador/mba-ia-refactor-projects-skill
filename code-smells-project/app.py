"""Composition root: cria o app, carrega config e registra middlewares e rotas."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from middlewares.error_handler import register_error_handlers
from models.database import close_db, init_db
from routes.routes import register_routes


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings())
    CORS(app, origins=app.config["CORS_ORIGINS"])
    register_error_handlers(app)
    register_routes(app)
    app.teardown_appcontext(close_db)
    init_db(
        app.config["DATABASE_PATH"],
        app.config["SEED_ADMIN_PASSWORD"],
        app.config["SEED_CLIENT_PASSWORD"],
    )
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    application = create_app()
    application.run(host=application.config["HOST"], port=application.config["PORT"],
                    debug=application.config["DEBUG"])
