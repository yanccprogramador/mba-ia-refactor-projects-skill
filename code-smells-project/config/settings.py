"""Configuração lida do ambiente e constantes de domínio."""
import os
import secrets


def _bool(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "sim")


class Settings:
    def __init__(self):
        # Sem SECRET_KEY no ambiente, usa uma chave efêmera (muda a cada boot).
        self.SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
        self.DEBUG = _bool("DEBUG")
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "5000"))
        self.APP_ENV = os.getenv("APP_ENV", "producao")
        self.DATABASE_PATH = os.getenv("DATABASE_PATH", "loja.db")
        self.CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
        # Sem ADMIN_TOKEN, as rotas /admin ainda aceitam Bearer de usuário admin.
        self.ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")
        self.TOKEN_MAX_AGE = int(os.getenv("TOKEN_MAX_AGE", "3600"))
        # Senhas dos usuários de exemplo; se ausentes, são aleatórias.
        self.SEED_ADMIN_PASSWORD = os.getenv("SEED_ADMIN_PASSWORD") or secrets.token_urlsafe(24)
        self.SEED_CLIENT_PASSWORD = os.getenv("SEED_CLIENT_PASSWORD") or secrets.token_urlsafe(24)


API_VERSION = "1.0.0"

CATEGORIA_PADRAO = "geral"
CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = [STATUS_PENDENTE, STATUS_APROVADO, "enviado", "entregue", STATUS_CANCELADO]

# (faturamento mínimo exclusivo, taxa), da maior faixa para a menor.
FAIXAS_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
