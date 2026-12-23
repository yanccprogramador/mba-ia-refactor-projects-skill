"""Mapeamento método + path → controller."""
from controllers import (pedido_controller as pedidos, produto_controller as produtos,
                         relatorio_controller as relatorios, sistema_controller as sistema,
                         usuario_controller as usuarios)
from middlewares.auth import require_admin, require_auth

ROTAS = (
    ("GET", "/", sistema.index),
    ("GET", "/health", sistema.health_check),

    ("GET", "/produtos", produtos.listar_produtos),
    ("GET", "/produtos/busca", produtos.buscar_produtos),
    ("GET", "/produtos/<int:id>", produtos.buscar_produto),
    ("POST", "/produtos", require_admin(produtos.criar_produto)),
    ("PUT", "/produtos/<int:id>", require_admin(produtos.atualizar_produto)),
    ("DELETE", "/produtos/<int:id>", require_admin(produtos.deletar_produto)),

    ("GET", "/usuarios", require_admin(usuarios.listar_usuarios)),
    ("GET", "/usuarios/<int:id>", require_auth(admin=True, allow_self=True)(usuarios.buscar_usuario)),
    ("POST", "/usuarios", usuarios.criar_usuario),
    ("POST", "/login", usuarios.login),

    ("POST", "/pedidos", require_auth()(pedidos.criar_pedido)),
    ("GET", "/pedidos", require_admin(pedidos.listar_todos_pedidos)),
    ("GET", "/pedidos/usuario/<int:usuario_id>",
     require_auth(admin=True, allow_self=True, self_param="usuario_id")(pedidos.listar_pedidos_usuario)),
    ("PUT", "/pedidos/<int:pedido_id>/status", require_admin(pedidos.atualizar_status_pedido)),

    ("GET", "/relatorios/vendas", require_admin(relatorios.relatorio_vendas)),

    ("POST", "/admin/reset-db", require_admin(sistema.reset_database)),
    ("POST", "/admin/query", require_admin(sistema.executar_query)),
)


def register_routes(app):
    for metodo, path, view in ROTAS:
        app.add_url_rule(path, f"{metodo} {path}", view, methods=[metodo])
