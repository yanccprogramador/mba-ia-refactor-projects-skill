# Catálogo de anti-patterns

Cruze o código com estes sinais. Classifique pela escala do desafio. Sempre cite arquivo e linha.

## CRITICAL

### God Class / God File
- **Sinais:** um arquivo ou classe cria o banco, registra rotas, executa SQL, aplica regra de negócio e monta a resposta. Ex.: `AppManager.js` com `initDb` + `setupRoutes` + queries.
- **Por que é grave:** viola completamente a separação de responsabilidades; qualquer mudança afeta o sistema inteiro.

### SQL Injection
- **Sinais:** SQL montado com concatenação ou interpolação de input: `"..." + str(id)`, f-string em `execute`, template string com variável de `req`/`request`.
- **Por que é grave:** permite ler, alterar ou apagar dados.

### Hardcoded Credentials
- **Sinais:** `SECRET_KEY = "..."`, `dbPass: "..."`, `paymentGatewayKey`, senha SMTP, token de admin no código.
- **Por que é grave:** expõe dados sensíveis e credenciais de produção.

### Unauthenticated Destructive Endpoints
- **Sinais:** rotas `/admin/reset-db`, `/admin/query`, `DELETE` de usuário/recurso, ou equivalentes que apagam dados ou executam SQL arbitrário sem autenticação. Também: cadastro que aceita `role: admin` sem autorização.
- **Por que é grave:** qualquer cliente pode destruir dados, extrair a base ou promover-se a admin.

### Sensitive Data Exposure
- **Sinais:** senha ou hash em `to_dict`/JSON; `SECRET_KEY` devolvida em `/health`; log de cartão completo ou chave de gateway.
- **Por que é grave:** vaza credenciais e dados de pagamento.

## HIGH

### Weak Password Hashing
- **Sinais:** senha em texto puro no banco; `hashlib.md5`; `sha1`; “crypto” caseiro com Base64 (`badCrypto`).
- **Equivalente moderno:** `werkzeug.security.generate_password_hash` / `bcrypt` / `crypto.pbkdf2` ou `scrypt` com salt.

### Fat Controllers / Fat Routes
- **Sinais:** rotas ou controllers com validação extensa, regra de negócio, SQL/ORM e formatação no mesmo handler.
- **Por que importa:** impede teste isolado e viola MVC/SRP.

### Mutable Global State
- **Sinais:** `globalCache = {}`, `let totalRevenue = 0`, listas globais de sessão ou faturamento.
- **Por que importa:** perde estado no restart e quebra com múltiplas instâncias.

### Tight Coupling / Missing Dependency Injection
- **Sinais:** conexão global implícita, import circular, instanciação de infraestrutura dentro da regra de negócio, impossível substituir o banco em teste.

### Broken Authentication Tokens
- **Sinais:** token previsível (`fake-jwt-token-` + id), login sem verificação de hash, ausência de expiração quando o endpoint finge emitir JWT.

### Missing Authentication and Authorization
- **Sinais:** login que não emite token nem sessão; rotas de escrita (`PUT`/`POST`/`DELETE` de produto, pedido, usuário) ou leitura sensível (`GET /pedidos`, listagem de usuários) sem verificar identidade ou role.
- **Por que importa:** qualquer cliente age como qualquer usuário. A Fase 3 deve emitir token no login e exigir autenticação por padrão nessas rotas.

## MEDIUM

### N+1 Queries
- **Sinais:** query dentro de `for`; `User.query.get` / `Category.query.get` por item da lista; callbacks aninhados buscando matrícula → usuário → pagamento.
- **Correção:** `JOIN`, `joinedload`, ou uma query agregada.

### Missing Centralized Error Handling
- **Sinais:** `try/except Exception` ou `try/catch` repetido em cada handler, `except:` nu, mensagens de erro inconsistentes.

### Missing Input Validation
- **Sinais:** rota que usa `request.get_json()` sem checar `None`; checkout sem validar tipos; update sem validar status/priority.

### Deprecated APIs
Identifique APIs obsoletas e recomende o equivalente moderno:

| API obsoleta | Equivalente moderno |
|---|---|
| `datetime.utcnow()` | `datetime.now(timezone.utc)` |
| `datetime.utcfromtimestamp()` | `datetime.fromtimestamp(ts, timezone.utc)` |
| `Model.query.get(id)` (SQLAlchemy 2 / Flask-SQLAlchemy 3 legado) | `db.session.get(Model, id)` |
| `Query.get()` | `Session.get()` |
| `new Buffer()` (Node) | `Buffer.from()` / `Buffer.alloc()` |
| `url.parse()` (Node legado) | `new URL()` |
| `crypto.createCipher` | `crypto.createCipheriv` |

### Referential Integrity Violation
- **Sinais:** `DELETE` do pai sem apagar filhos; ausência de transação; mensagem admitindo registros órfãos.

### Missing Middleware for Cross-Cutting Concerns
- **Sinais:** CORS, auth ou parsing repetidos; rotas administrativas sem middleware de autorização.

## LOW

### Magic Numbers
- **Sinais:** `0.1`, `0.05`, `10000`, `priority <= 2`, porta `5000` espalhados sem constante nomeada.

### Poor Naming
- **Sinais:** `u`, `e`, `p`, `cid`, `cc`, `d`, `t` para entidades de domínio.

### Code Duplication
- **Sinais:** o mesmo bloco de overdue, serialização ou validação copiado em várias rotas.

### Debug Leftovers / Unused Imports
- **Sinais:** `print` de debug, imports não usados (`os, sys, json` sem uso), comentários de código morto.

### Inconsistent Response Shape
- **Sinais:** alguns endpoints devolvem `{dados, sucesso}`, outros texto puro, outros `{error}` sem padrão — registre como LOW se não quebrar o contrato.
