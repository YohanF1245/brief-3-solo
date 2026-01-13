import psycopg2
from db_connect import get_connection

def run_sql_file(path):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()

    conn = get_connection()
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(sql)
    cur.close()
    conn.close()