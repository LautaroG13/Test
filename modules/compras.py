import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from datetime import datetime
from utils.helpers import safe_float, safe_int, open_file
from core.pdf_engine import generate_compra_pdf
from core.database import get_connection


class ComprasModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_izq = ctk.CTkFrame(tab, fg_color=self.app.card_color, width=350)
        f_izq.pack(side="left", fill="y", padx=10, pady=10)
        f_izq.pack_propagate(False)

        ctk.CTkLabel(f_izq, text="NUEVA COMPRA", font=("Arial", 14, "bold")).pack(pady=15)

        ctk.CTkLabel(f_izq, text="Proveedor:", text_color="#5c6691").pack(anchor="w", padx=15)
        self.cb_prov = ctk.CTkComboBox(f_izq, values=[], width=300, fg_color=self.app.entry_color)
        self.cb_prov.pack(padx=15, pady=5)

        ctk.CTkLabel(f_izq, text="Producto (SKU):", text_color="#5c6691").pack(anchor="w", padx=15)
        self.cb_prod = ctk.CTkComboBox(f_izq, values=[], width=300, fg_color=self.app.entry_color)
        self.cb_prod.pack(padx=15, pady=5)

        f_cant = ctk.CTkFrame(f_izq, fg_color="transparent")
        f_cant.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(f_cant, text="Cant:", width=40).pack(side="left")
        self.e_cant = ctk.CTkEntry(f_cant, width=70, fg_color=self.app.entry_color)
        self.e_cant.pack(side="left", padx=5)
        self.e_cant.insert(0, "1")
        ctk.CTkLabel(f_cant, text="Costo unit $:", width=80).pack(side="left")
        self.e_costo = ctk.CTkEntry(f_cant, width=80, fg_color=self.app.entry_color)
        self.e_costo.pack(side="left", padx=5)

        ctk.CTkButton(f_izq, text="+ AÑADIR ITEM", command=self._add_item,
                      fg_color="#3498db", width=300).pack(pady=10, padx=15)

        ctk.CTkLabel(f_izq, text="Observación:", text_color="#5c6691").pack(anchor="w", padx=15)
        self.e_obs = ctk.CTkEntry(f_izq, width=300, fg_color=self.app.entry_color,
                                  placeholder_text="Notas de la compra...")
        self.e_obs.pack(padx=15, pady=5)

        self.l_total = ctk.CTkLabel(f_izq, text="TOTAL: $0.00",
                                     font=("Arial", 20, "bold"), text_color=self.app.accent_color)
        self.l_total.pack(pady=15)

        ctk.CTkButton(f_izq, text="CONFIRMAR COMPRA", fg_color=self.app.accent_color,
                      command=self._confirmar, height=45, width=300).pack(pady=5, padx=15)
        ctk.CTkButton(f_izq, text="LIMPIAR", fg_color="#34495e",
                      command=self._limpiar, height=35, width=300).pack(pady=5, padx=15)

        f_der = ctk.CTkFrame(tab, fg_color="transparent")
        f_der.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(f_der, text="ITEMS DE LA COMPRA", font=("Arial", 12, "bold")).pack(pady=5)
        self.tabla_carrito = Sheet(f_der, headers=["SKU", "Producto", "Cant", "Costo Unit", "Subtotal"])
        self.tabla_carrito.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                                       table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla_carrito.set_column_widths([100, 200, 60, 100, 100])
        self.tabla_carrito.enable_bindings()
        self.tabla_carrito.pack(fill="both", expand=True, pady=5)

        ctk.CTkLabel(f_der, text="HISTORIAL DE COMPRAS", font=("Arial", 12, "bold")).pack(pady=5)
        self.tabla_hist = Sheet(f_der, headers=["ID", "Fecha", "Proveedor", "Total", "Estado"])
        self.tabla_hist.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                                    table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla_hist.set_column_widths([50, 100, 180, 100, 100])
        self.tabla_hist.enable_bindings()
        self.tabla_hist.pack(fill="both", expand=True, pady=5)

        self._setup_proveedores_panel(tab)

    def _setup_proveedores_panel(self, parent):
        f = ctk.CTkFrame(parent, fg_color=self.app.card_color, corner_radius=10)
        f.pack(side="bottom", fill="x", padx=10, pady=5)
        ctk.CTkLabel(f, text="PROVEEDORES", font=("Arial", 11, "bold")).pack(side="left", padx=10)
        self.e_p_nom = ctk.CTkEntry(f, placeholder_text="Nombre", width=130, fg_color=self.app.entry_color)
        self.e_p_cuit = ctk.CTkEntry(f, placeholder_text="CUIT", width=100, fg_color=self.app.entry_color)
        self.e_p_dir = ctk.CTkEntry(f, placeholder_text="Dirección", width=130, fg_color=self.app.entry_color)
        self.e_p_tel = ctk.CTkEntry(f, placeholder_text="Tel", width=100, fg_color=self.app.entry_color)
        self.e_p_mail = ctk.CTkEntry(f, placeholder_text="Mail", width=130, fg_color=self.app.entry_color)
        self.e_p_cont = ctk.CTkEntry(f, placeholder_text="Contacto", width=120, fg_color=self.app.entry_color)
        for w in [self.e_p_nom, self.e_p_cuit, self.e_p_dir, self.e_p_tel, self.e_p_mail, self.e_p_cont]:
            w.pack(side="left", padx=3)
        ctk.CTkButton(f, text="+ Proveedor", command=self._add_proveedor,
                      fg_color=self.app.accent_color, width=90).pack(side="left", padx=5)

    def _add_item(self):
        sel = self.cb_prod.get()
        if not sel:
            return
        try:
            cant = safe_int(self.e_cant.get(), 1)
            costo = safe_float(self.e_costo.get())
            sku = sel.split(" | ")[0] if " | " in sel else sel
            nombre = sel.split(" | ")[1] if " | " in sel else sel
            self.tabla_carrito.insert_row([sku, nombre, cant, f"{costo:.2f}", f"{cant * costo:.2f}"])
            self.tabla_carrito.redraw()
            self._recalc()
        except Exception as e:
            print(e)

    def _recalc(self):
        data = self.tabla_carrito.get_sheet_data()
        total = sum(safe_float(r[4]) for r in data if len(r) >= 5)
        self.l_total.configure(text=f"TOTAL: ${total:.2f}")

    def _confirmar(self):
        proveedor = self.cb_prov.get()
        items = self.tabla_carrito.get_sheet_data()
        if not proveedor or not items:
            messagebox.showwarning("Aura", "Seleccione proveedor e ingrese items.")
            return
        try:
            total = sum(safe_float(r[4]) for r in items if len(r) >= 5)
            obs = self.e_obs.get()
            conn = get_connection(self.app.ruta_db)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO compras (fecha, proveedor, total, estado, observacion) VALUES (?,?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M"), proveedor, total, "Recibido", obs)
            )
            c_id = cursor.lastrowid
            for r in items:
                if len(r) >= 5:
                    sku, nombre, cant, costo_u, sub = r[0], r[1], safe_int(r[2]), safe_float(r[3]), safe_float(r[4])
                    cursor.execute(
                        "INSERT INTO detalle_compras VALUES (?,?,?,?,?,?)",
                        (c_id, sku, nombre, cant, costo_u, sub)
                    )
                    cursor.execute(
                        "UPDATE productos SET stock = stock + ?, costo=?, margen=CASE WHEN ? > 0 THEN ROUND(((p_venta/?) - 1)*100, 2) ELSE margen END WHERE sku=?",
                        (cant, costo_u, costo_u, costo_u, sku)
                    )
            conn.commit()
            compra_items = [(r[0], r[1], r[2], r[3], r[4]) for r in items]
            path = generate_compra_pdf(self.app.ruta_base, self.app.ruta_logo_empresa, conn,
                                       c_id, proveedor, total, compra_items, obs)
            conn.close()
            open_file(path)
            messagebox.showinfo("Aura", f"Compra #{c_id} registrada. Stock actualizado.")
            self._limpiar()
            self.app.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Aura", f"Error: {e}")

    def _limpiar(self):
        self.tabla_carrito.set_sheet_data([])
        self.e_obs.delete(0, 'end')
        self.l_total.configure(text="TOTAL: $0.00")

    def _add_proveedor(self):
        nom = self.e_p_nom.get().strip()
        if not nom:
            return
        v = (nom, self.e_p_cuit.get(), self.e_p_dir.get(),
             self.e_p_tel.get(), self.e_p_mail.get(), self.e_p_cont.get())
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO proveedores VALUES (?,?,?,?,?,?)", v)
        conn.commit(); conn.close()
        self.app.refresh_all_data()

    def update_data(self, productos, proveedores, historial):
        self.cb_prod.configure(values=productos)
        self.cb_prov.configure(values=proveedores)
        self.tabla_hist.set_sheet_data(historial)
