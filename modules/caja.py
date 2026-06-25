import customtkinter as ctk
from tkinter import messagebox
from tksheet import Sheet
from datetime import datetime
import pandas as pd
from utils.helpers import safe_float
from core.database import get_connection


class CajaModule:
    def __init__(self, app):
        self.app = app
        self._caja_id = None

    def setup(self, tab):
        f_header = ctk.CTkFrame(tab, fg_color=self.app.card_color)
        f_header.pack(fill="x", padx=10, pady=10)

        self.l_estado = ctk.CTkLabel(f_header, text="CAJA CERRADA",
                                      font=("Arial", 16, "bold"), text_color="#e74c3c")
        self.l_estado.pack(side="left", padx=20, pady=15)

        self.l_saldo = ctk.CTkLabel(f_header, text="Saldo: $0.00",
                                     font=("Arial", 20, "bold"), text_color=self.app.accent_color)
        self.l_saldo.pack(side="left", padx=30)

        f_btn = ctk.CTkFrame(f_header, fg_color="transparent")
        f_btn.pack(side="right", padx=20)
        self.btn_abrir = ctk.CTkButton(f_btn, text="ABRIR CAJA", fg_color=self.app.accent_color,
                                        command=self._abrir_caja, width=130)
        self.btn_abrir.pack(side="left", padx=5)
        self.btn_cerrar = ctk.CTkButton(f_btn, text="CERRAR CAJA", fg_color="#e74c3c",
                                         command=self._cerrar_caja, width=130, state="disabled")
        self.btn_cerrar.pack(side="left", padx=5)

        f_mov = ctk.CTkFrame(tab, fg_color=self.app.card_color)
        f_mov.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(f_mov, text="Movimiento Manual:", font=("Arial", 11, "bold")).pack(side="left", padx=10)
        self.cb_tipo = ctk.CTkComboBox(f_mov, values=["INGRESO", "EGRESO"], width=110,
                                        fg_color=self.app.entry_color)
        self.cb_tipo.pack(side="left", padx=5)
        self.e_concepto = ctk.CTkEntry(f_mov, placeholder_text="Concepto", width=200,
                                        fg_color=self.app.entry_color)
        self.e_concepto.pack(side="left", padx=5)
        self.e_monto = ctk.CTkEntry(f_mov, placeholder_text="Monto $", width=100,
                                     fg_color=self.app.entry_color)
        self.e_monto.pack(side="left", padx=5)
        self.cb_metodo = ctk.CTkComboBox(f_mov, values=["Efectivo", "Transferencia", "Débito", "Crédito"],
                                          width=130, fg_color=self.app.entry_color)
        self.cb_metodo.pack(side="left", padx=5)
        ctk.CTkButton(f_mov, text="REGISTRAR", command=self._registrar_movimiento,
                      fg_color="#3498db", width=100).pack(side="left", padx=5)

        f_res = ctk.CTkFrame(tab, fg_color="transparent")
        f_res.pack(fill="x", padx=10, pady=5)

        self._cards_metodo = {}
        for metodo, color in [("Efectivo", "#2ecc71"), ("Transferencia", "#3498db"),
                               ("Débito", "#9b59b6"), ("Crédito", "#e67e22")]:
            cf = ctk.CTkFrame(f_res, fg_color=self.app.card_color, corner_radius=10, width=200)
            cf.pack(side="left", padx=8, expand=True)
            ctk.CTkLabel(cf, text=metodo, font=("Arial", 10, "bold"), text_color="#5c6691").pack(pady=5)
            lbl = ctk.CTkLabel(cf, text="$0.00", font=("Arial", 16, "bold"), text_color=color)
            lbl.pack(pady=5)
            self._cards_metodo[metodo] = lbl

        ctk.CTkLabel(tab, text="MOVIMIENTOS DEL DÍA", font=("Arial", 12, "bold")).pack(pady=5)
        self.tabla = Sheet(tab, headers=["ID", "Hora", "Tipo", "Concepto", "Monto", "Método", "Referencia"])
        self.tabla.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                               table_fg="white", header_fg="white", grid_color="#2e375e")
        self.tabla.set_column_widths([50, 80, 80, 220, 100, 110, 120])
        self.tabla.enable_bindings()
        self.tabla.pack(fill="both", expand=True, padx=10, pady=5)

    def _abrir_caja(self):
        dialogo = ctk.CTkInputDialog(text="Monto inicial de caja (efectivo):", title="Abrir Caja")
        monto_str = dialogo.get_input()
        if monto_str is None:
            return
        monto = safe_float(monto_str)
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO apertura_caja (fecha, monto_inicial, estado) VALUES (?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), monto, "Abierta")
        )
        self._caja_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO caja (fecha, tipo, concepto, monto, metodo, referencia) VALUES (?,?,?,?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), "INGRESO", "Fondo inicial", monto, "Efectivo", f"AperturaCaja#{self._caja_id}")
        )
        conn.commit(); conn.close()
        self.l_estado.configure(text="CAJA ABIERTA", text_color=self.app.accent_color)
        self.btn_abrir.configure(state="disabled")
        self.btn_cerrar.configure(state="normal")
        self.refresh()

    def _cerrar_caja(self):
        conn = get_connection(self.app.ruta_db)
        df = pd.read_sql(
            "SELECT SUM(CASE WHEN tipo='INGRESO' THEN monto ELSE -monto END) FROM caja WHERE DATE(fecha)=?",
            conn, params=(datetime.now().strftime("%Y-%m-%d"),)
        )
        saldo = df.iloc[0, 0] or 0
        if self._caja_id:
            cursor = conn.cursor()
            cursor.execute("UPDATE apertura_caja SET monto_final=?, estado=? WHERE id=?",
                           (saldo, "Cerrada", self._caja_id))
            conn.commit()
        conn.close()
        messagebox.showinfo("Aura", f"Caja cerrada. Saldo final: ${saldo:,.2f}")
        self._caja_id = None
        self.l_estado.configure(text="CAJA CERRADA", text_color="#e74c3c")
        self.btn_abrir.configure(state="normal")
        self.btn_cerrar.configure(state="disabled")
        self.refresh()

    def _registrar_movimiento(self):
        concepto = self.e_concepto.get().strip()
        monto_str = self.e_monto.get().strip()
        if not concepto or not monto_str:
            return
        tipo = self.cb_tipo.get()
        monto = safe_float(monto_str)
        metodo = self.cb_metodo.get()
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO caja (fecha, tipo, concepto, monto, metodo, referencia) VALUES (?,?,?,?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), tipo, concepto, monto, metodo, "Manual")
        )
        conn.commit(); conn.close()
        self.e_concepto.delete(0, 'end')
        self.e_monto.delete(0, 'end')
        self.refresh()

    def refresh(self):
        hoy = datetime.now().strftime("%Y-%m-%d")
        conn = get_connection(self.app.ruta_db)
        df = pd.read_sql(
            "SELECT id, fecha, tipo, concepto, monto, metodo, referencia FROM caja WHERE DATE(fecha)=?",
            conn, params=(hoy,)
        )
        conn.close()
        self.tabla.set_sheet_data(df.values.tolist())

        saldo = sum(r if t == "INGRESO" else -r for t, r in zip(df['tipo'], df['monto']))
        self.l_saldo.configure(text=f"Saldo: ${saldo:,.2f}")

        for metodo, lbl in self._cards_metodo.items():
            sub = df[df['metodo'] == metodo]
            total = sum(r if t == "INGRESO" else -r for t, r in zip(sub['tipo'], sub['monto']))
            lbl.configure(text=f"${total:,.2f}")

    def auto_registrar_venta(self, monto: float, metodo: str, referencia: str):
        """Llamado automáticamente al confirmar una venta cobrada."""
        conn = get_connection(self.app.ruta_db)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO caja (fecha, tipo, concepto, monto, metodo, referencia) VALUES (?,?,?,?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), "INGRESO", "Venta", monto, metodo, referencia)
        )
        conn.commit(); conn.close()
        self.refresh()
