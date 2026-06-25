import os
from datetime import datetime
from fpdf import FPDF


def _get_conf(conn) -> dict:
    import pandas as pd
    conf = pd.read_sql("SELECT * FROM configuracion", conn)
    if conf.empty:
        return {"emp": "Aura Business", "cuit": "-", "dir": "-", "tel": "-", "mail": "-", "ini": "-", "prov": "-"}
    r = conf.iloc[0]
    return {"emp": r[0] or "Aura Business", "cuit": r[1] or "-", "dir": r[2] or "-",
            "tel": r[3] or "-", "mail": r[4] or "-", "ini": r[5] or "-", "prov": r[6] or "-"}


def _get_cliente(conn, nombre: str) -> dict:
    import sqlite3
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes WHERE nombre=?", (nombre,))
    r = cursor.fetchone()
    if r:
        return {"nom": r[0], "fis": r[1], "cuit": r[2], "dir": r[3], "tel": r[4], "mail": r[5]}
    return {"nom": nombre, "fis": "-", "cuit": "-", "dir": "-", "tel": "-", "mail": "-"}


def setup_pdf_header(pdf: FPDF, c: dict, tipo_doc: str, ruta_logo_empresa: str, id_doc=None):
    pdf.set_draw_color(180, 180, 180)
    pdf.rect(10, 10, 190, 50)
    pdf.line(105, 10, 105, 60)
    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(100, 10, 10, 10, 'FD')
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(100, 10)
    pdf.cell(10, 10, "X", 0, 0, 'C')
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_xy(12, 15)
    pdf.cell(60, 8, c["emp"], 0, 1, 'L')
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(12); pdf.cell(60, 5, f"Dirección: {c['dir']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(60, 5, f"Teléfono: {c['tel']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(60, 5, f"Provincia: {c['prov']}", 0, 1, 'L')
    if os.path.exists(ruta_logo_empresa):
        pdf.image(ruta_logo_empresa, 72, 15, 30)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_xy(105, 15)
    pdf.cell(95, 8, tipo_doc.upper(), 0, 1, 'C')
    if id_doc:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(110, 26)
        pdf.cell(90, 6, f"Nro: 0001-{id_doc:08d}", 0, 1, 'L')
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(110, 38)
    pdf.cell(90, 4, f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", 0, 1, 'L')
    pdf.set_x(110); pdf.cell(90, 4, f"Inicio: {c['ini']}", 0, 1, 'L')
    pdf.set_x(110); pdf.cell(90, 4, f"CUIT: {c['cuit']}", 0, 1, 'L')


def generate_presupuesto_pdf(ruta_base: str, ruta_logo_empresa: str, conn,
                              id_doc, cli_nom: str, tot_final: float,
                              ven: str, items: list, tipo_doc: str, obs: str = ""):
    c = _get_conf(conn)
    cl = _get_cliente(conn, cli_nom)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 15)
    setup_pdf_header(pdf, c, tipo_doc, ruta_logo_empresa, id_doc)

    pdf.set_y(68)
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 68, 190, 24)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(12, 70)
    pdf.cell(90, 5, f"Nombre: {cl['nom']}", 0, 0, 'L'); pdf.cell(90, 5, f"IVA: {cl['fis']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(90, 5, f"CUIT: {cl['cuit']}", 0, 0, 'L'); pdf.cell(90, 5, f"Dirección: {cl['dir']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(90, 5, f"Tel: {cl['tel']}", 0, 0, 'L'); pdf.cell(90, 5, f"Mail: {cl['mail']}", 0, 1, 'L')

    pdf.set_y(98)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(235, 235, 235)
    pdf.cell(30, 9, "SKU", 'B', 0, 'C', 1); pdf.cell(80, 9, "DETALLE", 'B', 0, 'C', 1)
    pdf.cell(20, 9, "CANT", 'B', 0, 'C', 1); pdf.cell(30, 9, "P. UNIT", 'B', 0, 'C', 1)
    pdf.cell(30, 9, "SUBTOTAL", 'B', 1, 'C', 1)

    pdf.set_font("Helvetica", "", 9)
    sp = 0
    for r in items:
        s, p, ct, pr, st = (r[1], r[2], r[3], r[4], r[5]) if len(r) > 5 else (r[0], r[1], r[2], r[3], r[4])
        pdf.cell(30, 8, str(s), 0, 0, 'C'); pdf.cell(80, 8, str(p), 0, 0, 'L')
        pdf.cell(20, 8, str(ct), 0, 0, 'C'); pdf.cell(30, 8, f"$ {float(pr):.2f}", 0, 0, 'R')
        pdf.cell(30, 8, f"$ {float(st):.2f}", 0, 1, 'R'); sp += float(st)

    y_fin_tabla = pdf.get_y()
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 98, 190, y_fin_tabla - 98)

    if obs:
        pdf.ln(5); pdf.set_x(10)
        pdf.set_font("Helvetica", "B", 9); pdf.cell(0, 5, "OBSERVACIONES:", 0, 1, 'L')
        pdf.set_font("Helvetica", "", 9); pdf.multi_cell(110, 5, obs, 0, 'L')

    pdf.set_y(-60); pdf.set_x(130)
    pdf.set_font("Helvetica", "B", 10)
    ajs = tot_final - sp
    pdf.cell(40, 7, "Subtotal:", 0, 0, 'L'); pdf.cell(30, 7, f"$ {sp:.2f}", 0, 1, 'R')
    pdf.set_x(130); pdf.cell(40, 7, "Ajuste:", 0, 0, 'L'); pdf.cell(30, 7, f"$ {ajs:.2f}", 0, 1, 'R')
    pdf.set_x(130); pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(40, 11, "TOTAL:", 'T', 0, 'L', 1); pdf.cell(30, 11, f"$ {tot_final:.2f}", 'T', 1, 'R', 1)
    pdf.set_y(-25); pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Gracias por confiar en {c['emp']}", 0, 0, 'C')

    path = os.path.join(ruta_base, "Documentos", "Presupuestos", f"Presu_{id_doc}.pdf")
    pdf.output(path)
    return path


def generate_recibo_pdf(ruta_base: str, ruta_logo_empresa: str, conn,
                         id_pago, cli_nom: str, monto: float):
    c = _get_conf(conn)
    cl = _get_cliente(conn, cli_nom)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 15)
    setup_pdf_header(pdf, c, "RECIBO DE PAGO", ruta_logo_empresa, id_pago)
    pdf.set_y(68)
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 68, 190, 24)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_xy(12, 72)
    pdf.cell(180, 7, f"Recibimos de: {cl['nom'].upper()}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(180, 7, f"Domicilio: {cl['dir']}", 0, 1, 'L')
    pdf.set_y(100)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(190, 20, f"LA CANTIDAD DE: $ {monto:,.2f}", 1, 1, 'C', 1)
    pdf.set_font("Helvetica", "I", 10)
    pdf.ln(10); pdf.cell(190, 10, "Concepto: Pago a Cuenta Corriente", 0, 1, 'L')
    pdf.set_y(-25); pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Gracias por su pago. {c['emp']}", 0, 0, 'C')

    path = os.path.join(ruta_base, "Documentos", "Recibos", f"Recibo_{id_pago}.pdf")
    pdf.output(path)
    return path


def generate_resumen_pdf(ruta_base: str, ruta_logo_empresa: str, conn, cli_nom: str, moves: list):
    c = _get_conf(conn)
    cl = _get_cliente(conn, cli_nom)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 15)
    setup_pdf_header(pdf, c, "RESUMEN DE CUENTA", ruta_logo_empresa)
    pdf.set_y(68)
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 68, 190, 24)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(12, 70)
    pdf.cell(90, 5, f"Cliente: {cl['nom']}", 0, 0, 'L'); pdf.cell(90, 5, f"IVA: {cl['fis']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(90, 5, f"CUIT: {cl['cuit']}", 0, 0, 'L'); pdf.cell(90, 5, f"Dirección: {cl['dir']}", 0, 1, 'L')
    pdf.set_y(98)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(235, 235, 235)
    pdf.cell(40, 9, "FECHA", 'B', 0, 'C', 1); pdf.cell(110, 9, "CONCEPTO", 'B', 0, 'C', 1)
    pdf.cell(40, 9, "MONTO", 'B', 1, 'C', 1)
    pdf.set_font("Helvetica", "", 9)
    total_res = 0
    for m in moves:
        pdf.cell(40, 8, str(m[1]), 0, 0, 'C'); pdf.cell(110, 8, str(m[2]), 0, 0, 'L')
        pdf.cell(40, 8, f"$ {float(m[3]):,.2f}", 0, 1, 'R'); total_res += float(m[3])
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 98, 190, pdf.get_y() - 98)
    pdf.set_y(-40); pdf.set_x(130)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(40, 12, "SALDO FINAL:", 'T', 0, 'L', 1); pdf.cell(30, 12, f"$ {total_res:,.2f}", 'T', 1, 'R', 1)
    pdf.set_y(-25); pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Resumen generado por {c['emp']}", 0, 0, 'C')

    path = os.path.join(ruta_base, "Documentos", "Resumenes", f"Resumen_{cli_nom}.pdf")
    pdf.output(path)
    return path


def generate_compra_pdf(ruta_base: str, ruta_logo_empresa: str, conn,
                         id_doc, proveedor: str, tot_final: float, items: list, obs: str = ""):
    c = _get_conf(conn)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM proveedores WHERE nombre=?", (proveedor,))
    prov_info = cursor.fetchone()
    pv = {"nom": prov_info[0] if prov_info else proveedor, "cuit": prov_info[1] if prov_info else "-",
          "dir": prov_info[2] if prov_info else "-", "tel": prov_info[3] if prov_info else "-"}

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(True, 15)
    setup_pdf_header(pdf, c, "ORDEN DE COMPRA", ruta_logo_empresa, id_doc)

    pdf.set_y(68)
    pdf.set_draw_color(211, 211, 211)
    pdf.rect(10, 68, 190, 18)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(12, 70)
    pdf.cell(90, 5, f"Proveedor: {pv['nom']}", 0, 0, 'L'); pdf.cell(90, 5, f"CUIT: {pv['cuit']}", 0, 1, 'L')
    pdf.set_x(12); pdf.cell(90, 5, f"Dirección: {pv['dir']}", 0, 0, 'L'); pdf.cell(90, 5, f"Tel: {pv['tel']}", 0, 1, 'L')

    pdf.set_y(92)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(235, 235, 235)
    pdf.cell(30, 9, "SKU", 'B', 0, 'C', 1); pdf.cell(80, 9, "PRODUCTO", 'B', 0, 'C', 1)
    pdf.cell(20, 9, "CANT", 'B', 0, 'C', 1); pdf.cell(30, 9, "COSTO UNIT", 'B', 0, 'C', 1)
    pdf.cell(30, 9, "SUBTOTAL", 'B', 1, 'C', 1)

    pdf.set_font("Helvetica", "", 9)
    sp = 0
    for r in items:
        pdf.cell(30, 8, str(r[0]), 0, 0, 'C'); pdf.cell(80, 8, str(r[1]), 0, 0, 'L')
        pdf.cell(20, 8, str(r[2]), 0, 0, 'C'); pdf.cell(30, 8, f"$ {float(r[3]):.2f}", 0, 0, 'R')
        pdf.cell(30, 8, f"$ {float(r[4]):.2f}", 0, 1, 'R'); sp += float(r[4])

    if obs:
        pdf.ln(5); pdf.set_font("Helvetica", "B", 9); pdf.cell(0, 5, "OBSERVACIONES:", 0, 1, 'L')
        pdf.set_font("Helvetica", "", 9); pdf.multi_cell(110, 5, obs, 0, 'L')

    pdf.set_y(-40); pdf.set_x(130)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(40, 12, "TOTAL:", 'T', 0, 'L', 1); pdf.cell(30, 12, f"$ {tot_final:.2f}", 'T', 1, 'R', 1)

    path = os.path.join(ruta_base, "Documentos", "Compras", f"OC_{id_doc}.pdf")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pdf.output(path)
    return path
