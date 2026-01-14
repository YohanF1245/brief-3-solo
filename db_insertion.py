import pandas as pd
from psycopg2.extras import execute_values
from db_connect import get_connection

PKEYS = {
    "dim_temps": "temps_id",
    "dim_lieu": "lieu_id",
    "dim_meteo": "meteo_id",
    "dim_evenement": "evenement_id",
    "dim_contexte": "contexte_id",
    "dim_flotteur": "flotteur_id",
    "fact_operation": "operation_id"
}

INSERT_ORDER = list(PKEYS.keys())

def insert_df(conn, table, df):
    if df.empty:
        return 0

    cols = list(df.columns)
    values = [
        tuple(None if pd.isna(v) else v for v in row)
        for row in df.itertuples(index=False)
    ]

    sql = f"""
        INSERT INTO {table} ({','.join(cols)})
        VALUES %s
        ON CONFLICT ({PKEYS[table]}) DO NOTHING
    """

    with conn.cursor() as cur:
        execute_values(cur, sql, values, page_size=1000)

    conn.commit()
    return len(values)


def load_to_db(normalized, progress=None):
    conn = get_connection()

    results = {}

    total = len(INSERT_ORDER)

    for i, table in enumerate(INSERT_ORDER):
        rows = insert_df(conn, table, normalized[table])
        results[table] = rows

        if progress:
            progress.progress((i + 1) / total, f"{table}: {rows} lignes")

    conn.close()
    return results
