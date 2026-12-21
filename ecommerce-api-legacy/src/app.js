const express = require('express');
const settings = require('./config/settings');
const { openDatabase, initDatabase } = require('./models/database');
const createUserModel = require('./models/userModel');
const createCourseModel = require('./models/courseModel');
const createEnrollmentModel = require('./models/enrollmentModel');
const { createPaymentModel } = require('./models/paymentModel');
const createAuditLogModel = require('./models/auditLogModel');
const createCheckoutController = require('./controllers/checkoutController');
const createReportController = require('./controllers/reportController');
const createUserController = require('./controllers/userController');
const createRoutes = require('./routes/routes');
const createAdminAuth = require('./middlewares/adminAuth');
const errorHandler = require('./middlewares/errorHandler');

function createApp({ db, adminToken }) {
    const models = {
        db,
        userModel: createUserModel(db),
        courseModel: createCourseModel(db),
        enrollmentModel: createEnrollmentModel(db),
        paymentModel: createPaymentModel(db),
        auditLogModel: createAuditLogModel(db),
    };

    const app = express();
    app.use(express.json());
    app.use('/api', createRoutes({
        checkoutController: createCheckoutController(models),
        reportController: createReportController(models),
        userController: createUserController(models),
        adminAuth: createAdminAuth(adminToken),
    }));
    app.use(errorHandler);
    return app;
}

async function start() {
    const db = openDatabase(settings.dbPath);
    await initDatabase(db, settings);

    if (!settings.adminToken) {
        console.warn('ADMIN_TOKEN não definido: as rotas administrativas responderão 401.');
    }

    createApp({ db, adminToken: settings.adminToken }).listen(settings.port, () => {
        console.log(`LMS API rodando na porta ${settings.port}...`);
    });
}

if (require.main === module) {
    start().catch((err) => {
        console.error(err);
        process.exit(1);
    });
}

module.exports = { createApp };
