import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from core.database import get_connection


class PresupuestosModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_top = ctk.CTkFrame(tab, fg_color="transparent")
        f_top.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(f_top, text="REIMPRIMIR PDF", command=self._reimprimir,
                      fg_color="#3498db").pack(side="left", padx=5)
        ctk.CTkButton(f_top, text="CANCELAR", command=self._cancelar,
                      fg_color="#e74c3c").pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["ID", "Fecha", "Cliente", "Total", "Metodo", "Vendedor"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

    def _get_selected_id(self):
        sel = self.tabla.get_currently_selected()
        if not sel:
            return None
        r = sel[0] if isinstance(sel, (list, tuple)) else sel.row
        data = self.tabla.get_sheet_data()
        return data[r][0] if data else None

    def _reimprimir(self):
        # TODO(fase1-web): reimplementar con JOIN cliente_id/vendedor_id → nombres
        messagebox.showinfo("Aura", "Reimpresión disponible en la versión web (Fase 1).")

    def _cancelar(self):
        v_id = self._get_selected_id()
        if v_id and messagebox.askyesno("Aura", f"¿Eliminar presupuesto ID {v_id}?"):
            try:
                conn = get_connection(self.app.ruta_db)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ventas WHERE id=?", (v_id,))
                cursor.execute("DELETE FROM detalle_ventas WHERE id_venta=?", (v_id,))
                conn.commit(); conn.close()
                self.app.refresh_all_data()
            except Exception as e:
                messagebox.showerror("Aura", f"Error: {e}")

    def set_data(self, data):
        self.tabla.set_sheet_data(data)
