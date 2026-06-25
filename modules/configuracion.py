import os
import shutil
import customtkinter as ctk
from tkinter import messagebox, filedialog
from core.database import get_connection


class ConfiguracionModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        f = ctk.CTkFrame(scroll, fg_color=self.app.card_color, corner_radius=15)
        f.pack(pady=20, padx=100, fill="x")

        ctk.CTkLabel(f, text="DATOS FISCALES", font=("Arial", 20, "bold")).pack(pady=25)

        grid = ctk.CTkFrame(f, fg_color="transparent")
        grid.pack(pady=10, padx=40, fill="x")
        grid.columnconfigure(1, weight=1)

        self.entries = {}
        labs = ["Empresa", "Cuit", "Direccion", "Telefono", "Mail", "Inicio", "Provincia"]
        for i, lb in enumerate(labs):
            ctk.CTkLabel(grid, text=lb.upper(), font=("Arial", 11, "bold"),
                         text_color="#5c6691").grid(row=i, column=0, pady=12, padx=20, sticky="e")
            e = ctk.CTkEntry(grid, height=38, fg_color=self.app.entry_color, border_width=0)
            e.grid(row=i, column=1, pady=12, padx=20, sticky="ew")
            self.entries[lb] = e

        ctk.CTkButton(f, text="SELECCIONAR LOGO", command=self._upload_logo,
                      fg_color="#34495e").pack(pady=15)
        ctk.CTkButton(f, text="GUARDAR", fg_color=self.app.accent_color,
                      command=self._save, height=50, width=300).pack(pady=30)

    def _save(self):
        vals = [e.get() for e in self.entries.values()]
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO configuracion "
            "(id, empresa, cuit, direccion, telefono, mail, inicio, provincia) "
            "VALUES (1,?,?,?,?,?,?,?)", tuple(vals)
        )
        conn.commit(); conn.close()
        messagebox.showinfo("Aura", "Configuración guardada")

    def _upload_logo(self):
        p = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg")])
        if p:
            os.makedirs(os.path.dirname(self.app.ruta_logo_empresa), exist_ok=True)
            shutil.copy(p, self.app.ruta_logo_empresa)
            messagebox.showinfo("Aura", "Logo actualizado")

    def load_config(self, conf_row):
        if conf_row is None:
            return
        # conf_row: [id, empresa, cuit, direccion, telefono, mail, inicio, provincia]
        # skip index 0 (id), map entries to indices 1..7
        for i, (key, entry) in enumerate(self.entries.items()):
            val = conf_row[i + 1] if i + 1 < len(conf_row) else None
            entry.delete(0, 'end')
            entry.insert(0, str(val) if val else "")
