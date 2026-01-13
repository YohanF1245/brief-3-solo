import os
import streamlit as st

def show_directory(path="/app/data"):
    st.subheader(f"file brower {path}")

    try:
        entries = sorted(os.listdir(path))
    except Exception as e:
        st.error(str(e))
        return

    for entry in entries:
        full = os.path.join(path, entry)

        if os.path.isdir(full):
            if st.button(f"repertorie {entry}", key=full):
                st.session_state["cwd"] = full
        else:
            st.write(f"repertorie  {entry}")