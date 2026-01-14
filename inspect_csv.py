import pandas as pd

def inspect_csv(csv):
    summary = pd.DataFrame({
        "dtype": csv.dtypes,
        "null_%": (csv.isna().mean()*100).round(2),
            "null_count": csv.isna().sum(),
            "unique": csv.nunique()
        }).sort_values("null_%", ascending=False)
    return summary
