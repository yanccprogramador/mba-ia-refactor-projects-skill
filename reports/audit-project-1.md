# ARCHITECTURE AUDIT REPORT

**Project:** code-smells-project  
**Stack:** Python + Flask 3.1.1  
**Files:** 5 analisados | ~784 linhas de código  

## Summary
**CRITICAL:** 2 | **HIGH:** 1 | **MEDIUM:** 2 | **LOW:** 1

---

## Findings

### [CRITICAL] SQL Injection (Injeção de SQL)
- **File:** `models.py`:28, 48, 57, 110, 127, 280, 291
- **Description:** Concatenção de parâmetros do usuário (como ID de produto, nome, termo de busca, etc.) diretamente em strings SQL brutas enviadas ao SQLite.
- **Impact:** Permite que atacantes contornem o login, acessem, manipulem ou destruam dados confidenciais do banco de dados executando comandos SQL arbitrários.
- **Recommendation:** Refatorar todas as consultas usando placeholders parametrizados `?` suportados pelo driver SQLite.

### [CRITICAL] Ausência de Autenticação em Rotas Administrativas
- **File:** `app.py`:48-78
- **Description:** As rotas `/admin/reset-db` (limpa o banco de dados) e `/admin/query` (executa qualquer consulta SQL crua enviada via JSON) não possuem verificação de autenticação ou chaves de segurança.
- **Impact:** Qualquer pessoa na internet pode deletar o banco de dados ou rodar comandos arbitrários no banco de dados (RCE em nível SQL).
- **Recommendation:** Bloquear ou remover estes endpoints de desenvolvimento em produção, ou adicionar middlewares rígidos de controle de acesso. No escopo MVC, estas lógicas administrativas devem ser desativadas ou adequadamente protegidas.

### [HIGH] Exposição de Informações Confidenciais e Segredos Hardcoded
- **File:** `app.py`:7 e `controllers.py`:289
- **Description:** A chave `SECRET_KEY` está hardcoded em `app.py` e é explicitamente revelada em formato texto claro na rota pública `/health` do controller.
- **Impact:** Compromete totalmente a integridade das sessões, cookies e tokens gerados pelo Flask. Facilita ataques de decodificação e falsificação de privilégios.
- **Recommendation:** Mover a chave para variáveis de ambiente via `.env` e remover a revelação da chave no endpoint `/health`.

### [MEDIUM] Gargalo de Performance: Consultas N+1
- **File:** `models.py`:171-201 (`get_pedidos_usuario`) e 203-233 (`get_todos_pedidos`)
- **Description:** O sistema faz uma query inicial de pedidos e, para cada pedido em loop, executa uma nova query de itens e outra de produtos para resolver o nome do produto.
- **Impact:** O número de conexões/leituras cresce linearmente com a quantidade de dados. Em produção, isso gera lentidão grave e sobrecarga no banco de dados.
- **Recommendation:** Substituir o loop por uma query única combinando as tabelas via `LEFT JOIN`.

### [MEDIUM] Falta de Tratamento de Erros Centralizado
- **File:** `controllers.py` (todo o arquivo)
- **Description:** Praticamente todas as funções de controlador contêm blocos redundantes de `try-except Exception as e` retornando JSON de erro 500.
- **Impact:** Código duplicado, difícil de estender, poluindo os controladores e dificultando a padronização das respostas e do logging da aplicação.
- **Recommendation:** Criar um tratador global de erros com `@app.errorhandler(Exception)` no Flask e remover os tratamentos genéricos duplicados.

### [LOW] Regras de Negócio na Camada Model
- **File:** `models.py`:133-170 (`criar_pedido`) e 235-274 (`relatorio_vendas`)
- **Description:** O model executa regras de negócio como validação de estoque, formatação de relatórios fiscais e envio de logs de simulação de e-mail/SMS.
- **Impact:** Viola a separação de responsabilidades (SOLID SRP). Dificulta testes unitários puros e manutenção arquitetural.
- **Recommendation:** Mover essa lógica de negócios e integrações para a camada de Controller.

---

```
Total: 6 findings
```
