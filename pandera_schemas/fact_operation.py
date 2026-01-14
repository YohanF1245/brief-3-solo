import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "operation_id": Column(int, Check.greater_than(0), nullable=False),

    "temps_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),
    "lieu_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),
    "meteo_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),
    "evenement_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),
    "contexte_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),
    "flotteur_id": Column(int, Check.greater_than(0), nullable=True, coerce=True),

    "nombre_personnes_impliquees": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_blessees": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_decedees": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_disparues": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_secourues": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_assistees": Column(int, Check.ge(0), nullable=True, coerce=True),

    "nombre_personnes_impliquees_sans_clandestins": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_decedees_sans_clandestins": Column(int, Check.ge(0), nullable=True, coerce=True),
    "nombre_personnes_disparues_sans_clandestins": Column(int, Check.ge(0), nullable=True, coerce=True),

    "nombre_aeronefs_impliques": Column(int, Check.ge(0), nullable=True, coerce=True),
    "distance_cote_metres": Column(int, Check.ge(0), nullable=True, coerce=True)
})
