import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from core.database import get_connection, hash_password


class UsuariosModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_top = ctk.CTkFrame(tab, fg_color="transparent")
        f_top.pack(fill="x", padx=10, pady=10)

        self.e_usuario = ctk.CTkEntry(f_top, placeholder_text="Usuario", width=150)
        self.e_pass = ctk.CTkEntry(f_top, placeholder_text="Contraseña", show="*", width=150)
        self.cb_rol = ctk.CTkComboBox(f_top, values=["admin", "vendedor"], width=120)

        for w in [self.e_usuario, self.e_pass, self.cb_rol]:
            w.pack(side="left", padx=5)

        ctk.CTkButton(f_top, text="CREAR / ACTUALIZAR", command=self._add).pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["Usuario", "Rol"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

    def _add(self):
        u = self.e_usuario.get().strip().lower()
        p = self.e_pass.get().strip()
        if not u or not p:
            return
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO usuarios (usuario, pass, rol) VALUES (?,?,?)",
            (u, hash_password(p), self.cb_rol.get())
        )
        conn.commit(); conn.close()
        self.e_usuario.delete(0, 'end')
        self.e_pass.delete(0, 'end')
        messagebox.showinfo("Aura", "Usuario guardado")
        self.app.refresh_all_data()

    def set_data(self, data):
        # schema: id, usuario, pass, rol — show usuario (r[1]) and rol (r[3])
        safe = [[r[1], r[3]] for r in data if len(r) >= 4]
        self.tabla.set_sheet_data(safe)
