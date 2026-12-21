// `executor` permite participar de uma transação; o padrão é a conexão injetada.
function createUserModel(db) {
    return {
        findByEmail: (email, executor = db) =>
            executor.get('SELECT id, pass FROM users WHERE email = ?', [email]),
        async create({ name, email, passwordHash }, executor = db) {
            const { lastID } = await executor.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
            return lastID;
        },
        remove: (id, executor = db) => executor.run('DELETE FROM users WHERE id = ?', [id]),
    };
}

module.exports = createUserModel;
