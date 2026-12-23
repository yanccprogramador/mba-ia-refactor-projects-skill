# Criação de Skills — Refatoração Arquitetural Automatizada

Skill `refactor-arch` para Claude Code. Ela analisa uma codebase, audita anti-patterns de MVC/SOLID/segurança e refatora o projeto para MVC, preservando o contrato HTTP.

Ferramenta usada: **Claude Code** (`.claude/skills/refactor-arch/`).

## Análise Manual

A análise abaixo foi feita no código original dos três projetos, antes da skill.

### Projeto 1: `code-smells-project` (Python / Flask)

| # | Problema | Arquivo:Linha | Severidade | Justificativa |
|---|---|---|---|---|
| 1 | SQL Injection por concatenação | `models.py:28`, `47-50`, `109-111`, `126-129`, `289-297` | CRITICAL | Input do cliente entra direto no SQL. Login, busca e cadastro ficam exploráveis. |
| 2 | Rotas administrativas sem autenticação | `app.py:47-78` | CRITICAL | `/admin/reset-db` apaga a base e `/admin/query` executa SQL arbitrário. |
| 3 | `SECRET_KEY` hardcoded e exposta no `/health` | `app.py:7`, `controllers.py:289` | CRITICAL | Credencial de sessão no código e na resposta pública. |
| 4 | Senhas em texto puro na API e no banco | `models.py:83`, `99`, `105-111` | CRITICAL | `GET /usuarios` devolve a senha; o login compara texto puro. |
| 5 | God file de persistência e regra de negócio | `models.py:1-314` | CRITICAL | Quatro domínios, SQL, estoque e desconto no mesmo arquivo. |
| 6 | Queries N+1 em pedidos | `models.py:187-199`, `219-231` | MEDIUM | Para cada pedido há query de itens e, para cada item, query do produto. |
| 7 | `try/except Exception` repetido em todos os handlers | `controllers.py` | MEDIUM | Erro interno vaza `str(e)` e o tratamento não é padronizado. |
| 8 | Validação incompleta de payload | `controllers.py:167-171`, `195-203` | MEDIUM | Login e criação de pedido não tratam corpo ausente de forma consistente. |
| 9 | Magic numbers no relatório de vendas | `models.py:257-262` | LOW | Faixas `10000/5000/1000` e taxas `0.1/0.05/0.02` sem constante nomeada. |
| 10 | Serialização e validação duplicadas | `models.py:12-21`, `31-40`; `controllers.py:30-46`, `72-90` | LOW | O mesmo dicionário de produto e as mesmas regras de criação/edição se repetem. |

### Projeto 2: `ecommerce-api-legacy` (Node.js / Express)

| # | Problema | Arquivo:Linha | Severidade | Justificativa |
|---|---|---|---|---|
| 1 | God Class `AppManager` | `src/AppManager.js:4-139` | CRITICAL | Banco, rotas, checkout, relatório e exclusão vivem na mesma classe. |
| 2 | Credenciais hardcoded | `src/utils.js:1-7` | CRITICAL | Senha de banco e `pk_live_...` estão no fonte. |
| 3 | Log do cartão e da chave do gateway | `src/AppManager.js:45` | CRITICAL | Dado de pagamento e secret vão para o console. |
| 4 | Hash caseiro `badCrypto` | `src/utils.js:17-23` | HIGH | Base64 repetido não é hashing; senhas ficam recuperáveis. |
| 5 | Estado global mutável | `src/utils.js:9-15` | HIGH | `globalCache` e `totalRevenue` não sobrevivem a restart nem a múltiplas instâncias. |
| 6 | Relatório financeiro N+1 com callback hell | `src/AppManager.js:80-129` | MEDIUM | Uma query por curso, matrícula, usuário e pagamento, com contadores manuais. |
| 7 | DELETE de usuário deixa órfãos | `src/AppManager.js:131-137` | MEDIUM | A própria resposta admite matrículas e pagamentos sujos. |
| 8 | Validação só de presença | `src/AppManager.js:29-35` | MEDIUM | `card` ou `pwd` com tipo errado derruba o processo; o banco é em memória. |
| 9 | Nomes `u`, `e`, `p`, `cid`, `cc` | `src/AppManager.js:29-33` | LOW | Dificulta leitura do fluxo de checkout. |
| 10 | Magic numbers/strings | `src/AppManager.js:46`, `68`; `src/utils.js:19-22` | LOW | Prefixo `"4"`, senha padrão `"123456"`, `10000` e corte em `10` sem constante. |

### Projeto 3: `task-manager-api` (Python / Flask)

| # | Problema | Arquivo:Linha | Severidade | Justificativa |
|---|---|---|---|---|
| 1 | Hash MD5 de senha | `models/user.py:27-32` | HIGH | MD5 sem salt é inadequado para senha. |
| 2 | Hash devolvido em `to_dict()` | `models/user.py:16-25` | CRITICAL | Login e CRUD de usuário expõem o hash. |
| 3 | `SECRET_KEY` e senha SMTP hardcoded | `app.py:13`; `services/notification_service.py:9-10` | CRITICAL | Segredos no repositório. |
| 4 | Token previsível `fake-jwt-token-<id>` | `routes/user_routes.py:207-211` | HIGH | Qualquer cliente forja o token de outro usuário. |
| 5 | Rotas gordas sem controllers | `routes/task_routes.py:11-63`; `routes/user_routes.py:42-90` | HIGH | Validação, ORM e regra de negócio estão no handler HTTP. |
| 6 | `datetime.utcnow()` deprecated | `models/user.py:14`; `models/task.py:15-16`; várias rotas | MEDIUM | Python 3.12 marca a API como obsoleta. O equivalente moderno é `datetime.now(timezone.utc)`. |
| 7 | `Model.query.get()` legado | `routes/user_routes.py:29`; `routes/task_routes.py:42` | MEDIUM | SQLAlchemy 2 recomenda `db.session.get(Model, id)`. |
| 8 | N+1 em `GET /tasks` | `routes/task_routes.py:41-57` | MEDIUM | Cada task dispara `User.query.get` e `Category.query.get`. |
| 9 | Lógica de overdue duplicada | `routes/task_routes.py:30-39`; `routes/user_routes.py:171-180`; `models/task.py:50-60` | LOW | A regra já existe em `Task.is_overdue()` e mesmo assim foi copiada. |
| 10 | Imports mortos e nomes pobres | `app.py:7`; `routes/task_routes.py:16` | LOW | `os, sys, json` sem uso; `t`, `u`, `p1`..`p5` reduzem legibilidade. |

## Construção da Skill

### Decisões de design

A skill ficou em `SKILL.md` + 5 arquivos de referência, um para cada área obrigatória:

| Arquivo | Área |
|---|---|
| `analysis_heuristics.md` | Detecção de linguagem, framework, banco e arquitetura |
| `antipatterns_catalog.md` | Catálogo com sinais e severidade |
| `report_template.md` | Formato do relatório da Fase 2 |
| `mvc_guidelines.md` | Responsabilidades de config, models, routes, controllers e middlewares |
| `refactoring_playbook.md` | Transformações com código antes/depois |

O `SKILL.md` só orquestra as 3 fases. O conhecimento fica nos anexos, lidos sob demanda. A Fase 2 é obrigada a parar e perguntar `Proceed with refactoring (Phase 3)? [y/n]` antes de qualquer escrita.

`disable-model-invocation: true` evita disparo acidental: a skill roda quando o usuário invoca `/refactor-arch`.

### Anti-patterns do catálogo

O catálogo tem mais de 8 itens, distribuídos em CRITICAL/HIGH/MEDIUM/LOW:

- CRITICAL: God Class, SQL Injection, Hardcoded Credentials, endpoints destrutivos sem auth, exposição de dado sensível
- HIGH: hash fraco, fat controllers/routes, estado global mutável, acoplamento sem DI, token previsível, falta de autenticação e autorização
- MEDIUM: N+1, erro não centralizado, validação ausente, APIs deprecated, integridade referencial
- LOW: magic numbers, nomes pobres, duplicação, leftovers de debug

APIs deprecated entram com tabela de equivalente moderno (`utcnow` → `now(timezone.utc)`, `Query.get` → `Session.get`, `new Buffer` → `Buffer.from`).

O playbook tem 13 transformações com antes/depois, cobrindo Python e Node. A 13ª exige autenticação e autorização ativas por padrão: login emite token e rotas destrutivas ou sensíveis recusam chamada anônima.

### Como a skill ficou agnóstica

A Fase 1 descobre a stack por manifesto e imports, não pelo nome da pasta. O catálogo descreve o sinal, não o arquivo do boilerplate. O playbook traz o mesmo desenho em Python e JavaScript. Na Fase 3, monolito vira árvore MVC nova; projeto parcialmente organizado ganha controllers, config e error handler sem recomeçar do zero.

### Desafios

- **Dois Flask com organização diferente.** O projeto 1 precisava nascer em camadas; o projeto 3 já tinha `models/` e `routes/`. A skill passou a ramificar a Fase 3 pelo diagnóstico da Fase 1.
- **N+1 em SQL puro vs ORM.** O playbook documenta `JOIN` e `joinedload`.
- **Pausa da Fase 2 em modo não interativo.** A execução foi feita em dois passos: Fases 1–2, leitura do relatório, depois `y` para a Fase 3.
- **Contrato HTTP vs segurança.** A skill preserva paths e payloads, mas remove senha/hash/secret das respostas. Quando a auditoria aponta rota destrutiva, de escrita ou de dado sensível sem auth, a Fase 3 exige token por padrão (401/403). Isso vale para `DELETE /users/<id>` e `role: admin` no Task Manager, e para `PUT /produtos/<id>` e `GET /pedidos` no e-commerce.

## Resultados

A skill foi executada com Claude Code nos três projetos originais. A Fase 2 pausou e pediu confirmação nos três casos.

### Resumo dos relatórios

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| `code-smells-project` | Python + Flask 3.1.1 | 5 | 5 | 4 | 4 | 18 |
| `ecommerce-api-legacy` | Node.js + Express 4.22.1 | 4 | 5 | 4 | 5 | 18 |
| `task-manager-api` | Python + Flask 3.0.0 | 3 | 5 | 5 | 5 | 18 |

Relatórios completos: `reports/audit-project-1.md`, `reports/audit-project-2.md`, `reports/audit-project-3.md`.

O projeto 1 não tinha API deprecated. O projeto 2 só tinha pacotes transitivos deprecated no lockfile. O projeto 3 teve `utcnow` e `Query.get`.

### Antes / depois

**Projeto 1**

Antes: `app.py`, `controllers.py`, `models.py`, `database.py`

Depois:

```
code-smells-project/
├── app.py
├── config/settings.py
├── models/
├── controllers/
├── routes/routes.py
└── middlewares/
```

**Projeto 2**

Antes: `src/app.js`, `src/AppManager.js`, `src/utils.js`

Depois:

```
ecommerce-api-legacy/src/
├── app.js
├── config/settings.js
├── models/
├── controllers/
├── routes/routes.js
├── middlewares/
└── utils/
```

**Projeto 3**

Antes: `models/`, `routes/`, `services/`, `utils/` — rotas concentravam fluxo e queries.

Depois: as mesmas pastas, mais `controllers/`, `config/settings.py` e `middlewares/`. Rotas ficaram finas.

### Checklist de validação

#### Projeto 1 — code-smells-project

- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.1.1)
- [x] Domínio descrito corretamente (E-commerce)
- [x] Número de arquivos analisados condiz com a realidade (4)
- [x] Relatório segue o template
- [x] Findings com arquivo e linha
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (18)
- [x] Deprecated: nenhuma API obsoleta no código; o relatório registra isso
- [x] Skill pausou e pediu confirmação antes da Fase 3
- [x] Estrutura MVC
- [x] Config extraída (`config/settings.py` + `.env.example`)
- [x] Models por domínio
- [x] Routes separadas
- [x] Controllers concentram o fluxo
- [x] Error handling centralizado
- [x] Entry point claro (`app.py` / `create_app`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem

#### Projeto 2 — ecommerce-api-legacy

- [x] Linguagem detectada corretamente (JavaScript / Node.js)
- [x] Framework detectado corretamente (Express)
- [x] Domínio descrito corretamente (LMS com checkout)
- [x] Número de arquivos analisados condiz com a realidade (3)
- [x] Relatório segue o template
- [x] Findings com arquivo e linha
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (18)
- [x] Deprecated incluída (lockfile / pacotes transitivos)
- [x] Skill pausou e pediu confirmação antes da Fase 3
- [x] Estrutura MVC
- [x] Config extraída
- [x] Models criados
- [x] Routes separadas
- [x] Controllers concentram o fluxo
- [x] Error handling centralizado
- [x] Entry point claro (`src/app.js`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem

#### Projeto 3 — task-manager-api

- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.0.0)
- [x] Domínio descrito corretamente (Task Manager)
- [x] Número de arquivos analisados condiz com a realidade (15)
- [x] Relatório segue o template
- [x] Findings com arquivo e linha
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (18)
- [x] Deprecated incluída (`utcnow`, `Query.get`)
- [x] Skill pausou e pediu confirmação antes da Fase 3
- [x] Estrutura MVC (controllers adicionados ao projeto parcial)
- [x] Config extraída
- [x] Models adaptados
- [x] Routes finas
- [x] Controllers concentram o fluxo
- [x] Error handling centralizado
- [x] Entry point claro (`app.py` / `create_app`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem

### Logs de validação

**Projeto 1** — `python3 app.py` na porta 5000:

```
200 GET /
200 GET /health
200 GET /produtos
200 GET /produtos/1
200 GET /produtos/busca?q=Mouse
200 POST /login          (devolve token)
401 PUT /produtos/1      (sem token)
401 GET /pedidos         (sem token)
200 GET /usuarios        (Bearer admin)
200 GET /pedidos         (Bearer admin)
201 POST /pedidos        (Bearer cliente)
```

**Projeto 2** — `PORT=3001 ADMIN_TOKEN=dev-admin node src/app.js` (a porta 3000 já estava ocupada neste ambiente):

```
200 POST /api/checkout          {"msg":"Sucesso","enrollment_id":2}
400 POST /api/checkout          Pagamento recusado
401 GET  /api/admin/financial-report   (sem token)
200 GET  /api/admin/financial-report   (com X-Admin-Token)
401 DELETE /api/users/1                 (sem token)
200 DELETE /api/users/1                 (com X-Admin-Token)
```

**Projeto 3** — `python3 seed.py && python3 app.py`:

```
200 GET /  /health
200 POST /login          (devolve token)
401 DELETE /users/1      (sem token)
401 GET /users           (sem token)
403 POST /users          (role=admin sem token de admin)
201 POST /users          (role=user, público)
200 GET /users  /tasks  /categories  /reports/summary   (Bearer)
200 PUT/DELETE de tasks, users e categories             (Bearer admin)
password ausente nas respostas
```

### Comportamento em stacks diferentes

- No Flask monolítico, a skill criou a árvore MVC inteira e parametrizou o SQL.
- No Express, converteu callbacks da God Class para models/controllers com Promise e manteve os três paths de `api.http`.
- No Flask já modular, não recriou o projeto: extraiu controllers, centralizou config e trocou APIs deprecated.

## Como Executar

### Pré-requisitos

- Claude Code instalado e autenticado (`claude`)
- Python 3.10+ com Flask, flask-cors, flask-sqlalchemy e python-dotenv
- Node.js 18+ e npm

Se o modelo padrão do Claude Code estiver inválido, passe um modelo disponível, por exemplo `--model sonnet`.

### Invocar a skill

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Na Fase 2, responda `y` para autorizar a refatoração.

### Validar as APIs

```bash
# Projeto 1
cd code-smells-project
python3 app.py
curl http://localhost:5000/produtos
curl http://localhost:5000/health
curl -X PUT http://localhost:5000/produtos/1   # 401 sem token

# Projeto 2
cd ../ecommerce-api-legacy
npm install
ADMIN_TOKEN=dev-admin npm start
curl -X POST http://localhost:3000/api/checkout \
  -H 'Content-Type: application/json' \
  -d '{"usr":"Guilherme","eml":"gui@fullcycle.com.br","pwd":"senhaforte","c_id":2,"card":"4111222233334444"}'
curl http://localhost:3000/api/admin/financial-report -H 'X-Admin-Token: dev-admin'

# Projeto 3
cd ../task-manager-api
python3 seed.py
python3 app.py
curl http://localhost:5000/health
curl -X DELETE http://localhost:5000/users/1   # 401 sem token
curl -X POST http://localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"joao@email.com","password":"1234"}'
```

Copie `.env.example` para `.env` quando quiser fixar `SECRET_KEY`, `ADMIN_TOKEN` e senhas de seed. Sem token, as rotas destrutivas e de dados sensíveis respondem 401. Sem `ADMIN_TOKEN`, as rotas `/admin` do projeto 2 recusam o acesso; no projeto 1 elas ainda aceitam Bearer de usuário admin.
