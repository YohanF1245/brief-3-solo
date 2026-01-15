import pandas as pd
import psycopg2
from db_connect import get_connection

def get_death_by_month():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    select
    sum(op.nombre_personnes_decedees),
    make_date(dt.annee , dt.mois, 1) as month
    from  fact_operation as op 
    inner join dim_temps dt 
    on dt.temps_id = op.temps_id 
    group by month
    """)
    df = pd.DataFrame(cur.fetchall())
    df = df.dropna()
    df = df.rename(columns={0: "nombre_personnes_decedees", 1: "month"})
    cur.close()
    conn.close()
    return df
