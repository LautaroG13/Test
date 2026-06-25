from datetime import datetime
from typing import Optional


def listar_ventas(conn, desde: str, hasta: str, vendedor_id: Optional[int] = None,
                  cliente_id: Optional[int] = None, tipo: Optional[str] = None):
    query = """
        SELECT v.id, v.fecha, cl.nombre AS cliente, v.total, v.metodo,
               ve.nombre AS vendedor, v.tipo, v.desc_rec, v.observacion
        FROM ventas v
        LEFT JOIN clientes cl ON v.cliente_id = cl.id
        LEFT JOIN vendedores ve ON v.vendedor_id = ve.id
        WHERE v.fecha BETWEEN ? AND ?
    """
    params = [desde, hasta]

    if vendedor_id:
        query += " AND v.vendedor_id = ?"
        params.append(vendedor_id)
    if cliente_id:
        query += " AND v.cliente_id = ?"
        params.append(cliente_id)
    if tipo:
        query += " AND v.tipo = ?"
        params.append(tipo)

    query += " ORDER BY v.fecha DESC, v.id DESC"
    cursor = conn.cursor()
    cursor.execute(query, params)
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def obtener_venta(conn, venta_id: int):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.id, v.fecha, cl.nombre AS cliente, v.cliente_id,
               v.total, v.metodo, ve.nombre AS vendedor, v.vendedor_id,
               v.tipo, v.desc_rec, v.observacion
        FROM ventas v
        LEFT JOIN clientes cl ON v.cliente_id = cl.id
        LEFT JOIN vendedores ve ON v.vendedor_id = ve.id
        WHERE v.id = ?
    """, (venta_id,))
    row = cursor.fetchone()
    if not row:
        return None
    cols = [d[0] for d in cursor.description]
    venta = dict(zip(cols, row))

    cursor.execute("""
        SELECT sku, producto, cant, precio, subtotal
        FROM detalle_ventas WHERE id_venta = ?
    """, (venta_id,))
    cols_d = [d[0] for d in cursor.description]
    venta["items"] = [dict(zip(cols_d, r)) for r in cursor.fetchall()]
    return venta


def crear_venta(conn, data: dict) -> int:
    """
    data keys: cliente_id, vendedor_id, metodo, tipo, desc_rec, observacion, items
    items: list of {sku, producto, cant, precio, subtotal}
    """
    fecha = datetime.now().strftime("%Y-%m-%d")
    total = sum(float(i["subtotal"]) for i in data.get("items", []))

    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO ventas (fecha, cliente_id, total, metodo, vendedor_id, tipo, desc_rec, observacion)
           VALUES (?,?,?,?,?,?,?,?)""",
        (fecha, data.get("cliente_id"), total, data.get("metodo"),
         data.get("vendedor_id"), data.get("tipo", "Pagado"),
         data.get("desc_rec", 0), data.get("observacion", ""))
    )
    venta_id = cursor.lastrowid

    for item in data.get("items", []):
        cursor.execute(
            "INSERT INTO detalle_ventas (id_venta, sku, producto, cant, precio, subtotal) "
            "VALUES (?,?,?,?,?,?)",
            (venta_id, item["sku"], item["producto"],
             item["cant"], item["precio"], item["subtotal"])
        )
        # Update stock
        cursor.execute(
            "UPDATE productos SET stock = stock - ? WHERE sku = ?",
            (item["cant"], item["sku"])
        )

    # If deuda → register in cta_corriente
    if data.get("tipo") == "Deuda" and data.get("cliente_id"):
        cursor.execute(
            "INSERT INTO cta_corriente (fecha, cliente_id, concepto, monto) VALUES (?,?,?,?)",
            (fecha, data["cliente_id"], f"Venta #{venta_id}", total)
        )

    conn.commit()
    return venta_id


def cancelar_venta(conn, venta_id: int):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM ventas WHERE id=?", (venta_id,))
    if not cursor.fetchone():
        return False
    cursor.execute("DELETE FROM detalle_ventas WHERE id_venta=?", (venta_id,))
    cursor.execute("DELETE FROM ventas WHERE id=?", (venta_id,))
    conn.commit()
    return True
