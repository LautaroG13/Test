import os
import platform
from tkinter import messagebox


def open_file(path: str):
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            os.system(f"open '{path}'")
        else:
            os.system(f"xdg-open '{path}' &")
    except Exception:
        messagebox.showinfo("Aura", f"Documento generado en:\n{path}")


def safe_float(val, default=0.0) -> float:
    try:
        return float(str(val).replace(',', '.').replace('$', '').strip())
    except (ValueError, TypeError):
        return default


def safe_int(val, default=0) -> int:
    try:
        return int(str(val).strip())
    except (ValueError, TypeError):
        return default
