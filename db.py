import pyodbc
import config


def connect():
    if config.USE_WINDOWS_AUTH:
        connection_string = (
            f"DRIVER={{{config.DRIVER}}};SERVER={config.SERVER};"
            f"DATABASE={config.DATABASE};Trusted_Connection=yes;TrustServerCertificate=yes;"
        )
    else:
        connection_string = (
            f"DRIVER={{{config.DRIVER}}};SERVER={config.SERVER};DATABASE={config.DATABASE};"
            f"UID={config.SQL_USERNAME};PWD={config.SQL_PASSWORD};TrustServerCertificate=yes;"
        )
    return pyodbc.connect(connection_string, timeout=5)


def query(sql, params=(), fetch=True):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        if fetch:
            return cur.fetchall(), [c[0] for c in cur.description] if cur.description else []
        conn.commit()
        return None


def procedure(name, params=(), fetch=True):
    placeholders = ','.join('?' for _ in params)
    return query(f"EXEC dbo.{name} {placeholders}", params, fetch=fetch)
