const settings = require('../config/settings');
const courseModel = require('../models/courseModel');
const userModel = require('../models/userModel');
const enrollmentModel = require('../models/enrollmentModel');
const { logAndCache } = require('../utils/cache');

async function checkout(req, res, next) {
    try {
        const u = req.body.usr;
        const e = req.body.eml;
        const p = req.body.pwd;
        const cid = req.body.c_id;
        const cc = req.body.card;

        if (!u || !e || !cid || !cc) {
            return res.status(400).send("Bad Request");
        }

        const course = await courseModel.findCourseById(cid);
        if (!course) {
            return res.status(404).send("Curso não encontrado");
        }

        let user = await userModel.findUserByEmail(e);
        let userId;

        if (!user) {
            userId = await userModel.createUser(u, e, p || "123456");
        } else {
            userId = user.id;
        }

        // Lógica de Negócios: Gateway de pagamento externo
        console.log(`Processando cartão ${cc} na chave ${settings.paymentGatewayKey}`);
        const status = cc.startsWith("4") ? "PAID" : "DENIED";

        if (status === "DENIED") {
            return res.status(400).send("Pagamento recusado");
        }

        // Transação no banco de dados (matrícula + pagamento)
        const enrollmentId = await enrollmentModel.createEnrollmentAndPayment(userId, cid, course.price, status);

        // Registro de Auditoria e cache
        await enrollmentModel.logAudit(`Checkout curso ${cid} por ${userId}`);
        logAndCache(`last_checkout_${userId}`, course.title);

        return res.status(200).json({ msg: "Sucesso", enrollment_id: enrollmentId });
    } catch (err) {
        next(err);
    }
}

module.exports = { checkout };
