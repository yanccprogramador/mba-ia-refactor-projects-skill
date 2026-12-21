"""Autorização das rotas administrativas por token."""
import hmac
from functools import wraps

from flask import current_app, request

from middlewares.error_handler import ApiError

HEADER = "X-Admin-Token"


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        esperado = current_app.config["ADMIN_TOKEN"]
        if not esperado:
            raise ApiError("Rotas administrativas desabilitadas", 403, sucesso=False)
        recebido = request.headers.get(HEADER, "")
        if not hmac.compare_digest(recebido.encode(), esperado.encode()):
            raise ApiError("Não autorizado", 401, sucesso=False)
        return view(*args, **kwargs)

    return wrapper
