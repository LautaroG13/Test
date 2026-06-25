from datetime import datetime


def saldo_cliente(conn, cliente_id: int) -> float:
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM cta_corriente WHERE cliente_id=?", (cliente_id,))
    return cursor.fetchone()[0]


def movimientos_cliente(conn, cliente_id: int):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, fecha, concepto, monto FROM cta_corriente WHERE cliente_id=? ORDER BY fecha DESC, id DESC",
        (cliente_id,)
    )
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def registrar_pago(conn, cliente_id: int, monto: float, observacion: str = "") -> int:
    """A payment reduces the balance (negative monto)."""
    fecha = datetime.now().strftime("%Y-%m-%d")
    concepto = f"Pago recibido{'  —  ' + observacion if observacion else ''}"
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cta_corriente (fecha, cliente_id, concepto, monto) VALUES (?,?,?,?)",
        (fecha, cliente_id, concepto, -abs(monto))
    )
    conn.commit()
    return cursor.lastrowid


def resumen_clientes(conn):
    """Return all clients with outstanding balance > 0."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.nombre, c.tel, c.mail, SUM(cc.monto) AS saldo
        FROM cta_corriente cc
        JOIN clientes c ON cc.cliente_id = c.id
        GROUP BY cc.cliente_id
        HAVING SUM(cc.monto) > 0
        ORDER BY saldo DESC
    """)
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]
