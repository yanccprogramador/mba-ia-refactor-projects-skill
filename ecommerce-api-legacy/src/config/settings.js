const fs = require('fs');

// Carrega o .env quando existir, sem dependência extra (Node >= 20.12).
if (fs.existsSync('.env') && process.loadEnvFile) process.loadEnvFile('.env');

module.exports = {
    port: Number(process.env.PORT) || 3000,
    dbPath: process.env.DB_PATH || ':memory:',
    // Sem ADMIN_TOKEN as rotas administrativas ficam bloqueadas.
    adminToken: process.env.ADMIN_TOKEN || '',
    // Reservada para a integração real; hoje o gateway é simulado.
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    // Sem SEED_USER_PASSWORD o usuário seed recebe uma senha aleatória.
    seedUserPassword: process.env.SEED_USER_PASSWORD || '',
};
