import sqlite3
import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from datetime import datetime
import pandas as pd
from utils.helpers import safe_float, open_file
from core.pdf_engine import generate_recibo_pdf, generate_resumen_pdf
from core.database import get_connection


class CtaCorrienteModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_izq = ctk.CTkFrame(tab, fg_color=self.app.card_color, width=380)
        f_izq.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(f_izq, text="CONTROL DE COBROS", font=("Arial", 16, "bold")).pack(pady=20)
        self.cb_cli = ctk.CTkComboBox(f_izq, width=300, command=self._load_deuda)
        self.cb_cli.pack(pady=10)
        self.l_saldo = ctk.CTkLabel(f_izq, text="SALDO: $0.00",
                                     font=("Arial", 20, "bold"), text_color="#e74c3c")
        self.l_saldo.pack(pady=20)
        self.e_monto = ctk.CTkEntry(f_izq, placeholder_text="Monto Cobrado $", width=250, height=40)
        self.e_monto.pack(pady=10)
        ctk.CTkButton(f_izq, text="REGISTRAR PAGO", fg_color=self.app.accent_color,
                      command=self._registrar_pago, height=45, width=250).pack(pady=10)
        ctk.CTkButton(f_izq, text="REIMPRIMIR RECIBO", fg_color="#3498db",
                      command=self._reimprimir, height=40, width=250).pack(pady=5)
        ctk.CTkButton(f_izq, text="GENERAR RESUMEN", fg_color="#34495e",
                      command=self._generar_resumen, height=40, width=250).pack(pady=10)

        self.tabla = Sheet(tab, headers=["ID", "Fecha", "Concepto", "Monto"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.set_column_widths([60, 120, 250, 120])
        self.tabla.enable_bindings()
        self.tabla.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    def _load_deuda(self, choice=None):
        cli = choice or self.cb_cli.get()
        conn = get_connection(self.app.ruta_db)
        df = pd.read_sql("SELECT id, fecha, concepto, monto FROM cta_corriente WHERE cliente=?",
                         conn, params=(cli,))
        conn.close()
        saldo = df['monto'].sum()
        color = "#e74c3c" if saldo > 0 else "#2ecc71"
        self.l_saldo.configure(text=f"SALDO: $ {saldo:,.2f}", text_color=color)
        self.tabla.set_sheet_data(df.values.tolist())

    def _registrar_pago(self):
        cli = self.cb_cli.get()
        monto_str = self.e_monto.get()
        if not cli or not monto_str:
            return
        try:
            v = safe_float(monto_str)
            conn = get_connection(self.app.ruta_db)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO cta_corriente (fecha, cliente, concepto, monto) VALUES (?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d"), cli, "PAGO RECIBIDO", -v)
            )
            p_id = cursor.lastrowid
            conn.commit()
            path = generate_recibo_pdf(self.app.ruta_base, self.app.ruta_logo_empresa, conn, p_id, cli, v)
            conn.close()
            open_file(path)
            self.e_monto.delete(0, 'end')
            self._load_deuda(cli)
            self.app.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Aura", f"Error: {e}")

    def _reimprimir(self):
        sel = self.tabla.get_currently_selected()
        if not sel:
            messagebox.showwarning("Aura", "Seleccione un registro de la tabla."); return
        r = sel[0] if isinstance(sel, (list, tuple)) else sel.row
        row_data = self.tabla.get_sheet_data()[r]
        r_id = row_data[0]
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute("SELECT cliente, monto, concepto FROM cta_corriente WHERE id=?", (r_id,))
        res = cursor.fetchone()
        conn.close()
        if res and "PAGO" in str(res[2]).upper():
            conn = get_connection(self.app.ruta_db)
            path = generate_recibo_pdf(self.app.ruta_base, self.app.ruta_logo_empresa, conn, r_id, res[0], abs(res[1]))
            conn.close()
            open_file(path)
        else:
            messagebox.showwarning("Aura", "Solo se reimprimen comprobantes de PAGO.")

    def _generar_resumen(self):
        cli = self.cb_cli.get()
        if not cli:
            return
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute("SELECT id, fecha, concepto, monto FROM cta_corriente WHERE cliente=?", (cli,))
        moves = cursor.fetchall()
        conn.close()
        if moves:
            conn = get_connection(self.app.ruta_db)
            path = generate_resumen_pdf(self.app.ruta_base, self.app.ruta_logo_empresa, conn, cli, moves)
            conn.close()
            open_file(path)

    def update_clientes(self, clientes):
        self.cb_cli.configure(values=clientes)
