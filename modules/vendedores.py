import customtkinter as ctk
from tksheet import Sheet
from utils.helpers import safe_float
from core.database import get_connection


class VendedoresModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_top = ctk.CTkFrame(tab, fg_color="transparent")
        f_top.pack(fill="x", padx=10, pady=10)

        self.e_nombre = ctk.CTkEntry(f_top, placeholder_text="Nombre", width=150)
        self.e_comision = ctk.CTkEntry(f_top, placeholder_text="Comisión %", width=100)
        self.e_objetivo = ctk.CTkEntry(f_top, placeholder_text="Objetivo $", width=100)
        self.e_premio = ctk.CTkEntry(f_top, placeholder_text="Premio $", width=100)

        for w in [self.e_nombre, self.e_comision, self.e_objetivo, self.e_premio]:
            w.pack(side="left", padx=2)

        ctk.CTkButton(f_top, text="AÑADIR", command=self._add,
                      fg_color=self.app.accent_color).pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["Vendedor", "Comisión %", "Objetivo $", "Premio $"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

    def _add(self):
        nombre = self.e_nombre.get().strip()
        if not nombre:
            return
        v = (nombre, safe_float(self.e_comision.get()), safe_float(self.e_objetivo.get()),
             safe_float(self.e_premio.get()))
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO vendedores (nombre, comision, objetivo, premio) "
            "VALUES (?,?,?,?)", v
        )
        conn.commit(); conn.close()
        self.app.refresh_all_data()

    def set_data(self, data):
        self.tabla.set_sheet_data(data)
