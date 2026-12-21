from models.database import get_db, transaction

_CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar(row):
    return {campo: row[campo] for campo in _CAMPOS}


def listar():
    rows = get_db().execute("SELECT * FROM produtos WHERE ativo = 1").fetchall()
    return [serializar(row) for row in rows]


def buscar_por_id(produto_id):
    row = get_db().execute(
        "SELECT * FROM produtos WHERE id = ? AND ativo = 1", (produto_id,)
    ).fetchone()
    return serializar(row) if row else None


def pesquisar(termo, categoria=None, preco_min=None, preco_max=None):
    query = "SELECT * FROM produtos WHERE ativo = 1"
    params = []
    if termo:
        query += " AND (nome LIKE ? OR descricao LIKE ?)"
        params += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        query += " AND categoria = ?"
        params.append(categoria)
    if preco_min is not None:
        query += " AND preco >= ?"
        params.append(preco_min)
    if preco_max is not None:
        query += " AND preco <= ?"
        params.append(preco_max)
    return [serializar(row) for row in get_db().execute(query, params).fetchall()]


def criar(nome, descricao, preco, estoque, categoria):
    cursor = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    return cursor.lastrowid


def atualizar(produto_id, nome, descricao, preco, estoque, categoria):
    get_db().execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
        (nome, descricao, preco, estoque, categoria, produto_id),
    )


def remover(produto_id):
    """Produto já vendido é apenas desativado, para preservar o histórico dos pedidos."""
    with transaction() as db:
        vendido = db.execute(
            "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
        ).fetchone()
        if vendido:
            db.execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))
        else:
            db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
