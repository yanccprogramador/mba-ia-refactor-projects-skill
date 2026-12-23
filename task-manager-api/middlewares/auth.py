"""Autenticação por token Bearer e autorização por role, ativas por padrão."""
from functools import wraps

from flask import g, request

from middlewares.error_handler import ApiError
from models.user import User
from services.token_service import read_token


def current_user():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    if scheme != 'Bearer' or not token:
        return None
    user_id = read_token(token)
    user = User.find_by_id(user_id) if user_id else None
    return user if user and user.active else None


def can_manage_roles():
    """Só admin autenticado pode definir role/active."""
    user = current_user()
    return bool(user and user.is_admin())


def require_auth(admin=False, allow_self=False, self_param='user_id'):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                raise ApiError('Autenticação necessária', 401)
            is_self = allow_self and user.id == kwargs.get(self_param)
            if admin and not (user.is_admin() or is_self):
                raise ApiError('Acesso negado', 403)
            g.current_user = user
            return view(*args, **kwargs)
        return wrapper
    return decorator
