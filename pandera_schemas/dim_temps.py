import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "temps_id": Column(int, Check.greater_than(0), nullable=False),
    "date_jour": Column(pa.DateTime, nullable=True, coerce=True),
    "jour": Column(pa.Int, Check.between(1, 31), coerce=True, nullable=True),
    "mois": Column(pa.Int, Check.between(1, 12), coerce=True, nullable=True),
    "annee": Column(pa.Int, Check.between(1900, 2100), coerce=True, nullable=True),
    "semaine": Column(pa.Int, Check.between(1, 53), coerce=True, nullable=True),
    "jour_semaine": Column(str, nullable=True, coerce=True),
    "mois_texte": Column(str, nullable=True, coerce=True),
    "est_weekend": Column(bool, nullable=True, coerce=True),
    "est_jour_ferie": Column(bool, nullable=True, coerce=True),
    "est_vacances_scolaires": Column(bool, nullable=True, coerce=True),
    "phase_journee": Column(str, nullable=True, coerce=True)
})
