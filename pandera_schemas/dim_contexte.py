import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "contexte_id": Column(int, Check.greater_than(0)),
    "cross_nom": Column(str, nullable=True, coerce=True),
    "autorite": Column(str, nullable=True, coerce=True),
    "seconde_autorite": Column(str, nullable=True, coerce=True),
    "cross_sitrep": Column(str, nullable=True, coerce=True),
    "systeme_source": Column(str, nullable=True, coerce=True),
    "fuseau_horaire": Column(str, nullable=True, coerce=True),
    "est_dans_dst": Column(bool, nullable=True, coerce=True),
    "est_dans_stm": Column(bool, nullable=True, coerce=True),
    "avec_clandestins": Column(bool, nullable=True, coerce=True),
    "concerne_plongee": Column(bool, nullable=True, coerce=True),
    "implique_wingfoil": Column(bool, nullable=True, coerce=True),
    "sans_flotteur_implique": Column(bool, nullable=True, coerce=True)
})
