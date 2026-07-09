# Playbook de Refatoração

Este playbook fornece padrões de transformação concretos para eliminar os anti-patterns identificados durante a auditoria.

---

## 1. Eliminação de SQL Injection (Consultas Parametrizadas)

### Antes (Vulnerável)
```python
# Concatenação direta de strings permite injeção
cursor.execute("SELECT * FROM produtos WHERE nome LIKE '%" + termo + "%'")
```

### Depois (Seguro)
```python
# Uso de placeholders do driver SQLite (?)
cursor.execute("SELECT * FROM produtos WHERE nome LIKE ?", (f"%{termo}%",))
```

---

## 2. Extração de Segredos Hardcoded para Configurações por Variáveis de Ambiente

### Antes (Vulnerável)
```javascript
// utils.js
const config = {
    dbPass: "senha_super_secreta_prod_123",
    port: 3000
};
```

### Depois (Seguro)
```javascript
// config.js
require('dotenv').config(); // opcional para ler .env
const config = {
    dbPass: process.env.DB_PASS || "senha_padrao_dev",
    port: parseInt(process.env.PORT) || 3000
};
```

---

## 3. Substituição de MD5 / Criptografia Customizada por Hashing Seguro

### Antes (MD5 ou Customizado Inseguro)
```python
import hashlib
self.password = hashlib.md5(pwd.encode()).hexdigest()
```

### Depois (Seguro via PBKDF2 / Bcrypt)
```python
from werkzeug.security import generate_password_hash, check_password_hash
# Utiliza PBKDF2 com salt seguro por padrão no Flask/Werkzeug
self.password = generate_password_hash(pwd)
```

---

## 4. Otimização de N+1 Queries para Query Única com Joins

### Antes (N+1 Queries - Muito Lento)
```python
# models.py
cursor.execute("SELECT * FROM pedidos")
pedidos = cursor.fetchall()
for p in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(p['id']))
    # Loop interno executando queries adicionais para cada item...
```

### Depois (Query Única com JOIN ou Pré-carregamento)
```python
# models.py
cursor.execute("""
    SELECT p.*, ip.produto_id, ip.quantidade, ip.preco_unitario, prod.nome as produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido ip ON p.id = ip.pedido_id
    LEFT JOIN produtos prod ON ip.produto_id = prod.id
""")
rows = cursor.fetchall()
# Agrupar itens de pedidos em memória a partir de uma única consulta
```

---

## 5. Substituição de Estado Global Mutável em Memória por Banco de Dados

### Antes (Inseguro para concorrência e escalabilidade)
```javascript
let totalRevenue = 0;
function logPayment(amount) {
    totalRevenue += amount;
}
```

### Depois (Persistido no banco de dados via query de agregação)
```javascript
async function getRevenue(db) {
    return new Promise((resolve, reject) => {
        db.get("SELECT SUM(amount) as total FROM payments WHERE status = 'PAID'", (err, row) => {
            if (err) return reject(err);
            resolve(row.total || 0);
        });
    });
}
```

---

## 6. Tratamento de Erros Centralizado (DRY nos Controllers)

### Antes (Código Duplicado em todos os Controllers)
```python
def listar_produtos():
    try:
        produtos = get_todos_produtos()
        return jsonify(produtos), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
```

### Depois (Flask Centralized Error Handler)
```python
# app.py ou middlewares/error_handler.py
@app.errorhandler(Exception)
def handle_exception(e):
    # Logar erro real com stack trace interno
    app.logger.error(f"Erro interno: {str(e)}")
    return jsonify({"erro": "Ocorreu um erro interno no servidor"}), 500

# controllers.py (Sem try-except repetitivo se for apenas erro interno genérico)
def listar_produtos():
    produtos = get_todos_produtos()
    return jsonify(produtos), 200
```

---

## 7. Atualização de APIs Depreciadas (Legacy SQLAlchemy / Python datetime)

### Antes (Obsoleto)
```python
from datetime import datetime
# datetime.utcnow() está obsoleto
timestamp = datetime.utcnow()

# Model.query.get() está obsoleto no SQLAlchemy 2.0
user = User.query.get(user_id)
```

### Depois (Moderno)
```python
from datetime import datetime, timezone
# Use datetime ciente do fuso horário
timestamp = datetime.now(timezone.utc)

# Use session.get()
user = db.session.get(User, user_id)
```

---

## 8. Preservação de Integridade Referencial (Cascading Deletes)

### Antes (Vazamento de dados órfãos)
```javascript
// Exclui usuário mas deixa matrículas e pagamentos sujos
db.run("DELETE FROM users WHERE id = ?", [id]);
```

### Depois (Exclusão consistente ou CASCADE)
```javascript
// Exclui registros filhos em uma transação antes de deletar o pai
db.serialize(() => {
    db.run("BEGIN TRANSACTION");
    db.run("DELETE FROM enrollments WHERE user_id = ?", [id]);
    db.run("DELETE FROM users WHERE id = ?", [id]);
    db.run("COMMIT");
});
```

---

## 9. Eliminação de Código Duplicado (Deduplicação)

### Antes (Lógica idêntica repetida em várias rotas)
```python
# routes.py
if task.due_date and task.due_date < datetime.utcnow() and task.status != 'done':
    task_data['overdue'] = True
```

### Depois (Encapsulado no Model ou Helper)
```python
# models.py (Task Class)
@property
def is_overdue(self):
    if self.due_date and self.status not in ['done', 'cancelled']:
        return self.due_date < datetime.now(timezone.utc)
    return False
```
