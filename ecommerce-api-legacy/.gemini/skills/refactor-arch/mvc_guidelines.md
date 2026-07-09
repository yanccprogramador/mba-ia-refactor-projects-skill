# Diretrizes de Arquitetura (Padrão MVC Alvo)

Este documento define as regras arquiteturais para as quais os projetos analisados serão refatorados na Fase 3 da skill.

## 1. Responsabilidades das Camadas

### A. Config (`config/`)
- **Responsabilidade:** Centralizar a leitura e definição de parâmetros de configuração e segredos da aplicação.
- **Regras:**
  - Nenhum segredo ou credencial (senhas, tokens, portas, URIs de banco) deve ser hardcoded nos arquivos de código.
  - Carregar valores a partir de variáveis de ambiente (`os.getenv` em Python, `process.env` em Node.js) utilizando um arquivo de apoio `.env`.
  - Exportar um objeto ou módulo estruturado de configuração.

### B. Models (`models/`)
- **Responsabilidade:** Representar as entidades de dados, o esquema do banco de dados e encapsular todo o acesso e operações de persistência de dados.
- **Regras:**
  - Toda query SQL bruta, chamada ORM, ou manipulação de banco de dados deve estar restrita a esta camada.
  - As queries SQL brutas devem OBRIGATORIAMENTE usar parametrização (placeholders como `?` em SQLite) para prevenir injeção de SQL.
  - As funções/métodos de Model devem receber e retornar estruturas de dados simples (dicionários/objetos serializáveis) ou instâncias de modelos bem definidas.
  - Não deve haver lógica de tratamento de requisições HTTP nesta camada (sem acesso a `request`, sem retornos de `jsonify` ou `res.send`).

### C. Controllers (`controllers/`)
- **Responsabilidade:** Concentrar o fluxo de controle, a orquestração de chamadas de negócio e as regras de domínio.
- **Regras:**
  - O Controller recebe a entrada limpa (vinda da rota), valida as regras de negócio de domínio (ex: checagem de estoque, cálculo de descontos, validação de regras fiscais) e chama os Models necessários para persistência ou consulta.
  - Controla o fluxo de respostas chamando as views ou gerando os payloads de retorno.
  - Em Python/Flask ou Node.js/Express, a lógica interna dos endpoints (como a montagem do JSON e status HTTP) deve ser delegada a métodos/funções nos controllers.

### D. Views / Routes (`views/` ou `routes/`)
- **Responsabilidade:** Definir os pontos de entrada de requisições externas (mapeamento de endpoints, métodos HTTP, caminhos).
- **Regras:**
  - Devem ser extremamente finas (thin routes).
  - Extraem os parâmetros da requisição (URL params, Query params, JSON body) e chamam a função correspondente do Controller.
  - Não devem conter lógica de negócio complexa ou manipulações de banco de dados.

### E. Middlewares / Error Handlers (`middlewares/`)
- **Responsabilidade:** interceptar requisições ou gerenciar de forma centralizada os fluxos transversais (autenticação, CORS, tratamento global de erros).
- **Regras:**
  - Criar um middleware ou handler centralizado para capturar exceções não tratadas da aplicação, registrá-las adequadamente no console/log e retornar uma resposta JSON padronizada (geralmente status 500 com mensagem segura), eliminando blocos `try-except` duplicados nos controllers.
