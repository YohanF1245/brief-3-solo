import pandera.pandas as pa
from pandera import Column, DataFrameSchema, Check

schema = DataFrameSchema({
    "lieu_id": Column(int, Check.greater_than(0)),
    "departement": Column(str, nullable=True, coerce=True),
    "prefecture_maritime": Column(str, nullable=True, coerce=True),
    "zone_responsabilite": Column(str, nullable=True, coerce=True),
    "latitude": Column(float, Check.between(-90, 90), nullable=True, coerce=True),
    "longitude": Column(float, Check.between(-180, 180), nullable=True, coerce=True),
    "est_metropolitain": Column(bool, nullable=True, coerce=True)
})
