const { db } = require('./database');
const crypto = require('crypto');

function hashPassword(password) {
    // Implementa PBKDF2 seguro em vez do badCrypto
    return crypto.pbkdf2Sync(password, 'salt_salgadinho_123', 10000, 32, 'sha256').toString('hex');
}

function findUserByEmail(email) {
    return new Promise((resolve, reject) => {
        db.get("SELECT * FROM users WHERE email = ?", [email], (err, row) => {
            if (err) return reject(err);
            resolve(row);
        });
    });
}

function createUser(name, email, password) {
    return new Promise((resolve, reject) => {
        const hashedPassword = hashPassword(password);
        db.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", [name, email, hashedPassword], function(err) {
            if (err) return reject(err);
            resolve(this.lastID);
        });
    });
}

function deleteUserCascade(userId) {
    return new Promise((resolve, reject) => {
        db.serialize(() => {
            db.run("BEGIN TRANSACTION", (err) => {
                if (err) return reject(err);
                
                // 1. Excluir pagamentos de matrículas do usuário
                db.run("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", [userId], (err) => {
                    if (err) {
                        db.run("ROLLBACK");
                        return reject(err);
                    }
                    
                    // 2. Excluir matrículas do usuário
                    db.run("DELETE FROM enrollments WHERE user_id = ?", [userId], (err) => {
                        if (err) {
                            db.run("ROLLBACK");
                            return reject(err);
                        }
                        
                        // 3. Excluir o usuário
                        db.run("DELETE FROM users WHERE id = ?", [userId], function(err) {
                            if (err) {
                                db.run("ROLLBACK");
                                return reject(err);
                            }
                            
                            db.run("COMMIT", (err) => {
                                if (err) {
                                    db.run("ROLLBACK");
                                    return reject(err);
                                }
                                resolve(this.changes);
                            });
                        });
                    });
                });
            });
        });
    });
}

module.exports = { findUserByEmail, createUser, deleteUserCascade, hashPassword };
