# Due Voci – Chat con il centro (demo).
# Tre persone, tre viste: Andrei (caregiver, IT), il centro (IT), Elena (paziente, RO con voce).
# I messaggi pronti arrivano a Elena con frasi fisse in rumeno; il messaggio libero non viene tradotto.
import html
import json
from datetime import date, datetime
from pathlib import Path

import streamlit as st

from voce import pulsante_ascolta

BASE = Path(__file__).resolve().parent.parent
FRASI = BASE / "data" / "frasi_chat.json"
CHAT = BASE / "data" / "chat_demo.json"

st.set_page_config(page_title="Due Voci – Chat con il centro", page_icon="💬", layout="centered")
st.html(f"<style>{(BASE / 'stile.css').read_text(encoding='utf-8')}</style>")

AVATAR = {"caregiver": "🧑", "medico": "🩺"}


# ---------- dati ----------
@st.cache_data
def _carica_frasi(modificato):
    # `modificato` fa parte della chiave della cache: se il file cambia, viene riletto.
    with open(FRASI, encoding="utf-8") as f:
        return json.load(f)


def carica_frasi():
    return _carica_frasi(FRASI.stat().st_mtime)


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
    messaggi.append({"autore": autore, "it": it, "ro": ro, "libero": libero, "ora": datetime.now().strftime("%H:%M")})
    scrivi_chat(messaggi)


def e(testo):
    return html.escape(str(testo))


frasi = carica_frasi()
U = frasi["ui"]


# ---------- un messaggio come fumetto ----------
def fumetto(m, vista, n):
    autore = m["autore"]
    mio = autore == vista
    nome = U["tu"]["it"] if mio else (frasi["nomi_ro"] if vista == "paziente" else frasi["nomi"])[autore]
    if vista == "paziente":
        testo = frasi["avvisi"]["libero_ro"] if m["libero"] else m["ro"]
        sotto = f"<div class='dv-msg-sotto'>{e(m['it'])}</div>" if m["libero"] else ""
        classe = f"dv-msg {autore} grande"
    else:
        testo = m["it"]
        if m["libero"]:
            sotto = f"<div class='dv-msg-sotto'>⚠ {e(frasi['avvisi']['libero_it'])}</div>"
        else:
            sotto = f"<div class='dv-msg-sotto'>🇷🇴 {e(U['elena_legge']['it'])} {e(m['ro'])}</div>"
        classe = f"dv-msg {autore}" + (" mio" if mio else "")
    spazio, colonna = (st.columns([1, 4]) if mio else st.columns([4, 1])[::-1])
    with colonna:
        st.html(f"<div class='{classe}'><div class='dv-msg-nome'>{AVATAR[autore]} {e(nome)} · {e(m['ora'])}</div>"
                f"<div class='dv-msg-testo'>{e(testo)}</div>{sotto}</div>")
        if vista == "paziente":
            pulsante_ascolta(testo, "ro-RO", f"msg{n}")


def zona_messaggi(vista):
    messaggi = leggi_chat()
    if not messaggi:
        st.html(f"<div class='dv-avviso'>{e(U['vuoto']['ro' if vista == 'paziente' else 'it'])}</div>")
        return
    for n, m in enumerate(messaggi):
        fumetto(m, vista, n)


# Aggiornamento automatico ogni 3 secondi per Andrei e il centro.
# Nella vista di Elena niente aggiornamento automatico, per non interrompere la voce.
zona_messaggi_auto = st.fragment(run_every=3)(zona_messaggi) if hasattr(st, "fragment") else zona_messaggi


# ---------- intestazione e scelta della persona ----------
st.html("<div class='dv-header'><div class='dv-logo'>💬</div><div>"
        f"<h1>{e(U['titolo']['it'])} <span style='font-weight:500;color:#5B6573'>· {e(U['titolo']['ro'])}</span></h1>"
        f"<p>{e(U['sottotitolo']['it'])}</p></div></div>")

opzioni_viste = ["caregiver", "medico", "paziente"]
if "vista_chat" not in st.session_state:
    st.session_state["vista_chat"] = "paziente" if st.session_state.get("ruolo") == "paziente" else "caregiver"
vista = st.segmented_control(U["chi"]["it"] + " · " + U["chi"]["ro"], opzioni_viste,
                             format_func=lambda v: U["viste"][v], key="vista_chat", width="stretch")
vista = vista or "caregiver"

if vista == "paziente":
    st.html(f"<p class='dv-grande'><strong>{e(U['elena_intro']['ro'])}</strong></p>"
            f"<div class='dv-avviso'>{e(U['avviso']['ro'])}</div>")
    if st.button(f"🔄 {U['aggiorna']['ro']} / {U['aggiorna']['it']}", use_container_width=True):
        st.rerun()
    st.write("")
    zona_messaggi(vista)
    st.stop()

st.html(f"<div class='dv-avviso'>{e(U['avviso']['it'])}</div>")
if vista == "medico":
    c = frasi["contesto_demo"]
    with st.container(border=True):
        st.markdown(f"**📋 {U['scheda_paziente']['it']}**  \n"
                    f"**Paziente:** {c['paziente']} · **Lingua:** {c['lingua']}  \n"
                    f"**Bisogni:** {c['bisogni']}  \n**Piano terapeutico:** {c['piano_terapeutico']}")

st.write("")
with st.container(key="chat-messaggi"):
    zona_messaggi_auto(vista)

# ---------- scrivere ----------
st.divider()
st.subheader(f"{AVATAR[vista]} {U['scrivi'][vista]}")
elenco = frasi[vista]
data_testo = ""
if any("{data}" in f["it"] for f in elenco):
    d = st.date_input(U["data"]["it"], value=date.today(), format="DD/MM/YYYY")
    data_testo = d.strftime("%d/%m/%Y")
st.caption(U["pronti"]["it"])
colonne = st.columns(2)
for n, f in enumerate(elenco):
    it, ro = f["it"].replace("{data}", data_testo), f["ro"].replace("{data}", data_testo)
    if colonne[n % 2].button(it, key=f"pronto-{vista}-{n}", use_container_width=True, help=f"RO: {ro}"):
        aggiungi(vista, it, ro)
        st.rerun()

with st.expander(U["libero"]["it"]):
    testo = st.text_area(U["libero"]["it"], max_chars=300, label_visibility="collapsed")
    if st.button(U["invia"]["it"], type="primary"):
        if testo.strip():
            aggiungi(vista, testo.strip(), "", libero=True)
            st.rerun()
        else:
            st.error("Scrivi qualcosa prima di inviare.")

st.write("")
if st.button(U["svuota"]["it"]):
    scrivi_chat([])
    st.rerun()
