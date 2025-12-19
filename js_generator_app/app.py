import streamlit as st
from pathlib import Path
from generator import genera_js

st.set_page_config(
    page_title="Generatore JS Marca/Modello",
    page_icon="📄",
    layout="centered"
)

st.title("📄 Generatore file JS")
st.markdown(
    """
    **Istruzioni**
    - Il file Excel deve contenere **un foglio chiamato `geomarketing`**
    - Carica il file
    - Seleziona il paese
    - Scarica il file JS generato
    """
)

uploaded_file = st.file_uploader(
    "Carica il file Excel",
    type=["xlsx"]
)

country = st.selectbox(
    "Paese",
    ["DE", "ES", "IT", "FR", "PL", "UK", "BX"]
)

if uploaded_file and st.button("🚀 Genera file JS"):
    try:
        temp_file = Path("input.xlsx")
        with open(temp_file, "wb") as f:
            f.write(uploaded_file.getbuffer())

        output_file = genera_js(str(temp_file), country)

        with open(output_file, "r", encoding="utf-8") as f:
            st.download_button(
                "⬇️ Scarica file JS",
                f.read(),
                file_name=output_file.name,
                mime="application/javascript"
            )

        st.success("File generato correttamente ✅")

    except Exception as e:
        st.error(f"Errore: {e}")
