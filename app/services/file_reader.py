
import pandas as pd

def read_file(file, file_type):
    if file_type == "csv":
        return pd.read_csv(file)
    elif file_type == "xlsx":
        return pd.read_excel(file)
    elif file_type == "parquet":
        return pd.read_parquet(file)
    else:
        raise ValueError("Unsupported file type")
