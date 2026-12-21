const HttpError = require('../utils/httpError');

function createUserController({ db, userModel, enrollmentModel, paymentModel }) {
    return {
        async deleteUser(rawId) {
            const id = Number(rawId);
            if (!Number.isInteger(id) || id <= 0) throw new HttpError(400, 'Bad Request');

            await db.transaction(async (tx) => {
                await paymentModel.removeByUserId(id, tx);
                await enrollmentModel.removeByUserId(id, tx);
                await userModel.remove(id, tx);
            });

            return 'Usuário deletado, junto com suas matrículas e pagamentos.';
        },
    };
}

module.exports = createUserController;
