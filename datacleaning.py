# Assigment 2 : Streamlit

# Design a Data Cleaning App 	

# Load Dataset
import streamlit as st
import numpy as np
import pandas as pd
import warnings # - to hide warnings, no warnings in the future, easy for future projects
warnings.filterwarnings('ignore')
import io
import altair as alt 

# ML name
st.set_page_config(page_title="Let's Clean Some Data", layout='wide',page_icon="🛸")
st.title("🗑 Data Cleaning App")

# a.) user can upload csv , excel

uploaded_file = st.file_uploader("📁 Upload Your CSV File Here",type=['csv'])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.session_state.df = df
        # Save original safely
        if "df_original" not in st.session_state:
            st.session_state.df_original = df.copy()
            st.success("✅ File uploaded successfully!")
            # Convert boolean columns to string if any
            bool_cols = df.select_dtypes(include=['bool']).columns
            df[bool_cols] = df[bool_cols].astype(str)
    except Exception as e:
        st.error("❗️Could not read file. Please upload a CSV file again!")
        st.exception(e)
        st.stop()
else:
    st.warning("❗️Please upload a CSV file first.")
    st.stop()

# b.) show missing values and duplicate records to the user
# dropdown menu
st.header("**Data Preview**")

option = st.selectbox(
    "Choose an option",
    ("Preview Data", "Data Info", "Missing Values", "Duplicated Records")
)

# PREVIEW DATA
if option == "Preview Data":
    st.write("**Preview of Data**")
    if df is not None:
        st.dataframe(df.head())
        with st.expander("Click here to view full dataset"):
            st.dataframe(df)
    else:
        st.warning("Upload a file first!")

# DATA INFO
elif option == "Data Info":
    st.write("Complete Summary of Dataset")
    if df is not None:
        buffer = io.StringIO()
        df.info(buf=buffer)
        info = buffer.getvalue()
        st.text(info)
    else:
        st.warning("Upload a file first!")

# MISSING VALUES
elif option == "Missing Values":
    if df is not None:
        st.write("Number Of Missing Values :", df.isnull().sum().sum())
    else:
        st.warning("Upload a file first!")

# DUPLICATED RECORDS
elif option == "Duplicated Records":
    if df is not None:
        st.write("Number Of Duplicated Records :", df.duplicated().sum())
    else:
        st.warning("Upload a file first!")

# c.) provide a button to the user , for removing missing values
# d.) provide a button to the user , for handling of missing values
# e.) provide a button to the user , for removing duplicate values
# f.) provide a clean file to the user
    # think of a logic : once we clean the file , user can download the cleaned file
st.header("Missing Values and Duplicates Checker")

# INITIAL SETUP
if "df_clean" not in st.session_state:
    st.session_state.df_clean = df.copy()

df_clean = st.session_state.df_clean

# REMOVE MISSING VALUES
st.subheader("Step 1: Remove Missing Values")

missing_count = df_clean.isnull().sum().sum()
st.write(f"Total missing values: {missing_count}")

# Show table BEFORE removal
st.dataframe(df_clean.isnull().sum())

if missing_count > 0 and "missing_done" not in st.session_state:
    if st.button("Remove Missing Values"):
        st.session_state.confirm_missing = True

# Confirmation
if st.session_state.get("confirm_missing", False):
    st.warning("Are you sure you want to remove missing values?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Yes"):
            df_clean = df_clean.dropna()
            st.session_state.df_clean = df_clean
            st.session_state.missing_done = True
            st.session_state.confirm_missing = False
            st.success("Missing values removed!")
    with col2:
        if st.button("Cancel"):
            st.session_state.confirm_missing = False

# After removal → Show updated table
if st.session_state.get("missing_done", False):
    st.success("Updated Missing Values Table:")
    st.dataframe(df_clean.isnull().sum())

# REMOVE DUPLICATES (only after missing done)
if st.session_state.get("missing_done", False):
    st.subheader("Step 2: Remove Duplicate Records")

    dup_count = df_clean.duplicated().sum()
    st.write(f"Total duplicated rows: {dup_count}")

    if dup_count > 0 and "duplicate_done" not in st.session_state:
        if st.button("Remove Duplicates"):
            st.session_state.confirm_dup = True

    if st.session_state.get("confirm_dup", False):
        st.warning("Are you sure you want to remove duplicates?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Yes"):
                df_clean = df_clean.drop_duplicates()
                st.session_state.df_clean = df_clean
                st.session_state.duplicate_done = True
                st.session_state.confirm_dup = False
                st.success("Duplicates removed!")
        with col2:
            if st.button("Cancel"):
                st.session_state.confirm_dup = False

    # After removal → Show confirmation
    if st.session_state.get("duplicate_done", False):
        st.success("Duplicates removed successfully!")
        st.dataframe(df_clean)


# 3. DOWNLOAD CLEANED DATA (only when everything done)
if st.session_state.get("missing_done", False) and st.session_state.get("duplicate_done", False):
    st.subheader("Download Cleaned Data")

    st.download_button(
        label="Download",
        data=st.session_state.df_clean.to_csv(index=False).encode("utf-8"),
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )
