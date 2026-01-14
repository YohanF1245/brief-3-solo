import pandas as pd
file_paths = []

def load_csv(file_path):
    df = pd.read_csv(file_path)
    print(df.info())
    return df


