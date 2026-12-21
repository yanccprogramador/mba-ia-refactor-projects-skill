const crypto = require('crypto');
const HttpError = require('../utils/httpError');

const digest = (value) => crypto.createHash('sha256').update(value).digest();

function createAdminAuth(adminToken) {
    return function adminAuth(req, res, next) {
        const provided = req.get('X-Admin-Token') || '';
        if (adminToken && crypto.timingSafeEqual(digest(provided), digest(adminToken))) return next();
        return next(new HttpError(401, 'Não autorizado'));
    };
}

module.exports = createAdminAuth;
