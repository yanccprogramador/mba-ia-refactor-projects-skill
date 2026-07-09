const fs = require('fs');
const path = require('path');

const envPath = path.join(__dirname, '../../.env');
if (fs.existsSync(envPath)) {
    const envFile = fs.readFileSync(envPath, 'utf-8');
    envFile.split('\n').forEach(line => {
        const trimLine = line.trim();
        if (trimLine && !trimLine.startsWith('#') && trimLine.includes('=')) {
            const index = trimLine.indexOf('=');
            const key = trimLine.substring(0, index).trim();
            const val = trimLine.substring(index + 1).trim();
            process.env[key] = val;
        }
    });
}

const config = {
    dbUser: process.env.DB_USER || "admin_master",
    dbPass: process.env.DB_PASS || "senha_super_secreta_prod_123",
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "pk_live_1234567890abcdef",
    smtpUser: process.env.SMTP_USER || "no-reply@fullcycle.com.br",
    port: parseInt(process.env.PORT) || 3000
};

module.exports = config;
