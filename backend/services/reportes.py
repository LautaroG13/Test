from typing import Optional


def ventas_por_fecha(conn, desde: str, hasta: str, vendedor_id: Optional[int] = None):
    query = """
        SELECT DATE(v.fecha) AS fecha,
               COUNT(*) AS transacciones,
               SUM(v.total) AS monto_total,
               AVG(v.total) AS ticket_promedio
        FROM ventas v
        WHERE v.fecha BETWEEN ? AND ? AND v.tipo != 'Presupuesto'
    """
    params = [desde, hasta]
    if vendedor_id:
        query += " AND v.vendedor_id = ?"
        params.append(vendedor_id)
    query += " GROUP BY DATE(v.fecha) ORDER BY fecha DESC"
    cursor = conn.cursor()
    cursor.execute(query, params)
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def ranking_productos(conn, desde: str, hasta: str, vendedor_id: Optional[int] = None):
    query = """
        SELECT dv.sku, dv.producto,
               SUM(dv.cant) AS unidades,
               SUM(dv.subtotal) AS total
        FROM detalle_ventas dv
        JOIN ventas v ON dv.id_venta = v.id
        WHERE v.fecha BETWEEN ? AND ? AND v.tipo != 'Presupuesto'
    """
    params = [desde, hasta]
    if vendedor_id:
        query += " AND v.vendedor_id = ?"
        params.append(vendedor_id)
    query += " GROUP BY dv.sku ORDER BY total DESC"
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cols = [d[0] for d in cursor.description]
    total_global = sum(r[3] for r in rows) or 1
    result = []
    for row in rows:
        d = dict(zip(cols, row))
        d["pct"] = round(d["total"] / total_global * 100, 2)
        result.append(d)
    return result


def comisiones_vendedores(conn, desde: str, hasta: str):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ve.id, ve.nombre, ve.comision, ve.objetivo, ve.premio,
               COUNT(v.id) AS ventas,
               COALESCE(SUM(v.total), 0) AS monto_total
        FROM vendedores ve
        LEFT JOIN ventas v ON v.vendedor_id = ve.id
            AND v.fecha BETWEEN ? AND ?
            AND v.tipo != 'Presupuesto'
        GROUP BY ve.id
        ORDER BY monto_total DESC
    """, (desde, hasta))
    cols = [d[0] for d in cursor.description]
    result = []
    for row in cursor.fetchall():
        d = dict(zip(cols, row))
        d["comision_monto"] = round(d["monto_total"] * d["comision"] / 100, 2)
        d["premio_aplica"] = d["monto_total"] >= d["objetivo"]
        result.append(d)
    return result


def ventas_por_cliente(conn, desde: str, hasta: str):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT cl.id, cl.nombre,
               COUNT(v.id) AS cantidad,
               SUM(v.total) AS total,
               AVG(v.total) AS ticket_promedio
        FROM clientes cl
        JOIN ventas v ON v.cliente_id = cl.id
        WHERE v.fecha BETWEEN ? AND ? AND v.tipo != 'Presupuesto'
        GROUP BY cl.id
        ORDER BY total DESC
    """, (desde, hasta))
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def kpis(conn, desde: str, hasta: str):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) AS transacciones,
               COALESCE(SUM(total), 0) AS ventas_total,
               COALESCE(AVG(total), 0) AS ticket_promedio
        FROM ventas WHERE fecha BETWEEN ? AND ? AND tipo != 'Presupuesto'
    """, (desde, hasta))
    row = cursor.fetchone()
    cols = [d[0] for d in cursor.description]
    data = dict(zip(cols, row))

    cursor.execute(
        "SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE fecha BETWEEN ? AND ?",
        (desde, hasta)
    )
    data["gastos_total"] = cursor.fetchone()[0]
    data["utilidad"] = data["ventas_total"] - data["gastos_total"]
    return data
