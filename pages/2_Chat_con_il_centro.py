# Due Voci – Chat con il centro (demo).
# Tre persone, tre viste: Andrei (caregiver, IT), il centro (IT), Elena (paziente, nella sua lingua con voce).
# I messaggi pronti arrivano a Elena con frasi fisse nella sua lingua; il messaggio libero non viene tradotto.
import html
import json
from datetime import date, datetime
from pathlib import Path

import streamlit as st

from voce import pulsante_ascolta

BASE = Path(__file__).resolve().parent.parent
DATI = BASE / "data"
CHAT = DATI / "chat_demo.json"

st.set_page_config(page_title="Due Voci – Chat con il centro", page_icon="💬", layout="centered")
st.html(f"<style>{(BASE / 'stile.css').read_text(encoding='utf-8')}</style>")

AVATAR = {"caregiver": "🧑", "medico": "🩺"}


# ---------- dati ----------
@st.cache_data
def _carica(nome, modificato):
    # `modificato` fa parte della chiave della cache: se il file cambia, viene riletto.
    with open(DATI / nome, encoding="utf-8") as f:
        return json.load(f)


def carica(nome):
    return _carica(nome, (DATI / nome).stat().st_mtime)


def leggi_json(percorso, vuoto):
    try:
        return json.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return vuoto


def leggi_chat():
    return leggi_json(CHAT, [])


def scrivi_chat(messaggi):
    CHAT.write_text(json.dumps(messaggi, ensure_ascii=False, indent=2), encoding="utf-8")


def aggiungi(autore, testi, libero=False):
    messaggi = leggi_chat()
    messaggi.append({"autore": autore, "it": testi["it"], "testi": testi, "libero": libero,
                     "ora": datetime.now().strftime("%H:%M")})
    scrivi_chat(messaggi)


def e(testo):
    return html.escape(str(testo))


frasi = carica("frasi_chat.json")
U = frasi["ui"]
F = carica("frasi.json")
LINGUE = {l["codice"]: l for l in carica("opzioni.json")["lingue"]}

# Lingue scelte nella pagina principale (o salvate dall'ultima demo); predefinito: rumeno.
lingue = st.session_state.get("lingue") or leggi_json(DATI / "piano_demo.json", {}).get("lingue") or {}
LP = lingue.get("paziente", "ro")
ANZIANO = lingue.get("anziano", False)
STRANIERA = LP != "it"
VOCE = LINGUE[LP]["voce"]
RATE = 0.75 if ANZIANO else 0.9
if ANZIANO:
    st.html("<style>.dv-msg.grande .dv-msg-testo { font-size:1.75rem !important; }</style>")


def testo_in(m, l):
    """Testo del messaggio nella lingua `l` (i messaggi vecchi avevano solo it/ro)."""
    testi = m.get("testi") or {"it": m["it"], "ro": m.get("ro", "")}
    return testi.get(l) or testi["it"]


# ---------- un messaggio come fumetto ----------
def fumetto(m, vista, n):
    autore = m["autore"]
    mio = autore == vista
    if vista == "paziente":
        nome = frasi["nomi_paziente"][autore][LP]
        if m["libero"] and STRANIERA:
            testo = frasi["avvisi"]["libero_paziente"][LP]
            sotto = f"<div class='dv-msg-sotto'>{e(m['it'])}</div>"
        else:
            testo, sotto = testo_in(m, LP), ""
        classe = f"dv-msg {autore} grande"
    else:
        nome = U["tu"]["it"] if mio else frasi["nomi"][autore]
        testo = m["it"]
        if m["libero"]:
            sotto = f"<div class='dv-msg-sotto'>⚠ {e(frasi['avvisi']['libero_it'])}</div>"
        elif STRANIERA:
            sotto = f"<div class='dv-msg-sotto'>🗣 {e(U['elena_legge']['it'])} {e(testo_in(m, LP))}</div>"
        else:
            sotto = ""
        classe = f"dv-msg {autore}" + (" mio" if mio else "")
    spazio, colonna = (st.columns([1, 4]) if mio else st.columns([4, 1])[::-1])
    with colonna:
        st.html(f"<div class='{classe}'><div class='dv-msg-nome'>{AVATAR[autore]} {e(nome)} · {e(m['ora'])}</div>"
                f"<div class='dv-msg-testo'>{e(testo)}</div>{sotto}</div>")
        if vista == "paziente":
            pulsante_ascolta(testo, VOCE, f"msg{n}", etichetta=f"🔊 {F['ui']['ascolta'][LP]}", rate=RATE)


def zona_messaggi(vista):
    messaggi = leggi_chat()
    if not messaggi:
        l = LP if vista == "paziente" else "it"
        st.html(f"<div class='dv-avviso'>{e(U['vuoto'][l])}</div>")
        return
    for n, m in enumerate(messaggi):
        fumetto(m, vista, n)


# Aggiornamento automatico ogni 3 secondi per Andrei e il centro.
# Nella vista di Elena niente aggiornamento automatico, per non interrompere la voce.
zona_messaggi_auto = st.fragment(run_every=3)(zona_messaggi) if hasattr(st, "fragment") else zona_messaggi


# ---------- intestazione e scelta della persona ----------
titolo_lp = f" <span style='font-weight:500;color:#5B6573'>· {e(U['titolo'][LP])}</span>" if STRANIERA else ""
st.html("<div class='dv-header'><div class='dv-logo'>💬</div><div>"
        f"<h1>{e(U['titolo']['it'])}{titolo_lp}</h1><p>{e(U['sottotitolo']['it'])}</p></div></div>")

opzioni_viste = ["caregiver", "medico", "paziente"]
if "vista_chat" not in st.session_state:
    st.session_state["vista_chat"] = "paziente" if st.session_state.get("ruolo") == "paziente" else "caregiver"
domanda = U["chi"]["it"] + (f" · {U['chi'][LP]}" if STRANIERA else "")
vista = st.segmented_control(domanda, opzioni_viste, format_func=lambda v: U["viste"][v], key="vista_chat",
                             width="stretch") or "caregiver"

if vista == "paziente":
    st.html(f"<p class='dv-grande'><strong>{e(U['elena_intro'][LP])}</strong></p>"
            f"<div class='dv-avviso'>{e(U['avviso'][LP])}</div>")
    aggiorna = U["aggiorna"][LP] + (f" / {U['aggiorna']['it']}" if STRANIERA else "")
    if st.button(f"🔄 {aggiorna}", use_container_width=True):
        st.rerun()
    st.write("")
    zona_messaggi(vista)
    st.stop()

st.html(f"<div class='dv-avviso'>{e(U['avviso']['it'])}</div>")
if vista == "medico":
    c = frasi["contesto_demo"]
    bisogni = []
    if STRANIERA:
        bisogni.append(F["nota_lingua"]["it"].format(lingua=F["nomi_lingua"][LP]["it"]))
    bisogni.append("Arriva da Rieti (viaggio).")
    if ANZIANO:
        bisogni.append(F["nota_anziano"]["it"])
    with st.container(border=True):
        st.markdown(f"**📋 {U['scheda_paziente']['it']}**  \n"
                    f"**Paziente:** {c['paziente']} · **Lingua:** {LINGUE[LP]['nome_it']}  \n"
                    f"**Bisogni:** {' '.join(bisogni)}  \n**Piano terapeutico:** {c['piano_terapeutico']}")

st.write("")
with st.container(key="chat-messaggi"):
    zona_messaggi_auto(vista)

# ---------- scrivere ----------
st.divider()
st.subheader(f"{AVATAR[vista]} {U['scrivi'][vista]}")
# Se Elena parla italiano, i messaggi sul mediatore linguistico non servono.
elenco = [f for f in frasi[vista] if STRANIERA or not f.get("solo_lingua_straniera")]
data_testo = ""
if any("{data}" in f["it"] for f in elenco):
    d = st.date_input(U["data"]["it"], value=date.today(), format="DD/MM/YYYY")
    data_testo = d.strftime("%d/%m/%Y")
st.caption(U["pronti"]["it"])
colonne = st.columns(2)
for n, f in enumerate(elenco):
    testi = {l: f[l].replace("{data}", data_testo).replace("{lingua}", F["nomi_lingua"][LP][l])
             for l in LINGUE}
    aiuto = f"{LINGUE[LP]['nome']}: {testi[LP]}" if STRANIERA else None
    if colonne[n % 2].button(testi["it"], key=f"pronto-{vista}-{n}", use_container_width=True, help=aiuto):
        aggiungi(vista, testi)
        st.rerun()

with st.expander(U["libero"]["it"]):
    testo = st.text_area(U["libero"]["it"], max_chars=300, label_visibility="collapsed")
    if st.button(U["invia"]["it"], type="primary"):
        if testo.strip():
            aggiungi(vista, {"it": testo.strip()}, libero=True)
            st.rerun()
        else:
            st.error("Scrivi qualcosa prima di inviare.")

st.write("")
if st.button(U["svuota"]["it"]):
    scrivi_chat([])
    st.rerun()
