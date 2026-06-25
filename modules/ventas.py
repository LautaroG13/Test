import sqlite3
import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from datetime import datetime
from utils.helpers import safe_float, safe_int, open_file
from core.pdf_engine import generate_presupuesto_pdf
from core.database import get_connection


class VentasModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_top = ctk.CTkFrame(tab, fg_color="transparent")
        f_top.pack(fill="x", padx=10, pady=10)

        self.cb_cli = ctk.CTkComboBox(f_top, values=[], width=200, fg_color=self.app.entry_color)
        self.cb_cli.pack(side="left", padx=5)
        self.cb_ven = ctk.CTkComboBox(f_top, values=[], width=150, fg_color=self.app.entry_color)
        self.cb_ven.pack(side="left", padx=5)
        self.cb_prod = ctk.CTkComboBox(f_top, values=[], width=350, fg_color=self.app.entry_color)
        self.cb_prod.pack(side="left", padx=5)
        self.e_cant = ctk.CTkEntry(f_top, width=60, fg_color=self.app.entry_color)
        self.e_cant.pack(side="left", padx=5)
        self.e_cant.insert(0, "1")
        ctk.CTkButton(f_top, text="Añadir Item", command=self._add_item,
                      fg_color="#3498db", width=100).pack(side="left", padx=5)
        ctk.CTkButton(f_top, text="Quitar Selec.", command=self._quitar_item,
                      fg_color="#e74c3c", width=100).pack(side="left", padx=5)

        self.tabla = Sheet(tab, headers=["SKU", "Producto", "Cant", "Precio", "Subtotal"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.set_column_widths([120, 400, 80, 120, 150])
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=5)

        f_bot = ctk.CTkFrame(tab, fg_color=self.app.card_color)
        f_bot.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(f_bot, text="Observación:").pack(side="left", padx=5)
        self.e_obs = ctk.CTkEntry(f_bot, width=250, fg_color=self.app.entry_color,
                                  placeholder_text="Notas de la venta...")
        self.e_obs.pack(side="left", padx=5)

        ctk.CTkLabel(f_bot, text="Ajuste (+/-):").pack(side="left", padx=5)
        self.e_desc = ctk.CTkEntry(f_bot, width=70, fg_color=self.app.entry_color)
        self.e_desc.pack(side="left", padx=2)
        self.e_desc.insert(0, "0")
        self.e_desc.bind("<KeyRelease>", lambda e: self._recalc())
        self.cb_tipo = ctk.CTkComboBox(f_bot, values=["%", "$"], width=60)
        self.cb_tipo.pack(side="left", padx=2)
        self.cb_tipo.set("%")
        self.cb_tipo.configure(command=lambda x: self._recalc())

        self.l_sub = ctk.CTkLabel(f_bot, text="Subtotal: $0.00", font=("Arial", 12), text_color="gray")
        self.l_sub.pack(side="right", padx=10)
        self.l_tot = ctk.CTkLabel(f_bot, text="TOTAL: $0.00",
                                   font=("Arial", 22, "bold"), text_color=self.app.accent_color)
        self.l_tot.pack(side="right", padx=20)
        ctk.CTkButton(f_bot, text="PRESUPUESTO", fg_color="#34495e",
                      command=lambda: self._finalizar("Presupuesto")).pack(side="right", padx=5)
        ctk.CTkButton(f_bot, text="A CTA. CTE.", fg_color="#3498db",
                      command=lambda: self._finalizar("Deuda")).pack(side="right", padx=5)
        ctk.CTkButton(f_bot, text="COBRAR", fg_color=self.app.accent_color,
                      command=lambda: self._finalizar("Pagado")).pack(side="right", padx=5)

    def _add_item(self):
        sel = self.cb_prod.get()
        if " | " not in sel:
            return
        try:
            p = sel.split(" | ")
            cant = safe_int(self.e_cant.get(), 1)
            precio = safe_float(p[2].replace("$", ""))
            self.tabla.insert_row([p[0], p[1], cant, f"{precio:.2f}", f"{cant * precio:.2f}"])
            self.tabla.redraw()
            self._recalc()
        except Exception:
            pass

    def _quitar_item(self):
        sel = self.tabla.get_currently_selected()
        if sel:
            r = sel[0] if isinstance(sel, (list, tuple)) else sel.row
            self.tabla.delete_row(r)
            self.tabla.redraw()
            self._recalc()

    def _recalc(self):
        try:
            d = self.tabla.get_sheet_data()
            sub = sum(safe_float(r[4]) for r in d if len(r) >= 5)
            val = safe_float(self.e_desc.get())
            ajuste = sub * (val / 100) if self.cb_tipo.get() == "%" else val
            total = sub + ajuste
            self.l_sub.configure(text=f"Subtotal: ${sub:.2f}")
            self.l_tot.configure(text=f"TOTAL: ${max(0, total):.2f}")
        except Exception:
            pass

    def _finalizar(self, modo: str):
        try:
            t_str = self.l_tot.cget("text").replace("TOTAL: $", "").replace(",", "").strip()
            tot = safe_float(t_str)
            cli = self.cb_cli.get()
            ven = self.cb_ven.get()
            items = self.tabla.get_sheet_data()
            obs = self.e_obs.get()
            if not items or tot <= 0:
                return

            conn = get_connection(self.app.ruta_db)
            cursor = conn.cursor()
            dv = safe_float(self.e_desc.get())
            tipo = 'Presupuesto' if modo == 'Presupuesto' else 'Venta'

            cursor.execute(
                "INSERT INTO ventas (fecha, cliente, total, metodo, vendedor, tipo, desc_rec, observacion) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M"), cli, tot, modo, ven, tipo, dv, obs)
            )
            v_id = cursor.lastrowid

            for r in items:
                if len(r) >= 5:
                    cursor.execute("INSERT INTO detalle_ventas VALUES (?,?,?,?,?,?)",
                                   (v_id, r[0], r[1], safe_int(r[2]), safe_float(r[3]), safe_float(r[4])))
                    if modo != "Presupuesto":
                        cursor.execute("UPDATE productos SET stock = stock - ? WHERE sku=?",
                                       (safe_int(r[2]), r[0]))

            if modo == "Deuda":
                cursor.execute(
                    "INSERT INTO cta_corriente (fecha, cliente, concepto, monto) VALUES (?,?,?,?)",
                    (datetime.now().strftime("%Y-%m-%d"), cli, f"Venta ID {v_id}", tot)
                )

            conn.commit()

            if modo == "Presupuesto":
                path = generate_presupuesto_pdf(
                    self.app.ruta_base, self.app.ruta_logo_empresa, conn,
                    v_id, cli, tot, ven, items, "PRESUPUESTO", obs
                )
                open_file(path)

            conn.close()
            messagebox.showinfo("Aura", "Registro exitoso")
            self.tabla.set_sheet_data([])
            self.e_obs.delete(0, 'end')
            self._recalc()
            self.app.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Aura Error", f"Fallo: {e}")

    def update_combos(self, clientes, vendedores, productos):
        self.cb_cli.configure(values=clientes)
        self.cb_ven.configure(values=vendedores)
        self.cb_prod.configure(values=productos)
