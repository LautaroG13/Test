import customtkinter as ctk
from tkinter import messagebox, filedialog
from tksheet import Sheet
from datetime import datetime
import pandas as pd
import os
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
        desde = self.e_desde.get().strip()
        hasta = self.e_hasta.get().strip()
        ven_filtro = self.cb_ven.get()

        conn = get_connection(self.app.ruta_db)

        ven_cond = "" if ven_filtro == "Todos" else f" AND vendedor='{ven_filtro}'"
        query_base = f"SELECT * FROM ventas WHERE tipo='Venta' AND fecha BETWEEN '{desde}' AND '{hasta} 23:59:59'{ven_cond}"

        df_v = pd.read_sql(query_base, conn)
        df_g = pd.read_sql(f"SELECT * FROM gastos WHERE fecha BETWEEN '{desde}' AND '{hasta}'", conn)
        df_det = pd.read_sql(
            f"SELECT dv.*, v.fecha, v.cliente, v.vendedor FROM detalle_ventas dv "
            f"JOIN ventas v ON dv.id_venta=v.id "
            f"WHERE v.tipo='Venta' AND v.fecha BETWEEN '{desde}' AND '{hasta} 23:59:59'{ven_cond}", conn
        )
        df_vend = pd.read_sql("SELECT * FROM vendedores", conn)
        conn.close()

        total_ventas = df_v['total'].sum() if not df_v.empty else 0
        n_trans = len(df_v)
        ticket_prom = (total_ventas / n_trans) if n_trans > 0 else 0
        total_gastos = df_g['monto'].sum() if not df_g.empty else 0

        self.cards["Ventas Totales"].configure(text=f"${total_ventas:,.2f}")
        self.cards["N° Transacciones"].configure(text=str(n_trans))
        self.cards["Ticket Promedio"].configure(text=f"${ticket_prom:,.2f}")
        self.cards["Gastos del Período"].configure(text=f"${total_gastos:,.2f}")

        if not df_v.empty:
            df_v['dia'] = df_v['fecha'].str[:10]
            por_fecha = df_v.groupby('dia').agg(
                ventas=('id', 'count'), total=('total', 'sum')
            ).reset_index()
            por_fecha['ticket'] = por_fecha['total'] / por_fecha['ventas']
            self.tab_fecha.set_sheet_data(por_fecha.values.tolist())
        else:
            self.tab_fecha.set_sheet_data([])

        if not df_det.empty:
            rank = df_det.groupby(['sku', 'producto']).agg(
                unidades=('cant', 'sum'), total=('subtotal', 'sum')
            ).reset_index().sort_values('total', ascending=False)
            total_gral = rank['total'].sum()
            rank['pct'] = (rank['total'] / total_gral * 100).round(1).astype(str) + '%'
            self.tab_productos.set_sheet_data(rank.values.tolist())
        else:
            self.tab_productos.set_sheet_data([])

        if not df_v.empty and not df_vend.empty:
            filas = []
            for _, vend in df_vend.iterrows():
                ventas_vend = df_v[df_v['vendedor'] == vend['nombre']]
                monto = ventas_vend['total'].sum()
                n = len(ventas_vend)
                com_pct = vend['comision']
                com_monto = monto * com_pct / 100
                premio = vend['premio'] if monto >= vend['objetivo'] else 0
                filas.append([vend['nombre'], n, f"{monto:.2f}", f"{com_pct}%",
                               f"{com_monto:.2f}", f"{premio:.2f}"])
            self.tab_comisiones.set_sheet_data(filas)
        else:
            self.tab_comisiones.set_sheet_data([])

        if not df_v.empty:
            cols = ['id', 'fecha', 'cliente', 'vendedor', 'total', 'metodo']
            self.tab_detalle.set_sheet_data(df_v[cols].values.tolist())

        if not df_v.empty:
            por_cli = df_v.groupby('cliente').agg(
                cant=('id', 'count'), total=('total', 'sum')
            ).reset_index()
            por_cli['ticket'] = (por_cli['total'] / por_cli['cant']).round(2)
            por_cli = por_cli.sort_values('total', ascending=False)
            self.tab_clientes.set_sheet_data(por_cli.values.tolist())

        self._last_data = {'ventas': df_v, 'detalle': df_det, 'gastos': df_g}

    def exportar_excel(self):
        if not self._last_data:
            messagebox.showwarning("Aura", "Primero genere un reporte.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"Reporte_{datetime.now().strftime('%Y%m%d')}.xlsx"
        )
        if not path:
            return
        try:
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                if not self._last_data['ventas'].empty:
                    self._last_data['ventas'].to_excel(writer, sheet_name='Ventas', index=False)
                if not self._last_data['detalle'].empty:
                    self._last_data['detalle'].to_excel(writer, sheet_name='Detalle', index=False)
                if not self._last_data['gastos'].empty:
                    self._last_data['gastos'].to_excel(writer, sheet_name='Gastos', index=False)
            messagebox.showinfo("Aura", f"Exportado en:\n{path}")
        except Exception as e:
            messagebox.showerror("Aura", f"Error al exportar: {e}")

    def update_vendedores(self, vendedores):
        self.cb_ven.configure(values=["Todos"] + vendedores)
