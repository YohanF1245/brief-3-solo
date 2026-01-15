import pandas as pd
import psycopg2
from db_connect import get_connection

def get_meteo_death_influence():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        select op.operation_id, m.vent_force, op.nombre_personnes_decedees from fact_operation as op
        inner join dim_meteo as m 
        on m.meteo_id = op.meteo_id
    """)
    df = pd.DataFrame(cur.fetchall())
    df = df.dropna()
    df = df.rename(columns={0: "operation_id", 1: "vent_force", 2: "nombre_personnes_decedees"})
    cur.close()
    conn.close()
    return df