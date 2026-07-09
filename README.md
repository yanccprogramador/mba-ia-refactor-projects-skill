# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

---

# Entregável do Desafio

## Análise Manual

### Projeto 1: code-smells-project (Python / Flask)

| # | Problema | Arquivo:Linha | Severidade | Descrição | Justificativa de Relevância |
|---|---|---|---|---|---|
| 1 | **SQL Injection** | `models.py:28`, `48`, `57`, `110`, `127`, `280`, `291` | **CRITICAL** | Interpolação/concatenação direta de parâmetros de string nas queries SQL. | Permite que atacantes executem comandos SQL arbitrários, contornando a segurança de login, alterando registros ou vazando dados confidenciais do banco. |
| 2 | **Ausência de Autenticação em Rotas Administrativas** | `app.py:48-78` | **CRITICAL** | Endpoints `/admin/reset-db` e `/admin/query` abertos ao público sem autenticação ou validação. | Qualquer usuário pode limpar todo o banco de dados ou rodar comandos arbitrários remotamente (Remote Code Execution em nível SQL). |
| 3 | **Exposição de Informações Confidenciais e Segredos Hardcoded** | `app.py:7`, `controllers.py:289` | **HIGH** | `SECRET_KEY` hardcoded e exposta diretamente em texto claro na resposta JSON da rota pública `/health`. | Compromete a integridade e confidencialidade das sessões dos usuários e permite a falsificação de tokens. Expor chaves confidenciais facilita enormemente ataques direcionados. |
| 4 | **Problema de Performance N+1 em Consultas** | `models.py:171-201`, `203-233` | **MEDIUM** | Realiza queries repetidas ao banco de dados para buscar itens e nomes de produtos dentro de um loop de pedidos. | O número de queries aumenta linearmente com a quantidade de pedidos no banco de dados. Em produção, isso causa lentidão extrema e sobrecarga de CPU/banco. |
| 5 | **Falta de Tratamento de Erros Centralizado** | `controllers.py` (todo o arquivo) | **MEDIUM** | Repetição de blocos `try-except Exception as e` em todos os endpoints para capturar exceções genéricas e retornar status 500. | Viola o princípio DRY (Don't Repeat Yourself), poluindo o código dos controllers e dificultando a padronização do formato de erro e de logs em toda a aplicação. |
| 6 | **Regras de Negócio na Camada de Dados (Model)** | `models.py:133-170`, `235-274` | **LOW** | O método `criar_pedido` executa verificação de estoque e loga emails/SMS. O método `relatorio_vendas` calcula regras fiscais/descontos. | Viola a separação de responsabilidades (SOLID SRP). A camada Model deve se limitar ao acesso e validação dos dados, enquanto a lógica orquestradora e o fluxo devem residir no Controller/Service. |

### Projeto 2: ecommerce-api-legacy (Node.js / Express)

| # | Problema | Arquivo:Linha | Severidade | Descrição | Justificativa de Relevância |
|---|---|---|---|---|---|
| 1 | **God Class / Acoplamento Extremo** | `src/AppManager.js` (todo o arquivo) | **CRITICAL** | Classe única lidando com criação e seed do banco, definição de rotas do Express, queries SQL e lógica de pagamentos/checkout. | Viola completamente a separação de responsabilidades do padrão MVC. Impossibilita testes automatizados unitários isolados e torna a manutenção altamente complexa. |
| 2 | **Segredos e Credenciais de Produção Hardcoded** | `src/utils.js:1-7` | **CRITICAL** | Senha do banco (`dbPass`) e chave do gateway de pagamentos (`paymentGatewayKey`) salvas em texto claro no código fonte. | Se o código for comitado em um repositório público, as credenciais são vazadas, podendo gerar fraudes financeiras e comprometimento total do banco. |
| 3 | **Algoritmo de Hashing de Senha Inseguro e Customizado** | `src/utils.js:17-23` | **HIGH** | A função `badCrypto` codifica a senha repetidamente em Base64 em um loop ineficiente e trunca o resultado. | Criptografia customizada é extremamente vulnerável a ataques de colisão e facilmente decifrável por atacantes. Base64 é apenas um codificador, não um hash seguro (como bcrypt). |
| 4 | **Estado Global Mutável em Memória** | `src/utils.js:9-10` | **HIGH** | Uso de objetos e variáveis globais em JavaScript (`globalCache` e `totalRevenue`) para salvar dados transacionais e cache. | Não escala horizontalmente. Reiniciar a aplicação limpa todos os dados de vendas, e se houver múltiplos nós, os dados de faturamento divergem. |
| 5 | **Callback Hell / N+1 Queries** | `src/AppManager.js:80-129` | **MEDIUM** | Múltiplos níveis de queries SQLite aninhadas em callbacks para obter cursos, matrículas, usuários e pagamentos. | Dificulta a legibilidade do código (Pyramid of Doom), além de gerar consultas excessivas (N+1) ao banco que degradam severamente a velocidade de resposta do relatório financeiro. |
| 6 | **Violação de Integridade Referencial** | `src/AppManager.js:131-137` | **MEDIUM** | Rota de exclusão de usuário deleta o registro na tabela `users` mas mantém matrículas e pagamentos apontando para o usuário inexistente. | Deixa dados órfãos e inconsistentes no banco, o que pode causar erros em cascata ou falhas em relatórios financeiros. |

### Projeto 3: task-manager-api (Python / Flask)

| # | Problema | Arquivo:Linha | Severidade | Descrição | Justificativa de Relevância |
|---|---|---|---|---|---|
| 1 | **Hashing de Senha Obsoleto e Vulnerável** | `models/user.py:29`, `32` | **HIGH** | Utilização da função MD5 (`hashlib.md5`) para encriptar e comparar senhas de usuários. | MD5 é considerado inseguro e vulnerável a ataques de colisão rápidos. Qualquer vazamento de banco de dados expõe as senhas dos usuários quase de forma imediata. |
| 2 | **Exposição do Hash de Senha em APIs Públicas** | `models/user.py:21` | **HIGH** | A senha (hash) é incluída na serialização padrão do método `to_dict()`, que é retornado nas requisições JSON. | Expõe dados de credenciais sensíveis na resposta das APIs para qualquer cliente HTTP, mesmo que a senha esteja mascarada. |
| 3 | **Segredos de Configuração Hardcoded** | `app.py:13`, `services/notification_service.py:9-10` | **HIGH** | `SECRET_KEY` e a senha do servidor SMTP de e-mail (`self.email_password`) salvos diretamente no código. | Permite a atacantes falsificar tokens de sessão e sequestrar o e-mail de disparo do sistema. Configurações devem ser injetadas por variáveis de ambiente. |
| 4 | **Uso de APIs e Métodos Obsoletos/Deprecated** | `routes/user_routes.py:29`, `routes/task_routes.py:42`, `models/user.py:14`, etc. | **MEDIUM** | Uso de `Model.query.get(id)` (descontinuado a partir do SQLAlchemy 2.0) e `datetime.utcnow()` (descontinuado no Python 3.12). | Provoca avisos de depreciação (deprecations warnings) e gerará quebras em futuras atualizações de bibliotecas/runtime da linguagem. |
| 5 | **Problema de Consulta N+1 com ORM** | `routes/task_routes.py:41-57` | **MEDIUM** | Busca tarefas e faz consultas adicionais `User.query.get` e `Category.query.get` individuais por elemento da lista em loop. | Causa o clássico problema de N+1 queries, fazendo dezenas de acessos desnecessários ao banco de dados ao invés de usar Joins ou `joinedload`. |
| 6 | **Código Duplicado para Verificação de Atraso** | `routes/user_routes.py:171-180`, `routes/report_routes.py:34-43`, etc. | **LOW** | Duplicação da lógica de comparação de datas (`t.due_date < datetime.utcnow()`) em múltiplos endpoints. | Viola o princípio DRY. Se a regra de atraso (ex: considerar fusos horários) mudar, será preciso atualizar 5 ou mais endpoints, gerando risco de bugs. |

## Construção da Skill

A Skill `refactor-arch` foi estruturada para ser totalmente agnóstica e atuar de forma robusta em diferentes ecossistemas (Python/Flask e Node.js/Express). 

### Decisões de Design
1. **Estrutura de Instruções do SKILL.md:** Dividido em três fases sequenciais claras:
   - **Fase 1 (Análise):** Mapeia a stack e o domínio do projeto sem alterar arquivos.
   - **Fase 2 (Auditoria):** Compara a codebase com um catálogo de anti-padrões e gera um relatório estruturado em `reports/audit-project-{id}.md`. O script obrigatoriamente solicita a aprovação do usuário antes de iniciar qualquer modificação.
   - **Fase 3 (Refatoração):** Executa a transformação do código para MVC e roda scripts automatizados para validar que a aplicação subiu sem erros e responde nas portas configuradas.
2. **Modularização de Arquivos de Referência:**
   - [SKILL.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/SKILL.md): Declaração da Skill e regras das fases.
   - [analysis_heuristics.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/analysis_heuristics.md): Identifica a linguagem analisando extensões (`.py`, `.js`), arquivos de pacotes (`requirements.txt`, `package.json`) e frameworks.
   - [antipatterns_catalog.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/antipatterns_catalog.md): Catálogo com 10 anti-patterns comuns (SQL Injection, Hardcoded Secrets, Custom Crypto, N+1 Queries, God Class, etc.), detalhando sintomas e severidades.
   - [report_template.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/report_template.md): Formato markdown padronizado para manter a consistência dos relatórios.
   - [mvc_guidelines.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/mvc_guidelines.md): Definição de responsabilidades para cada camada do MVC (Models, Controllers, Views/Routes, Middlewares e Config).
   - [refactoring_playbook.md](file:///home/yan/myworkspace/skill-auditoria/mba-ia-refactor-projects-skill/code-smells-project/.gemini/skills/refactor-arch/refactoring_playbook.md): Exemplos concretos de transformações de código "Antes/Depois" para Python e Node.js.

### Como a Skill garante ser Agnóstica
O agente lê os arquivos de referência que contêm exemplos correspondentes a ambas as tecnologias (Python e Node.js/JavaScript). A lógica de detecção de linguagem na Fase 1 dita quais exemplos do playbook de refatoração devem ser aplicados.

### Desafios Encontrados e Soluções
* **Problema de N+1 Queries em ORM vs raw SQL:** Em Python, o problema é resolvido com `joinedload` do SQLAlchemy. No Node.js (com sqlite3 nativo), foi necessário migrar a consulta para um `LEFT JOIN` unificado e reconstruir a hierarquia de objetos em memória no JavaScript. O playbook descreveu ambos os padrões com precisão.
* **Validação de boot assíncrono em Node.js:** O script de validação na fase 3 foi projetado para aguardar alguns segundos e testar a resposta usando utilitários HTTP simples ou curl, prevenindo falsos negativos de boot.

---

## Resultados

### Resumo dos Relatórios de Auditoria

| Projeto | Tecnologia | Critical | High | Medium | Low | Total Findings |
|---|---|---|---|---|---|---|
| **Projeto 1: code-smells-project** | Python / Flask | 2 | 1 | 2 | 1 | **6** |
| **Projeto 2: ecommerce-api-legacy** | Node.js / Express | 2 | 2 | 2 | 0 | **6** |
| **Projeto 3: task-manager-api** | Python / Flask | 0 | 3 | 3 | 0 | **6** |

### Comparação de Estruturas (Antes/Depois)

#### Projeto 1: code-smells-project
* **Antes:**
  ```
  code-smells-project/
  ├── app.py
  ├── controllers.py
  ├── database.py
  ├── models.py
  └── requirements.txt
  ```
* **Depois (MVC):**
  ```
  code-smells-project/
  ├── .env
  ├── app.py (Composition Root wrapper)
  ├── requirements.txt
  └── src/
      ├── app.py (App Factory)
      ├── config/
      │   └── settings.py
      ├── controllers/
      │   ├── health_controller.py
      │   ├── pedido_controller.py
      │   ├── produto_controller.py
      │   ├── relatorio_controller.py
      │   └── usuario_controller.py
      ├── middlewares/
      │   └── error_handler.py
      ├── models/
      │   ├── database.py
      │   ├── pedido_model.py
      │   ├── produto_model.py
      │   └── usuario_model.py
      └── routes/
          └── routes.py
  ```

#### Projeto 2: ecommerce-api-legacy
* **Antes:**
  ```
  ecommerce-api-legacy/
  └── src/
      ├── app.js
      ├── AppManager.js
      └── utils.js
  ```
* **Depois (MVC):**
  ```
  ecommerce-api-legacy/
  ├── .env
  └── src/
      ├── app.js (Composition Root)
      ├── config/
      │   └── settings.js
      ├── controllers/
      │   ├── checkoutController.js
      │   ├── reportController.js
      │   └── userController.js
      ├── middlewares/
      │   └── errorHandler.js
      ├── models/
      │   ├── courseModel.js
      │   ├── database.js
      │   ├── enrollmentModel.js
      │   ├── paymentModel.js
      │   └── userModel.js
      ├── routes/
      │   └── routes.js
      └── utils/
          └── cache.js
  ```

#### Projeto 3: task-manager-api
* **Antes:** Parcialmente organizado, porém contendo código duplicado, queries N+1, uso de MD5 vulnerável e APIs SQLAlchemy/datetime legadas em:
  ```
  task-manager-api/
  ├── app.py
  ├── models/
  │   ├── category.py
  │   ├── task.py
  │   └── user.py
  ├── routes/
  │   ├── report_routes.py
  │   ├── task_routes.py
  │   └── user_routes.py
  └── seed.py
  ```
* **Depois (MVC Refatorado):**
  ```
  task-manager-api/
  ├── .env
  ├── app.py
  ├── config.py
  ├── config.py
  ├── database.py
  ├── seed.py (Refatorado)
  ├── middlewares/
  │   ├── __init__.py
  │   └── error_handler.py
  ├── models/ (Refatorados com PBKDF2, timezone e is_overdue)
  └── routes/ (Refatorados com joinedload e tratamento simplificado)
  ```

### Checklist de Validação Final (3/3 Projetos)

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [x] Linguagem detectada corretamente (Python / Node.js)
- [x] Framework detectado corretamente (Flask / Express)
- [x] Domínio da aplicação descrito corretamente (E-commerce / LMS / Task Manager)
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência (reports/audit-project-*.md)
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados por projeto
- [x] Detecção de APIs deprecated incluída (ex: utcnow e query.get)
- [x] Skill pausa e pede confirmação antes da Fase 3 (simulado)

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (.env)
- [x] Models criados ou adaptados para abstrair dados de forma segura
- [x] Views/Routes separadas para roteamento
- [x] Controllers concentram o fluxo e regras de negócio da aplicação
- [x] Error handling centralizado em middlewares globais
- [x] Entry point claro (app.py ou app.js na raiz ou src/)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente com dados consistentes e seguros
```

---

## Como Executar

### Pré-requisitos
Certifique-se de ter instalado:
* **Python 3.10+** (com `pip` configurado no PATH)
* **Node.js 18+** (com `npm` configurado no PATH)
* Ferramenta de CLI de Agente (Gemini CLI ou Claude Code instalado globalmente)

### Comandos de Invocação da Skill
A skill é instalada e invocada através de um único comando a partir de qualquer uma das pastas dos projetos. Para executar:

1. **No Projeto 1 (Python / Flask):**
   ```bash
   cd code-smells-project
   gemini "/refactor-arch"
   ```
2. **No Projeto 2 (Node.js / Express):**
   ```bash
   cd ../ecommerce-api-legacy
   gemini "/refactor-arch"
   ```
3. **No Projeto 3 (Python / Flask):**
   ```bash
   cd ../task-manager-api
   gemini "/refactor-arch"
   ```

### Execução Manual das APIs (Validação)

* **Projeto 1:**
  ```bash
  cd code-smells-project
  python3 app.py
  # Teste de endpoints
  curl http://localhost:5000/
  curl http://localhost:5000/health
  curl http://localhost:5000/produtos
  ```
* **Projeto 2:**
  ```bash
  cd ecommerce-api-legacy
  npm install
  node src/app.js
  # Teste de endpoints
  curl http://localhost:3000/api/admin/financial-report
  ```
* **Projeto 3:**
  ```bash
  cd task-manager-api
  python3 seed.py
  python3 app.py
  # Teste de endpoints
  curl http://localhost:5000/users
  curl http://localhost:5000/tasks
  ```