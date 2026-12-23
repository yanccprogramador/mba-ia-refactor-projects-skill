================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 3 | HIGH: 5 | MEDIUM: 5 | LOW: 5

## Findings

### [CRITICAL] Unauthenticated Destructive Endpoints
File: routes/user_routes.py:52, 119-122, 134-151; routes/task_routes.py:225-238; routes/report_routes.py:211-223; app.py:15
Description: Nenhuma rota exige autenticação ou autorização. DELETE /users/<id> apaga o usuário e todas as suas tasks. POST /users e PUT /users/<id> aceitam `role: admin` de qualquer cliente. CORS está liberado para todas as origens.
Impact: Qualquer cliente pode apagar dados, promover-se a admin, trocar a senha de outro usuário e ler dados pessoais.
Recommendation: Middleware de autenticação e autorização por role nas rotas sensíveis, ativo por padrão. Login já deve devolver token assinado; DELETE, alteração de `role`/`active` e criação com `role: admin` exigem token.

### [CRITICAL] Sensitive Data Exposure
File: models/user.py:16-25 (linha 21); usado em routes/user_routes.py:33, 85, 129, 209
Description: User.to_dict() inclui `password` (hash), devolvido por GET /users/<id>, POST /users, PUT /users/<id> e POST /login.
Impact: Somado à falta de autenticação e ao MD5, permite obter e quebrar a senha de qualquer usuário.
Recommendation: Remover `password` da serialização.

### [CRITICAL] Hardcoded Credentials
File: app.py:13; services/notification_service.py:7-10
Description: SECRET_KEY `'super-secret-key-123'` e usuário/senha SMTP escritos no código.
Impact: Segredos expostos no repositório e no histórico do git.
Recommendation: Mover para variáveis de ambiente (config/ + python-dotenv), criar .env.example e rotacionar os segredos, caso sejam reais.

### [HIGH] Weak Password Hashing
File: models/user.py:27-32
Description: Senhas gravadas com `hashlib.md5`, sem salt.
Impact: Hashes quebráveis por dicionário ou rainbow table.
Recommendation: `werkzeug.security.generate_password_hash` / `check_password_hash`. Prever re-seed ou migração dos hashes existentes.

### [HIGH] Broken Authentication Tokens
File: routes/user_routes.py:207-211
Description: O login devolve `'fake-jwt-token-' + str(user.id)`: previsível, sem assinatura nem expiração, e nenhuma rota o valida.
Impact: Autenticação apenas aparente; o token de qualquer usuário é forjável.
Recommendation: Token assinado com expiração (itsdangerous ou PyJWT), mantendo o campo `token` no payload.

### [HIGH] Debug Mode Exposed on All Interfaces
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0')`.
Impact: Expõe tracebacks e o debugger do Werkzeug à rede, com risco de execução remota de código.
Recommendation: Ler DEBUG e HOST do ambiente, com debug desligado por padrão.

### [HIGH] Fat Routes (sem camada de controllers)
File: routes/task_routes.py:11-63, 85-154, 156-223, 273-299; routes/user_routes.py:42-90, 92-132; routes/report_routes.py:12-101
Description: Os handlers concentram validação, regra de negócio, consultas ORM e serialização. Não existe controllers/.
Impact: Regra de negócio não testável sem HTTP e divergente entre rotas.
Recommendation: Rotas finas que delegam a controllers; consultas e regras de domínio nos models.

### [HIGH] Tight Coupling / Missing Dependency Injection
File: app.py:9-31; seed.py:2; services/notification_service.py:15
Description: App e configuração são criados no escopo do módulo, sem factory; `db.create_all()` roda no import; o SMTP é instanciado dentro do envio.
Impact: Impossível trocar banco ou SMTP em testes; importar `app` já cria o banco.
Recommendation: Application factory `create_app(config)`, URI vinda de config e cliente SMTP injetável.

### [MEDIUM] N+1 Queries
File: routes/task_routes.py:41-57; routes/user_routes.py:22; routes/report_routes.py:53-68, 161-163
Description: Consulta por item dentro de loop (usuário e categoria por task, tasks por usuário, contagem por categoria).
Impact: O número de queries cresce com o volume de dados.
Recommendation: `joinedload`/`selectinload` e agregações com `group_by`.

### [MEDIUM] Missing Input Validation
File: routes/task_routes.py:96, 113, 167, 182, 261, 264; routes/report_routes.py:196-202; routes/user_routes.py:102-103, 124-125
Description: Tipos não verificados: `priority` como string (113, 182), `title` nulo (167) ou `?priority=abc` (261) geram exceção. update_category não trata corpo `null` (197). `name`, `active` e `color` são gravados sem validação.
Impact: Erros 500 em vez de 400 e dados inconsistentes.
Recommendation: Validação centralizada por schema (marshmallow já está no requirements), preservando mensagens e status atuais.

### [MEDIUM] Missing Centralized Error Handling
File: routes/task_routes.py:62, 137, 151, 204, 221, 236; routes/user_routes.py:87, 130, 149; routes/report_routes.py:186, 207, 221
Description: try/except repetido por handler, vários `except:` nus, e handlers sem tratamento algum. Não há errorhandler global.
Impact: Falhas engolidas sem log e respostas de erro inconsistentes (JSON ou HTML).
Recommendation: Middleware com `@app.errorhandler`, rollback e logging.

### [MEDIUM] Deprecated API: datetime.utcnow()
File: models/task.py:15-16, 52; models/user.py:14; models/category.py:11; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-74
Description: `datetime.utcnow` está deprecated desde o Python 3.12.
Impact: DeprecationWarning e remoção futura.
Recommendation: `datetime.now(timezone.utc)`. As colunas são naive: usar um helper único que devolva UTC sem tzinfo, para não quebrar comparações nem o formato das datas no JSON.

### [MEDIUM] Deprecated API: Query.get()
File: routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213
Description: `Model.query.get(id)` é legado no SQLAlchemy 2.
Impact: LegacyAPIWarning e dependência de API antiga.
Recommendation: `db.session.get(Model, id)`.

### [LOW] Code Duplication
File: routes/task_routes.py:17-39, 71-80, 283-287; routes/user_routes.py:162-180; routes/report_routes.py:33-36, 132-135; models/task.py:50-60
Description: Cálculo de overdue e serialização de task copiados, embora Task.is_overdue() e to_dict() existam. Listas de status e regex de email também repetidas (task_routes.py:110, 177; user_routes.py:61, 106).
Impact: Correções precisam ser replicadas em vários pontos.
Recommendation: Reutilizar os métodos do model e um módulo único de constantes e validadores.

### [LOW] Dead Code, Unused Imports and Debug Prints
File: app.py:7; routes/task_routes.py:7, 149, 153, 219, 234; routes/user_routes.py:6, 83, 89, 147; routes/report_routes.py:7-8; models/task.py:3, 38-48; utils/helpers.py:3-7, 57-108; services/notification_service.py:4-48; requirements.txt:4-6
Description: Imports sem uso; NotificationService, process_task_data e validate_* nunca são chamados; marshmallow, requests e python-dotenv não são importados; `print` usado como log.
Impact: Ruído e falsa impressão de funcionalidades.
Recommendation: Remover o que não for aproveitado na refatoração e usar `logging`.

### [LOW] Magic Numbers
File: routes/task_routes.py:96, 99, 104, 113, 182; routes/user_routes.py:64, 115; routes/report_routes.py:45, 129, 180; app.py:34
Description: Limites de título, prioridade, senha, janela de 7 dias, cor padrão e porta literais; as constantes de utils/helpers.py:110-116 não são usadas.
Impact: Regras difíceis de localizar e alterar.
Recommendation: Centralizar em constantes/config.

### [LOW] Poor Naming
File: routes/task_routes.py:16; routes/user_routes.py:14; routes/report_routes.py:24-28, 55, 161; models/category.py:14; seed.py:16-61
Description: `t`, `u`, `c`, `d`, `p1`..`p5`, `u1`, `c1` para entidades de domínio.
Impact: Legibilidade reduzida.
Recommendation: `task`, `user`, `category`, `priority_counts`.

### [LOW] Misplaced Responsibility
File: routes/report_routes.py:157-223
Description: O CRUD de categorias está no blueprint de relatórios.
Impact: Baixa coesão; dificulta localizar e evoluir o domínio de categorias.
Recommendation: Criar category_routes e category_controller, mantendo os mesmos paths.

================================
Total: 18 findings
================================
