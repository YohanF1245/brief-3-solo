
from create_db import run_sql_file
import streamlit as st

st.title("1 CREATEDATABASE")

if st.button("Create Database"):
    try:
        run_sql_file("schema.sql")
        st.success("Database create successfully")
    except Exception as e:
        st.error("erreur : ")
        st.code(e)