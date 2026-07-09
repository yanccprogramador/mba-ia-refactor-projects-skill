from flask import request, jsonify
from src.models import produto_model, pedido_model

def criar_pedido():
    dados = request.get_json()
    if not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        return jsonify({"erro": "Usuario ID é obrigatório"}), 400
    if not itens or len(itens) == 0:
        return jsonify({"erro": "Pedido deve ter pelo menos 1 item"}), 400

    # Lógica de Negócios: Validação de estoque e cálculo de total
    total = 0.0
    items_to_save = []
    
    for item in itens:
        prod_id = item.get("produto_id")
        qtd = item.get("quantidade")
        if not prod_id or not qtd or qtd <= 0:
            return jsonify({"erro": "Produto ID e Quantidade válidos são obrigatórios"}), 400
            
        produto = produto_model.get_produto_por_id(prod_id)
        if produto is None:
            return jsonify({"erro": f"Produto {prod_id} não encontrado", "sucesso": False}), 400
        if produto["estoque"] < qtd:
            return jsonify({"erro": f"Estoque insuficiente para {produto['nome']}", "sucesso": False}), 400
            
        total += produto["preco"] * qtd
        items_to_save.append({
            "produto_id": prod_id,
            "quantidade": qtd,
            "preco_unitario": produto["preco"]
        })

    # Persistência via Model em Transação
    resultado = pedido_model.salvar_pedido(usuario_id, total, items_to_save)

    # Notificações pós-pedido
    print(f"ENVIANDO EMAIL: Pedido {resultado['pedido_id']} criado para usuario {usuario_id}")
    print("ENVIANDO SMS: Seu pedido foi recebido!")
    print("ENVIANDO PUSH: Novo pedido recebido pelo sistema")

    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso"
    }), 201

def listar_pedidos_usuario(usuario_id):
    pedidos = pedido_model.get_pedidos_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200

def listar_todos_pedidos():
    pedidos = pedido_model.get_todos_pedidos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200

def atualizar_status_pedido(pedido_id):
    dados = request.get_json()
    if not dados:
        return jsonify({"erro": "Dados inválidos"}), 400
        
    novo_status = dados.get("status", "")
    if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
        return jsonify({"erro": "Status inválido"}), 400

    pedido_model.atualizar_status_pedido(pedido_id, novo_status)

    if novo_status == "aprovado":
        print(f"NOTIFICAÇÃO: Pedido {pedido_id} foi aprovado! Preparar envio.")
    if novo_status == "cancelado":
        print(f"NOTIFICAÇÃO: Pedido {pedido_id} cancelado. Devolver estoque.")

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
