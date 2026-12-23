import logging

from flask import jsonify

from controllers import validators
from middlewares.error_handler import ApiError
from models import usuario_model
from services.token_service import issue_token

logger = logging.getLogger(__name__)


def listar_usuarios():
    return jsonify({"dados": usuario_model.listar(), "sucesso": True}), 200


def buscar_usuario(id):
    usuario = usuario_model.buscar_por_id(id)
    if not usuario:
        raise ApiError("Usuário não encontrado", 404)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar_usuario():
    dados = validators.corpo_json()
    campos = [dados.get(campo, "") for campo in ("nome", "email", "senha")]
    if not all(campos):
        raise ApiError("Nome, email e senha são obrigatórios")
    if not all(isinstance(campo, str) for campo in campos):
        raise ApiError("Dados inválidos")

    usuario_id = usuario_model.criar(*campos)
    if usuario_id is None:
        raise ApiError("Email já cadastrado")
    logger.info("Usuário criado: id=%s", usuario_id)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    dados = validators.corpo_json(aceita_vazio=True)
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha:
        raise ApiError("Email e senha são obrigatórios")
    if not isinstance(email, str) or not isinstance(senha, str):
        raise ApiError("Dados inválidos")

    usuario = usuario_model.autenticar(email, senha)
    if not usuario:
        logger.info("Login recusado")
        raise ApiError("Email ou senha inválidos", 401, sucesso=False)
    logger.info("Login bem-sucedido: id=%s", usuario["id"])
    return jsonify({
        "dados": usuario,
        "token": issue_token(usuario["id"]),
        "sucesso": True,
        "mensagem": "Login OK",
    }), 200
