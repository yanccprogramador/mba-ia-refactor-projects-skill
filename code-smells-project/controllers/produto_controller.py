import logging

from flask import jsonify, request

from controllers import validators
from middlewares.error_handler import ApiError
from models import produto_model

logger = logging.getLogger(__name__)


def listar_produtos():
    return jsonify({"dados": produto_model.listar(), "sucesso": True}), 200


def buscar_produto(id):
    produto = produto_model.buscar_por_id(id)
    if not produto:
        raise ApiError("Produto não encontrado", 404, sucesso=False)
    return jsonify({"dados": produto, "sucesso": True}), 200


def buscar_produtos():
    resultados = produto_model.pesquisar(
        request.args.get("q", ""),
        request.args.get("categoria"),
        validators.preco_de_filtro(request.args.get("preco_min"), "preco_min"),
        validators.preco_de_filtro(request.args.get("preco_max"), "preco_max"),
    )
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


def criar_produto():
    produto = validators.produto(validators.corpo_json())
    produto_id = produto_model.criar(**produto)
    logger.info("Produto criado: id=%s", produto_id)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(id):
    if not produto_model.buscar_por_id(id):
        raise ApiError("Produto não encontrado", 404)
    produto_model.atualizar(id, **validators.produto(validators.corpo_json()))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(id):
    if not produto_model.buscar_por_id(id):
        raise ApiError("Produto não encontrado", 404)
    produto_model.remover(id)
    logger.info("Produto removido: id=%s", id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
