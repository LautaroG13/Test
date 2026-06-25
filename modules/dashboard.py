import customtkinter as ctk
import pandas as pd
import sqlite3


class DashboardModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f = ctk.CTkFrame(tab, fg_color="transparent")
        f.pack(fill="x", pady=20)
        self.dash_ing = self._card(f, "INGRESOS", "#2ecc71")
        self.dash_gas = self._card(f, "GASTOS", "#e74c3c")
        self.dash_uti = self._card(f, "UTILIDAD NETA", "#3498db")
        self.dash_cta = self._card(f, "DEUDA CLIENTES", "#f39c12")
        ctk.CTkButton(tab, text="ACTUALIZAR", fg_color="#34495e",
                      command=self.refresh).pack(pady=15)

    def _card(self, master, titulo, color):
        f = ctk.CTkFrame(master, fg_color=self.app.card_color, width=280, height=140, corner_radius=15)
        f.pack(side="left", padx=15, expand=True)
        ctk.CTkLabel(f, text=titulo, font=("Arial", 11, "bold"), text_color="#5c6691").pack(pady=10)
        lbl = ctk.CTkLabel(f, text="$ 0.00", font=("Arial", 28, "bold"), text_color=color)
        lbl.pack(pady=10)
        return lbl

    def refresh(self):
        conn = sqlite3.connect(self.app.ruta_db)
        i_row = pd.read_sql("SELECT SUM(total) FROM ventas WHERE tipo='Venta' OR tipo='Pagado'", conn).iloc[0, 0]
        g_row = pd.read_sql("SELECT SUM(monto) FROM gastos", conn).iloc[0, 0]
        c_row = pd.read_sql("SELECT SUM(monto) FROM cta_corriente", conn).iloc[0, 0]
        conn.close()
        self.dash_ing.configure(text=f"$ {(i_row or 0):,.2f}")
        self.dash_gas.configure(text=f"$ {(g_row or 0):,.2f}")
        self.dash_uti.configure(text=f"$ {((i_row or 0) - (g_row or 0)):,.2f}")
        self.dash_cta.configure(text=f"$ {(c_row or 0):,.2f}")
