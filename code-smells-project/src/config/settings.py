import os

# Carregador manual simples de arquivo .env para evitar dependências externas adicionais
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
if os.path.exists(env_path):
    with open(env_path, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

class Settings:
    SECRET_KEY = os.getenv("SECRET_KEY", "minha-chave-super-secreta-123")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    DB_PATH = os.getenv("DB_PATH", "loja.db")
    ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "admin-super-token-999")
    PORT = int(os.getenv("PORT", "5000"))

settings = Settings()
