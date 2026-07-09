const { db } = require('./database');

function findCourseById(courseId) {
    return new Promise((resolve, reject) => {
        db.get("SELECT * FROM courses WHERE id = ? AND active = 1", [courseId], (err, row) => {
            if (err) return reject(err);
            resolve(row);
        });
    });
}

function findAllCourses() {
    return new Promise((resolve, reject) => {
        db.all("SELECT * FROM courses", [], (err, rows) => {
            if (err) return reject(err);
            resolve(rows || []);
        });
    });
}

module.exports = { findCourseById, findAllCourses };
