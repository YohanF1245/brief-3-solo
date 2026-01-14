import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "evenement_id": Column(int, Check.greater_than(0)),
    "type_operation": Column(str, nullable=True, coerce=True),
    "evenement": Column(str, nullable=True, coerce=True),
    "categorie_evenement": Column(str, nullable=True, coerce=True),
    "pourquoi_alerte": Column(str, nullable=True, coerce=True),
    "qui_alerte": Column(str, nullable=True, coerce=True),
    "categorie_qui_alerte": Column(str, nullable=True, coerce=True),
    "moyen_alerte": Column(str, nullable=True, coerce=True)
})
