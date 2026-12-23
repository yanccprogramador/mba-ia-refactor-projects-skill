"""Autenticação por token Bearer e autorização por tipo, ativas por padrão."""
import hmac
from functools import wraps

from flask import current_app, g, request

from middlewares.error_handler import ApiError
from models import usuario_model
from services.token_service import read_token

ADMIN_HEADER = "X-Admin-Token"


def _bearer_user():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme != "Bearer" or not token:
        return None
    usuario_id = read_token(token)
    return usuario_model.buscar_por_id(usuario_id) if usuario_id else None


def _admin_token_ok():
    esperado = current_app.config.get("ADMIN_TOKEN") or ""
    recebido = request.headers.get(ADMIN_HEADER, "")
    if not esperado or not recebido:
        return False
    return hmac.compare_digest(recebido.encode(), esperado.encode())


def current_user():
    return getattr(g, "current_user", None)


def require_auth(admin=False, allow_self=False, self_param="id"):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = _bearer_user()
            if not user:
                raise ApiError("Autenticação necessária", 401, sucesso=False)
            is_self = allow_self and user["id"] == kwargs.get(self_param)
            if admin and user.get("tipo") != "admin" and not is_self:
                raise ApiError("Acesso negado", 403, sucesso=False)
            g.current_user = user
            return view(*args, **kwargs)

        return wrapper

    return decorator


def require_admin(view):
    """Rotas administrativas: token de admin no header ou Bearer de usuário admin."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        if _admin_token_ok():
            g.current_user = {"id": None, "tipo": "admin"}
            return view(*args, **kwargs)
        user = _bearer_user()
        if not user:
            raise ApiError("Não autorizado", 401, sucesso=False)
        if user.get("tipo") != "admin":
            raise ApiError("Acesso negado", 403, sucesso=False)
        g.current_user = user
        return view(*args, **kwargs)

    return wrapper
