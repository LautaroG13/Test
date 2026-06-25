import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
import itertools
from utils.helpers import safe_float, safe_int
from core.database import get_connection


class ProductosModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f = ctk.CTkFrame(tab, fg_color=self.app.card_color, width=320)
        f.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(f, text="NUEVO PRODUCTO", font=("Arial", 14, "bold")).pack(pady=15)
        self.e_nombre = ctk.CTkEntry(f, placeholder_text="Nombre del Producto")
        self.e_costo = ctk.CTkEntry(f, placeholder_text="Costo")
        self.e_margen = ctk.CTkEntry(f, placeholder_text="Margen %")
        self.e_precio = ctk.CTkEntry(f, placeholder_text="Precio Venta")
        self.e_variantes = ctk.CTkEntry(f, placeholder_text="Variantes (S,M,L / Rojo,Azul)")
        self.e_stock_min = ctk.CTkEntry(f, placeholder_text="Stock Mínimo (alerta)")

        for e in [self.e_nombre, self.e_costo, self.e_margen, self.e_precio, self.e_variantes, self.e_stock_min]:
            e.pack(pady=5, fill="x", padx=15)

        self.e_costo.bind("<KeyRelease>", lambda e: self._sync("costo"))
        self.e_margen.bind("<KeyRelease>", lambda e: self._sync("margen"))
        self.e_precio.bind("<KeyRelease>", lambda e: self._sync("precio"))

        ctk.CTkButton(f, text="GENERAR MATRIZ", command=self._gen_matriz,
                      fg_color="#3498db").pack(pady=15, fill="x", padx=15)
        ctk.CTkButton(f, text="ELIMINAR SELECCIONADO", fg_color="#e74c3c",
                      command=self._eliminar).pack(pady=5, fill="x", padx=15)

        self.l_stock_warn = ctk.CTkLabel(f, text="", text_color="#f39c12", font=("Arial", 11))
        self.l_stock_warn.pack(pady=5)

        self.tabla = Sheet(tab, headers=["SKU", "Producto", "Variante", "P. Venta", "Stock", "Costo", "Margen %", "Stock Mín."])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.enable_bindings("edit_cell", "single_select", "row_select",
                                   "column_width_resize", "row_height_resize")
        self.tabla.extra_bindings([("end_edit_cell", self._on_cell_edit)])
        self.tabla.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    def _sync(self, origin):
        try:
            costo = safe_float(self.e_costo.get())
            margen = safe_float(self.e_margen.get())
            precio = safe_float(self.e_precio.get())
            if origin in ("costo", "margen"):
                nuevo = costo * (1 + margen / 100)
                self.e_precio.delete(0, 'end'); self.e_precio.insert(0, f"{nuevo:.2f}")
            elif origin == "precio" and costo > 0:
                nuevo_m = ((precio / costo) - 1) * 100
                self.e_margen.delete(0, 'end'); self.e_margen.insert(0, f"{nuevo_m:.2f}")
        except Exception:
            pass

    def _on_cell_edit(self, event):
        row, col, old_val, new_val, _ = event
        if old_val == new_val:
            return
        data = self.tabla.get_sheet_data()
        sku = data[row][0]
        try:
            p_venta = safe_float(data[row][3])
            stock = safe_int(data[row][4])
            costo = safe_float(data[row][5])
            margen = safe_float(data[row][6])
            stock_min = safe_int(data[row][7])

            if col in (5, 6):
                p_venta = costo * (1 + margen / 100)
                self.tabla.set_cell_data(row, 3, f"{p_venta:.2f}")
            elif col == 3 and costo > 0:
                margen = ((p_venta / costo) - 1) * 100
                self.tabla.set_cell_data(row, 6, f"{margen:.2f}")

            conn = get_connection(self.app.ruta_db)
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE productos SET p_venta=?, stock=?, costo=?, margen=?, stock_minimo=? WHERE sku=?",
                (p_venta, stock, costo, margen, stock_min, sku)
            )
            conn.commit(); conn.close()
        except Exception:
            self.app.refresh_all_data()

    def _gen_matriz(self):
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        try:
            n = self.e_nombre.get()
            c = safe_float(self.e_costo.get())
            m = safe_float(self.e_margen.get())
            p = safe_float(self.e_precio.get())
            s_min = safe_int(self.e_stock_min.get())
            gs = [[v.strip() for v in g.split(",") if v.strip()]
                  for g in self.e_variantes.get().split("/") if g.strip()]
            for combo in itertools.product(*gs):
                sku = f"{n[:3].upper()}-" + "-".join([cb[:2].upper() for cb in combo])
                cursor.execute(
                    "INSERT OR REPLACE INTO productos VALUES (?,?,?,?,?,?,?,?)",
                    (sku, n, " ".join(combo), p, 0, c, m, s_min)
                )
            conn.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Verifique datos: {e}")
        conn.close()
        self.app.refresh_all_data()

    def _eliminar(self):
        sel = self.tabla.get_currently_selected()
        if not sel:
            return
        r = sel[0] if isinstance(sel, (list, tuple)) else sel.row
        sku = self.tabla.get_sheet_data()[r][0]
        if sku and messagebox.askyesno("Borrar", f"¿Eliminar {sku}?"):
            conn = get_connection(self.app.ruta_db)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM productos WHERE sku=?", (sku,))
            conn.commit(); conn.close()
            self.app.refresh_all_data()

    def set_data(self, data):
        self.tabla.set_sheet_data(data)
        alertas = [r[1] for r in data if len(r) >= 8 and safe_int(r[4]) <= safe_int(r[7]) and safe_int(r[7]) > 0]
        if alertas:
            self.l_stock_warn.configure(text=f"⚠ Stock bajo: {', '.join(alertas[:3])}{'...' if len(alertas) > 3 else ''}")
        else:
            self.l_stock_warn.configure(text="")
