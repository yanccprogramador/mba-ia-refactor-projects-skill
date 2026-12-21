const { Router } = require('express');

const handle = (action) => (req, res, next) => action(req, res).catch(next);

function createRoutes({ checkoutController, reportController, userController, adminAuth }) {
    const router = Router();

    router.post('/checkout', handle(async (req, res) => {
        res.status(200).json(await checkoutController.checkout(req.body || {}));
    }));

    router.get('/admin/financial-report', adminAuth, handle(async (req, res) => {
        res.json(await reportController.financialReport());
    }));

    router.delete('/users/:id', adminAuth, handle(async (req, res) => {
        res.send(await userController.deleteUser(req.params.id));
    }));

    return router;
}

module.exports = createRoutes;
