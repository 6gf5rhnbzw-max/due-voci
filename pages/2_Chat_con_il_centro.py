# Due Voci – Chat con il centro (demo)
# Pagina Streamlit: va nella cartella pages/ accanto ad app.py.
# Prova da sola: streamlit run pages/2_Chat_con_il_centro.py
import html
import json
from datetime import date, datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

BASE = Path(__file__).resolve().parent.parent
FRASI = BASE / "data" / "frasi_chat.json"
CHAT = BASE / "data" / "chat_demo.json"

st.set_page_config(page_title="Due Voci – Chat con il centro", layout="centered")

AVATAR = {"caregiver": "🧑", "medico": "🩺"}
VISTE = {
    "Andrei – caregiver": "caregiver",
    "Centro – medico o infermiere": "medico",
    "Elena – paziente (in rumeno)": "paziente",
}


# ---------- dati ----------
@st.cache_data
def carica_frasi():
    with open(FRASI, encoding="utf-8") as f:
        return json.load(f)


def leggi_chat():
    if not CHAT.exists():
        return []
    try:
        return json.loads(CHAT.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def scrivi_chat(messaggi):
    CHAT.write_text(json.dumps(messaggi, ensure_ascii=False, indent=2), encoding="utf-8")


def aggiungi(autore, it, ro, libero=False):
    messaggi = leggi_chat()
    messaggi.append(
        {
            "autore": autore,
            "it": it,
            "ro": ro,
            "libero": libero,
            "ora": datetime.now().strftime("%H:%M"),
        }
    )
    scrivi_chat(messaggi)


# ---------- voce ----------
def pulsante_ascolta(testo, lingua, n):
    testo_js = json.dumps(testo)
    components.html(
        f"""
        <button id="b{n}" aria-label="Ascolta il messaggio / Ascultă mesajul"
          style="font-size:18px;padding:8px 16px;border:2px solid #222;border-radius:8px;background:#fff;cursor:pointer">
          🔊 Ascultă / Ascolta
        </button>
        <script>
          document.getElementById("b{n}").onclick = function () {{
            var u = new SpeechSynthesisUtterance({testo_js});
            u.lang = "{lingua}";
            u.rate = 0.9;
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(u);
          }};
        </script>
        """,
        height=55,
    )


# ---------- messaggi ----------
def mostra_messaggi(vista, frasi):
    messaggi = leggi_chat()
    if not messaggi:
        st.info("Nessun messaggio. / Niciun mesaj.")
        return
    for n, m in enumerate(messaggi):
        nome = frasi["nomi"][m["autore"]]
        with st.chat_message(m["autore"], avatar=AVATAR[m["autore"]]):
            st.markdown(f"**{nome}** · {m['ora']}")
            if vista == "paziente":
                if m["libero"]:
                    testo_ro = frasi["avvisi"]["libero_ro"]
                    st.markdown(
                        f"<p style='font-size:1.4rem'>{html.escape(testo_ro)}</p>",
                        unsafe_allow_html=True,
                    )
                    st.caption(f"Testo originale (italiano): {m['it']}")
                else:
                    testo_ro = m["ro"]
                    st.markdown(
                        f"<p style='font-size:1.6rem;line-height:1.4'>{html.escape(testo_ro)}</p>",
                        unsafe_allow_html=True,
                    )
                pulsante_ascolta(testo_ro, "ro-RO", n)
            else:
                st.write(m["it"])
                if m["libero"]:
                    st.caption(frasi["avvisi"]["libero_it"])
                elif vista == "caregiver":
                    st.caption(f"Per Elena (RO): {m['ro']}")


def zona_messaggi(vista, frasi):
    mostra_messaggi(vista, frasi)


# Aggiornamento automatico ogni 3 secondi (Streamlit >= 1.37).
# Nella vista di Elena niente aggiornamento automatico, per non interrompere la voce.
if hasattr(st, "fragment"):
    zona_messaggi_auto = st.fragment(run_every=3)(zona_messaggi)
else:
    zona_messaggi_auto = zona_messaggi


# ---------- pagina ----------
frasi = carica_frasi()

st.title("Chat con il centro")
st.warning(
    "Chat dimostrativa con dati sintetici: i messaggi restano su questo computer. "
    "Non usarla per le urgenze: chiama il 112. "
    "Le decisioni sulla cura le prende solo il medico."
)

with st.sidebar:
    scelta = st.radio("Chi sei?", list(VISTE.keys()))
    vista = VISTE[scelta]
    st.divider()
    if st.button("Svuota la chat (solo demo)"):
        scrivi_chat([])
        st.rerun()

if vista == "medico":
    c = frasi["contesto_demo"]
    st.info(
        f"**Paziente:** {c['paziente']}  \n"
        f"**Lingua:** {c['lingua']}  \n"
        f"**Bisogni:** {c['bisogni']}  \n"
        f"**Piano terapeutico:** {c['piano_terapeutico']}"
    )

if vista == "paziente":
    st.markdown("<p style='font-size:1.3rem'>Mesajele de la centru și de la Andrei, în română.</p>",
                unsafe_allow_html=True)
    if st.button("Actualizează / Aggiorna"):
        st.rerun()
    zona_messaggi(vista, frasi)
else:
    zona_messaggi_auto(vista, frasi)

    st.divider()
    st.subheader("Scrivi")
    elenco = frasi[vista]
    i = st.selectbox(
        "Messaggio pronto (frase fissa in rumeno, revisione IA)",
        range(len(elenco)),
        format_func=lambda k: elenco[k]["it"],
    )
    frase = elenco[i]
    data_testo = ""
    if "{data}" in frase["it"]:
        d = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
        data_testo = d.strftime("%d/%m/%Y")
    it = frase["it"].replace("{data}", data_testo)
    ro = frase["ro"].replace("{data}", data_testo)
    st.caption(f"Elena leggerà (RO): {ro}")
    if st.button("Invia messaggio pronto", type="primary"):
        aggiungi(vista, it, ro)
        st.rerun()

    with st.expander("Messaggio libero (solo in italiano, non viene tradotto)"):
        testo = st.text_area("Testo del messaggio", max_chars=300)
        if st.button("Invia messaggio libero"):
            if testo.strip():
                aggiungi(vista, testo.strip(), "", libero=True)
                st.rerun()
            else:
                st.error("Scrivi qualcosa prima di inviare.")
