from datetime import datetime
from typing import Optional


def listar_compras(conn, desde: str, hasta: str, proveedor_id: Optional[int] = None):
    query = """
        SELECT c.id, c.fecha, p.nombre AS proveedor, c.total, c.estado, c.observacion
        FROM compras c
        LEFT JOIN proveedores p ON c.proveedor_id = p.id
        WHERE c.fecha BETWEEN ? AND ?
    """
    params = [desde, hasta]
    if proveedor_id:
        query += " AND c.proveedor_id = ?"
        params.append(proveedor_id)
    query += " ORDER BY c.fecha DESC, c.id DESC"
    cursor = conn.cursor()
    cursor.execute(query, params)
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def obtener_compra(conn, compra_id: int):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.fecha, p.nombre AS proveedor, c.proveedor_id,
               c.total, c.estado, c.observacion
        FROM compras c
        LEFT JOIN proveedores p ON c.proveedor_id = p.id
        WHERE c.id = ?
    """, (compra_id,))
    row = cursor.fetchone()
    if not row:
        return None
    cols = [d[0] for d in cursor.description]
    compra = dict(zip(cols, row))

    cursor.execute(
        "SELECT sku, producto, cant, costo, subtotal FROM detalle_compras WHERE id_compra=?",
        (compra_id,)
    )
    cols_d = [d[0] for d in cursor.description]
    compra["items"] = [dict(zip(cols_d, r)) for r in cursor.fetchall()]
    return compra


def crear_compra(conn, data: dict) -> int:
    """
    data keys: proveedor_id, observacion, items
    items: list of {sku, producto, cant, costo, subtotal}
    """
    fecha = datetime.now().strftime("%Y-%m-%d")
    total = sum(float(i["subtotal"]) for i in data.get("items", []))

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO compras (fecha, proveedor_id, total, estado, observacion) VALUES (?,?,?,?,?)",
        (fecha, data.get("proveedor_id"), total, "Recibida", data.get("observacion", ""))
    )
    compra_id = cursor.lastrowid

    for item in data.get("items", []):
        cursor.execute(
            "INSERT INTO detalle_compras (id_compra, sku, producto, cant, costo, subtotal) "
            "VALUES (?,?,?,?,?,?)",
            (compra_id, item["sku"], item["producto"],
             item["cant"], item["costo"], item["subtotal"])
        )
        cursor.execute(
            "UPDATE productos SET stock = stock + ?, costo = ? WHERE sku = ?",
            (item["cant"], item["costo"], item["sku"])
        )

    conn.commit()
    return compra_id


def listar_proveedores(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, cuit, direccion, tel, mail, contacto FROM proveedores ORDER BY nombre")
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def crear_proveedor(conn, data: dict) -> int:
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO proveedores (nombre, cuit, direccion, tel, mail, contacto) "
        "VALUES (?,?,?,?,?,?)",
        (data["nombre"], data.get("cuit", ""), data.get("direccion", ""),
         data.get("tel", ""), data.get("mail", ""), data.get("contacto", ""))
    )
    conn.commit()
    return cursor.lastrowid
