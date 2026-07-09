# Catálogo de Anti-Patterns e Code Smells

Este catálogo serve como base para identificar falhas arquiteturais, de segurança e de qualidade de código na Fase 2 da skill. Cada achado deve ser classificado de acordo com as diretrizes abaixo.

---

## 1. Severidade: CRITICAL

### [CRITICAL] SQL Injection (Injeção de SQL)
- **Sinal de Detecção:** Uso de concatenação ou interpolação de strings para construir queries SQL brutas que contêm variáveis vindas de parâmetros da requisição (ex: `+ str(id)` ou `'%" + termo + "%'`).
- **Impacto:** Permite que atacantes contornem a lógica da aplicação, acessem dados restritos, alterem registros ou apaguem o banco de dados.

### [CRITICAL] Falha Grave de Separação de Camadas (God Class / God File)
- **Sinal de Detecção:** Um único arquivo ou classe contendo lógica de banco de dados, definição de rotas de rede/HTTP, tratamento de requisições, lógica de negócios complexa e formatação de respostas (ex: `AppManager.js` contendo Express rotas e queries SQL).
- **Impacto:** Impede testes unitários isolados, torna o código acoplado, rígido e extremamente complexo de manter.

### [CRITICAL] Ausência de Autenticação/Autorização em Rotas Destrutivas ou Administrativas
- **Sinal de Detecção:** Rotas que executam ações destrutivas (como apagar tabelas, resetar banco) ou que permitem execução de comandos livres (como rotas `/admin/query` ou `/admin/reset-db`) sem nenhum tipo de middleware de autenticação, token ou checagem de privilégios.
- **Impacto:** Expõe o controle completo dos dados da aplicação para qualquer cliente conectado à internet.

---

## 2. Severidade: HIGH

### [HIGH] Credenciais Confidenciais e Segredos Hardcoded
- **Sinal de Detecção:** Chaves de API, senhas de banco de dados, tokens de gateways de pagamento ou chaves secretas salvas direto no código-fonte como strings (ex: `SECRET_KEY = 'super-secret-key-123'`, `dbPass = "senha_super_secreta"`).
- **Impacto:** Se o repositório for exposto ou compartilhado, atacantes ganham acesso direto aos serviços externos de produção, banco de dados ou sistemas de pagamento.

### [HIGH] Criptografia Fraca / Algoritmos de Hashing Inseguros para Senhas
- **Sinal de Detecção:** Armazenamento de senhas em texto claro ou uso de algoritmos vulneráveis como MD5 (`hashlib.md5`), SHA-1, ou funções de codificação customizadas (como loops em Base64 para "ofuscar" senhas).
- **Impacto:** Senhas expostas em vazamentos de banco de dados podem ser facilmente quebradas via brute-force ou rainbow tables devido à alta taxa de colisões e velocidade de processamento.

### [HIGH] Estado Global Mutável em Memória para Dados Transacionais
- **Sinal de Detecção:** Armazenamento de informações dinâmicas de requisições ou transações de negócio (ex: cache de checkouts, faturamento acumulado, lista de sessões ativas) em variáveis globais em memória da aplicação (ex: `let totalRevenue = 0` ou `globalCache = {}`).
- **Impacto:** Perda de persistência ao reiniciar a aplicação. Quebra de consistência de dados em ambientes escalados horizontalmente (múltiplas instâncias ou servidores).

---

## 3. Severidade: MEDIUM

### [MEDIUM] Gargalo de Performance: Consultas N+1
- **Sinal de Detecção:** Realização de consultas SQL adicionais ao banco de dados dentro de um loop de iteração (ex: buscar pedidos e, para cada pedido, executar uma query adicional para buscar itens, e outra para buscar o produto).
- **Impacto:** Degrada drasticamente o desempenho à medida que o volume de registros cresce. Gera dezenas de conexões concorrentes ineficientes com o banco de dados.

### [MEDIUM] Quebra de Integridade Referencial (Vazamento de Banco)
- **Sinal de Detecção:** Operações de deleção que removem o registro pai (ex: um usuário) sem tratar em cascata ou remover de forma consistente as referências filhas (ex: matrículas, pagamentos, tarefas associadas), gerando chaves estrangeiras inválidas no banco de dados.
- **Impacto:** Banco de dados corrompido com registros órfãos, causando falhas silenciosas em queries de relatórios ou contagens.

### [MEDIUM] Ausência de Tratamento de Erros Centralizado (Exceções Genéricas)
- **Sinal de Detecção:** Ocorrência repetitiva de blocos `try-except` ou `try-catch` em todos os controladores capturando `Exception` genérica e retornando status 500 com a string de erro do sistema de forma duplicada.
- **Impacto:** Dificulta a manutenção do código (violação do DRY), impossibilita a padronização de respostas de erro da API e prejudica o log e monitoramento adequado de erros.

### [MEDIUM] Uso de APIs Depreciadas ou Obsoletas (Deprecated APIs)
- **Sinal de Detecção:**
  - Em Python: Uso de `datetime.utcnow()` (descontinuado a partir do Python 3.12, substituído por `datetime.now(timezone.utc)`).
  - Em SQLAlchemy: Uso de `Model.query.get(id)` ou `session.query(Model).get(id)` (obsoleto no SQLAlchemy 2.0+, substituído por `session.get(Model, id)`).
  - Em Node.js: Métodos de Buffer depreciados como `new Buffer()` ou imports ineficientes de drivers.
- **Impacto:** Incompatibilidade futura de pacotes, poluição dos logs de console com avisos de depreciação e possíveis falhas de execução ao atualizar dependências.

---

## 4. Severidade: LOW

### [LOW] Duplicação de Código (Copy-Paste Code)
- **Sinal de Detecção:** Trechos de lógica de validação ou cálculo copiados e colados em múltiplos arquivos ou endpoints (ex: checagem manual repetida de tarefas vencidas).
- **Impacto:** Aumenta a probabilidade de bugs durante futuras manutenções, pois qualquer alteração na regra exige a modificação manual em todos os locais duplicados.

### [LOW] Falta de Padronização de Nomenclatura e Magic Numbers
- **Sinal de Detecção:** Presença de números fixos sem significado semântico explícito no código (ex: `preco * 0.1` ou `0.05` diretamente em expressões) ou variáveis com nomes não descritivos (ex: `u`, `e`, `p`, `cid`, `cc`).
- **Impacto:** Prejudica a legibilidade e dificulta o entendimento do código por outros desenvolvedores.
