from flask import jsonify
import logging

logger = logging.getLogger(__name__)

def handle_generic_exception(e):
    logger.exception("Ocorreu um erro não tratado na aplicação:")
    # Retornar uma resposta segura sem revelar detalhes internos
    return jsonify({
        "erro": "Erro interno no servidor",
        "sucesso": False,
        "detalhes": str(e) if not isinstance(e, Exception) else "Consulte os logs para mais detalhes."
    }), 500

def init_error_handlers(app):
    # Registrar o tratador global de exceções
    app.register_error_handler(Exception, handle_generic_exception)
