from flask import jsonify, request
from src.config.settings import settings
from src.models import database
from src.controllers import (
    produto_controller,
    usuario_controller,
    pedido_controller,
    relatorio_controller,
    health_controller
)

def require_admin_auth():
    # Verifica o header X-Admin-Token ou query parameter token
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    if not token or token != settings.ADMIN_TOKEN:
        return jsonify({"erro": "Não autorizado. Token de administrador inválido ou ausente."}), 401
    return None

def init_routes(app):
    # Rotas de Produtos
    app.add_url_rule("/produtos", "listar_produtos", produto_controller.listar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/busca", "buscar_produtos", produto_controller.buscar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/<int:id>", "buscar_produto", produto_controller.buscar_produto, methods=["GET"])
    app.add_url_rule("/produtos", "criar_produto", produto_controller.criar_produto, methods=["POST"])
    app.add_url_rule("/produtos/<int:id>", "atualizar_produto", produto_controller.atualizar_produto, methods=["PUT"])
    app.add_url_rule("/produtos/<int:id>", "deletar_produto", produto_controller.deletar_produto, methods=["DELETE"])

    # Rotas de Usuários
    app.add_url_rule("/usuarios", "listar_usuarios", usuario_controller.listar_usuarios, methods=["GET"])
    app.add_url_rule("/usuarios/<int:id>", "buscar_usuario", usuario_controller.buscar_usuario, methods=["GET"])
    app.add_url_rule("/usuarios", "criar_usuario", usuario_controller.criar_usuario, methods=["POST"])
    app.add_url_rule("/login", "login", usuario_controller.login, methods=["POST"])

    # Rotas de Pedidos
    app.add_url_rule("/pedidos", "criar_pedido", pedido_controller.criar_pedido, methods=["POST"])
    app.add_url_rule("/pedidos", "listar_todos_pedidos", pedido_controller.listar_todos_pedidos, methods=["GET"])
    app.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", pedido_controller.listar_pedidos_usuario, methods=["GET"])
    app.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", pedido_controller.atualizar_status_pedido, methods=["PUT"])

    # Rotas de Relatórios e Saúde
    app.add_url_rule("/relatorios/vendas", "relatorio_vendas", relatorio_controller.relatorio_vendas, methods=["GET"])
    app.add_url_rule("/health", "health_check", health_controller.health_check, methods=["GET"])

    @app.route("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health"
            }
        })

    # Rotas Administrativas (com token de autenticação)
    @app.route("/admin/reset-db", methods=["POST"])
    def reset_database():
        auth_err = require_admin_auth()
        if auth_err:
            return auth_err
            
        db = database.get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM itens_pedido")
        cursor.execute("DELETE FROM pedidos")
        cursor.execute("DELETE FROM produtos")
        cursor.execute("DELETE FROM usuarios")
        db.commit()
        
        # Recarregar sementes (seeds) para garantir que o sistema não fique vazio
        database.init_db_schema(db)
        
        print("!!! BANCO DE DADOS RESETADO !!!")
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    @app.route("/admin/query", methods=["POST"])
    def executar_query():
        auth_err = require_admin_auth()
        if auth_err:
            return auth_err
            
        dados = request.get_json()
        query = dados.get("sql", "")
        if not query:
            return jsonify({"erro": "Query não informada"}), 400

        db = database.get_db()
        cursor = db.cursor()
        
        # Nota: Por motivos de segurança, o comando de query livre é restrito a administradores autenticados.
        cursor.execute(query)
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            result = [dict(row) for row in rows]
            return jsonify({"dados": result, "sucesso": True}), 200
        else:
            db.commit()
            return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
