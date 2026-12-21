# Heurísticas de análise de projeto

Use estas regras na Fase 1. Prefira evidência de arquivos de manifesto e imports, não o nome da pasta.

## Linguagem

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, arquivos `.py` | Python |
| `package.json`, `package-lock.json`, arquivos `.js` / `.ts` | Node.js / JavaScript ou TypeScript |
| `go.mod`, arquivos `.go` | Go |
| `pom.xml`, `build.gradle`, arquivos `.java` | Java |
| `composer.json`, arquivos `.php` | PHP |
| `Gemfile`, arquivos `.rb` | Ruby |

Se houver mais de uma linguagem, escolha a da aplicação principal (entry point + manifesto).

## Framework

Procure imports e dependências:

- Flask: `from flask import Flask`, `flask` em `requirements.txt`. Versão vem do pin (`flask==3.1.1`) ou do pacote instalado.
- Express: `require('express')` / `from 'express'`, `express` em `package.json`.
- FastAPI: `from fastapi import FastAPI`.
- Django: `django` em requirements e `manage.py`.
- NestJS: `@nestjs/core`.
- Spring: `spring-boot` no manifesto.

Se a versão não estiver pinada, leia `node_modules/<pkg>/package.json` ou `pip show`.

## Dependências relevantes

Liste bibliotecas de HTTP, CORS, ORM, driver de banco, auth e config (`flask-cors`, `flask-sqlalchemy`, `sqlite3`, `python-dotenv`, `express`, etc.).

## Banco de dados

| Sinal | Banco |
|---|---|
| `sqlite3`, `sqlite:///`, arquivos `.db` | SQLite |
| `psycopg`, `pg`, `postgres` | PostgreSQL |
| `mysql`, `pymysql` | MySQL |
| `flask_sqlalchemy`, `sqlalchemy` | ORM SQLAlchemy (descubra o dialeto pela URI) |
| `mongoose`, `mongodb` | MongoDB |
| `:memory:` | SQLite em memória |

Extraia nomes de tabelas de `CREATE TABLE`, `__tablename__` e models ORM.

## Domínio

Infira pelo conjunto de rotas, tabelas e nomes de entidades:

- `produtos`, `pedidos`, `usuarios`, `/login`, `/relatorios/vendas` → E-commerce API
- `courses`, `enrollments`, `payments`, `/checkout` → LMS API com checkout
- `tasks`, `categories`, `/tasks`, `/reports` → Task Manager API

Descreva o domínio em uma linha, citando as entidades principais.

## Arquitetura atual

Classifique com evidência:

1. **Monolito sem camadas**: poucos arquivos na raiz, SQL + HTTP + regra de negócio misturados.
2. **God Class / God File**: uma classe ou arquivo registra rotas, abre banco, aplica regra e formata resposta.
3. **Camadas parciais**: existem `models/`, `routes/`, `services/`, mas rotas ainda concentram fluxo, queries ou regra de negócio; controllers ausentes ou anêmicos.
4. **MVC adequado**: rotas finas, controllers orquestram, models persistem, config isolada.

Conte arquivos de aplicação: `.py`, `.js`, `.ts` fora de testes, venv, node_modules e da skill.

## Entry point e porta

- Python: `app.py`, `if __name__ == "__main__"`, `app.run(..., port=)`.
- Node: `main` do `package.json`, `app.listen`.
- Porta padrão: Flask 5000, Express 3000, salvo config explícita.
