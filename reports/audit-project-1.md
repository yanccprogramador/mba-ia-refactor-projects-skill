================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 5 | HIGH: 5 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] SQL Injection
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155-166, 174, 188, 192, 220, 224, 279-281, 289-297
Description: SQL montado por concatenação em quase todas as queries. Há entrada direta do cliente em login (email, senha), cadastro de usuário, criação e edição de produto, busca (q, categoria) e itens de pedido (produto_id).
Impact: POST /login com email "' OR 1=1 --" e qualquer senha autentica sem credencial. A busca e os cadastros permitem ler ou alterar dados. Um nome com apóstrofo já quebra o INSERT.
Recommendation: Queries parametrizadas (placeholders "?") em todos os models, inclusive onde o valor hoje é int.

### [CRITICAL] Unauthenticated Destructive Endpoints
File: app.py:47-57, 59-78
Description: /admin/reset-db apaga as quatro tabelas e /admin/query executa o SQL que vier no corpo, ambos sem autenticação.
Impact: Qualquer cliente que alcance a porta 5000 (bind em 0.0.0.0) extrai ou destrói toda a base.
Recommendation: Remover /admin/query ou protegê-lo com autorização de admin; proteger /admin/reset-db com token vindo de variável de ambiente.

### [CRITICAL] Hardcoded Credentials
File: app.py:7; controllers.py:289; database.py:76-78
Description: SECRET_KEY "minha-chave-super-secreta-123" fixa no código e repetida no health check. Usuários seed, inclusive o admin, com senhas fracas no fonte.
Impact: Quem lê o repositório conhece a chave e a senha do admin; rotacionar exige alterar código.
Recommendation: Mover para variáveis de ambiente, criar .env.example e não duplicar o valor.

### [CRITICAL] Sensitive Data Exposure
File: models.py:83, 99; controllers.py:287-289
Description: GET /usuarios e GET /usuarios/<id> devolvem o campo senha em texto puro. GET /health devolve secret_key, db_path e a flag debug.
Impact: Vazamento de todas as credenciais por uma única requisição anônima.
Recommendation: Remover senha da serialização e secret_key, db_path e debug do health.

### [CRITICAL] God File
File: models.py:1-314
Description: Um único arquivo concentra quatro domínios (produtos, usuários, pedidos, relatórios), SQL, autenticação, regra de estoque, cálculo de desconto e serialização. app.py:47-78 também executa SQL dentro do registro de rotas.
Impact: Sem separação de responsabilidades; qualquer mudança afeta um arquivo compartilhado por todo o sistema e nada é testável isoladamente.
Recommendation: Separar um model por entidade, mover regras para controllers e criar routes, config e middlewares.

### [HIGH] Weak Password Hashing
File: models.py:105-111, 122-129; database.py:75-83
Description: Senhas gravadas e comparadas em texto puro.
Impact: Qualquer leitura da base expõe todas as senhas.
Recommendation: werkzeug.security.generate_password_hash e check_password_hash, inclusive no seed. Um loja.db já existente precisa ser migrado ou recriado.

### [HIGH] Missing Authentication and Authorization
File: app.py:9, 11-30; controllers.py:167-186, 195
Description: O login não emite token nem sessão e nenhuma rota verifica identidade. Listar usuários e pedidos, alterar produtos, mudar status e ver faturamento são públicos; o pedido aceita o usuario_id enviado pelo cliente. CORS está liberado para qualquer origem.
Impact: Qualquer cliente age como qualquer usuário.
Recommendation: Login deve emitir token assinado. Middleware de autenticação e autorização ativo por padrão nas rotas de escrita e de dados sensíveis (`PUT /produtos/<id>`, `GET /pedidos`, listagem de usuários). CORS restrito por configuração.

### [HIGH] Debug Mode Exposed
File: app.py:8, 88
Description: DEBUG=True e app.run(debug=True) com host="0.0.0.0".
Impact: O debugger do Werkzeug fica acessível na rede; protegido só por PIN, permite execução de código, além de expor stack traces.
Recommendation: Ler DEBUG, HOST e PORT do ambiente, com debug desligado por padrão.

### [HIGH] Fat Controllers
File: controllers.py:24-96, 188-220, 264-292
Description: Handlers acumulam validação extensa, regra de negócio, notificações simuladas e formatação; health_check executa SQL direto.
Impact: Viola MVC e SRP e impede teste sem contexto HTTP e banco.
Recommendation: Extrair validadores e serviços de notificação; levar o SQL do health para um model.

### [HIGH] Mutable Global State and Tight Coupling
File: database.py:4-10
Description: Conexão SQLite única e global, com check_same_thread=False, compartilhada entre requisições; caminho do banco fixo; get_db também cria schema e seed.
Impact: Requisições concorrentes dividem a mesma transação (o commit de uma confirma escritas parciais de outra) e não dá para trocar o banco em teste.
Recommendation: Conexão por requisição (flask.g), caminho por configuração e inicialização de schema separada.

### [MEDIUM] Missing Input Validation
File: controllers.py:43-54, 87-90, 118-121, 146-160, 167-171, 195-203, 237-245; app.py:61-62; models.py:139-146
Description: Tipos não são validados (preco em texto ou preco_min inválido geram 500; corpo ausente em login e status também). quantidade negativa é aceita, e itens repetidos são checados um a um contra o mesmo estoque. A edição de produto não valida categoria nem tamanho do nome. E-mail pode se repetir. Status de pedido inexistente responde 200.
Impact: Quantidade negativa gera total negativo e aumenta o estoque; itens repetidos podem deixar o estoque negativo.
Recommendation: Validadores únicos para criação e edição, quantidade inteira positiva, estoque somado por produto, respostas 400 e 404.

### [MEDIUM] Referential Integrity and Atomicity
File: models.py:65-70, 133-169; database.py:36-53
Description: Excluir produto não trata itens_pedido; não há foreign keys; a criação de pedido não tem rollback em caso de falha no meio; o usuario_id não é verificado.
Impact: Registros órfãos e pedidos parciais que o próximo commit grava.
Recommendation: Foreign keys, transação explícita com rollback e política definida para exclusão de produto já vendido.

### [MEDIUM] N+1 Queries
File: models.py:187-199, 219-231; também 139-166
Description: Para cada pedido consulta os itens e, para cada item, o nome do produto.
Impact: O número de queries cresce com pedidos x itens.
Recommendation: JOIN único entre pedidos, itens_pedido e produtos, agrupando em memória.

### [MEDIUM] Missing Centralized Error Handling
File: controllers.py:10-12, 21-22, 60-62, 95-96, 218-220, 291-292 (padrão repetido em todos os handlers); app.py:77-78
Description: try/except Exception em cada handler, devolvendo str(e) ao cliente.
Impact: Duplicação, mensagens internas de SQL expostas e erros de cliente transformados em 500.
Recommendation: Error handler central com mensagem genérica para 500 e log do detalhe.

### [LOW] Magic Numbers and Hardcoded Domain Values
File: models.py:257-262; controllers.py:47-52, 242; app.py:88
Description: Faixas de desconto, limites de nome, categorias, status e porta escritos direto no código.
Impact: Regras difíceis de localizar e de alterar com consistência.
Recommendation: Constantes nomeadas em config.

### [LOW] Code Duplication
File: models.py:12-21, 31-40, 304-313, 178-200, 211-232; controllers.py:30-46, 72-90
Description: Serialização de produto repetida três vezes, montagem de pedido duas, validação de produto duas.
Impact: Correções precisam ser replicadas e já divergiram entre criação e edição.
Recommendation: Funções únicas de serialização e validação.

### [LOW] Debug Leftovers and Unused Imports
File: controllers.py:8, 11, 57, 106, 161, 179-182, 208-210, 248-250; app.py:56, 83-86; models.py:2; database.py:2
Description: print como log, incluindo e-mails de usuários; import sqlite3 e import os sem uso.
Impact: Ruído, dados pessoais no console e nenhum nível de log.
Recommendation: Usar logging e remover os imports.

### [LOW] Inconsistent Response Shape
File: controllers.py:12, 18-20, 29, 70, 142, 292
Description: Alguns erros trazem "sucesso": false, outros só "erro"; o health usa "detalhes".
Impact: O cliente precisa tratar formatos diferentes.
Recommendation: Padronizar no error handler, preservando as chaves que já existem.

## Notes
- Deprecated APIs: nenhuma identificada nos 4 arquivos.
- Análise estática: a aplicação não foi executada nesta etapa.

================================
Total: 18 findings
================================
