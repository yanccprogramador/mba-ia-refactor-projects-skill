# Template do relatório de auditoria (Fase 2)

Imprima o relatório neste formato. Não omita seções. Findings em ordem CRITICAL → HIGH → MEDIUM → LOW.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome do diretório do projeto>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<LOC> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <nome do anti-pattern>
File: <arquivo>:<linha ou intervalo>
Description: <o que foi encontrado, com evidência>
Impact: <efeito em segurança, arquitetura ou manutenção>
Recommendation: <correção alinhada ao playbook>

### [HIGH] <nome>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

### [MEDIUM] <nome>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

### [LOW] <nome>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

================================
Total: <N> findings
================================
```

Regras:

- `File` usa caminho relativo ao projeto e linha real.
- Não invente finding sem evidência no código.
- Inclua pelo menos um finding de API deprecated quando o código usar APIs obsoletas.
- Depois do relatório, imprima a pergunta de confirmação da Fase 2 e **pare**.
