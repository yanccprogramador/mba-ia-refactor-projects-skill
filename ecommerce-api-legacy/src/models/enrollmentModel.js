function createEnrollmentModel(db) {
    return {
        async create({ userId, courseId }, executor = db) {
            const { lastID } = await executor.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
            return lastID;
        },
        removeByUserId: (userId, executor = db) =>
            executor.run('DELETE FROM enrollments WHERE user_id = ?', [userId]),
        listReportRows: (executor = db) => executor.all(`
            SELECT c.id AS course_id, c.title, e.id AS enrollment_id,
                   u.name AS student, p.amount, p.status
            FROM courses c
            LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN users u ON u.id = e.user_id
            LEFT JOIN payments p ON p.enrollment_id = e.id
            ORDER BY c.id, e.id
        `),
    };
}

module.exports = createEnrollmentModel;
