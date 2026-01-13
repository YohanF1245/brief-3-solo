import streamlit as st
from create_schema_viz import build_mcd_from_db

st.title("Create Schema Visualization")

st.graphviz_chart(build_mcd_from_db())