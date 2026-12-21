from werkzeug.security import check_password_hash, generate_password_hash

from models.database import get_db, transaction

_CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
_CAMPOS_LOGIN = ("id", "nome", "email", "tipo")


def listar():
    rows = get_db().execute("SELECT * FROM usuarios").fetchall()
    return [{campo: row[campo] for campo in _CAMPOS_PUBLICOS} for row in rows]


def buscar_por_id(usuario_id):
    row = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return {campo: row[campo] for campo in _CAMPOS_PUBLICOS} if row else None


def autenticar(email, senha):
    rows = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchall()
    for row in rows:
        if check_password_hash(row["senha"], senha):
            return {campo: row[campo] for campo in _CAMPOS_LOGIN}
    return None


def criar(nome, email, senha, tipo="cliente"):
    """Devolve o id criado, ou None se o e-mail já estiver cadastrado."""
    senha_hash = generate_password_hash(senha)
    with transaction() as db:
        if db.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone():
            return None
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
        return cursor.lastrowid
