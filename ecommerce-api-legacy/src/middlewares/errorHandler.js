const HttpError = require('../utils/httpError');

// Mantém o contrato original: erros são devolvidos como texto puro.
function errorHandler(err, req, res, next) {
    if (res.headersSent) return next(err);

    const status = err.status || 500;
    if (status >= 500) {
        console.error(err);
        return res.status(500).send('Erro interno');
    }
    return res.status(status).send(err instanceof HttpError ? err.message : 'Bad Request');
}

module.exports = errorHandler;
