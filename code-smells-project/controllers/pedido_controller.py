import logging

from flask import g, jsonify

from config import settings
from controllers import validators
from middlewares.error_handler import ApiError
from models import pedido_model

logger = logging.getLogger(__name__)


def criar_pedido():
    dados = validators.corpo_json()
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ApiError("Usuario ID é obrigatório")
    if not itens:
        raise ApiError("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list) or not all(isinstance(item, dict) for item in itens):
        raise ApiError("Itens inválidos")

    usuario_id = validators.inteiro_positivo(usuario_id, "Usuario ID inválido")
    atual = getattr(g, "current_user", None)
    if atual and atual.get("tipo") != "admin" and atual.get("id") != usuario_id:
        raise ApiError("Acesso negado", 403, sucesso=False)
    itens = [
        (validators.inteiro_positivo(item.get("produto_id"), "produto_id inválido"),
         validators.inteiro_positivo(item.get("quantidade"), "quantidade inválida"))
        for item in itens
    ]

    try:
        resultado = pedido_model.criar(usuario_id, itens, settings.STATUS_PENDENTE)
    except pedido_model.PedidoInvalido as erro:
        raise ApiError(str(erro), sucesso=False) from None

    # Notificações simuladas (e-mail, SMS, push), como na versão original.
    logger.info("Notificando pedido criado: pedido=%s usuario=%s", resultado["pedido_id"], usuario_id)
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar_todos_pedidos():
    return jsonify({"dados": pedido_model.listar(), "sucesso": True}), 200


def listar_pedidos_usuario(usuario_id):
    return jsonify({"dados": pedido_model.listar(usuario_id), "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    status = validators.corpo_json(aceita_vazio=True).get("status", "")
    if status not in settings.STATUS_VALIDOS:
        raise ApiError("Status inválido")
    if not pedido_model.atualizar_status(pedido_id, status):
        raise ApiError("Pedido não encontrado", 404)
    if status in (settings.STATUS_APROVADO, settings.STATUS_CANCELADO):
        logger.info("Notificando status do pedido: pedido=%s status=%s", pedido_id, status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
