import sqlite3
import hashlib


def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def get_connection(ruta_db: str) -> sqlite3.Connection:
    conn = sqlite3.connect(ruta_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(ruta_db: str):
    try:
        conn = get_connection(ruta_db)
        cursor = conn.cursor()

        # ── Master tables (integer PKs) ────────────────────────────────────
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre    TEXT NOT NULL UNIQUE,
                fiscal    TEXT,
                cuit      TEXT,
                direccion TEXT,
                tel       TEXT,
                mail      TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vendedores (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre    TEXT NOT NULL UNIQUE,
                comision  REAL DEFAULT 0,
                objetivo  REAL DEFAULT 0,
                premio    REAL DEFAULT 0
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proveedores (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre    TEXT NOT NULL UNIQUE,
                cuit      TEXT,
                direccion TEXT,
                tel       TEXT,
                mail      TEXT,
                contacto  TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL UNIQUE,
                pass    TEXT NOT NULL,
                rol     TEXT NOT NULL
            )
        ''')

        # ── Products (SKU is a valid natural business PK) ──────────────────
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                sku          TEXT PRIMARY KEY,
                nombre       TEXT,
                variante     TEXT,
                p_venta      REAL,
                stock        INTEGER DEFAULT 0,
                costo        REAL,
                margen       REAL,
                stock_minimo INTEGER DEFAULT 0
            )
        ''')

        # ── Transaction tables (integer FKs, no denormalized name columns) ─
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ventas (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha       TEXT,
                cliente_id  INTEGER REFERENCES clientes(id),
                total       REAL,
                metodo      TEXT,
                vendedor_id INTEGER REFERENCES vendedores(id),
                tipo        TEXT,
                desc_rec    REAL DEFAULT 0,
                observacion TEXT DEFAULT ""
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id_venta INTEGER REFERENCES ventas(id),
                sku      TEXT,
                producto TEXT,
                cant     INTEGER,
                precio   REAL,
                subtotal REAL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gastos (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha       TEXT,
                gasto       TEXT,
                monto       REAL,
                observacion TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cta_corriente (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha      TEXT,
                cliente_id INTEGER REFERENCES clientes(id),
                concepto   TEXT,
                monto      REAL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS compras (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha        TEXT,
                proveedor_id INTEGER REFERENCES proveedores(id),
                total        REAL,
                estado       TEXT,
                observacion  TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detalle_compras (
                id_compra INTEGER REFERENCES compras(id),
                sku       TEXT,
                producto  TEXT,
                cant      INTEGER,
                costo     REAL,
                subtotal  REAL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS caja (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha      TEXT,
                tipo       TEXT,
                concepto   TEXT,
                monto      REAL,
                metodo     TEXT,
                referencia TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS apertura_caja (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha         TEXT,
                monto_inicial REAL,
                monto_final   REAL,
                estado        TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                id        INTEGER PRIMARY KEY DEFAULT 1,
                empresa   TEXT,
                cuit      TEXT,
                direccion TEXT,
                telefono  TEXT,
                mail      TEXT,
                inicio    TEXT,
                provincia TEXT
            )
        ''')

        _migrate(cursor)

        cursor.execute("SELECT id FROM usuarios WHERE LOWER(usuario)='admin'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO usuarios (usuario, pass, rol) VALUES (?, ?, ?)",
                ('admin', hash_password('1234'), 'admin')
            )

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error DB init: {e}")


def _migrate(cursor: sqlite3.Cursor):
    """
    Forward-only migrations for existing installations.
    Safe to run on empty or pre-existing databases.

    To import a legacy AuraDB.db (TEXT-keyed tables from the original schema),
    use scripts/migrate_legacy.py — it backfills integer IDs and remaps TEXT
    references to integer FKs before running init_db().
    """
    _add_column_if_missing(cursor, "ventas", "desc_rec", "REAL DEFAULT 0")
    _add_column_if_missing(cursor, "ventas", "observacion", "TEXT DEFAULT ''")
    _add_column_if_missing(cursor, "productos", "stock_minimo", "INTEGER DEFAULT 0")

    try:
        cursor.execute("SELECT usuario, pass FROM usuarios")
        for user, pwd in cursor.fetchall():
            if len(pwd) != 64:
                cursor.execute(
                    "UPDATE usuarios SET pass=? WHERE usuario=?",
                    (hash_password(pwd), user)
                )
    except Exception:
        pass


def _add_column_if_missing(cursor, table, column, definition):
    try:
        cursor.execute(f"SELECT {column} FROM {table} LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
