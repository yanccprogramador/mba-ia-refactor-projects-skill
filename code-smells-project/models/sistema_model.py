"""Operações de infraestrutura: health check e rotas administrativas."""
from models.database import get_db, transaction


def contagens():
    row = get_db().execute(
        "SELECT (SELECT COUNT(*) FROM produtos WHERE ativo = 1) AS produtos, "
        "(SELECT COUNT(*) FROM usuarios) AS usuarios, "
        "(SELECT COUNT(*) FROM pedidos) AS pedidos"
    ).fetchone()
    return dict(row)


def limpar_dados():
    with transaction() as db:
        db.execute("DELETE FROM itens_pedido")
        db.execute("DELETE FROM pedidos")
        db.execute("DELETE FROM produtos")
        db.execute("DELETE FROM usuarios")


def executar_sql(sql):
    """Uso exclusivo da rota administrativa autenticada. Devolve linhas ou None."""
    cursor = get_db().execute(sql)
    if cursor.description is None:
        return None
    return [dict(row) for row in cursor.fetchall()]
