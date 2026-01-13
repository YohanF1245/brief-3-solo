import streamlit as st

st.title("2_SOUS_L_OCEAN")
st.subheader("Le site de boule de bébou")


st.image(
    "https://www.bandoltourisme.fr/wp-content/uploads/2021/03/Petanque-boules.jpg",
    caption="Mon image",
    use_container_width=True
)

st.markdown("""
<style>
.stApp {
    background-color: #ffb6c1; /* rose bonbon */
}
</style>
""", unsafe_allow_html=True)