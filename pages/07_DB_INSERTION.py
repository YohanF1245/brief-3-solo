import streamlit as st
from prepare_df_for_injection import prepare_df_for_injection
from db_insertion import load_to_db

st.title("📦 Chargement vers PostgreSQL")

if st.button("🚀 Charger la base de données"):
    with st.spinner("Préparation des données…"):
        normalized = prepare_df_for_injection()

    st.success("Données prêtes")

    progress = st.progress(0, "Insertion…")

    results = load_to_db(normalized, progress)

    st.success("Chargement terminé 🎉")

    st.subheader("Résultat")
    st.json(results)
