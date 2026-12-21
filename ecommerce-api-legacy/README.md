# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Configuração

Copie `.env.example` para `.env` e preencha os valores. O `.env` é carregado no boot (Node 20.12 ou superior).

- `ADMIN_TOKEN`: exigido no header `X-Admin-Token` por `/api/admin/financial-report` e `DELETE /api/users/:id`. Sem ele, essas rotas respondem 401.
- `SEED_USER_PASSWORD`: senha do usuário seed (aleatória se vazia).

No checkout, `pwd` é obrigatório; para um e-mail já cadastrado, a senha precisa conferir.
