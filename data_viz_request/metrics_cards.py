import pandas as pd
import psycopg2
from db_connect import get_connection

def get_metrics_cards():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    select
	sum(nombre_personnes_secourues) as nombre_personnes_secourues,
	sum(nombre_personnes_decedees) as nombre_personnes_decedees,
	sum(nombre_personnes_impliquees) as nombre_personnes_impliquees,
	sum(nombre_personnes_blessees) as nombre_personnes_blesses,
	sum(nombre_personnes_disparues) as nombre_personnes_disparues,
	count(evenement_id)
from fact_operation as op
    """)
    df = pd.DataFrame(cur.fetchall())
    df = df.rename(columns={0: "nombre_personnes_secourues", 1: "nombre_personnes_decedees", 2: "nombre_personnes_impliquees", 3: "nombre_personnes_blessees", 4: "nombre_personnes_disparues", 5: "nombre_evenements"})
    cur.close()
    conn.close()
    return df