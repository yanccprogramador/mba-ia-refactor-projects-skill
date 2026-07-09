# ARCHITECTURE AUDIT REPORT

**Project:** task-manager-api  
**Stack:** Python + Flask 3.0.0 + SQLAlchemy 2.x (via Flask-SQLAlchemy)  
**Files:** 8 analisados | ~580 linhas de código  

## Summary
**CRITICAL:** 0 | **HIGH:** 3 | **MEDIUM:** 3 | **LOW:** 0

---

## Findings

### [HIGH] Algoritmo de Hashing de Senha Vulnerável (MD5)
- **File:** `models/user.py`:27-32
- **Description:** A API armazena e valida as senhas dos usuários utilizando o algoritmo de hashing MD5 (`hashlib.md5`).
- **Impact:** MD5 é criptograficamente quebrado. Um atacante com acesso de leitura ao banco de dados consegue reverter os hashes de senha quase instantaneamente usando rainbow tables ou força bruta.
- **Recommendation:** Substituir MD5 por um algoritmo de derivação seguro como PBKDF2 (padrão do `werkzeug.security.generate_password_hash`) ou Bcrypt.

### [HIGH] Vazamento do Hash de Senha na Resposta JSON (Information Disclosure)
- **File:** `models/user.py`:16-25
- **Description:** O método `to_dict()` do modelo `User` inclui o campo `'password'` (contendo o hash MD5) na serialização padrão do objeto.
- **Impact:** Expõe o hash de segurança da senha de todos os usuários a qualquer requisição que liste ou exiba os dados dos usuários na API.
- **Recommendation:** Remover o campo `'password'` do dicionário retornado pelo método `to_dict()`.

### [HIGH] Uso de APIs Depreciadas e Obsoletas (SQLAlchemy 2.0 e Python 3.12)
- **File:** `routes/task_routes.py` (vários locais) e `models/user.py`:14
- **Description:** O projeto faz uso generalizado de `Model.query.get(id)` que foi descontinuado no SQLAlchemy 2.0. Também usa `datetime.utcnow()` que foi marcado como obsoleto no Python 3.12.
- **Impact:** Quebra de compatibilidade futura ao atualizar dependências de framework ou versão do interpretador Python.
- **Recommendation:** Substituir `Model.query.get(id)` por `db.session.get(Model, id)`. Substituir `datetime.utcnow()` por `datetime.now(timezone.utc)` importando `from datetime import timezone`.

### [MEDIUM] Gargalo de Performance por N+1 Queries
- **File:** `routes/task_routes.py`:16-59
- **Description:** No endpoint `GET /tasks`, para cada tarefa retornada, o código faz uma consulta SQL para obter o nome do usuário (`User.query.get`) e outra para a categoria (`Category.query.get`).
- **Impact:** Se houver 100 tarefas cadastradas, o Flask executará 201 queries separadas no SQLite, degradando gravemente a performance sob carga.
- **Recommendation:** Utilizar a opção de carregamento adiantado (`joinedload`) do SQLAlchemy na consulta original: `db.select(Task).options(joinedload(Task.user), joinedload(Task.category))`.

### [MEDIUM] Duplicação de Código (Regra Overdue)
- **File:** `routes/task_routes.py`:30-39, 71-80, 283-287 e `models/task.py`:50-60
- **Description:** A lógica para verificar se uma tarefa está atrasada (verificação de `due_date` menor que data atual e status diferente de concluído/cancelado) está replicada em quatro locais distintos.
- **Impact:** Dificulta a manutenção e evolução do código. Se a regra de atraso mudar, é necessário alterar múltiplos pontos com alto risco de inconsistência.
- **Recommendation:** Eliminar os blocos repetidos das rotas e centralizar a chamada no método `task.is_overdue()` do próprio modelo `Task`.

### [MEDIUM] Tratamento de Erros Descentralizado e Repetitivo
- **File:** `routes/task_routes.py` e `routes/user_routes.py`
- **Description:** Uso excessivo de blocos `try-except` individuais em cada rota, capturando exceções genéricas e retornando respostas de erro genéricas sem registrar a exceção real.
- **Impact:** Código poluído e poluição visual. Dificulta a padronização das respostas de erro da API.
- **Recommendation:** Implementar um manipulador global de exceções via `@app.errorhandler` no Flask, simplificando os controladores e rotas.

---

```
Total: 6 findings
```
