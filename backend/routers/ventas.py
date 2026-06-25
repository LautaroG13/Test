from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.auth import get_current_user
import backend.services.ventas as svc

router = APIRouter(prefix="/api/ventas", tags=["ventas"])


class ItemVenta(BaseModel):
    sku: str
    producto: str
    cant: int
    precio: float
    subtotal: float


class VentaCreate(BaseModel):
    cliente_id: Optional[int] = None
    vendedor_id: Optional[int] = None
    metodo: str = "Efectivo"
    tipo: str = "Pagado"
    desc_rec: float = 0
    observacion: str = ""
    items: List[ItemVenta]


@router.get("/")
def listar(desde: str, hasta: str,
           vendedor_id: Optional[int] = None,
           cliente_id: Optional[int] = None,
           tipo: Optional[str] = None,
           conn=Depends(get_db),
           _user=Depends(get_current_user)):
    return svc.listar_ventas(conn, desde, hasta, vendedor_id, cliente_id, tipo)


@router.get("/{venta_id}")
def obtener(venta_id: int, conn=Depends(get_db), _user=Depends(get_current_user)):
    v = svc.obtener_venta(conn, venta_id)
    if not v:
        raise HTTPException(404, "Venta no encontrada")
    return v


@router.post("/", status_code=201)
def crear(body: VentaCreate, conn=Depends(get_db), _user=Depends(get_current_user)):
    if not body.items:
        raise HTTPException(400, "La venta debe tener al menos un ítem")
    venta_id = svc.crear_venta(conn, body.model_dump())
    return {"id": venta_id}


@router.delete("/{venta_id}", status_code=204)
def cancelar(venta_id: int, conn=Depends(get_db), _user=Depends(get_current_user)):
    if not svc.cancelar_venta(conn, venta_id):
        raise HTTPException(404, "Venta no encontrada")
