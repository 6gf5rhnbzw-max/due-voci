# Due Voci – app principale (3 sezioni). La chat è in pages/.
# Avvio: uv run streamlit run app.py
import json
from pathlib import Path

import streamlit as st

BASE = Path(__file__).resolve().parent
DATI = BASE / "data"

st.set_page_config(page_title="Due Voci", page_icon="🗣️", layout="wide")


@st.cache_data
def carica(nome):
    with open(DATI / nome, encoding="utf-8") as f:
        return json.load(f)


opzioni = carica("opzioni.json")
citta = carica("citta.json")

# ---------- sidebar: i campi chiusi da cui parte tutto ----------
with st.sidebar:
    st.header("La vostra situazione")
    patologie = opzioni["patologie"]
    i = st.selectbox(
        "Patologia",
        range(len(patologie)),
        format_func=lambda k: patologie[k]["it"],
        key="patologia_idx",
    )
    nomi_citta = list(citta.keys())
    casa = st.selectbox("Città di casa", nomi_citta, index=nomi_citta.index("Rieti"), key="casa")
    lingue = opzioni["lingue_genitore"]
    j = st.selectbox(
        "Lingua del genitore",
        range(len(lingue)),
        format_func=lambda k: lingue[k]["it"],
        key="lingua_idx",
    )

# Contesto condiviso tra le sezioni (letto da studi, domande, organizzarsi).
st.session_state["contesto"] = {
    "patologia": patologie[i],
    "casa": {"nome": casa, **citta[casa]},
    "lingua": lingue[j],
}

# ---------- pagina ----------
st.title("Due Voci")
st.caption("Capire, orientarsi, organizzarsi: lo stesso percorso di cura, per chi organizza e per chi si cura.")

tab_capire, tab_orientarsi, tab_organizzarsi = st.tabs(["1. Capire", "2. Orientarsi", "3. Organizzarsi"])

with tab_capire:
    st.subheader("Studi in reclutamento vicino a casa")
    st.info("In costruzione: studi da ClinicalTrials.gov (prompt A1) e timeline del farmaco (prompt C2).")

with tab_orientarsi:
    st.subheader("Domande da portare al medico")
    st.info("In costruzione: domande al medico, nota ed email (prompt A2), distanza e mappa (prompt A3).")

with tab_organizzarsi:
    st.subheader("Rinnovi, documenti e viaggio")
    st.info("In costruzione: semaforo, checklist e promemoria .ics (prompt C1).")

st.divider()
st.markdown(
    "**Parlane con il tuo medico o farmacista. Emergenza: 112.**  \n"
    "Discutați cu medicul sau farmacistul dumneavoastră. Urgențe: 112.  \n"
    "Demo con dati sintetici e open data. Le frasi in rumeno sono una revisione IA, da verificare con una persona madrelingua."
)
