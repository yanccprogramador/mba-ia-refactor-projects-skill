================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 4 | LOW: 5

## Findings

### [CRITICAL] God Class
File: src/AppManager.js:4-139
Description: AppManager cria o banco, define o schema, insere seeds, registra as três rotas, executa SQL, processa pagamento e monta as respostas.
Impact: Nenhuma parte pode ser testada ou alterada isoladamente; qualquer mudança afeta o sistema inteiro.
Recommendation: Separar em config/, models/, controllers/, routes/ e middlewares/, com app.js apenas compondo a aplicação.

### [CRITICAL] Unauthenticated Destructive and Administrative Endpoints
File: src/AppManager.js:80-129, 131-137
Description: DELETE /api/users/:id apaga usuários e GET /api/admin/financial-report expõe receita e nomes dos alunos, ambos sem autenticação ou autorização.
Impact: Qualquer cliente que alcance a porta 3000 pode apagar usuários e ler os dados financeiros.
Recommendation: Middleware de autorização de admin nas duas rotas, com token vindo de variável de ambiente.

### [CRITICAL] Hardcoded Credentials
File: src/utils.js:1-7; src/AppManager.js:18
Description: Senha de banco, chave live do gateway de pagamento e usuário SMTP fixos no código. O usuário seed tem a senha "123" em texto puro.
Impact: Quem lê o repositório obtém as credenciais; rotacionar exige alterar código.
Recommendation: Ler de variáveis de ambiente, criar .env.example e rotacionar a chave já versionada, se for real.

### [CRITICAL] Sensitive Data Exposure
File: src/AppManager.js:45
Description: O checkout grava no console o número completo do cartão e a chave do gateway.
Impact: Dados de pagamento e a chave ficam em qualquer coletor de logs, em violação ao PCI DSS.
Recommendation: Remover o log ou registrar somente os 4 últimos dígitos; nunca registrar a chave.

### [HIGH] Weak Password Hashing
File: src/utils.js:17-23; src/AppManager.js:18, 68
Description: badCrypto repete os 2 primeiros caracteres do Base64 da senha e corta em 10. Não há salt nem função de hash. Sem "pwd", a senha vira "123456". O seed grava a senha em texto puro.
Impact: Senhas diferentes que começam igual geram o mesmo valor; o resultado não protege a senha.
Recommendation: crypto.scrypt ou bcrypt com salt, inclusive no seed; exigir senha ao criar usuário.

### [HIGH] Broken Authentication
File: src/AppManager.js:40, 66-75
Description: Quando o e-mail já existe, o checkout usa a conta encontrada sem verificar a senha.
Impact: Quem conhece o e-mail de um aluno cria matrículas e pagamentos em nome dele.
Recommendation: Verificar a senha contra o hash antes de matricular usuário existente. Isso muda o comportamento do endpoint e precisa ser uma decisão explícita na Fase 3.

### [HIGH] Fat Routes
File: src/AppManager.js:28-78, 80-129
Description: Os handlers concentram validação, SQL, regra de pagamento, matrícula, auditoria, agregação e resposta em callbacks aninhados.
Impact: Impede teste isolado e viola MVC/SRP.
Recommendation: Rotas finas, controllers para orquestrar e models para persistir, com async/await.

### [HIGH] Mutable Global State
File: src/utils.js:9-15, 25; src/AppManager.js:59
Description: globalCache cresce a cada checkout e nunca é lido nem expirado. totalRevenue é uma variável global exportada por valor.
Impact: Memória sem limite, estado perdido no restart e divergente entre instâncias.
Recommendation: Remover ambos; se o cache for necessário, encapsular em serviço com expiração.

### [HIGH] Tight Coupling / Missing Dependency Injection
File: src/AppManager.js:5-8; src/app.js:8-10
Description: A conexão SQLite ':memory:' é criada dentro do construtor, sem possibilidade de substituição.
Impact: Não há como injetar banco de teste nem configurar o caminho por ambiente.
Recommendation: Criar a conexão em módulo próprio e injetá-la nos models.

### [MEDIUM] N+1 Queries
File: src/AppManager.js:83-127
Description: Uma query de matrículas por curso e, para cada matrícula, uma de usuário e outra de pagamento, coordenadas por contadores manuais.
Impact: O número de queries cresce com os dados e a ordem dos cursos no relatório depende de qual callback termina primeiro.
Recommendation: Uma query com LEFT JOIN entre courses, enrollments, users e payments, agrupada em memória.

### [MEDIUM] Missing Centralized Error Handling
File: src/AppManager.js:38, 41, 51, 55, 57-61, 92-93, 104-106, 133-135
Description: Erros são tratados caso a caso ou ignorados. Erro de banco na busca do curso vira 404; o erro da auditoria é descartado; o DELETE responde sucesso mesmo com erro ou ID inexistente. No relatório, um erro em enrollments deixa a variável indefinida e a linha 93 lança exceção.
Impact: Falhas passam por sucesso, podem derrubar o processo ou deixar a requisição sem resposta correta.
Recommendation: Middleware de erro central e acesso ao banco com Promises que propaguem as falhas.

### [MEDIUM] Missing Input Validation
File: src/AppManager.js:29-35, 46, 68, 132
Description: Só há checagem de presença; tipos e formatos não são validados. "card" numérico faz cc.startsWith lançar TypeError dentro de um callback; "pwd" numérico faz o mesmo em Buffer.from para usuário novo.
Impact: Uma única requisição anônima derruba o processo e, como o banco é em memória, apaga todos os dados.
Recommendation: Validar tipos e formatos de usr, eml, pwd, c_id, card e id antes de acessar o banco.

### [MEDIUM] Referential Integrity Violation / Missing Transaction
File: src/AppManager.js:12-16, 50-63, 69-71, 133-135
Description: Não há chaves estrangeiras nem UNIQUE em users.email. O DELETE mantém matrículas e pagamentos órfãos, como a própria resposta admite. O checkout não usa transação, e o usuário novo é criado antes de o cartão ser recusado.
Impact: Dados parciais ou órfãos; o relatório passa a mostrar alunos como "Unknown".
Recommendation: Transação no checkout, constraints no schema e tratamento dos registros filhos na exclusão.

### [LOW] Poor Naming
File: src/AppManager.js:29-33, 52, 89
Description: Variáveis u, e, p, cid, cc, c e enrId para entidades de domínio.
Impact: Leitura e revisão mais difíceis.
Recommendation: Nomes descritivos internamente, mantendo os campos do payload HTTP.

### [LOW] Magic Numbers and Strings
File: src/AppManager.js:46, 48, 68, 108; src/utils.js:19, 22
Description: Prefixo de cartão "4", status "PAID"/"DENIED", senha padrão "123456" e os valores 10000 e 10 sem constante nomeada.
Impact: Regras de negócio escondidas e fáceis de divergir.
Recommendation: Constantes nomeadas em config ou no módulo de domínio.

### [LOW] Unused Code and Debug Leftovers
File: src/AppManager.js:2; src/utils.js:2-3, 5, 10, 13
Description: totalRevenue é importado e não usado; dbUser, dbPass e smtpUser não são usados; há log de depuração no cache.
Impact: Ruído e superfície desnecessária de exposição.
Recommendation: Remover o código não usado.

### [LOW] Inconsistent Response Shape
File: src/AppManager.js:35, 38, 41, 48, 51, 55, 60, 70, 84, 87, 135
Description: Erros e a exclusão retornam texto puro; checkout e relatório retornam JSON.
Impact: O cliente precisa tratar formatos diferentes.
Recommendation: Centralizar a montagem das respostas, preservando o formato atual para não quebrar o contrato.

### [LOW] Deprecated Transitive Dependencies
File: package-lock.json:1569-1573 (prebuild-install); outras entradas marcadas "deprecated"
Description: O lockfile marca pacotes transitivos como obsoletos, entre eles prebuild-install, glob, tar, inflight, rimraf e npmlog. Nenhuma API deprecated foi encontrada no código da aplicação.
Impact: Pacotes sem manutenção; o próprio lockfile cita vulnerabilidades em versões antigas de glob e tar.
Recommendation: Avaliar a atualização de sqlite3 para uma versão major mais recente ou a troca do driver, e rodar npm audit.

================================
Total: 18 findings
================================
