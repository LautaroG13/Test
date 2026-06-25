import sqlite3
import os
import hashlib


def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def get_connection(ruta_db: str) -> sqlite3.Connection:
    return sqlite3.connect(ruta_db)


def init_db(ruta_db: str):
    try:
        conn = get_connection(ruta_db)
        cursor = conn.cursor()

        cursor.execute('''CREATE TABLE IF NOT EXISTS productos
            (sku TEXT PRIMARY KEY, nombre TEXT, variante TEXT, p_venta REAL,
             stock INTEGER, costo REAL, margen REAL, stock_minimo INTEGER DEFAULT 0)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS clientes
            (nombre TEXT PRIMARY KEY, fiscal TEXT, cuit TEXT, direccion TEXT, tel TEXT, mail TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS ventas
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, cliente TEXT, total REAL,
             metodo TEXT, vendedor TEXT, tipo TEXT, desc_rec REAL, observacion TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS detalle_ventas
            (id_venta INTEGER, sku TEXT, producto TEXT, cant INTEGER, precio REAL, subtotal REAL)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS gastos
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, gasto TEXT, monto REAL, observacion TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS vendedores
            (nombre TEXT PRIMARY KEY, comision REAL, objetivo REAL, premio REAL)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS usuarios
            (usuario TEXT PRIMARY KEY, pass TEXT, rol TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS cta_corriente
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, cliente TEXT, concepto TEXT, monto REAL)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS configuracion
            (empresa TEXT, cuit TEXT, direccion TEXT, telefono TEXT, mail TEXT, inicio TEXT, provincia TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS proveedores
            (nombre TEXT PRIMARY KEY, cuit TEXT, direccion TEXT, tel TEXT, mail TEXT, contacto TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS compras
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, proveedor TEXT,
             total REAL, estado TEXT, observacion TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS detalle_compras
            (id_compra INTEGER, sku TEXT, producto TEXT, cant INTEGER, costo REAL, subtotal REAL)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS caja
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, tipo TEXT,
             concepto TEXT, monto REAL, metodo TEXT, referencia TEXT)''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS apertura_caja
            (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, monto_inicial REAL,
             monto_final REAL, estado TEXT)''')

        _migrate(cursor)

        cursor.execute("SELECT * FROM usuarios WHERE LOWER(usuario)='admin'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO usuarios VALUES ('admin', ?, 'admin')", (hash_password('1234'),))

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error DB init: {e}")


def _migrate(cursor: sqlite3.Cursor):
    _add_column_if_missing(cursor, "ventas", "desc_rec", "REAL DEFAULT 0")
    _add_column_if_missing(cursor, "ventas", "observacion", "TEXT DEFAULT ''")
    _add_column_if_missing(cursor, "productos", "stock_minimo", "INTEGER DEFAULT 0")

    cursor.execute("SELECT usuario, pass FROM usuarios")
    for user, pwd in cursor.fetchall():
        if len(pwd) != 64:
            cursor.execute("UPDATE usuarios SET pass=? WHERE usuario=?", (hash_password(pwd), user))


def _add_column_if_missing(cursor, table, column, definition):
    try:
        cursor.execute(f"SELECT {column} FROM {table} LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
