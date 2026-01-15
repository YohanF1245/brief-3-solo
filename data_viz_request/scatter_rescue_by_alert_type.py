import pandas as pd
import psycopg2
from db_connect import get_connection

def get_scatter_rescue_by_alert_type():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    select
	sum(op.nombre_personnes_secourues) as nb_secour,
	count(de.moyen_alerte) as nombre_alert,
	de.moyen_alerte  as moyen_alerte,
	case
		when op.distance_cote_metres < 10000 then '0-10 km'
		when op.distance_cote_metres < 50000 then '10-50 km'
		when op.distance_cote_metres < 100000 then '50-100km'
		else '100km ou plus'
	end as distance_cote_range
from fact_operation as op
inner join dim_evenement de 
on de.evenement_id = op.evenement_id 
group by de.moyen_alerte, distance_cote_range  
""")
    df = pd.DataFrame(cur.fetchall())
    df = df.rename(columns={0: "nb_secour", 1: "nombre_alert", 2: "moyen_alerte", 3: "distance_cote_range"})
    cur.close()
    conn.close()
    return df