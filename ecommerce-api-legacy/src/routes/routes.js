const express = require('express');
const router = express.Router();
const checkoutController = require('../controllers/checkoutController');
const reportController = require('../controllers/reportController');
const userController = require('../controllers/userController');

router.post('/checkout', checkoutController.checkout);
router.get('/admin/financial-report', reportController.getFinancialReport);
router.delete('/users/:id', userController.deleteUser);

module.exports = router;
