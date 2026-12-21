const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;

async function hashPassword(password) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const key = await scrypt(password, salt, KEY_BYTES);
    return `${salt}:${key.toString('hex')}`;
}

async function verifyPassword(password, storedHash) {
    const [salt, key] = storedHash.split(':');
    const candidate = await scrypt(password, salt, KEY_BYTES);
    return crypto.timingSafeEqual(candidate, Buffer.from(key, 'hex'));
}

module.exports = { hashPassword, verifyPassword };
