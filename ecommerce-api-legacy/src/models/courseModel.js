function createCourseModel(db) {
    return {
        findActiveById: (id, executor = db) =>
            executor.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]),
    };
}

module.exports = createCourseModel;
