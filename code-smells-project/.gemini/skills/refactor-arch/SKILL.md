---
name: refactor-arch
description: Analisa, audita e refatora codebases para o padrão MVC de forma agnóstica de tecnologia.
version: 1.0.0
tags:
  - refactoring
  - mvc
  - architecture
  - audit
---

# Skill de Auditoria e Refatoração Arquitetural (`refactor-arch`)

Esta skill automatiza a análise, auditoria de segurança/arquitetura e refatoração de projetos de backend para o padrão de arquitetura Model-View-Controller (MVC).

## Instruções de Execução

Quando esta skill for invocada (ex: `/refactor-arch`), você deve executar as três fases sequencialmente:

### FASE 1: PROJECT ANALYSIS
1. Detectar a stack tecnológica (Linguagem, Framework, Gerenciadores de Dependência).
2. Identificar o domínio do projeto e mapear a arquitetura atual (arquivos de origem, tabelas do banco de dados).
3. Utilizar as diretrizes em `analysis_heuristics.md` para guiar a detecção.
4. Imprimir na saída do terminal um resumo exatamente com a seguinte estrutura:
   ```
   ================================
   PHASE 1: PROJECT ANALYSIS
   ================================
   Language:      <Linguagem>
   Framework:     <Framework e Versão>
   Dependencies:  <Dependências principais de interesse>
   Domain:        <Domínio da API/Aplicação>
   Architecture:  <Descrição da arquitetura atual e arquivos analisados>
   Source files:  <Quantidade de arquivos analisados>
   DB tables:     <Tabelas encontradas no banco de dados>
   ================================
   ```

### FASE 2: ARCHITECTURE AUDIT REPORT
1. Analisar detalhadamente todos os arquivos fonte em busca de problemas listados no arquivo `antipatterns_catalog.md` (no mínimo 8 anti-patterns cobertos).
2. Identificar e documentar cada achado com arquivo e linha exatos, classificados pelas severidades: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.
3. Incluir detecção de APIs deprecated e APIs obsoletas.
4. Gerar um relatório formatado conforme o arquivo `report_template.md`.
5. Apresentar os achados no terminal ordenados por severidade decrescente (`CRITICAL` -> `HIGH` -> `MEDIUM` -> `LOW`), mostrando um sumário e detalhes dos findings.
6. **PAUSAR** a execução e perguntar ao usuário:
   ```
   Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
   >
   ```
7. Não modificar nenhum arquivo de código-fonte antes de receber a confirmação afirmativa (`y` ou `yes`). Se o usuário responder `n` ou `no`, aborte.

### FASE 3: REFACTORING & VALIDATION
1. Refatorar a estrutura do projeto seguindo as regras de MVC descritas em `mvc_guidelines.md` e os padrões de transformação descritos no `refactoring_playbook.md`.
2. Criar a estrutura final de diretórios MVC:
   - Configurações centralizadas em `config/` (extraindo todas as chaves e segredos anteriormente hardcoded para carregar do ambiente via `.env`).
   - Models em `models/` (abstraindo acesso ao banco e queries parametrizadas).
   - Views ou rotas em `views/` ou `routes/` (tratando roteamento e payloads JSON).
   - Controllers em `controllers/` (concentrando fluxo, regras de negócio e validações).
   - Middlewares em `middlewares/` (contendo tratamento de erro global centralizado).
   - Ponto de entrada limpo no diretório raiz (`app.py`, `app.js` ou equivalente).
3. Realizar a validação pós-refatoração:
   - Garantir que a aplicação inicia com sucesso.
   - Garantir que os endpoints originais continuam respondendo corretamente e com as mesmas assinaturas e formatos esperados (sem quebra de contrato).
   - Garantir que não há regressões funcionais.
   - Limpar quaisquer arquivos legados não mais utilizados.
4. Imprimir na saída do terminal o seguinte sumário de conclusão:
   ```
   ================================
   PHASE 3: REFACTORING COMPLETE
   ================================
   New Project Structure:
   <Desenho em árvore da nova estrutura de diretórios do projeto>

   Validation
     ✓ Application boots without errors
     ✓ All endpoints respond correctly
     ✓ Zero anti-patterns remaining
   ================================
   ```
