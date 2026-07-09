const cache = {};

function logAndCache(key, data) {
    console.log(`[LOG] Salvando no cache: ${key}`);
    cache[key] = data;
}

function getCache(key) {
    return cache[key];
}

module.exports = { logAndCache, getCache };
