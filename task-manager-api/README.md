# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Configuração

Copie `.env.example` para `.env`. Variáveis principais:

- `SECRET_KEY`: assina os tokens de login. Sem ela, uma chave efêmera é gerada a cada boot.
- `APP_HOST`, `APP_PORT` (padrão `0.0.0.0:5000`) e `APP_DEBUG` (desligado por padrão).
- Autenticação ativa por padrão: `POST /login` devolve `token`; as rotas de usuários, tasks, categorias e relatórios exigem `Authorization: Bearer <token>`. `DELETE /users/<id>` e alteração de `role`/`active` exigem admin.

As senhas usam hash com salt. Bancos criados pela versão anterior (MD5) precisam ser populados de novo com `python seed.py`, que **apaga os dados existentes**.

## Estrutura

`routes/` (HTTP) → `controllers/` (casos de uso) → `models/` (persistência), com `config/`, `middlewares/` e `services/`.
