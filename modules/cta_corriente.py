import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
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
        ctk.CTkButton(f_izq, text="GENERAR RESUMEN", fg_color="#34495e",
                      command=self._generar_resumen, height=40, width=250).pack(pady=10)

        self.tabla = Sheet(tab, headers=["ID", "Fecha", "Concepto", "Monto"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.set_column_widths([60, 120, 250, 120])
        self.tabla.enable_bindings()
        self.tabla.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    def _load_deuda(self, choice=None):
        # TODO(fase1-web): query por cliente_id — reimplementar en services/cta_corriente.py
        cli = choice or self.cb_cli.get()
        try:
            import pandas as pd
            conn = get_connection(self.app.ruta_db)
            df = pd.read_sql(
                "SELECT cc.id, cc.fecha, cc.concepto, cc.monto "
                "FROM cta_corriente cc "
                "JOIN clientes c ON cc.cliente_id = c.id "
                "WHERE c.nombre = ?",
                conn, params=(cli,)
            )
            conn.close()
            saldo = df['monto'].sum() if not df.empty else 0
            color = "#e74c3c" if saldo > 0 else "#2ecc71"
            self.l_saldo.configure(text=f"SALDO: $ {saldo:,.2f}", text_color=color)
            self.tabla.set_sheet_data(df.values.tolist() if not df.empty else [])
        except Exception as e:
            self.l_saldo.configure(text="SALDO: $0.00")
            self.tabla.set_sheet_data([])

    def _registrar_pago(self):
        # TODO(fase1-web): reimplementar en services/cta_corriente.py con cliente_id
        messagebox.showinfo(
            "Aura",
            "Registro de pagos deshabilitado temporalmente.\n"
            "Funcionalidad disponible en la versión web (Fase 1)."
        )

    def _generar_resumen(self):
        # TODO(fase1-web): reimplementar con cliente_id
        messagebox.showinfo("Aura", "Disponible en la versión web (Fase 1).")

    def update_clientes(self, clientes):
        self.cb_cli.configure(values=clientes)
