import os
import sys

# Ensure repo root is on path so desktop core/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routers import auth, ventas, compras, cta_corriente, reportes, maestros
from backend.core.database import DB_PATH
from core.database import init_db

# Ensure DB schema is current on startup
init_db(DB_PATH)

app = FastAPI(
    title="Aura ERP API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(ventas.router)
app.include_router(compras.router)
app.include_router(cta_corriente.router)
app.include_router(reportes.router)
app.include_router(maestros.router)

# Serve the minimal frontend
_frontend = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend):
    app.mount("/static", StaticFiles(directory=os.path.join(_frontend, "static")), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(os.path.join(_frontend, "index.html"))
