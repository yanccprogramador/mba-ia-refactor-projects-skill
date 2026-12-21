"""Índice, health check e rotas administrativas."""
import logging
import sqlite3

from flask import current_app, jsonify

from config import settings
from controllers import validators
from middlewares.error_handler import ApiError
from models import sistema_model

logger = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": settings.API_VERSION,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health_check():
    try:
        contagens = sistema_model.contagens()
    except sqlite3.Error:
        logger.exception("Health check falhou")
        return jsonify({"status": "erro", "detalhes": "Banco indisponível"}), 500
    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": contagens,
        "versao": settings.API_VERSION,
        "ambiente": current_app.config["APP_ENV"],
    }), 200


def reset_database():
    sistema_model.limpar_dados()
    logger.warning("Banco de dados resetado")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_query():
    sql = validators.corpo_json(aceita_vazio=True).get("sql", "")
    if not sql or not isinstance(sql, str):
        raise ApiError("Query não informada")
    logger.warning("Query administrativa executada")
    linhas = sistema_model.executar_sql(sql)
    if linhas is None:
        return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
    return jsonify({"dados": linhas, "sucesso": True}), 200
