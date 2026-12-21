"""Tratamento centralizado de erros com JSON estável."""
from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, mensagem, status=400, sucesso=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status
        self.sucesso = sucesso  # None omite a chave, como no contrato original


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(err):
        corpo = {"erro": err.mensagem}
        if err.sucesso is not None:
            corpo["sucesso"] = err.sucesso
        return jsonify(corpo), err.status

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({"erro": err.description, "sucesso": False}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        app.logger.exception("Erro não tratado")
        return jsonify({"erro": "Erro interno"}), 500
