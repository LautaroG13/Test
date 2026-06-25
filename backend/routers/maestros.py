"""
CRUD endpoints for master tables: clientes, vendedores, productos.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.auth import get_current_user, require_admin

router = APIRouter(prefix="/api", tags=["maestros"])


# ── Clientes ────────────────────────────────────────────────────────────────

class ClienteIn(BaseModel):
    nombre: str
    fiscal: str = ""
    cuit: str = ""
    direccion: str = ""
    tel: str = ""
    mail: str = ""


@router.get("/clientes")
def listar_clientes(conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, fiscal, cuit, direccion, tel, mail FROM clientes ORDER BY nombre")
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


@router.post("/clientes", status_code=201)
def crear_cliente(body: ClienteIn, conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO clientes (nombre, fiscal, cuit, direccion, tel, mail) VALUES (?,?,?,?,?,?)",
        (body.nombre, body.fiscal, body.cuit, body.direccion, body.tel, body.mail)
    )
    conn.commit()
    return {"id": cursor.lastrowid}


@router.delete("/clientes/{cliente_id}", status_code=204)
def eliminar_cliente(cliente_id: int, conn=Depends(get_db), _u=Depends(require_admin)):
    conn.cursor().execute("DELETE FROM clientes WHERE id=?", (cliente_id,))
    conn.commit()


# ── Vendedores ─────────────────────────────────────────────────────────────

class VendedorIn(BaseModel):
    nombre: str
    comision: float = 0
    objetivo: float = 0
    premio: float = 0


@router.get("/vendedores")
def listar_vendedores(conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, comision, objetivo, premio FROM vendedores ORDER BY nombre")
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


@router.post("/vendedores", status_code=201)
def crear_vendedor(body: VendedorIn, conn=Depends(get_db), _u=Depends(require_admin)):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO vendedores (nombre, comision, objetivo, premio) VALUES (?,?,?,?)",
        (body.nombre, body.comision, body.objetivo, body.premio)
    )
    conn.commit()
    return {"id": cursor.lastrowid}


# ── Productos ──────────────────────────────────────────────────────────────

class ProductoIn(BaseModel):
    sku: str
    nombre: str
    variante: str = ""
    p_venta: float = 0
    stock: int = 0
    costo: float = 0
    margen: float = 0
    stock_minimo: int = 0


@router.get("/productos")
def listar_productos(conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute("SELECT sku, nombre, variante, p_venta, stock, costo, margen, stock_minimo FROM productos ORDER BY nombre")
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


@router.post("/productos", status_code=201)
def crear_producto(body: ProductoIn, conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO productos (sku, nombre, variante, p_venta, stock, costo, margen, stock_minimo) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (body.sku, body.nombre, body.variante, body.p_venta,
         body.stock, body.costo, body.margen, body.stock_minimo)
    )
    conn.commit()
    return {"sku": body.sku}


@router.get("/productos/bajo-stock")
def bajo_stock(conn=Depends(get_db), _u=Depends(get_current_user)):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT sku, nombre, stock, stock_minimo FROM productos WHERE stock <= stock_minimo ORDER BY stock"
    )
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]
