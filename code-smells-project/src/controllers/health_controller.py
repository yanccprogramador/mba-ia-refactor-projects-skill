from flask import jsonify
from src.models import database, produto_model, usuario_model, pedido_model
from src.config.settings import settings

def health_check():
    db = database.get_db()
    cursor = db.cursor()
    cursor.execute("SELECT 1")
    
    # Obter dados consolidados usando os modelos
    produtos = len(produto_model.get_todos_produtos())
    usuarios = len(usuario_model.get_todos_usuarios())
    pedidos = len(pedido_model.get_todos_pedidos())

    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produtos,
            "usuarios": usuarios,
            "pedidos": pedidos
        },
        "versao": "1.0.0",
        "ambiente": "producao",
        "db_path": settings.DB_PATH,
        "debug": settings.DEBUG
        # SECRET_KEY foi removida da resposta para evitar Information Disclosure (Vulnerabilidade)
    }), 200
