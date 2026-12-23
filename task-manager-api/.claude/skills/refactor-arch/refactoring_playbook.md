# Playbook de refatoração

Aplique o padrão correspondente a cada finding. Os exemplos cobrem Python e Node; adapte a sintaxe, não o desenho.

## 1. SQL Injection → query parametrizada

Antes (Python):

```python
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
```

Depois:

```python
cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
```

Antes (Node):

```javascript
db.get("SELECT * FROM users WHERE email = '" + email + "'", cb);
```

Depois:

```javascript
db.get("SELECT * FROM users WHERE email = ?", [email], cb);
```

## 2. Hardcoded credentials → config por ambiente

Antes:

```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
```

Depois:

```python
# config/settings.py
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
```

Antes (Node):

```javascript
const config = { paymentGatewayKey: "pk_live_..." };
```

Depois:

```javascript
paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "dev-gateway-key"
```

Crie `.env.example` com as chaves, sem valores reais.

## 3. God Class → MVC

Antes: `AppManager` cria tabelas, registra `app.post('/api/checkout')` e executa SQL.

Depois:

- `models/database.js` inicializa e semeia
- `models/courseModel.js`, `userModel.js`, `enrollmentModel.js`
- `controllers/checkoutController.js`
- `routes/routes.js` só declara `router.post('/checkout', checkoutController.checkout)`
- `app.js` faz composition root

## 4. Fat routes → controllers + rotas finas

Antes:

```python
@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    for t in tasks:
        user = User.query.get(t.user_id)
        ...
```

Depois:

```python
# routes/task_routes.py
task_bp.add_url_rule('/tasks', view_func=task_controller.get_tasks, methods=['GET'])

# controllers/task_controller.py
def get_tasks():
    tasks = task_repository.list_with_relations()
    return jsonify([serialize_task(t) for t in tasks]), 200
```

## 5. Weak hashing → hash com salt

Antes:

```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```

Depois:

```python
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
```

Antes (Node):

```javascript
function badCrypto(pwd) { /* loop Base64 */ }
```

Depois:

```javascript
const crypto = require('crypto');
function hashPassword(pwd, salt) {
  return crypto.pbkdf2Sync(pwd, salt, 10000, 32, 'sha256').toString('hex');
}
```

Não devolva o hash em `to_dict` / JSON.

## 6. N+1 → JOIN ou eager load

Antes:

```python
for t in tasks:
    user = User.query.get(t.user_id)
```

Depois:

```python
stmt = db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
tasks = db.session.execute(stmt).scalars().unique().all()
```

Antes (SQL puro / Node):

```javascript
courses.forEach(c => db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], ...))
```

Depois:

```javascript
db.all(`
  SELECT c.title, e.id AS enrollment_id, u.name, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id
`, [], cb);
```

## 7. Global mutable state → persistência

Antes:

```javascript
let totalRevenue = 0;
function logAndCache(key, data) { globalCache[key] = data; }
```

Depois: faturamento sai de `SUM(payments.amount)` no banco. Cache em memória só para dado descartável, nunca como fonte da verdade.

## 8. Error handling espalhado → middleware

Antes:

```python
try:
    ...
except Exception as e:
    return jsonify({"erro": str(e)}), 500
```

Depois:

```python
@app.errorhandler(Exception)
def handle_exception(err):
    app.logger.exception(err)
    return jsonify({"erro": "Erro interno"}), 500
```

Node:

```javascript
function errorHandler(err, req, res, next) {
  console.error(err);
  res.status(500).json({ error: "Erro interno" });
}
```

## 9. Deprecated APIs → equivalentes modernos

Antes:

```python
user = User.query.get(user_id)
now = datetime.utcnow()
```

Depois:

```python
user = db.session.get(User, user_id)
now = datetime.now(timezone.utc)
```

Antes (Node):

```javascript
const buf = new Buffer(pwd);
```

Depois:

```javascript
const buf = Buffer.from(pwd);
```

## 10. Delete sem cascata → transação

Antes:

```javascript
db.run("DELETE FROM users WHERE id = ?", [id], () => {
  res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
});
```

Depois:

```javascript
await db.run("BEGIN");
await db.run("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", [id]);
await db.run("DELETE FROM enrollments WHERE user_id = ?", [id]);
await db.run("DELETE FROM users WHERE id = ?", [id]);
await db.run("COMMIT");
```

## 11. Magic numbers e nomes pobres

Antes:

```python
if faturamento > 10000:
    desconto = faturamento * 0.1
```

Depois:

```python
DESCONTO_ACIMA_10K = 0.10
LIMITE_FATURAMENTO_10K = 10000
if faturamento > LIMITE_FATURAMENTO_10K:
    desconto = faturamento * DESCONTO_ACIMA_10K
```

Antes (Node): `let u = req.body.usr; let cc = req.body.card;`
Depois: `const userName = req.body.usr; const cardNumber = req.body.card;`

## 12. Validação ausente

Antes: `dados = request.get_json()` e acesso direto a `dados["email"]`.

Depois: se `dados` for `None`, retornar 400; validar campos obrigatórios no controller antes de chamar o model.

## 13. Rotas abertas → autenticação e autorização ativas por padrão

Aplique sempre que a auditoria apontar endpoint destrutivo, administrativo, de escrita ou de dado sensível sem auth. Paths e payloads de sucesso permanecem; a diferença é exigir token. **Não** deixe a proteção atrás de flag desligada (`AUTH_REQUIRED=false`).

Antes (Python):

```python
@app.route('/login', methods=['POST'])
def login():
    user = autenticar(request.json['email'], request.json['senha'])
    return jsonify(user)  # sem token

@app.route('/produtos/<int:id>', methods=['PUT'])
def atualizar_produto(id):
    ...  # qualquer cliente altera o catálogo

@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    ...  # qualquer cliente apaga usuário

@app.route('/users', methods=['POST'])
def create_user():
    role = request.json.get('role', 'user')  # aceita role=admin
```

Depois (Python):

```python
@app.route('/login', methods=['POST'])
def login():
    user = autenticar(...)
    return jsonify({**user, 'token': issue_token(user['id'])})

@app.route('/produtos/<int:id>', methods=['PUT'])
@require_auth(admin=True)
def atualizar_produto(id):
    ...

@app.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth(admin=True)
def delete_user(user_id):
    ...

@app.route('/users', methods=['POST'])
def create_user():
    if request.json.get('role', 'user') != 'user' and not current_user_is_admin():
        return jsonify({'erro': 'Acesso negado'}), 403
```

Antes (Node):

```javascript
app.delete('/api/users/:id', (req, res) => {
  db.run('DELETE FROM users WHERE id = ?', [req.params.id], () => res.send('ok'));
});
```

Depois (Node):

```javascript
app.delete('/api/users/:id', adminAuth, async (req, res) => {
  await userController.deleteUser(req.params.id);
  res.send('ok');
});
```

Regras do padrão:

- Login público emite token assinado com expiração.
- Rotas públicas típicas: health, login, cadastro sem privilégio, catálogo somente leitura.
- Sem token ou token inválido: 401. Token válido sem role suficiente: 403.
- Cadastro público não aceita `role`/`tipo` privilegiado.
- Validação: chamada sem token deve falhar; com token válido, o endpoint original responde.

## Validação pós-refatoração

1. Instalar dependências.
2. Subir a aplicação na porta original.
3. Chamar os endpoints públicos listados no README/`api.http`/rotas do código original.
4. Confirmar que rotas protegidas respondem 401 sem token.
5. Autenticar e chamar os endpoints protegidos; confirmar status e JSON compatíveis.
6. Encerrar o processo de teste.
