const paymentModel = require('../models/paymentModel');

async function getFinancialReport(req, res, next) {
    try {
        const rows = await paymentModel.getFinancialReportData();
        
        const reportMap = {};
        
        for (const row of rows) {
            const courseTitle = row.course_title;
            
            if (!reportMap[courseTitle]) {
                reportMap[courseTitle] = {
                    course: courseTitle,
                    revenue: 0,
                    students: []
                };
            }
            
            // Se houver uma matrícula (LEFT JOIN retorna dados do estudante)
            if (row.student_name) {
                reportMap[courseTitle].students.push({
                    student: row.student_name,
                    paid: row.payment_amount || 0
                });
                
                if (row.payment_status === 'PAID') {
                    reportMap[courseTitle].revenue += row.payment_amount;
                }
            }
        }
        
        const report = Object.values(reportMap);
        return res.status(200).json(report);
    } catch (err) {
        next(err);
    }
}

module.exports = { getFinancialReport };
