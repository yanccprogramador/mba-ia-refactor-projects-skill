from flask import Flask
from flask_cors import CORS
from src.config.settings import settings
from src.models import database
from src.routes.routes import init_routes
from src.middlewares import error_handler
import logging

def create_app():
    # Inicializa logging básico
    logging.basicConfig(level=logging.INFO)
    
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG
    
    CORS(app)
    
    # Inicializa banco de dados (teardown context)
    database.init_app(app)
    
    # Inicializa tratador global de erros
    error_handler.init_error_handlers(app)
    
    # Inicializa rotas
    init_routes(app)
    
    return app
