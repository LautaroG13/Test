import sqlite3
from .database import get_connection, hash_password


def validar_usuario(ruta_db: str, usuario: str, password: str):
    """Retorna (usuario, rol) si credenciales válidas, None si no."""
    conn = get_connection(ruta_db)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT rol, usuario FROM usuarios WHERE LOWER(usuario)=? AND pass=?",
        (usuario.strip().lower(), hash_password(password.strip()))
    )
    res = cursor.fetchone()
    conn.close()
    return (res[1], res[0]) if res else None
