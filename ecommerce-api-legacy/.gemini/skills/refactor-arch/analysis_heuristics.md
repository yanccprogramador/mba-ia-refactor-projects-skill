# Heurísticas de Análise de Projeto

Este documento fornece as heurísticas necessárias para identificar a tecnologia, framework, banco de dados e estrutura arquitetural de um projeto sob auditoria.

## 1. Detecção de Linguagem e Ambiente

- **Python:**
  - Presença de arquivos com extensão `.py`.
  - Presença de arquivos como `requirements.txt`, `Pipfile`, `setup.py` ou `pyproject.toml`.
- **Node.js (JavaScript / TypeScript):**
  - Presença de arquivos `.js`, `.jsx`, `.ts` ou `.tsx`.
  - Presença de arquivo `package.json` ou `yarn.lock` / `pnpm-lock.yaml`.

## 2. Detecção de Frameworks de Backend

- **Flask (Python):**
  - Ocorrências de `import flask` ou `from flask import Flask`.
  - Definição de rotas com `@app.route` ou `app.add_url_rule`.
- **Express (Node.js):**
  - Ocorrências de `require('express')` ou `import express`.
  - Definição de rotas com `app.get(`, `app.post(`, etc., ou uso de `express.Router()`.

## 3. Detecção de Banco de Dados e ORM

- **SQLite Nativo:**
  - Ocorrência de `import sqlite3` em Python ou `require('sqlite3')` em Node.js.
  - Presença de arquivos `.db` ou `.sqlite` (ex: `loja.db`, `tasks.db`).
  - Utilização de `sqlite3.connect` ou `new sqlite3.Database`.
- **SQLAlchemy (Python):**
  - Ocorrência de `from flask_sqlalchemy import SQLAlchemy` ou `import sqlalchemy`.
  - Definição de modelos herdando de `db.Model`.

## 4. Mapeamento do Domínio da Aplicação

O domínio do projeto deve ser inferido com base nos nomes das tabelas do banco de dados e nos endpoints de rotas mapeados:
- Tabelas `produtos`, `usuarios`, `pedidos`, `itens_pedido` ou rotas correspondentes -> **API de E-commerce (produtos, pedidos, usuários)**.
- Tabelas `users`, `courses`, `enrollments`, `payments` -> **API de LMS / Educação (matrículas, checkout de cursos, pagamentos)**.
- Tabelas `tasks`, `users`, `categories` ou rotas correspondentes -> **API de Gerenciamento de Tarefas / Task Manager (tasks, usuários, categorias)**.

## 5. Mapeamento de Arquitetura Atual

A arquitetura atual deve ser catalogada em uma das seguintes categorias:
- **Monolito Sem Camadas (Flat Structure):** Todos os arquivos de código-fonte estão concentrados na raiz do projeto (ex: `app.py`, `models.py`, `controllers.py` mas sem pastas, com forte acoplamento e mistura de lógicas).
- **God Class / Single File:** O projeto inteiro (banco, rotas, lógica) está concentrado em um único arquivo de classe geradora (ex: `AppManager.js`).
- **Camadas Parciais:** O projeto já possui subpastas (ex: `models/`, `routes/`, `services/`), mas possui alto acoplamento, vazamento de persistência nas rotas ou falta de padrões claros (ex: controllers ausentes).
