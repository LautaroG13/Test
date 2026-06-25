from typing import Optional
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
import io

from backend.core.database import get_db
from backend.core.auth import get_current_user
import backend.services.reportes as svc

router = APIRouter(prefix="/api/reportes", tags=["reportes"])


@router.get("/kpis")
def kpis(desde: str, hasta: str, conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.kpis(conn, desde, hasta)


@router.get("/ventas-por-fecha")
def ventas_fecha(desde: str, hasta: str, vendedor_id: Optional[int] = None,
                 conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.ventas_por_fecha(conn, desde, hasta, vendedor_id)


@router.get("/ranking-productos")
def ranking(desde: str, hasta: str, vendedor_id: Optional[int] = None,
            conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.ranking_productos(conn, desde, hasta, vendedor_id)


@router.get("/comisiones")
def comisiones(desde: str, hasta: str, conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.comisiones_vendedores(conn, desde, hasta)


@router.get("/clientes")
def clientes(desde: str, hasta: str, conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.ventas_por_cliente(conn, desde, hasta)


@router.get("/exportar-excel")
def exportar(desde: str, hasta: str, conn=Depends(get_db), _user=Depends(get_current_user)):
    try:
        import pandas as pd

        sheets = {
            "KPIs": pd.DataFrame([svc.kpis(conn, desde, hasta)]),
            "Ventas por Fecha": pd.DataFrame(svc.ventas_por_fecha(conn, desde, hasta)),
            "Ranking Productos": pd.DataFrame(svc.ranking_productos(conn, desde, hasta)),
            "Comisiones": pd.DataFrame(svc.comisiones_vendedores(conn, desde, hasta)),
            "Clientes": pd.DataFrame(svc.ventas_por_cliente(conn, desde, hasta)),
        }
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            for name, df in sheets.items():
                if not df.empty:
                    df.to_excel(writer, sheet_name=name, index=False)
        buf.seek(0)
        filename = f"Reporte_{desde}_a_{hasta}.xlsx"
        return StreamingResponse(
            buf,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except ImportError:
        from fastapi import HTTPException
        raise HTTPException(500, "openpyxl no instalado")
