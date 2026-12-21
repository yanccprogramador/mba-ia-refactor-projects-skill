"""Composition root da Task Manager API."""
import logging

from flask import Flask
from flask_cors import CORS

from config import Settings
from database import db
from middlewares.error_handler import register_error_handlers
from routes import blueprints


def create_app(config=Settings, **overrides):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')

    app = Flask(__name__)
    app.config.from_object(config)
    app.config.update(overrides)

    CORS(app, origins=app.config['CORS_ORIGINS'])
    db.init_app(app)
    register_error_handlers(app)
    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=app.config['DEBUG'], host=app.config['HOST'], port=app.config['PORT'])
