
def sort_data(df, column):
    if column in df.columns:
        return df.sort_values(by=column)
    return df
