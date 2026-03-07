
import streamlit as st
import pandas as pd
from io import BytesIO
from services.file_reader import read_file
from services.sorter import sort_data

st.set_page_config(page_title="Universal Data Cleaner", layout="wide")
st.title("📊 Universal Data File Cleaner & Formatter")

uploaded_file = st.file_uploader(
    "Upload CSV / Excel / Parquet",
    type=["csv", "xlsx", "parquet"]
)

if uploaded_file is not None:
    file_type = uploaded_file.name.split(".")[-1].lower()
    df = read_file(uploaded_file, file_type)

    st.subheader("Original Data")
    st.dataframe(df, use_container_width=True)

    selected_columns = st.multiselect(
        "Select Columns to Clean (leave empty for all)",
        df.columns.tolist()
    )
    if not selected_columns:
        selected_columns = df.columns.tolist()

    fill_value = st.text_input("Fill empty values with", value="")

    sort_column = st.selectbox(
        "Sort Column (optional)",
        ["None"] + df.columns.tolist()
    )

    if st.button("Clean Data"):
        cleaned_df = df.copy()

        cleaned_df[selected_columns] = cleaned_df[selected_columns].fillna(fill_value)

        for col in selected_columns:
            if cleaned_df[col].dtype == "object":
                cleaned_df[col] = (
                    cleaned_df[col]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .str.title()
                )

        for col in selected_columns:
            if cleaned_df[col].dtype == "object":
                converted = pd.to_datetime(cleaned_df[col], errors="coerce", dayfirst=True)
                if converted.notna().mean() > 0.6:
                    cleaned_df[col] = converted.dt.strftime("%Y-%m-%d")

        if sort_column != "None":
            cleaned_df = sort_data(cleaned_df, sort_column)

        st.subheader("Cleaned Data")
        st.dataframe(cleaned_df, use_container_width=True)

        output_format = st.selectbox("Download Format", ["csv", "xlsx", "parquet"])

        if output_format == "csv":
            st.download_button("Download CSV", cleaned_df.to_csv(index=False), "cleaned.csv")
        elif output_format == "xlsx":
            buffer = BytesIO()
            cleaned_df.to_excel(buffer, index=False, engine="openpyxl")
            st.download_button("Download Excel", buffer.getvalue(), "cleaned.xlsx")
        else:
            buffer = BytesIO()
            cleaned_df.to_parquet(buffer, index=False)
            st.download_button("Download Parquet", buffer.getvalue(), "cleaned.parquet")
