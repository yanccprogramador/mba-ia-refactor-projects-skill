# Guidelines de arquitetura MVC

A Fase 3 deve deixar o backend neste formato, adaptando nomes à linguagem.

## Estrutura alvo

Python/Flask:

```
app.py                      # composition root / entry point
config/settings.py          # ou config.py
models/
controllers/
routes/                     # views HTTP: só mapeiam request → controller
middlewares/error_handler.py
```

Node.js/Express:

```
src/app.js                  # composition root
src/config/settings.js
src/models/
src/controllers/
src/routes/
src/middlewares/errorHandler.js
```

Projetos já parcialmente organizados podem manter a raiz (`app.py`, `models/`, `routes/`) desde que ganhem `controllers/`, config e error handler.

## Responsabilidades

### Config
- Lê ambiente (`os.getenv`, `process.env`, `python-dotenv`).
- Concentra `SECRET_KEY`, URI de banco, porta, tokens, SMTP, salts.
- Nenhum secret de produção no código.

### Models
- Única camada que fala com o banco.
- Queries parametrizadas ou ORM.
- Encapsula persistência e invariantes de dados (`set_password`, `is_overdue`).
- Não importa `request`, `jsonify`, `req` ou `res`.

### Views / Routes
- Declaram método + path.
- Extraem input HTTP e chamam o controller.
- Sem SQL, sem regra de desconto, sem hash de senha.

### Controllers
- Orquestram o caso de uso.
- Validam regra de negócio (estoque, status, permissão).
- Chamam models e devolvem payload/status.
- Não abrem conexão SQLite diretamente.

### Middlewares
- Error handler global com JSON estável.
- Auth de rotas administrativas quando o endpoint original era destrutivo.
- CORS e parsing no composition root.

### Entry point
- Cria o app, carrega config, registra middlewares e rotas, sobe o servidor.
- Sem regra de negócio.

## Contratos

- Mantenha paths e métodos originais.
- Pode omitir senha/hash/secret das respostas.
- Endpoints administrativos podem passar a exigir token, desde que continuem existindo.
- Seed e scripts auxiliares devem continuar funcionando.

## O que não fazer

- Não trocar Flask por FastAPI nem Express por Nest.
- Não introduzir banco novo.
- Não apagar a skill em `.claude/skills/refactor-arch/`.
- Não marcar validação como ok sem subir o processo e chamar os endpoints.
