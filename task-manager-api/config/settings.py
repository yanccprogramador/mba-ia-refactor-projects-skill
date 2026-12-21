import os
import secrets

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


class Settings:
    # Sem SECRET_KEY no ambiente, gera uma chave efêmera (tokens expiram a cada restart)
    SECRET_KEY = os.getenv('SECRET_KEY') or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///tasks.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    HOST = os.getenv('APP_HOST', '0.0.0.0')
    PORT = int(os.getenv('APP_PORT', '5000'))
    DEBUG = _env_bool('APP_DEBUG')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')

    AUTH_REQUIRED = _env_bool('AUTH_REQUIRED')
    TOKEN_MAX_AGE = int(os.getenv('TOKEN_MAX_AGE', '3600'))

    EMAIL_HOST = os.getenv('EMAIL_HOST', '')
    EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
    EMAIL_USER = os.getenv('EMAIL_USER', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
