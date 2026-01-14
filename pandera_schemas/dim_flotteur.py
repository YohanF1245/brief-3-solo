import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "flotteur_id": Column(int, Check.greater_than(0)),
    "pavillon": Column(str, nullable=True, coerce=True),
    "numero_ordre": Column(int, nullable=True, coerce=True),
    "type_flotteur": Column(str, nullable=True, coerce=True),
    "resultat_flotteur": Column(str, nullable=True, coerce=True),
    "categorie_flotteur": Column(str, nullable=True, coerce=True),
    "numero_immatriculation": Column(str, nullable=True, coerce=True)
})
