import streamlit as st
import pandas as pd
import pandera as pa
from pandera_schemas import dim_temps, dim_lieu, dim_meteo, dim_evenement, dim_contexte, dim_flotteur, fact_operation
from prepare_df_for_injection import prepare_df_for_injection

st.title("Validate DataFrames")



def validate_table(name, df, schema):
    st.subheader(name)

    try:
        schema.schema.validate(df, lazy=True)
        st.success("✅ Données valides")
        st.write(df.head())

    except pa.errors.SchemaErrors as e:
        st.error("❌ Erreurs détectées")

        failure = e.failure_cases
        st.dataframe(failure)

        # Filtrer les NaN et convertir en int pour l'indexation
        valid_indices = failure["index"].dropna().unique()
        if len(valid_indices) > 0:
            # Convertir en int si possible, sinon utiliser tel quel
            try:
                valid_indices = valid_indices.astype(int)
            except (ValueError, TypeError):
                pass
            bad_rows = df.loc[valid_indices]
            st.subheader("Lignes invalides")
            st.dataframe(bad_rows)
        else:
            st.info("Aucune ligne spécifique identifiée (erreurs au niveau du schéma)")

with st.spinner("Validation des données..."):
    normalized = prepare_df_for_injection()
    validate_table("dim_temps", normalized["dim_temps"], dim_temps)
    validate_table("dim_lieu", normalized["dim_lieu"], dim_lieu)
    validate_table("dim_meteo", normalized["dim_meteo"], dim_meteo)
    validate_table("dim_evenement", normalized["dim_evenement"], dim_evenement)
    validate_table("dim_contexte", normalized["dim_contexte"], dim_contexte)
    validate_table("dim_flotteur", normalized["dim_flotteur"], dim_flotteur)
    validate_table("fact_operation", normalized["fact_operation"], fact_operation)