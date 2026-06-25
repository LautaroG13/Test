import os
import json
import hmac
import hashlib
import base64
import time

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from .database import get_db, hash_password

SECRET_KEY = os.environ.get("AURA_SECRET", "aura-dev-secret-change-in-prod").encode()
ACCESS_TOKEN_EXPIRE_SECONDS = 8 * 60 * 60  # 8 hours

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    pad = 4 - len(s) % 4
    return base64.urlsafe_b64decode(s + "=" * (pad % 4))


def _sign(header_b64: str, payload_b64: str) -> str:
    msg = f"{header_b64}.{payload_b64}".encode()
    sig = hmac.new(SECRET_KEY, msg, hashlib.sha256).digest()
    return _b64url(sig)


def authenticate_user(conn, username: str, password: str):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, usuario, rol FROM usuarios WHERE LOWER(usuario)=? AND pass=?",
        (username.strip().lower(), hash_password(password.strip()))
    )
    row = cursor.fetchone()
    if not row:
        return None
    return {"id": row[0], "usuario": row[1], "rol": row[2]}


def create_access_token(data: dict) -> str:
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = data.copy()
    payload["exp"] = int(time.time()) + ACCESS_TOKEN_EXPIRE_SECONDS
    payload_b64 = _b64url(json.dumps(payload).encode())
    sig = _sign(header, payload_b64)
    return f"{header}.{payload_b64}.{sig}"


def _verify_token(token: str) -> dict:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("bad format")
        header_b64, payload_b64, sig = parts
        expected = _sign(header_b64, payload_b64)
        if not hmac.compare_digest(sig, expected):
            raise ValueError("bad signature")
        payload = json.loads(_b64url_decode(payload_b64))
        if payload.get("exp", 0) < time.time():
            raise ValueError("expired")
        return payload
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e


def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = _verify_token(token)
    usuario = payload.get("sub")
    rol = payload.get("rol")
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
    return {"usuario": usuario, "rol": rol}


def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Se requiere rol admin")
    return current_user
