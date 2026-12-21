from models.database import get_db, transaction


class PedidoInvalido(Exception):
    """Invariante de dados violada ao criar um pedido."""


def criar(usuario_id, itens, status):
    """itens: lista de (produto_id, quantidade). Valida estoque e grava atomicamente."""
    with transaction() as db:
        if not db.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone():
            raise PedidoInvalido("Usuário não encontrado")

        produtos = {}
        solicitado = {}
        total = 0
        for produto_id, quantidade in itens:
            produto = db.execute(
                "SELECT nome, preco, estoque FROM produtos WHERE id = ? AND ativo = 1", (produto_id,)
            ).fetchone()
            if produto is None:
                raise PedidoInvalido(f"Produto {produto_id} não encontrado")
            solicitado[produto_id] = solicitado.get(produto_id, 0) + quantidade
            if produto["estoque"] < solicitado[produto_id]:
                raise PedidoInvalido(f"Estoque insuficiente para {produto['nome']}")
            produtos[produto_id] = produto
            total += produto["preco"] * quantidade

        pedido_id = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, status, total),
        ).lastrowid

        for produto_id, quantidade in itens:
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                "VALUES (?, ?, ?, ?)",
                (pedido_id, produto_id, quantidade, produtos[produto_id]["preco"]),
            )
            db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?", (quantidade, produto_id)
            )

    return {"pedido_id": pedido_id, "total": total}


def listar(usuario_id=None):
    """Pedidos com itens e nomes de produto em uma única query."""
    query = """
        SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
               i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario,
               pr.nome AS produto_nome
        FROM pedidos p
        LEFT JOIN itens_pedido i ON i.pedido_id = p.id
        LEFT JOIN produtos pr ON pr.id = i.produto_id
    """
    params = ()
    if usuario_id is not None:
        query += " WHERE p.usuario_id = ?"
        params = (usuario_id,)
    query += " ORDER BY p.id, i.id"

    pedidos = {}
    for row in get_db().execute(query, params):
        pedido = pedidos.setdefault(row["id"], {
            "id": row["id"],
            "usuario_id": row["usuario_id"],
            "status": row["status"],
            "total": row["total"],
            "criado_em": row["criado_em"],
            "itens": [],
        })
        if row["item_id"] is not None:
            pedido["itens"].append({
                "produto_id": row["produto_id"],
                "produto_nome": row["produto_nome"] if row["produto_nome"] is not None else "Desconhecido",
                "quantidade": row["quantidade"],
                "preco_unitario": row["preco_unitario"],
            })
    return list(pedidos.values())


def atualizar_status(pedido_id, status):
    """Devolve False se o pedido não existir."""
    cursor = get_db().execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))
    return cursor.rowcount > 0


def totais_por_status():
    return get_db().execute(
        "SELECT status, COUNT(*) AS quantidade, COALESCE(SUM(total), 0) AS total "
        "FROM pedidos GROUP BY status"
    ).fetchall()
