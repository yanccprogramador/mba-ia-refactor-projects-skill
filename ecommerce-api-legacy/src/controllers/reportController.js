const { PAYMENT_STATUS } = require('../models/paymentModel');

function createReportController({ enrollmentModel }) {
    return {
        async financialReport() {
            const courses = new Map();

            for (const row of await enrollmentModel.listReportRows()) {
                if (!courses.has(row.course_id)) {
                    courses.set(row.course_id, { course: row.title, revenue: 0, students: [] });
                }
                if (row.enrollment_id === null) continue;

                const course = courses.get(row.course_id);
                if (row.status === PAYMENT_STATUS.PAID) course.revenue += row.amount;
                course.students.push({ student: row.student ?? 'Unknown', paid: row.amount ?? 0 });
            }

            return [...courses.values()];
        },
    };
}

module.exports = createReportController;
