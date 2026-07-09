from src.models.database import get_db

def salvar_pedido(usuario_id, total, itens):
    db = get_db()
    cursor = db.cursor()
    
    try:
        # Inserir o pedido
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total)
        )
        pedido_id = cursor.lastrowid
        
        # Inserir os itens e atualizar o estoque
        for item in itens:
            cursor.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], item["preco_unitario"])
            )
            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"])
            )
            
        db.commit()
        return {"pedido_id": pedido_id, "total": total}
    except Exception as e:
        db.rollback()
        raise e

def get_pedidos_usuario(usuario_id):
    db = get_db()
    cursor = db.cursor()
    # Query única com Joins para evitar o problema N+1
    cursor.execute("""
        SELECT pe.id as pedido_id, pe.usuario_id, pe.status, pe.total, pe.criado_em,
               ip.produto_id, ip.quantidade, ip.preco_unitario, pr.nome as produto_nome
        FROM pedidos pe
        LEFT JOIN itens_pedido ip ON pe.id = ip.pedido_id
        LEFT JOIN produtos pr ON ip.produto_id = pr.id
        WHERE pe.usuario_id = ?
    """, (usuario_id,))
    rows = cursor.fetchall()
    
    pedidos_dict = {}
    for r in rows:
        pid = r["pedido_id"]
        if pid not in pedidos_dict:
            pedidos_dict[pid] = {
                "id": pid,
                "usuario_id": r["usuario_id"],
                "status": r["status"],
                "total": r["total"],
                "criado_em": r["criado_em"],
                "itens": []
            }
        if r["produto_id"] is not None:
            pedidos_dict[pid]["itens"].append({
                "produto_id": r["produto_id"],
                "produto_nome": r["produto_nome"] if r["produto_nome"] else "Desconhecido",
                "quantidade": r["quantidade"],
                "preco_unitario": r["preco_unitario"]
            })
    return list(pedidos_dict.values())

def get_todos_pedidos():
    db = get_db()
    cursor = db.cursor()
    # Query única com Joins para evitar o problema N+1
    cursor.execute("""
        SELECT pe.id as pedido_id, pe.usuario_id, pe.status, pe.total, pe.criado_em,
               ip.produto_id, ip.quantidade, ip.preco_unitario, pr.nome as produto_nome
        FROM pedidos pe
        LEFT JOIN itens_pedido ip ON pe.id = ip.pedido_id
        LEFT JOIN produtos pr ON ip.produto_id = pr.id
    """)
    rows = cursor.fetchall()
    
    pedidos_dict = {}
    for r in rows:
        pid = r["pedido_id"]
        if pid not in pedidos_dict:
            pedidos_dict[pid] = {
                "id": pid,
                "usuario_id": r["usuario_id"],
                "status": r["status"],
                "total": r["total"],
                "criado_em": r["criado_em"],
                "itens": []
            }
        if r["produto_id"] is not None:
            pedidos_dict[pid]["itens"].append({
                "produto_id": r["produto_id"],
                "produto_nome": r["produto_nome"] if r["produto_nome"] else "Desconhecido",
                "quantidade": r["quantidade"],
                "preco_unitario": r["preco_unitario"]
            })
    return list(pedidos_dict.values())

def atualizar_status_pedido(pedido_id, novo_status):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE pedidos SET status = ? WHERE id = ?",
        (novo_status, pedido_id)
    )
    db.commit()
    return True

def get_relatorio_dados():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM pedidos")
    total_pedidos = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(total) FROM pedidos")
    faturamento = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'")
    pendentes = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'")
    aprovados = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'")
    cancelados = cursor.fetchone()[0]
    
    return {
        "total_pedidos": total_pedidos,
        "faturamento": faturamento,
        "pendentes": pendentes,
        "aprovados": aprovados,
        "cancelados": cancelados
    }
