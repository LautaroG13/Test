import customtkinter as ctk
from tksheet import Sheet
from core.database import get_connection


class ClientesModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f = ctk.CTkFrame(tab, fg_color="transparent")
        f.pack(fill="x", padx=10, pady=10)

        self.e_nombre = ctk.CTkEntry(f, width=140, placeholder_text="Nombre")
        self.cb_fiscal = ctk.CTkComboBox(f, values=["RI", "CF", "Mono"], width=130)
        self.e_cuit = ctk.CTkEntry(f, width=120, placeholder_text="CUIT")
        self.e_dir = ctk.CTkEntry(f, width=140, placeholder_text="Dirección")
        self.e_tel = ctk.CTkEntry(f, width=110, placeholder_text="Teléfono")
        self.e_mail = ctk.CTkEntry(f, width=140, placeholder_text="Mail")

        for w in [self.e_nombre, self.cb_fiscal, self.e_cuit, self.e_dir, self.e_tel, self.e_mail]:
            w.pack(side="left", padx=2)

        ctk.CTkButton(f, text="+ Agregar", command=self._add,
                      fg_color=self.app.accent_color, width=80).pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["Nombre", "Fiscal", "CUIT", "Dirección", "Tel", "Mail"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=5)

    def _add(self):
        v = (self.e_nombre.get(), self.cb_fiscal.get(), self.e_cuit.get(),
             self.e_dir.get(), self.e_tel.get(), self.e_mail.get())
        if not v[0]:
            return
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO clientes (nombre, fiscal, cuit, direccion, tel, mail) "
            "VALUES (?,?,?,?,?,?)", v
        )
        conn.commit(); conn.close()
        self.app.refresh_all_data()

    def set_data(self, data):
        self.tabla.set_sheet_data(data)
