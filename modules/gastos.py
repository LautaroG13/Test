import customtkinter as ctk
from tksheet import Sheet
from datetime import datetime
from utils.helpers import safe_float
from core.database import get_connection


class GastosModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f = ctk.CTkFrame(tab, fg_color="transparent")
        f.pack(fill="x", padx=10, pady=10)

        self.e_desc = ctk.CTkEntry(f, placeholder_text="Descripción del gasto", width=200)
        self.e_monto = ctk.CTkEntry(f, placeholder_text="Monto $", width=100)
        self.e_obs = ctk.CTkEntry(f, placeholder_text="Observación", width=250)

        for w in [self.e_desc, self.e_monto, self.e_obs]:
            w.pack(side="left", padx=2)

        ctk.CTkButton(f, text="Cargar Gasto", command=self._add,
                      fg_color="#e74c3c").pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["Fecha", "Gasto", "Monto", "Observación"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=5)

    def _add(self):
        if not self.e_desc.get() or not self.e_monto.get():
            return
        v = (datetime.now().strftime("%Y-%m-%d"), self.e_desc.get(),
             safe_float(self.e_monto.get()), self.e_obs.get())
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO gastos (fecha, gasto, monto, observacion) VALUES (?,?,?,?)", v)
        conn.commit(); conn.close()
        self.e_desc.delete(0, 'end')
        self.e_monto.delete(0, 'end')
        self.e_obs.delete(0, 'end')
        self.app.refresh_all_data()

    def set_data(self, data):
        self.tabla.set_sheet_data(data)
