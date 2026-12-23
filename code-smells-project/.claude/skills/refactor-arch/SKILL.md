---
name: refactor-arch
description: Analisa, audita e refatora qualquer backend para o padrão MVC. Use quando o usuário invocar /refactor-arch ou pedir auditoria arquitetural, detecção de anti-patterns e refatoração MVC independente da stack.
disable-model-invocation: true
---

# refactor-arch

Skill de auditoria e refatoração arquitetural. Execute as 3 fases **em sequência**. Não pule a pausa da Fase 2.

Leia os arquivos de referência desta pasta **antes** de cada fase correspondente:

- Fase 1: [analysis_heuristics.md](analysis_heuristics.md)
- Fase 2: [antipatterns_catalog.md](antipatterns_catalog.md) e [report_template.md](report_template.md)
- Fase 3: [mvc_guidelines.md](mvc_guidelines.md) e [refactoring_playbook.md](refactoring_playbook.md)

Trabalhe no diretório do projeto atual (cwd). Ignore `.git`, `node_modules`, `.venv`, `venv`, `__pycache__`, `.claude` e `reports`.

## Fase 1 — Análise

1. Detecte linguagem, framework e versão, dependências, banco de dados, domínio e arquitetura atual usando [analysis_heuristics.md](analysis_heuristics.md).
2. Conte apenas arquivos de código-fonte da aplicação (não conte dependências, caches nem esta skill).
3. Imprima **exatamente** este bloco, preenchido com os valores reais:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão>
Dependencies:  <dependências principais>
Domain:        <domínio>
Architecture:  <arquitetura atual>
Source files:  <N> files analyzed
DB tables:     <tabelas ou "nenhuma detectada">
================================
```

Não modifique nenhum arquivo nesta fase.

## Fase 2 — Auditoria

1. Cruze **todo** o código-fonte com [antipatterns_catalog.md](antipatterns_catalog.md).
2. Cada finding precisa de arquivo e linha (ou intervalo) **exatos**.
3. Inclua APIs deprecated quando existirem, com o equivalente moderno.
4. Gere no mínimo 5 findings quando o código tiver problemas reais. Cubra CRITICAL/HIGH, MEDIUM e LOW se o código apresentar esses níveis.
5. Ordene findings por severidade: CRITICAL → HIGH → MEDIUM → LOW.
6. Imprima o relatório seguindo [report_template.md](report_template.md).
7. Se existir o diretório `../reports/`, salve o mesmo relatório em:
   - `../reports/audit-project-1.md` quando o projeto for `code-smells-project`
   - `../reports/audit-project-2.md` quando o projeto for `ecommerce-api-legacy`
   - `../reports/audit-project-3.md` quando o projeto for `task-manager-api`
   - caso contrário, `../reports/audit-report.md`
8. **Pare.** Não altere código. Pergunte exatamente:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
>
```

9. Só avance se a resposta for `y`, `yes`, `s` ou `sim`. Qualquer outra resposta encerra a skill.

## Fase 3 — Refatoração

Só execute depois da confirmação.

1. Siga [mvc_guidelines.md](mvc_guidelines.md) e [refactoring_playbook.md](refactoring_playbook.md).
2. Adapte a transformação ao estado atual:
   - Monolito ou God Class: crie `config/`, `models/`, `controllers/`, `views/` ou `routes/`, `middlewares/` e um entry point claro.
   - Projeto já parcialmente organizado: não recomece do zero. Extraia lógica de rotas para controllers, mantenha models, centralize config e erros.
3. Preserve o contrato HTTP: mesmos paths, métodos e formato de payload dos endpoints originais, salvo remoção de dados sensíveis (senhas, hashes, secrets). Quando a auditoria apontar rotas destrutivas, administrativas, de escrita ou de dados sensíveis sem autenticação, **exija token por padrão**. Login deve emitir token assinado. 401 sem credencial e 403 sem permissão são a correção de segurança, não uma quebra indevida do contrato. Não deixe autenticação desligada por flag (`AUTH_REQUIRED=false` ou equivalente).
4. Extraia secrets para variáveis de ambiente. Crie `.env.example`. Não deixe credenciais reais hardcoded.
5. Use queries parametrizadas, hashing seguro de senha, autenticação/autorização ativas por padrão e tratamento de erro centralizado.
6. Remova arquivos legados que deixaram de ser usados, sem apagar README, seed, requirements/package.json, testes ou esta skill.
7. Valide de verdade:
   - instale dependências se necessário
   - suba a aplicação
   - chame os endpoints públicos e confirme que rotas protegidas recusam chamada sem token
   - autentique (login ou token de admin) e chame os endpoints originais protegidos
   - corrija falhas até boot e endpoints funcionarem
8. Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore da estrutura MVC>

## Validation
  ✓ Application boots without errors
  ✓ Public endpoints respond correctly
  ✓ Protected endpoints reject requests without a token
  ✓ Authenticated endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

Se algum endpoint falhar, não marque a validação como sucesso.
