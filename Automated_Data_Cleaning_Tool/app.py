import io
import re

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Automated Data Cleaning Tool", page_icon="🧹", layout="wide")
st.title("🧹 Automated Data Cleaning Tool")
st.write("CSV ya Excel file upload karke common data-cleaning steps apply karein.")

uploaded_file = st.file_uploader("Apni data file upload karein", type=["csv", "xlsx", "xls"])


def load_data(file):
    if file.name.lower().endswith(".csv"):
        return pd.read_csv(file)
    return pd.read_excel(file)


def clean_column_name(name):
    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_") or "column"


if uploaded_file is not None:
    try:
        original_df = load_data(uploaded_file)
        cleaned_df = original_df.copy()

        st.subheader("Original data")
        st.dataframe(original_df.head(100), use_container_width=True)
        st.caption(f"Rows: {len(original_df)} | Columns: {len(original_df.columns)}")

        st.subheader("Cleaning options")
        left, right = st.columns(2)
        with left:
            remove_duplicates = st.checkbox("Duplicate rows remove karein", value=True)
            trim_text = st.checkbox("Text values ke extra spaces trim karein", value=True)
            standardize_columns = st.checkbox("Column names standardize karein", value=True)
        with right:
            missing_action = st.selectbox(
                "Missing values kaise handle karein?",
                ["Kuch nahi", "Rows remove karein", "Text columns mein 'Unknown', numeric columns mein median fill karein"],
            )

        if trim_text:
            text_columns = cleaned_df.select_dtypes(include=["object", "string"]).columns
            for column in text_columns:
                cleaned_df[column] = cleaned_df[column].map(
                    lambda value: value.strip() if isinstance(value, str) else value
                )

        if standardize_columns:
            names = [clean_column_name(column) for column in cleaned_df.columns]
            counts = {}
            unique_names = []
            for name in names:
                counts[name] = counts.get(name, 0) + 1
                unique_names.append(name if counts[name] == 1 else f"{name}_{counts[name]}")
            cleaned_df.columns = unique_names

        if remove_duplicates:
            cleaned_df = cleaned_df.drop_duplicates()

        if missing_action == "Rows remove karein":
            cleaned_df = cleaned_df.dropna()
        elif missing_action.startswith("Text columns"):
            for column in cleaned_df.columns:
                if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                    median = cleaned_df[column].median()
                    if pd.notna(median):
                        cleaned_df[column] = cleaned_df[column].fillna(median)
                else:
                    cleaned_df[column] = cleaned_df[column].fillna("Unknown")

        st.subheader("Cleaning summary")
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Original rows", len(original_df))
        metric2.metric("Cleaned rows", len(cleaned_df))
        metric3.metric("Duplicates removed", len(original_df) - len(original_df.drop_duplicates()))

        st.subheader("Cleaned data preview")
        st.dataframe(cleaned_df.head(100), use_container_width=True)

        output = io.BytesIO()
        output_format = st.radio("Download format", ["CSV", "Excel"], horizontal=True)
        if output_format == "CSV":
            download_data = cleaned_df.to_csv(index=False).encode("utf-8-sig")
            file_name, mime_type = "cleaned_data.csv", "text/csv"
        else:
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                cleaned_df.to_excel(writer, index=False, sheet_name="Cleaned Data")
            download_data = output.getvalue()
            file_name = "cleaned_data.xlsx"
            mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        st.download_button("Cleaned file download karein", download_data, file_name, mime_type)
    except Exception as error:
        st.error(f"File read ya clean nahi ho paayi: {error}")
        st.info("CSV ke liye UTF-8 file try karein. Excel files ke liye .xlsx format recommended hai.")
else:
    st.info("Shuru karne ke liye upar CSV ya Excel file upload karein.")
