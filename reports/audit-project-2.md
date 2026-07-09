# ARCHITECTURE AUDIT REPORT

**Project:** ecommerce-api-legacy  
**Stack:** Node.js + Express 4.x  
**Files:** 3 analisados | ~183 linhas de código  

## Summary
**CRITICAL:** 2 | **HIGH:** 2 | **MEDIUM:** 2 | **LOW:** 0

---

## Findings

### [CRITICAL] Estado Mutável em Memória para Dados Críticos
- **File:** `src/utils.js`:9-10
- **Description:** Uso de variáveis globais mutáveis na memória (`globalCache` e `totalRevenue`) para guardar estado de negócio.
- **Impact:** Em ambientes distribuídos com múltiplas instâncias de servidores (load balancer) ou reinicialização do processo Node.js, os dados do cache e faturamento são perdidos ou ficam inconsistentes entre usuários.
- **Recommendation:** Armazenar dados financeiros no banco de dados e usar bancos de chave-valor externos (como Redis) para caches. No MVC, persistir os pagamentos e usar queries de agregação do SQLite.

### [CRITICAL] Violação de Integridade Referencial na Exclusão (Dados Órfãos)
- **File:** `src/AppManager.js`:131-137
- **Description:** A remoção de usuários via endpoint `/api/users/:id` deleta o registro na tabela `users` mas não limpa as matrículas (`enrollments`) e pagamentos (`payments`) vinculados ao ID deletado.
- **Impact:** Causa vazamento de dados, inconsistência referencial no banco de dados (chaves estrangeiras inválidas) e falhas nas rotas que tentam buscar informações do usuário a partir das tabelas filhas.
- **Recommendation:** Implementar restrições de chave estrangeira com `ON DELETE CASCADE` ou deletar de forma consistente os registros dependentes nas tabelas filhas antes de remover o usuário em uma transação do banco.

### [HIGH] Criptografia de Senha Customizada Insegura (badCrypto)
- **File:** `src/utils.js`:17-23
- **Description:** A função `badCrypto` utiliza um loop de 10.000 iterações convertendo a senha para representação Base64 (codificação, não criptografia) e pegando fatias da string.
- **Impact:** Ataques de força bruta instantâneos ou colisões simples de senha. Facilita o vazamento total de senhas de usuários em caso de comprometimento do banco.
- **Recommendation:** Utilizar a biblioteca nativa `crypto` do Node.js com algoritmos de derivação de chaves seguros (como `pbkdf2` ou `scrypt`), ou pacotes comprovados de mercado como `bcryptjs`.

### [HIGH] Segredos de API e Credenciais Expostas (Hardcoded Secrets)
- **File:** `src/utils.js`:1-7
- **Description:** Chaves de Gateway de Pagamento, credenciais de SMTP e dados de conexão com banco de dados estão escritos no código fonte em formato estático.
- **Impact:** Vazamento das chaves de produção ao commitar o código no repositório. Permite desvio de pagamentos ou envio de e-mails falsificados.
- **Recommendation:** Configurar e ler estes dados a partir de variáveis de ambiente usando arquivos `.env` gerenciados pela biblioteca `dotenv`.

### [MEDIUM] Callback Hell e Gargalo N+1 nas Consultas
- **File:** `src/AppManager.js`:80-129
- **Description:** O endpoint de relatório financeiro realiza consultas repetitivas de forma aninhada. Para cada curso, busca matrículas, para cada matrícula, busca usuário e pagamento correspondente.
- **Impact:** Problema grave de N+1 queries. Lentidão exponencial do endpoint conforme o número de matrículas cresce, bloqueando o Event Loop do Node.js.
- **Recommendation:** Consolidar toda a consulta de dados em uma única query SQL usando `LEFT JOIN` entre as tabelas `courses`, `enrollments`, `users` e `payments`.

### [MEDIUM] Classe Deus (God Class) violando SRP
- **File:** `src/AppManager.js`
- **Description:** A classe `AppManager` concentra lógica de banco, tratamento de chamadas Express, regras de negócio (validação de gateway, hashing de senha, log em arquivo e controle de concorrência) de toda a aplicação.
- **Impact:** Código difícil de testar, manter ou escalar. Qualquer alteração em banco ou rotas impacta toda a aplicação.
- **Recommendation:** Refatorar a codebase dividindo a lógica nas pastas clássicas do padrão MVC: `models/`, `controllers/`, `routes/`, `config/` e `middlewares/`.

---

```
Total: 6 findings
```
