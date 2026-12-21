const HttpError = require('../utils/httpError');
const { hashPassword, verifyPassword } = require('../utils/password');
const { PAYMENT_STATUS } = require('../models/paymentModel');

const APPROVED_CARD_PREFIX = '4';
const CARD_PATTERN = /^\d{13,19}$/;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+$/;

const isFilled = (value) => typeof value === 'string' && value.trim() !== '';

function parseCheckout({ usr: name, eml: email, pwd: password, c_id: rawCourseId, card: cardNumber }) {
    const courseId = Number(rawCourseId);
    const isValid = isFilled(name)
        && isFilled(email) && EMAIL_PATTERN.test(email)
        && isFilled(password)
        && Number.isInteger(courseId) && courseId > 0
        && typeof cardNumber === 'string' && CARD_PATTERN.test(cardNumber);

    if (!isValid) throw new HttpError(400, 'Bad Request');
    return { name, email, password, courseId, cardNumber };
}

function createCheckoutController({ db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel }) {
    async function findOrCreateUser({ name, email, password }, tx) {
        const user = await userModel.findByEmail(email, tx);
        if (!user) {
            return userModel.create({ name, email, passwordHash: await hashPassword(password) }, tx);
        }
        if (!(await verifyPassword(password, user.pass))) throw new HttpError(401, 'Credenciais inválidas');
        return user.id;
    }

    return {
        async checkout(input) {
            const data = parseCheckout(input);

            // Qualquer falha desfaz tudo, inclusive o usuário recém-criado.
            const enrollmentId = await db.transaction(async (tx) => {
                const course = await courseModel.findActiveById(data.courseId, tx);
                if (!course) throw new HttpError(404, 'Curso não encontrado');

                const userId = await findOrCreateUser(data, tx);

                if (!data.cardNumber.startsWith(APPROVED_CARD_PREFIX)) {
                    throw new HttpError(400, 'Pagamento recusado');
                }

                const id = await enrollmentModel.create({ userId, courseId: course.id }, tx);
                await paymentModel.create({ enrollmentId: id, amount: course.price, status: PAYMENT_STATUS.PAID }, tx);
                await auditLogModel.record(`Checkout curso ${course.id} por ${userId}`, tx);
                return id;
            });

            return { msg: 'Sucesso', enrollment_id: enrollmentId };
        },
    };
}

module.exports = createCheckoutController;
