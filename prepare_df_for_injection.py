import pandas as pd
import os
from csv_load import load_csv
from schema_reader import get_schema


# ---------- Utils ---------
MR_PROPRE = -9_999_999
def normalize_join_col(s):
    if pd.api.types.is_numeric_dtype(s):
        return s.fillna(MR_PROPRE)
    elif pd.api.types.is_bool_dtype(s):
        return s.fillna(False)
    else:
        return s.fillna(MR_PROPRE)


def normalize_df_for_join(df, cols):
    out = df[cols].copy()
    for c in cols:
        out[c] = normalize_join_col(out[c])
    return out

def denormalize_after_join(df):
    return df.replace(MR_PROPRE, pd.NA)
# ---------- Main ----------

def prepare_df_for_injection():

    # 1) Charger et merger les CSV
    files = sorted(f for f in os.listdir("data") if f.endswith(".csv"))
    dfs = [load_csv(os.path.join("data", f)) for f in files]

    big_df = dfs[0]
    for df in dfs[1:]:
        big_df = big_df.merge(df, on="operation_id", how="left")

    # Alignement noms
    big_df["date_jour"] = big_df["jour"]
    big_df = big_df.rename(columns={"cross": "cross_nom"})

    # 2) Charger le schéma SQL
    tables, columns, pks, fks = get_schema()

    cols_bytable = {}
    for t, c in columns:
        cols_bytable.setdefault(t, []).append(c)

    normalized = {}
    id_maps = {}

    dim_tables = [t for t in tables if t.startswith("dim_")]
    fact_tables = [t for t in tables if t.startswith("fact_")]

    # 3) Construire les dimensions
    for table in dim_tables:
        pk = next(c for t, c in pks if t == table)
        dim_cols = [c for c in cols_bytable[table] if c != pk and c in big_df.columns]

        if not dim_cols:
            continue

        work = normalize_df_for_join(big_df, dim_cols)

        dim_df = work.drop_duplicates().reset_index(drop=True)
        dim_df[pk] = range(1, len(dim_df) + 1)

        normalized[table] = dim_df
        id_maps[table] = dim_df

    # 4) Injecter les clés étrangères
    for table, dim_df in id_maps.items():
        pk = next(c for t, c in pks if t == table)
        dim_cols = [c for c in dim_df.columns if c != pk]

        left = normalize_df_for_join(big_df, dim_cols)
        right = normalize_df_for_join(dim_df, dim_cols)

        merged = left.merge(
            right.assign(**{pk: dim_df[pk]}),
            on=dim_cols,
            how="left"
        )

        big_df[pk] = merged[pk]
    # 5) Construire les facts
    for table in fact_tables:
        pk = next(c for t, c in pks if t == table)
        cols = [c for c in cols_bytable[table] if c in big_df.columns]

        df = big_df[cols].copy()
        normalized[table] = df.drop_duplicates(pk)

    # 6) Typage dim_temps
    if "dim_temps" in normalized:
        dt = normalized["dim_temps"]
        dt["date_jour"] = pd.to_datetime(dt["date_jour"], errors="coerce")
        dt["jour"] = dt["date_jour"].dt.day

        for c in ["est_weekend", "est_jour_ferie", "est_vacances_scolaires"]:
            if c in dt.columns:
                dt[c] = dt[c].fillna(False).astype(bool)

        normalized["dim_temps"] = dt

    
    for k in normalized:
        normalized[k] = denormalize_after_join(normalized[k])
    return normalized
