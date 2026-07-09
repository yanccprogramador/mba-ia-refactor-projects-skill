const userModel = require('../models/userModel');

async function deleteUser(req, res, next) {
    try {
        const id = parseInt(req.params.id);
        if (isNaN(id)) {
            return res.status(400).send("ID de usuário inválido");
        }

        const changes = await userModel.deleteUserCascade(id);
        if (changes === 0) {
            return res.status(404).send("Usuário não encontrado");
        }

        return res.status(200).send("Usuário, matrículas e pagamentos deletados com sucesso do banco.");
    } catch (err) {
        next(err);
    }
}

module.exports = { deleteUser };
