import streamlit as st
from show_db import list_tables, load_table

st.title("2 SHOW DB")


tables = list_tables()
table = st.selectbox("Select a table", tables)

if table:
    df = load_table(table)
    st.dataframe(df, use_container_width=True)