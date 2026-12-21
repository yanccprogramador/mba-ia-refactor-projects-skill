from flask import jsonify

from config import settings
from models import pedido_model


def _desconto(faturamento):
    for minimo, taxa in settings.FAIXAS_DESCONTO:
        if faturamento > minimo:
            return faturamento * taxa
    return 0


def relatorio_vendas():
    linhas = pedido_model.totais_por_status()
    por_status = {linha["status"]: linha["quantidade"] for linha in linhas}
    total_pedidos = sum(por_status.values())
    faturamento = sum(linha["total"] for linha in linhas)
    desconto = _desconto(faturamento)

    return jsonify({"sucesso": True, "dados": {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status.get(settings.STATUS_PENDENTE, 0),
        "pedidos_aprovados": por_status.get(settings.STATUS_APROVADO, 0),
        "pedidos_cancelados": por_status.get(settings.STATUS_CANCELADO, 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }}), 200
