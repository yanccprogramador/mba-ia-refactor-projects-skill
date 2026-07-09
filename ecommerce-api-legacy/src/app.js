const express = require('express');
const config = require('./config/settings');
const { initDb } = require('./models/database');
const routes = require('./routes/routes');
const errorHandler = require('./middlewares/errorHandler');

const app = express();
app.use(express.json());

// Inicializar banco de dados SQLite em memória
initDb().then(() => {
    console.log("Banco de dados em memória inicializado e semeado.");
}).catch(err => {
    console.error("Erro ao inicializar banco de dados:", err);
});

// Registrar rotas
app.use('/api', routes);

// Middleware global de tratamento de erros
app.use(errorHandler);

// Iniciar servidor
app.listen(config.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
});
