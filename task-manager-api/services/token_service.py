from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer

_SALT = 'auth-token'


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=_SALT)


def issue_token(user_id):
    return _serializer().dumps({'user_id': user_id})


def read_token(token):
    """Devolve o user_id ou None se o token for inválido ou expirado."""
    try:
        data = _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE'])
    except BadSignature:
        return None
    return data['user_id']
