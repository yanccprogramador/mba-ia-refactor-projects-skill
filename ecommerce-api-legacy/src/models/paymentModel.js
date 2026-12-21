const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });

function createPaymentModel(db) {
    return {
        create: ({ enrollmentId, amount, status }, executor = db) =>
            executor.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]),
        removeByUserId: (userId, executor = db) =>
            executor.run('DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [userId]),
    };
}

module.exports = { createPaymentModel, PAYMENT_STATUS };
