const crypto = require('crypto');
const sqlite3 = require('sqlite3');
const { hashPassword } = require('../utils/password');

const SCHEMA = `
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, pass TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL NOT NULL, active INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), course_id INTEGER NOT NULL REFERENCES courses(id));
    CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER NOT NULL REFERENCES enrollments(id), amount REAL NOT NULL, status TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at DATETIME NOT NULL);
`;

function openDatabase(filename) {
    const connection = new sqlite3.Database(filename);

    const executor = {
        run: (sql, params = []) => new Promise((resolve, reject) => {
            connection.run(sql, params, function (err) {
                if (err) return reject(err);
                resolve({ lastID: this.lastID, changes: this.changes });
            });
        }),
        get: (sql, params = []) => new Promise((resolve, reject) => {
            connection.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
        }),
        all: (sql, params = []) => new Promise((resolve, reject) => {
            connection.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
        }),
        exec: (sql) => new Promise((resolve, reject) => {
            connection.exec(sql, (err) => (err ? reject(err) : resolve()));
        }),
    };

    // A conexão é única: a fila impede que outra requisição leia ou grave
    // no meio de uma transação aberta.
    let queue = Promise.resolve();
    function enqueue(task) {
        const result = queue.then(task);
        queue = result.catch(() => {});
        return result;
    }

    return {
        run: (sql, params) => enqueue(() => executor.run(sql, params)),
        get: (sql, params) => enqueue(() => executor.get(sql, params)),
        all: (sql, params) => enqueue(() => executor.all(sql, params)),
        exec: (sql) => enqueue(() => executor.exec(sql)),
        // `work` deve usar somente o `tx` recebido.
        transaction: (work) => enqueue(async () => {
            await executor.exec('BEGIN');
            try {
                const result = await work(executor);
                await executor.exec('COMMIT');
                return result;
            } catch (err) {
                await executor.exec('ROLLBACK');
                throw err;
            }
        }),
    };
}

async function initDatabase(db, { seedUserPassword }) {
    await db.exec(SCHEMA);

    const { total } = await db.get('SELECT COUNT(*) AS total FROM courses');
    if (total > 0) return;

    const passwordHash = await hashPassword(seedUserPassword || crypto.randomBytes(24).toString('hex'));
    await db.transaction(async (tx) => {
        await tx.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', passwordHash]);
        await tx.run('INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)', ['Clean Architecture', 997.0, 'Docker', 497.0]);
        await tx.run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
        await tx.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (1, ?, ?)', [997.0, 'PAID']);
    });
}

module.exports = { openDatabase, initDatabase };
