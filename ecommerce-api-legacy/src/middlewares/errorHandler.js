function errorHandler(err, req, res, next) {
    console.error("[ERROR] Erro não tratado capturado pelo middleware global:", err);
    res.status(500).json({
        erro: "Ocorreu um erro interno no servidor",
        sucesso: false
    });
}

module.exports = errorHandler;
