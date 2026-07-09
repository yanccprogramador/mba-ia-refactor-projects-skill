from flask import jsonify
import logging

def init_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Recurso não encontrado', 'sucesso': False}), 404

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Requisição inválida', 'sucesso': False}), 400

    @app.errorhandler(Exception)
    def handle_exception(e):
        # Logs the detailed exception safely
        logging.error(f"Erro não tratado capturado globalmente: {str(e)}", exc_info=True)
        return jsonify({'error': 'Erro interno no servidor', 'sucesso': False}), 500
