const { db } = require('./database');

function getFinancialReportData() {
    return new Promise((resolve, reject) => {
        // Query otimizada com Joins para obter todos os dados em uma única chamada de banco
        const sql = `
            SELECT c.id as course_id, c.title as course_title,
                   u.name as student_name,
                   p.amount as payment_amount, p.status as payment_status
            FROM courses c
            LEFT JOIN enrollments e ON c.id = e.course_id
            LEFT JOIN users u ON e.user_id = u.id
            LEFT JOIN payments p ON e.id = p.enrollment_id
        `;
        db.all(sql, [], (err, rows) => {
            if (err) return reject(err);
            resolve(rows || []);
        });
    });
}

module.exports = { getFinancialReportData };
