import streamlit as st
import pandas as pd
import plotly.express as px
from data_viz_request.meteo_death_influence import get_meteo_death_influence
from data_viz_request.operation_map import get_operations_coordinates
from data_viz_request.death_by_month import get_death_by_month
from data_viz_request.metrics_cards import get_metrics_cards
from data_viz_request.scatter_rescue_by_alert_type import get_scatter_rescue_by_alert_type

st.title("Data Visualization")
st.subheader("Metrics Cards")
metrics_cards = get_metrics_cards()
col1, col2, col3 = st.columns(3)
col4, col5, col6 = st.columns(3)
col1.metric("Nb alerts", metrics_cards["nombre_evenements"])
col2.metric("Nb saved", metrics_cards["nombre_personnes_secourues"])
col3.metric("Nb dead", metrics_cards["nombre_personnes_decedees"])
col4.metric("Nb involved", metrics_cards["nombre_personnes_impliquees"])
col5.metric("Nb injured", metrics_cards["nombre_personnes_blessees"])
col6.metric("Nb MIA", metrics_cards["nombre_personnes_disparues"])

tab1, tab2, tab3, tab4 = st.tabs(["Operations Map", "Meteo death influence", "Death by month", "Scatter Rescue by Alert Type"])

with tab1:  
    with st.spinner("Loading opeartion map..."):
        operations = get_operations_coordinates()
        st.map(operations)

with tab2:
    with st.spinner("Loading meteo death influence..."):
        meteo_death_influence = get_meteo_death_influence()
        st.bar_chart(meteo_death_influence, x="vent_force", y="nombre_personnes_decedees")

with tab3:
    with st.spinner("Loading death by month..."):
        death_by_month = get_death_by_month()
        death_by_month["month"] = pd.to_datetime(death_by_month["month"])

        min_date = death_by_month["month"].min()
        max_date = death_by_month["month"].max()

        start, end = st.slider(
            "Date select",
            min_value=min_date.to_pydatetime(),
            max_value=max_date.to_pydatetime(),
            value=(
                min_date.to_pydatetime(),
                max_date.to_pydatetime()
            ),
            format="YYYY-MM"
        )

        filtered = death_by_month[
            (death_by_month["month"] >= pd.to_datetime(start)) &
            (death_by_month["month"] <= pd.to_datetime(end))
        ]

        st.line_chart(filtered, x="month", y="nombre_personnes_decedees")

with tab4:
    with st.spinner("Loading scatter rescue by alert type..."):
            
        df = get_scatter_rescue_by_alert_type()

        df["nb_secour"] = pd.to_numeric(df["nb_secour"], errors="coerce").fillna(0)

        df["distance_cote_range"] = (
            df["distance_cote_range"].astype(str)
            .str.strip()
            .str.replace("100km ou plu", "100+ km")
            .str.replace("50-100km", "50–100 km")
            .str.replace("0-10 km", "0–10 km")
            .str.replace("10-50 km", "10–50 km")
        )

        order = ["0–10 km", "10–50 km", "50–100 km", "100+ km"]
        df["distance_cote_range"] = pd.Categorical(df["distance_cote_range"], categories=order, ordered=True)

        pivot = df.pivot_table(
            index="moyen_alerte",
            columns="distance_cote_range",
            values="nb_secour",
            aggfunc="sum",
            fill_value=0
        )

        fig = px.imshow(
            pivot,
            aspect="auto",
            color_continuous_scale="Turbo",
            zmin=0,
            zmax=float(pivot.values.max()),
            title="People rescued by alert system vs distance from coast",
            labels={"x": "Distance from coast", "y": "Alert system", "color": "People rescued"}
        )

        st.plotly_chart(fig, use_container_width=True)