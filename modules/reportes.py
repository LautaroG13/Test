import customtkinter as ctk
from tkinter import messagebox, filedialog
from tksheet import Sheet
from datetime import datetime
import pandas as pd
from core.database import get_connection


class ReportesModule:
    def __init__(self, app):
        self.app = app

    def setup(self, tab):
        f_filtros = ctk.CTkFrame(tab, fg_color=self.app.card_color)
        f_filtros.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(f_filtros, text="Desde:", font=("Arial", 11)).pack(side="left", padx=10)
        self.e_desde = ctk.CTkEntry(f_filtros, width=110, fg_color=self.app.entry_color,
                                     placeholder_text="YYYY-MM-DD")
        self.e_desde.pack(side="left", padx=5)
        self.e_desde.insert(0, datetime.now().strftime("%Y-%m-01"))

        ctk.CTkLabel(f_filtros, text="Hasta:", font=("Arial", 11)).pack(side="left", padx=10)
        self.e_hasta = ctk.CTkEntry(f_filtros, width=110, fg_color=self.app.entry_color,
                                     placeholder_text="YYYY-MM-DD")
        self.e_hasta.pack(side="left", padx=5)
        self.e_hasta.insert(0, datetime.now().strftime("%Y-%m-%d"))

        ctk.CTkLabel(f_filtros, text="Vendedor:", font=("Arial", 11)).pack(side="left", padx=10)
        self.cb_ven = ctk.CTkComboBox(f_filtros, values=["Todos"], width=150, fg_color=self.app.entry_color)
        self.cb_ven.pack(side="left", padx=5)

        ctk.CTkButton(f_filtros, text="GENERAR", command=self.generar,
                      fg_color=self.app.accent_color, width=120).pack(side="left", padx=10)
        ctk.CTkButton(f_filtros, text="EXPORTAR EXCEL", command=self.exportar_excel,
                      fg_color="#27ae60", width=130).pack(side="left", padx=5)

        f_cards = ctk.CTkFrame(tab, fg_color="transparent")
        f_cards.pack(fill="x", padx=10, pady=5)

        self.cards = {}
        for titulo, color in [("Ventas Totales", "#2ecc71"), ("N° Transacciones", "#3498db"),
                               ("Ticket Promedio", "#9b59b6"), ("Gastos del Período", "#e74c3c")]:
            cf = ctk.CTkFrame(f_cards, fg_color=self.app.card_color, corner_radius=12, width=240, height=100)
            cf.pack(side="left", padx=10, expand=True)
            ctk.CTkLabel(cf, text=titulo, font=("Arial", 10, "bold"), text_color="#5c6691").pack(pady=8)
            lbl = ctk.CTkLabel(cf, text="$0.00", font=("Arial", 20, "bold"), text_color=color)
            lbl.pack()
            self.cards[titulo] = lbl

        self.inner_tabs = ctk.CTkTabview(tab, fg_color=self.app.bg_color,
                                          segmented_button_selected_color=self.app.accent_color)
        self.inner_tabs.pack(fill="both", expand=True, padx=10, pady=5)

        for t in ["Ventas por Fecha", "Ranking Productos", "Comisiones Vendedores",
                  "Detalle de Ventas", "Ventas por Cliente"]:
            self.inner_tabs.add(t)

        self.tab_fecha = self._make_sheet(
            self.inner_tabs.tab("Ventas por Fecha"),
            ["Fecha", "Ventas", "Monto Total", "Ticket Promedio"]
        )
        self.tab_productos = self._make_sheet(
            self.inner_tabs.tab("Ranking Productos"),
            ["SKU", "Producto", "Unidades Vendidas", "Total $", "% del Total"]
        )
        self.tab_comisiones = self._make_sheet(
            self.inner_tabs.tab("Comisiones Vendedores"),
            ["Vendedor", "Ventas", "Monto Total", "Comisión %", "Comisión $", "Premio"]
        )
        self.tab_detalle = self._make_sheet(
            self.inner_tabs.tab("Detalle de Ventas"),
            ["ID", "Fecha", "Cliente", "Vendedor", "Total", "Método"]
        )
        self.tab_clientes = self._make_sheet(
            self.inner_tabs.tab("Ventas por Cliente"),
            ["Cliente", "Cantidad", "Total $", "Ticket Promedio"]
        )

        self._last_data = {}

    def _make_sheet(self, parent, headers):
        s = Sheet(parent, headers=headers)
        s.set_options(table_bg=self.app.card_color, header_bg=self.app.entry_color,
                      table_fg="white", header_fg="white", grid_color="#2e375e")
        s.enable_bindings()
        s.pack(fill="both", expand=True, padx=5, pady=5)
        return s

    def generar(self):
        # TODO(fase1-web): reimplementar con JOINs a clientes/vendedores por cliente_id/vendedor_id
        messagebox.showinfo(
            "Aura",
            "Generación de reportes deshabilitada temporalmente.\n"
            "Disponible en la versión web con filtros interactivos (Fase 3)."
        )

    def exportar_excel(self):
        if not self._last_data:
            messagebox.showwarning("Aura", "Primero genere un reporte.")
            return
        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx")],
                initialfile=f"Reporte_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            if not path:
                return
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                for sheet_name, df in self._last_data.items():
                    if not df.empty:
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
            messagebox.showinfo("Aura", f"Exportado en:\n{path}")
        except Exception as e:
            messagebox.showerror("Aura", f"Error al exportar: {e}")

    def update_vendedores(self, vendedores):
        self.cb_ven.configure(values=["Todos"] + vendedores)
