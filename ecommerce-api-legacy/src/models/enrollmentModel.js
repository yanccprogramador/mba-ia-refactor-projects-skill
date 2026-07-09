const { db } = require('./database');

function createEnrollmentAndPayment(userId, courseId, amount, status) {
    return new Promise((resolve, reject) => {
        db.serialize(() => {
            db.run("BEGIN TRANSACTION", (err) => {
                if (err) return reject(err);
                
                db.run("INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)", [userId, courseId], function(err) {
                    if (err) {
                        db.run("ROLLBACK");
                        return reject(err);
                    }
                    const enrollmentId = this.lastID;
                    
                    db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)", [enrollmentId, amount, status], function(err) {
                        if (err) {
                            db.run("ROLLBACK");
                            return reject(err);
                        }
                        
                        db.run("COMMIT", (err) => {
                            if (err) {
                                db.run("ROLLBACK");
                                return reject(err);
                            }
                            resolve(enrollmentId);
                        });
                    });
                });
            });
        });
    });
}

function logAudit(action) {
    return new Promise((resolve, reject) => {
        db.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action], (err) => {
            if (err) return reject(err);
            resolve();
        });
    });
}

module.exports = { createEnrollmentAndPayment, logAudit };
