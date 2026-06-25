from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.auth import get_current_user
import backend.services.compras as svc

router = APIRouter(prefix="/api/compras", tags=["compras"])


class ItemCompra(BaseModel):
    sku: str
    producto: str
    cant: int
    costo: float
    subtotal: float


class CompraCreate(BaseModel):
    proveedor_id: Optional[int] = None
    observacion: str = ""
    items: List[ItemCompra]


class ProveedorCreate(BaseModel):
    nombre: str
    cuit: str = ""
    direccion: str = ""
    tel: str = ""
    mail: str = ""
    contacto: str = ""


@router.get("/")
def listar(desde: str, hasta: str, proveedor_id: Optional[int] = None,
           conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.listar_compras(conn, desde, hasta, proveedor_id)


@router.get("/{compra_id}")
def obtener(compra_id: int, conn=Depends(get_db), _user=Depends(get_current_user)):
    c = svc.obtener_compra(conn, compra_id)
    if not c:
        raise HTTPException(404, "Compra no encontrada")
    return c


@router.post("/", status_code=201)
def crear(body: CompraCreate, conn=Depends(get_db), _user=Depends(get_current_user)):
    if not body.items:
        raise HTTPException(400, "La compra debe tener al menos un ítem")
    compra_id = svc.crear_compra(conn, body.model_dump())
    return {"id": compra_id}


@router.get("/proveedores/")
def listar_proveedores(conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.listar_proveedores(conn)


@router.post("/proveedores/", status_code=201)
def crear_proveedor(body: ProveedorCreate, conn=Depends(get_db), _user=Depends(get_current_user)):
    pid = svc.crear_proveedor(conn, body.model_dump())
    return {"id": pid}
