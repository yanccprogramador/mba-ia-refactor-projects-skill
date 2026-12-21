"""Validação de entrada compartilhada pelos controllers."""
import math

from flask import request

from config import settings
from middlewares.error_handler import ApiError


def corpo_json(aceita_vazio=False):
    """aceita_vazio: deixa {} seguir para a mensagem específica do endpoint."""
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not (dados or aceita_vazio):
        raise ApiError("Dados inválidos")
    return dados


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool) and math.isfinite(valor)


def inteiro_positivo(valor, mensagem):
    """Aceita int ou string numérica, como a API original aceitava para ids."""
    if isinstance(valor, str) and valor.isdecimal():
        valor = int(valor)
    if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
        raise ApiError(mensagem)
    return valor


def preco_de_filtro(valor, nome):
    if not valor:
        return None
    try:
        numero = float(valor)
    except ValueError:
        raise ApiError(f"{nome} inválido") from None
    if not math.isfinite(numero):
        raise ApiError(f"{nome} inválido")
    return numero


def produto(dados):
    for campo, mensagem in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"),
                            ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise ApiError(mensagem)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", settings.CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ApiError("Nome inválido")
    if not isinstance(descricao, str):
        raise ApiError("Descrição inválida")
    if not _numero(preco):
        raise ApiError("Preço inválido")
    if not isinstance(estoque, int) or isinstance(estoque, bool):
        raise ApiError("Estoque inválido")
    if preco < 0:
        raise ApiError("Preço não pode ser negativo")
    if estoque < 0:
        raise ApiError("Estoque não pode ser negativo")
    if len(nome) < settings.NOME_PRODUTO_MIN:
        raise ApiError("Nome muito curto")
    if len(nome) > settings.NOME_PRODUTO_MAX:
        raise ApiError("Nome muito longo")
    if categoria not in settings.CATEGORIAS_VALIDAS:
        raise ApiError("Categoria inválida. Válidas: " + str(settings.CATEGORIAS_VALIDAS))

    return {"nome": nome, "descricao": descricao, "preco": preco,
            "estoque": estoque, "categoria": categoria}
