import pandas as pd
from db_connect import get_connection


def list_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)

    tables = [row[0] for row in cur.fetchall()]

    cur.close()
    conn.close()

    return tables


def load_table(table_name, limit=1000):
    conn = get_connection()

    query = f'SELECT * FROM "{table_name}" LIMIT %s'   # 🔥 safe quoting + limit
    df = pd.read_sql(query, conn, params=[limit])

    conn.close()
    return df
