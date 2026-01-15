import streamlit as st
import pandas as pd
from db_connect import get_connection
from show_db import list_tables, load_table

st.title("CRUD Operations")

tables = list_tables()
selected_table = st.selectbox("Select a table", tables)

if selected_table:
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute(f"""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """, (selected_table,))
    
    columns_info = cur.fetchall()
    column_names = [col[0] for col in columns_info]
    
    cur.execute(f"""
        SELECT kcu.column_name, ccu.table_name AS foreign_table_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_name = %s
    """, (selected_table,))
    
    foreign_keys = {row[0]: row[1] for row in cur.fetchall()}
    
    tab1, tab2, tab3, tab4 = st.tabs(["Read", "Create", "Update", "Delete"])
    
    with tab1:
        st.subheader("Read Data")
        limit = st.number_input("Limit", min_value=1, max_value=10000, value=1000)
        df = load_table(selected_table, limit)
        st.dataframe(df, use_container_width=True)
    
    with tab2:
        st.subheader("Create New Record")
        form_data = {}
        
        for col_name, data_type, is_nullable in columns_info:
            if col_name.endswith("_id") and "SERIAL" in data_type.upper():
                continue
            
            col_label = col_name
            if col_name in foreign_keys:
                fk_table = foreign_keys[col_name]
                fk_df = load_table(fk_table, 1000)
                if not fk_df.empty:
                    fk_id_col = fk_table.replace("dim_", "").replace("fact_", "") + "_id"
                    if fk_id_col in fk_df.columns:
                        options = fk_df[fk_id_col].tolist()
                        form_data[col_name] = st.selectbox(col_label, options, key=f"create_{col_name}")
                    else:
                        options = fk_df.iloc[:, 0].tolist()
                        form_data[col_name] = st.selectbox(col_label, options, key=f"create_{col_name}")
                else:
                    form_data[col_name] = st.number_input(col_label, value=0, key=f"create_{col_name}")
            elif "INT" in data_type.upper():
                form_data[col_name] = st.number_input(col_label, value=0, key=f"create_{col_name}")
            elif "FLOAT" in data_type.upper() or "DOUBLE" in data_type.upper() or "REAL" in data_type.upper():
                form_data[col_name] = st.number_input(col_label, value=0.0, key=f"create_{col_name}")
            elif "BOOL" in data_type.upper():
                form_data[col_name] = st.checkbox(col_label, key=f"create_{col_name}")
            elif "DATE" in data_type.upper():
                form_data[col_name] = st.date_input(col_label, key=f"create_{col_name}")
            else:
                form_data[col_name] = st.text_input(col_label, key=f"create_{col_name}")
        
        if st.button("Insert Record"):
            try:
                cols = [k for k in form_data.keys() if form_data[k] is not None]
                values = [form_data[k] for k in cols]
                placeholders = ", ".join(["%s"] * len(cols))
                cols_str = ", ".join([f'"{col}"' for col in cols])
                
                query = f'INSERT INTO "{selected_table}" ({cols_str}) VALUES ({placeholders})'
                cur.execute(query, values)
                conn.commit()
                st.success("Record inserted successfully")
            except Exception as e:
                st.error(f"Error: {str(e)}")
                conn.rollback()
    
    with tab3:
        st.subheader("Update Record")
        
        df = load_table(selected_table, 1000)
        if not df.empty:
            pk_col = column_names[0]
            record_options = df[pk_col].tolist()
            selected_id = st.selectbox("Select record to update", record_options, key="update_select")
            
            if selected_id:
                cur.execute(f'SELECT * FROM "{selected_table}" WHERE "{pk_col}" = %s', (selected_id,))
                record = cur.fetchone()
                
                if record:
                    update_data = {}
                    for i, (col_name, data_type, is_nullable) in enumerate(columns_info):
                        current_value = record[i]
                        col_label = col_name
                        widget_key = f"update_{selected_id}_{col_name}"
                        
                        if col_name in foreign_keys:
                            fk_table = foreign_keys[col_name]
                            fk_df = load_table(fk_table, 1000)
                            if not fk_df.empty:
                                fk_id_col = fk_table.replace("dim_", "").replace("fact_", "") + "_id"
                                if fk_id_col in fk_df.columns:
                                    options = fk_df[fk_id_col].tolist()
                                    update_data[col_name] = st.selectbox(col_label, options, index=options.index(current_value) if current_value in options else 0, key=widget_key)
                                else:
                                    options = fk_df.iloc[:, 0].tolist()
                                    update_data[col_name] = st.selectbox(col_label, options, index=options.index(current_value) if current_value in options else 0, key=widget_key)
                            else:
                                update_data[col_name] = st.number_input(col_label, value=int(current_value) if current_value else 0, key=widget_key)
                        elif "INT" in data_type.upper():
                            update_data[col_name] = st.number_input(col_label, value=int(current_value) if current_value else 0, key=widget_key)
                        elif "FLOAT" in data_type.upper() or "DOUBLE" in data_type.upper() or "REAL" in data_type.upper():
                            update_data[col_name] = st.number_input(col_label, value=float(current_value) if current_value else 0.0, key=widget_key)
                        elif "BOOL" in data_type.upper():
                            update_data[col_name] = st.checkbox(col_label, value=bool(current_value) if current_value is not None else False, key=widget_key)
                        elif "DATE" in data_type.upper():
                            update_data[col_name] = st.date_input(col_label, value=current_value, key=widget_key)
                        else:
                            update_data[col_name] = st.text_input(col_label, value=str(current_value) if current_value else "", key=widget_key)
                    
                    if st.button("Update Record", key=f"update_btn_{selected_id}"):
                        try:
                            set_clause = ", ".join([f'"{col}" = %s' for col in update_data.keys()])
                            values = list(update_data.values()) + [selected_id]
                            query = f'UPDATE "{selected_table}" SET {set_clause} WHERE "{pk_col}" = %s'
                            cur.execute(query, values)
                            conn.commit()
                            st.success("Record updated successfully")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                            conn.rollback()
        else:
            st.info("No records to update")
    
    with tab4:
        st.subheader("Delete Record")
        
        df = load_table(selected_table, 1000)
        if not df.empty:
            pk_col = column_names[0]
            record_options = df[pk_col].tolist()
            selected_id = st.selectbox("Select record to delete", record_options, key="delete_select")
            
            if selected_id:
                cur.execute(f'SELECT * FROM "{selected_table}" WHERE "{pk_col}" = %s', (selected_id,))
                record = cur.fetchone()
                
                if record:
                    st.write("Record to delete:")
                    record_dict = {column_names[i]: record[i] for i in range(len(column_names))}
                    st.json(record_dict)
                    
                    if st.button("Delete Record", type="primary"):
                        try:
                            query = f'DELETE FROM "{selected_table}" WHERE "{pk_col}" = %s'
                            cur.execute(query, (selected_id,))
                            conn.commit()
                            st.success("Record deleted successfully")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                            conn.rollback()
        else:
            st.info("No records to delete")
    
    cur.close()
    conn.close()

