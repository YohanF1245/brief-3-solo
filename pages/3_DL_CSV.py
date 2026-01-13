import streamlit as st
from ingest import dl_csv
from file_browser import show_directory

if "cwd" not in st.session_state:
    st.session_state["cwd"] = "/app/data"

st.title("3 DL CSV")

st.subheader("DL csv")

if st.button("DL csv"):
    try:
        dl_csv()
        st.success("CSV downloaded successfully")
    except Exception as e:
        st.error("erreur : ")
        st.code(e)

st.subheader("file browser")
show_directory(st.session_state["cwd"])

