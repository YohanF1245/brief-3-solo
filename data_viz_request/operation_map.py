from db_connect import get_connection
import pandas as pd
def get_operations_coordinates():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT longitude, latitude
        FROM dim_lieu
    """)
    
    operations = cur.fetchall()
    df = pd.DataFrame(operations, columns=["longitude", "latitude"])
    df.dropna(inplace=True)
    df.reset_index(drop=True, inplace=True)
    cur.close()
    conn.close()
    return df