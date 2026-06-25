import os
import sys
import customtkinter as ctk
from PIL import Image
from tkinter import messagebox
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import init_db, get_connection
from core.auth import validar_usuario
from modules.dashboard import DashboardModule
from modules.ventas import VentasModule
from modules.cta_corriente import CtaCorrienteModule
from modules.presupuestos import PresupuestosModule
from modules.productos import ProductosModule
from modules.clientes import ClientesModule
from modules.gastos import GastosModule
from modules.vendedores import VendedoresModule
from modules.usuarios import UsuariosModule
from modules.configuracion import ConfiguracionModule
from modules.compras import ComprasModule
from modules.caja import CajaModule
from modules.reportes import ReportesModule


class AuraERP:
    def __init__(self):
        self.ruta_base = os.path.dirname(os.path.abspath(__file__))
        self.ruta_db = os.path.join(self.ruta_base, "AuraDB.db")
        self.ruta_logo_aura = os.path.join(self.ruta_base, "Aura-Logo.png")
        self.ruta_logo_empresa = os.path.join(self.ruta_base, "Recursos", "Logos", "logo_empresa.png")

        self.bg_color = "#0a0e1a"
        self.card_color = "#161b2e"
        self.entry_color = "#1f253d"
        self.accent_color = "#2ecc71"

        self.usuario_actual = ""
        self.rol_actual = ""

        self.root = ctk.CTk()
        self.root.title("Aura ERP Pro - v11.0")
        self.root.geometry("1500x960")
        ctk.set_appearance_mode("dark")

        self._setup_folders()
        init_db(self.ruta_db)
        self._mostrar_login()

    def _setup_folders(self):
        for path in ["Recursos/Logos", "Documentos/Presupuestos", "Documentos/Recibos",
                     "Documentos/Resumenes", "Documentos/Compras", "DB"]:
            os.makedirs(os.path.join(self.ruta_base, path), exist_ok=True)

    def _mostrar_login(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.configure(fg_color=self.bg_color)

        f = ctk.CTkFrame(self.root, fg_color="transparent")
        f.place(relx=0.5, rely=0.5, anchor="center")

        if os.path.exists(self.ruta_logo_aura):
            try:
                img = ctk.CTkImage(Image.open(self.ruta_logo_aura), size=(220, 220))
                ctk.CTkLabel(f, image=img, text="").pack(pady=10)
            except Exception:
                pass

        ctk.CTkLabel(f, text="AURA ERP Pro", font=("Arial", 22, "bold"),
                     text_color=self.accent_color).pack(pady=5)

        self._u_ent = ctk.CTkEntry(f, placeholder_text="Usuario", width=300, height=45,
                                    justify="center", fg_color=self.entry_color)
        self._u_ent.pack(pady=10)
        self._p_ent = ctk.CTkEntry(f, placeholder_text="Contraseña", show="*", width=300, height=45,
                                    justify="center", fg_color=self.entry_color)
        self._p_ent.pack(pady=10)
        self._p_ent.bind("<Return>", lambda e: self._login())

        ctk.CTkButton(f, text="ENTRAR AL SISTEMA", command=self._login,
                      fg_color=self.accent_color, width=300, height=45,
                      font=("Arial", 14, "bold")).pack(pady=20)

    def _login(self):
        result = validar_usuario(self.ruta_db, self._u_ent.get(), self._p_ent.get())
        if result:
            self.usuario_actual, self.rol_actual = result
            self._cargar_erp()
        else:
            messagebox.showerror("Aura", "Credenciales incorrectas")

    def _cargar_erp(self):
        for w in self.root.winfo_children():
            w.destroy()

        header = ctk.CTkFrame(self.root, height=60, fg_color=self.card_color, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header,
                     text=f"AURA ERP  |  {self.usuario_actual.upper()}  ({self.rol_actual.upper()})",
                     text_color="white", font=("Arial", 13, "bold")).pack(side="left", padx=25)
        ctk.CTkButton(header, text="Cerrar Sesión", width=110, fg_color="#e74c3c",
                      command=self._mostrar_login).pack(side="right", padx=15, pady=10)

        self.tabs = ctk.CTkTabview(self.root, fg_color=self.bg_color,
                                    segmented_button_selected_color=self.accent_color,
                                    segmented_button_unselected_hover_color=self.card_color)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        vistas = ["Dashboard", "Ventas", "Caja", "Cta. Corriente", "Presupuestos",
                  "Productos", "Compras", "Clientes", "Gastos", "Vendedores", "Reportes"]
        if self.rol_actual == "admin":
            vistas += ["Usuarios", "Configuración"]

        for v in vistas:
            self.tabs.add(v)

        self.mod_dashboard = DashboardModule(self)
        self.mod_ventas = VentasModule(self)
        self.mod_caja = CajaModule(self)
        self.mod_cta = CtaCorrienteModule(self)
        self.mod_presupuestos = PresupuestosModule(self)
        self.mod_productos = ProductosModule(self)
        self.mod_compras = ComprasModule(self)
        self.mod_clientes = ClientesModule(self)
        self.mod_gastos = GastosModule(self)
        self.mod_vendedores = VendedoresModule(self)
        self.mod_reportes = ReportesModule(self)

        self.mod_dashboard.setup(self.tabs.tab("Dashboard"))
        self.mod_ventas.setup(self.tabs.tab("Ventas"))
        self.mod_caja.setup(self.tabs.tab("Caja"))
        self.mod_cta.setup(self.tabs.tab("Cta. Corriente"))
        self.mod_presupuestos.setup(self.tabs.tab("Presupuestos"))
        self.mod_productos.setup(self.tabs.tab("Productos"))
        self.mod_compras.setup(self.tabs.tab("Compras"))
        self.mod_clientes.setup(self.tabs.tab("Clientes"))
        self.mod_gastos.setup(self.tabs.tab("Gastos"))
        self.mod_vendedores.setup(self.tabs.tab("Vendedores"))
        self.mod_reportes.setup(self.tabs.tab("Reportes"))

        if self.rol_actual == "admin":
            self.mod_usuarios = UsuariosModule(self)
            self.mod_config = ConfiguracionModule(self)
            self.mod_usuarios.setup(self.tabs.tab("Usuarios"))
            self.mod_config.setup(self.tabs.tab("Configuración"))
        else:
            self.mod_usuarios = None
            self.mod_config = None

        self.refresh_all_data()

    def refresh_all_data(self):
        conn = get_connection(self.ruta_db)

        p_df = pd.read_sql("SELECT * FROM productos", conn)
        self.mod_productos.set_data(p_df.values.tolist())
        prod_combo = [f"{r[0]} | {r[1]} | ${r[3]}" for r in p_df.values]

        c_df = pd.read_sql("SELECT * FROM clientes", conn)
        self.mod_clientes.set_data(c_df.values.tolist())
        clientes = c_df['nombre'].tolist() if not c_df.empty else []

        v_df = pd.read_sql("SELECT * FROM vendedores", conn)
        self.mod_vendedores.set_data(v_df.values.tolist())
        vendedores = v_df['nombre'].tolist() if not v_df.empty else []

        prov_df = pd.read_sql("SELECT nombre FROM proveedores", conn)
        proveedores = prov_df['nombre'].tolist() if not prov_df.empty else []

        comp_df = pd.read_sql(
            "SELECT c.id, c.fecha, p.nombre AS proveedor, c.total, c.estado "
            "FROM compras c LEFT JOIN proveedores p ON c.proveedor_id = p.id",
            conn
        )

        g_df = pd.read_sql("SELECT fecha, gasto, monto, observacion FROM gastos", conn)
        self.mod_gastos.set_data(g_df.values.tolist())

        pre_df = pd.read_sql(
            "SELECT v.id, v.fecha, cl.nombre AS cliente, v.total, v.metodo, ve.nombre AS vendedor "
            "FROM ventas v "
            "LEFT JOIN clientes cl ON v.cliente_id = cl.id "
            "LEFT JOIN vendedores ve ON v.vendedor_id = ve.id "
            "WHERE v.tipo = 'Presupuesto'",
            conn
        )
        self.mod_presupuestos.set_data(pre_df.values.tolist())

        if self.mod_usuarios:
            u_df = pd.read_sql("SELECT * FROM usuarios", conn)
            self.mod_usuarios.set_data(u_df.values.tolist())

        if self.mod_config:
            conf_df = pd.read_sql("SELECT * FROM configuracion", conn)
            if not conf_df.empty:
                self.mod_config.load_config(conf_df.iloc[0].tolist())

        conn.close()

        self.mod_ventas.update_combos(clientes, vendedores, prod_combo)
        self.mod_cta.update_clientes(clientes)
        self.mod_compras.update_data(prod_combo, proveedores, comp_df.values.tolist())
        self.mod_reportes.update_vendedores(vendedores)

        self.mod_dashboard.refresh()
        self.mod_caja.refresh()


if __name__ == "__main__":
    app = AuraERP()
    app.root.mainloop()
