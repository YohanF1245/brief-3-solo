import streamlit as st
from csv_load import load_csv
import os
from inspect_csv import inspect_csv

st.title("Check csv quality")

file_paths = []

for file in os.listdir("data"):
    if file.endswith(".csv"):
        file_paths.append(os.path.join("data", file))

for file_path in file_paths:
    csv = load_csv(file_path)
    st.subheader(file_path + " : csv head")
    st.dataframe(csv.head())
    st.subheader(file_path + " : csv info")
    summary = inspect_csv(csv)
    st.dataframe(summary.T)
    st.sidebar.markdown(f"**{file_path}**")