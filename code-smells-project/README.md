# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Configuração

A configuração vem de variáveis de ambiente (veja `.env.example`). O arquivo `.env` não é carregado automaticamente:

```bash
cp .env.example .env   # preencha os valores
set -a; . ./.env; set +a
python app.py
```

- `SEED_ADMIN_PASSWORD` / `SEED_CLIENT_PASSWORD`: senhas dos usuários de exemplo, usadas só na criação do banco. Sem elas, são geradas senhas aleatórias.
- `POST /login` devolve `token`. Rotas de escrita e de dados sensíveis exigem `Authorization: Bearer <token>`.
- `ADMIN_TOKEN`: aceito no header `X-Admin-Token` pelas rotas administrativas. Sem ele, essas rotas ainda aceitam Bearer de usuário `admin`.
- Um `loja.db` criado pela versão anterior tem as senhas convertidas para hash no boot. As foreign keys só existem em bancos novos.

## Estrutura

`app.py` (composition root), `config/`, `models/`, `controllers/`, `routes/`, `middlewares/`.
