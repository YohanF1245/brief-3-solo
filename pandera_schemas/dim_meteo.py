import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "meteo_id": Column(int, Check.greater_than(0)),
    "vent_force": Column(int, Check.between(0, 12), nullable=True, coerce=True),
    "vent_direction": Column(int, Check.between(0, 360), nullable=True, coerce=True),
    "vent_direction_categorie": Column(str, nullable=True, coerce=True),
    "mer_force": Column(int, Check.between(0, 9), nullable=True, coerce=True),
    "maree_port": Column(str, nullable=True, coerce=True),
    "maree_categorie": Column(str, nullable=True, coerce=True),
    "maree_coefficient": Column(int, Check.between(0, 120), nullable=True, coerce=True)
})
