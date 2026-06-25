from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.auth import get_current_user
import backend.services.cta_corriente as svc

router = APIRouter(prefix="/api/cta-corriente", tags=["cta_corriente"])


class PagoCreate(BaseModel):
    monto: float
    observacion: str = ""


@router.get("/resumen")
def resumen(conn=Depends(get_db), _user=Depends(get_current_user)):
    return svc.resumen_clientes(conn)


@router.get("/{cliente_id}")
def movimientos(cliente_id: int, conn=Depends(get_db), _user=Depends(get_current_user)):
    return {
        "saldo": svc.saldo_cliente(conn, cliente_id),
        "movimientos": svc.movimientos_cliente(conn, cliente_id),
    }


@router.post("/{cliente_id}/pago", status_code=201)
def registrar_pago(cliente_id: int, body: PagoCreate,
                   conn=Depends(get_db), _user=Depends(get_current_user)):
    mov_id = svc.registrar_pago(conn, cliente_id, body.monto, body.observacion)
    return {"id": mov_id, "saldo": svc.saldo_cliente(conn, cliente_id)}
