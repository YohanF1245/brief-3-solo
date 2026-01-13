import graphviz
from schema_reader import get_schema

def build_mcd_from_db():
    tables, columns, pks, fks = get_schema()

    pk_map = {}
    for t, c in pks:
        pk_map.setdefault(t, []).append(c)

    col_map = {}
    for t, c in columns:
        col_map.setdefault(t, []).append(c)

    dot = graphviz.Digraph(engine="dot")
    dot.attr(rankdir="LR")

    for table in tables:
        label = f"{{{table}|"
        if table in pk_map:
            for c in pk_map[table]:
                label += f"PK {c}\\l"
        for c in col_map.get(table, []):
            label += f"{c}\\l"
        label += "}}"

        dot.node(table, label, shape="record")

    for t, c, ft, fc in fks:
        dot.edge(ft, t, label=f"{fc} → {c}")

    return dot
