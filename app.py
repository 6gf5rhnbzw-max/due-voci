# Due Voci – app principale (3 sezioni). La chat è in pages/.
# Avvio: uv run streamlit run app.py
import html
import json
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

from organizza import crea_ics, data_prenotazione, semaforo
from studi import cerca_studi, eta_anni, eta_leggibile, km
from voce import pulsante_ascolta

BASE = Path(__file__).resolve().parent
DATI = BASE / "data"

st.set_page_config(page_title="Due Voci", page_icon="🗣️", layout="wide")


@st.cache_data
def carica(nome):
    with open(DATI / nome, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(ttl=600, show_spinner="Cerco gli studi nel registro pubblico…")
def studi_in_cache(query, lat, lon):
    return cerca_studi(query, lat, lon)


opzioni = carica("opzioni.json")
citta = carica("citta.json")
F = carica("frasi.json")
tappe = carica("tappe.json")["tappe"]
centri = carica("centri.json")["centri"]
casi = carica("casi_demo.json")["casi"]


def gg(d):
    return d.strftime("%d/%m/%Y")


def grande(testo):
    """Testo grande per la scheda del genitore."""
    st.markdown(f"<p style='font-size:1.35rem;line-height:1.45;margin:0 0 .4rem'>{html.escape(testo)}</p>",
                unsafe_allow_html=True)


FASE_BREVE = {
    "PHASE1": ("fase 1", "faza 1"), "PHASE2": ("fase 2", "faza 2"), "PHASE3": ("fase 3", "faza 3"),
    "PHASE4": ("fase 4", "faza 4"), "NA": ("senza fase", "fără fază"),
    "OSSERVAZIONALE": ("osservazionale", "observațional"),
}


def frase_eta(s):
    mn, mx = eta_leggibile(s["eta_min"]), eta_leggibile(s["eta_max"])
    out = {}
    for l in ("it", "ro"):
        if mn and mx:
            out[l] = F["eta"]["tra"][l].format(min=mn[l], max=mx[l])
        elif mn:
            out[l] = F["eta"]["da"][l].format(min=mn[l])
        elif mx:
            out[l] = F["eta"]["fino"][l].format(max=mx[l])
        else:
            out[l] = F["eta"]["tutte"][l]
    return out


# ---------- sidebar: i campi chiusi da cui parte tutto ----------
with st.sidebar:
    st.header("La vostra situazione")
    patologie = opzioni["patologie"]
    i = st.selectbox("Patologia", range(len(patologie)), format_func=lambda k: patologie[k]["it"], key="patologia_idx")
    nomi_citta = list(citta.keys())
    casa = st.selectbox("Città di casa", nomi_citta, index=nomi_citta.index("Rieti"), key="casa")
    lingue = opzioni["lingue_genitore"]
    j = st.selectbox("Lingua del genitore", range(len(lingue)), format_func=lambda k: lingue[k]["it"], key="lingua_idx")
    c = st.selectbox("Centro che segue Elena (sintetico)", range(len(centri)),
                     format_func=lambda k: centri[k]["nome"], key="centro_idx")
    st.caption("Persona della demo: Andrei (21 anni) e la madre Elena (50 anni), che parla rumeno.")

patologia, lingua, centro = patologie[i], lingue[j], centri[c]
lat_casa, lon_casa = citta[casa]["lat"], citta[casa]["lon"]
voce_ro = lingua["voce"]

st.title("Due Voci")
st.caption("Capire, orientarsi, organizzarsi: lo stesso percorso di cura, per chi organizza (italiano) "
           "e per chi si cura (rumeno, scritto e letto ad alta voce).")

tab_capire, tab_orientarsi, tab_organizzarsi = st.tabs(["1. Capire", "2. Orientarsi", "3. Organizzarsi"])

# =====================================================================
# 1. CAPIRE
# =====================================================================
with tab_capire:
    st.subheader(f"Studi che cercano partecipanti entro 150 km da {casa} – {patologia['it']}")
    tutti, fonte, quando = studi_in_cache(patologia["query"], lat_casa, lon_casa)
    solo_adulti = st.toggle("Solo studi aperti agli adulti (dato del registro)", value=True)
    studi = [s for s in tutti if not solo_adulti or eta_anni(s["eta_max"]) is None or eta_anni(s["eta_max"]) >= 18]
    st.session_state["studi"] = studi

    if fonte == "diretta":
        st.success(f"In diretta da ClinicalTrials.gov: {len(studi)} studi.")
    elif fonte == "copia":
        st.warning(f"Registro non raggiungibile: copia salvata il {quando} ({len(studi)} studi).")
    else:
        st.error("Registro e copia non disponibili: studi di ESEMPIO, non reali.")

    for n, s in enumerate(studi[:8]):
        sede = s["sedi"][0]
        fase = F["fasi"][s["fase"]]
        eta = frase_eta(s)
        dove = {l: F["sede"][l].format(centro=sede["centro"], citta=sede["citta"], km=sede["km"]) for l in ("it", "ro")}
        with st.container(border=True):
            st.markdown(f"**[{s['nct']}]({s['link']})** · {FASE_BREVE[s['fase']][0]} · {sede['km']} km"
                        + (" · **ESEMPIO**" if s["esempio"] else ""))
            col_it, col_ro = st.columns(2)
            with col_it:
                st.markdown("**Per Andrei (IT)**")
                for t in (fase["it"], F["stato"]["RECRUITING"]["it"], eta["it"], dove["it"]):
                    st.write(t)
            with col_ro:
                st.markdown("**Pentru Elena (RO)**")
                testo_ro = " ".join([fase["ro"], F["stato"]["RECRUITING"]["ro"], eta["ro"] + ".", dove["ro"] + "."])
                for t in (fase["ro"], F["stato"]["RECRUITING"]["ro"], eta["ro"], dove["ro"]):
                    grande(t)
                pulsante_ascolta(testo_ro, voce_ro, f"studio{n}")
            st.caption(f"“{s['titolo']}” — {F['testo_originale']['it']} / {F['testo_originale']['ro']}")
    if len(studi) > 8:
        st.caption(f"Altri {len(studi) - 8} studi sul registro: cercate {patologia['query']} su clinicaltrials.gov.")

    st.divider()
    st.subheader("Il viaggio di un farmaco / Drumul unui medicament")
    st.info(f"**{F['box_393']['it']}**  \n{F['box_393']['ro']}")
    colonne = st.columns(len(tappe))
    for col, t in zip(colonne, tappe):
        with col:
            with st.container(border=True):
                if t.get("qui"):
                    st.markdown(f"📍 **{F['elena_qui']['it']} / {F['elena_qui']['ro']}**")
                st.markdown(f"**{t['nome']['it']}**")
                st.caption(t["it"])
                st.markdown(f"*{t['ro']}*")

# =====================================================================
# 2. ORIENTARSI
# =====================================================================
with tab_orientarsi:
    studi = st.session_state.get("studi", [])
    if not studi:
        st.info("Nessuno studio vicino a casa per questa patologia: provate un'altra città o patologia.")
    else:
        k = st.selectbox("Studio da discutere con il medico", range(len(studi)),
                         format_func=lambda x: f"{studi[x]['nct']} – {FASE_BREVE[studi[x]['fase']][0]} – "
                                               f"{studi[x]['sedi'][0]['citta']} ({studi[x]['sedi'][0]['km']} km)")
        s = studi[k]
        sede = s["sedi"][0]

        st.subheader("Dove si trova / Unde se află")
        col_tab, col_map = st.columns([2, 3])
        with col_tab:
            st.dataframe(pd.DataFrame([{"Centro": x["centro"], "Città": x["citta"], "km da casa": x["km"]} for x in s["sedi"]]),
                         hide_index=True, use_container_width=True)
        with col_map:
            punti = [{"lat": x["lat"], "lon": x["lon"], "colore": "#d62728"} for x in s["sedi"]]
            punti.append({"lat": lat_casa, "lon": lon_casa, "colore": "#1f77b4"})
            st.map(pd.DataFrame(punti), color="colore", size=900)
            st.caption("🔴 sedi dello studio · 🔵 casa")

        st.subheader("Domande da portare al medico / Întrebări pentru medic")
        mn, mx = eta_leggibile(s["eta_min"]), eta_leggibile(s["eta_max"])
        valori = {
            "it": {"nct": s["nct"], "fase": FASE_BREVE[s["fase"]][0], "centro": sede["centro"], "km": sede["km"],
                   "min": mn["it"] if mn else "", "max": mx["it"] if mx else ""},
            "ro": {"nct": s["nct"], "fase": FASE_BREVE[s["fase"]][1], "centro": sede["centro"], "km": sede["km"],
                   "min": mn["ro"] if mn else "", "max": mx["ro"] if mx else ""},
        }
        condizioni = {"sempre": True, "eta": bool(mn and mx), "lontano": sede["km"] > 50, "lingua": lingua["codice"] != "it"}
        domande = [d for d in F["domande"] if condizioni[d["quando"]]]
        col_it, col_ro = st.columns(2)
        with col_it:
            st.markdown("**Per il medico (IT)**")
            for n, d in enumerate(domande, 1):
                st.write(f"{n}. {d['it'].format(**valori['it'])}")
            st.markdown(f"*{F['fine_domande']['it']}*")
        with col_ro:
            st.markdown("**Pentru Elena (RO)**")
            testi_ro = [d["ro"].format(**valori["ro"]) for d in domande]
            for n, t in enumerate(testi_ro, 1):
                grande(f"{n}. {t}")
            grande(F["fine_domande"]["ro"])
            pulsante_ascolta(" ".join(testi_ro + [F["fine_domande"]["ro"]]), voce_ro, "domande")

        st.subheader("Nota per il medico")
        km_centro = km(lat_casa, lon_casa, centro["lat"], centro["lon"])
        nota = F["nota_medico"]["it"].format(casa=casa, km=km_centro)
        st.info(nota)

        oggetto = f"Domande sullo studio {s['nct']} – paziente Elena"
        corpo = (f"Gentile centro,\n\nmia madre Elena è seguita presso di voi. Abbiamo visto lo studio {s['nct']} "
                 f"({s['link']}) e vorremmo parlarne alla prossima visita.\n\n"
                 + "\n".join(f"- {d['it'].format(**valori['it'])}" for d in domande)
                 + f"\n\n{nota}\n\nGrazie,\nAndrei")
        st.link_button(f"✉️ Scrivi al centro ({centro['email']})",
                       f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}")

# =====================================================================
# 3. ORGANIZZARSI
# =====================================================================
with tab_organizzarsi:
    st.subheader("Rinnovo del piano terapeutico / Reînnoirea planului terapeutic")
    scelte = [x["nome"] for x in casi] + ["Inserisco io la data"]
    caso = st.radio("Caso", scelte, horizontal=True)
    if caso == scelte[-1]:
        scadenza = st.date_input("Data di scadenza del piano terapeutico", value=date.today() + timedelta(days=30),
                                 format="DD/MM/YYYY")
    else:
        scadenza = date.today() + timedelta(days=next(x for x in casi if x["nome"] == caso)["giorni_alla_scadenza"])

    colore, margine, giorni = semaforo(scadenza, centro["attesa_giorni"])
    entro = data_prenotazione(scadenza, centro["attesa_giorni"])
    sfondo = {"ROSSO": "#b00020", "GIALLO": "#f2c200", "VERDE": "#1b7f3b"}[colore]
    testo_col = "#000" if colore == "GIALLO" else "#fff"
    st.markdown(
        f"<div style='background:{sfondo};color:{testo_col};padding:18px 22px;border-radius:12px;"
        f"font-size:1.6rem;font-weight:700'>{html.escape(F['semaforo'][colore]['it'])}<br>"
        f"<span style='font-size:1.2rem;font-weight:500'>{html.escape(F['semaforo'][colore]['ro'])}</span></div>",
        unsafe_allow_html=True,
    )
    st.write(f"Mancano **{giorni} giorni** alla scadenza ({gg(scadenza)}); {centro['nome']} ha in media "
             f"**{centro['attesa_giorni']} giorni** di attesa → margine **{margine} giorni** "
             f"(rosso sotto 0, giallo sotto 15). **Prenotate entro il {gg(entro)}.**")
    st.caption("Tempi d'attesa sintetici: il semaforo è un prototipo.")

    col_doc, col_viaggio = st.columns(2)
    with col_doc:
        st.markdown("**Documenti da portare**")
        for n, d in enumerate(F["documenti"]):
            st.checkbox(d["it"], key=f"doc{n}")
    with col_viaggio:
        if centro["citta"] != casa:
            st.markdown(f"**Viaggio {casa} → {centro['citta']}**")
            for n, v in enumerate(F["viaggio"]):
                st.checkbox(v["it"].format(citta=centro["citta"]), key=f"viaggio{n}")
        else:
            st.markdown("**Viaggio**")
            st.write("Il centro è nella vostra città: nessun viaggio da organizzare.")

    col_a, col_b = st.columns(2)
    with col_a:
        ics = crea_ics(
            f"Prenotare il rinnovo del piano terapeutico – {centro['nome']}",
            entro,
            f"Il piano terapeutico di Elena scade il {gg(scadenza)}. Email del centro: {centro['email']}",
        )
        st.download_button("📅 Promemoria sul calendario (.ics)", ics, file_name="rinnovo-piano-terapeutico.ics",
                           mime="text/calendar")
    with col_b:
        oggetto = "Rinnovo piano terapeutico – paziente Elena"
        corpo = (f"Gentile centro,\n\nil piano terapeutico di mia madre Elena scade il {gg(scadenza)}. "
                 f"Possiamo prenotare la visita di rinnovo?\nMia madre parla rumeno: è possibile avere un mediatore "
                 f"linguistico alla visita?\n\nGrazie,\nAndrei")
        st.link_button("✉️ Email pronta per il rinnovo",
                       f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}")

    st.divider()
    st.markdown("### Pentru Elena")
    scheda_ro = [
        F["semaforo"][colore]["ro"],
        F["scadenza"]["ro"].format(data=gg(scadenza)),
        F["prenota_entro"]["ro"].format(data=gg(entro)),
        F["documenti_titolo"]["ro"] + " " + "; ".join(d["ro"] for d in F["documenti"]) + ".",
    ]
    for t in scheda_ro:
        grande(t)
    pulsante_ascolta(" ".join(scheda_ro), voce_ro, "scheda")

# ---------- disclaimer (su ogni pagina) ----------
st.divider()
st.markdown(
    f"**{F['disclaimer']['it']}**  \n{F['disclaimer']['ro']}  \n"
    "Demo con dati sintetici e open data. Le frasi in rumeno sono una revisione IA, da verificare con una persona madrelingua."
)
