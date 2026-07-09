from flask import jsonify
from src.models import pedido_model

def relatorio_vendas():
    # Obtém dados consolidados do model
    dados = pedido_model.get_relatorio_dados()
    
    total_pedidos = dados["total_pedidos"]
    faturamento = dados["faturamento"]
    pendentes = dados["pendentes"]
    aprovados = dados["aprovados"]
    cancelados = dados["cancelados"]

    # Regras de Negócio: Cálculo de desconto progressivo de vendas
    desconto = 0.0
    if faturamento > 10000:
        desconto = faturamento * 0.1
    elif faturamento > 5000:
        desconto = faturamento * 0.05
    elif faturamento > 1000:
        desconto = faturamento * 0.02

    return jsonify({
        "dados": {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0
        },
        "sucesso": True
    }), 200
