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

st.set_page_config(page_title="Due Voci", page_icon="🗣️", layout="wide", initial_sidebar_state="collapsed")
st.html(f"<style>{(BASE / 'stile.css').read_text(encoding='utf-8')}</style>")


@st.cache_data
def _carica(nome, modificato):
    # `modificato` fa parte della chiave della cache: se il file cambia, viene riletto.
    with open(DATI / nome, encoding="utf-8") as f:
        return json.load(f)


def carica(nome):
    return _carica(nome, (DATI / nome).stat().st_mtime)


@st.cache_data(ttl=600, show_spinner="Cerco gli studi nel registro pubblico…")
def studi_in_cache(query, lat, lon):
    return cerca_studi(query, lat, lon)


opzioni = carica("opzioni.json")
citta = carica("citta.json")
F = carica("frasi.json")
tappe = carica("tappe.json")["tappe"]
centri = carica("centri.json")["centri"]
casi = carica("casi_demo.json")["casi"]

FASE_BREVE = {
    "PHASE1": ("fase 1", "faza 1"), "PHASE2": ("fase 2", "faza 2"), "PHASE3": ("fase 3", "faza 3"),
    "PHASE4": ("fase 4", "faza 4"), "NA": ("senza fase", "fără fază"),
    "OSSERVAZIONALE": ("osservazionale", "observațional"),
}
COLORI_SEMAFORO = {"ROSSO": "#B3261E", "GIALLO": "#E0A800", "VERDE": "#2E7D4F"}


def e(testo):
    return html.escape(str(testo))


def gg(d):
    return d.strftime("%d/%m/%Y")


def chips(voci):
    """voci: lista di (testo, forte, link)."""
    parti = []
    for testo, forte, link in voci:
        cls = "dv-chip forte" if forte else "dv-chip"
        tag = f"<span class='{cls}'>{e(testo)}</span>"
        parti.append(f"<a href='{e(link)}' target='_blank' style='text-decoration:none'>{tag}</a>" if link else tag)
    st.html(f"<div class='dv-chips'>{''.join(parti)}</div>")


def riquadro_ro(chiave, frasi, voce, titolo="Pentru Elena · în română"):
    """Riquadro grigio per il genitore: frasi grandi in rumeno + pulsante Ascultă."""
    with st.container(key=f"ro-{chiave}"):
        st.html(f"<div class='dv-etichetta'>{e(titolo)}</div>"
                + "".join(f"<p class='dv-grande'>{e(t)}</p>" for t in frasi))
        pulsante_ascolta(" ".join(frasi), voce, chiave)


def etichetta(testo):
    st.html(f"<div class='dv-etichetta'>{e(testo)}</div>")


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


ICONA_FASE = {"PHASE1": "🧪", "PHASE2": "🧪", "PHASE3": "💊", "PHASE4": "✅", "NA": "🩺", "OSSERVAZIONALE": "🔍"}


@st.dialog("Informazioni sullo studio", width="large")
def dettagli_studio(s):
    sede = s["sedi"][0]
    fase = F["fasi"][s["fase"]]
    eta = frase_eta(s)
    dove = {l: F["sede"][l].format(centro=sede["centro"], citta=sede["citta"], km=sede["km"]) for l in ("it", "ro")}
    st.html(f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>Vai al sito ufficiale ↗</a>"
            f"<div class='dv-codice'>{e(s['nct'])}</div>")
    chips([(FASE_BREVE[s["fase"]][0], True, None), (f"{sede['km']} km da casa", False, None), (sede["citta"], False, None)]
          + ([("ESEMPIO", True, None)] if s["esempio"] else []))
    col_it, col_ro = st.columns(2, gap="large")
    with col_it:
        etichetta("Per Andrei · in italiano")
        st.markdown(f"**{fase['it']}**  \n{F['stato']['RECRUITING']['it']}  \n{eta['it']}.  \n{dove['it']}.")
    with col_ro:
        riquadro_ro(f"dett-{s['nct']}", [fase["ro"], F["stato"]["RECRUITING"]["ro"], eta["ro"] + ".", dove["ro"] + "."],
                    voce_ro)
    if len(s["sedi"]) > 1:
        etichetta("Altre sedi vicine")
        st.markdown("\n".join(f"- {x['centro']}, {x['citta']} – {x['km']} km" for x in s["sedi"][1:6]))
    st.caption(f"Titolo originale: “{s['titolo']}”. {F['testo_originale']['it']} / {F['testo_originale']['ro']}")
    st.caption("Per le domande da portare al medico su questo studio, aprite la sezione ② Orientarsi.")


# ---------- intestazione ----------
st.html(
    "<div class='dv-header'><div class='dv-logo'>DV</div><div>"
    "<h1>Due Voci</h1>"
    "<p>Capire, orientarsi, organizzarsi: lo stesso percorso di cura in italiano per chi organizza "
    "e in rumeno, scritto e letto ad alta voce, per chi si cura.</p></div></div>"
)

# ---------- profilo: i campi chiusi da cui parte tutto ----------
with st.container(key="profilo"):
    etichetta("La vostra situazione · persona della demo: Andrei (21 anni) e la madre Elena (50 anni)")
    c1, c2, c3, c4 = st.columns([1.1, 0.9, 0.8, 1.6])
    patologie = opzioni["patologie"]
    i = c1.selectbox("Patologia", range(len(patologie)), format_func=lambda k: patologie[k]["it"], key="patologia_idx")
    nomi_citta = list(citta.keys())
    casa = c2.selectbox("Città di casa", nomi_citta, index=nomi_citta.index("Rieti"), key="casa")
    lingue = opzioni["lingue_genitore"]
    j = c3.selectbox("Lingua del genitore", range(len(lingue)), format_func=lambda k: lingue[k]["it"], key="lingua_idx")
    c = c4.selectbox("Centro che segue Elena (sintetico)", range(len(centri)),
                     format_func=lambda k: centri[k]["nome"], key="centro_idx")

patologia, lingua, centro = patologie[i], lingue[j], centri[c]
lat_casa, lon_casa = citta[casa]["lat"], citta[casa]["lon"]
voce_ro = lingua["voce"]

tab_capire, tab_orientarsi, tab_organizzarsi = st.tabs(
    ["① Capire · studi e tappe", "② Orientarsi · con il medico", "③ Organizzarsi · rinnovi e viaggio"])

# =====================================================================
# 1. CAPIRE
# =====================================================================
with tab_capire:
    st.subheader(f"Studi che cercano partecipanti vicino a {casa}")
    tutti, fonte, quando = studi_in_cache(patologia["query"], lat_casa, lon_casa)
    col_info, col_filtro = st.columns([3, 2])
    with col_filtro:
        solo_adulti = st.toggle("Solo studi aperti agli adulti", value=True,
                                help="Filtro sull'età indicata dal registro. Non dice se uno studio è adatto: lo dice il medico.")
    studi = [s for s in tutti if not solo_adulti or eta_anni(s["eta_max"]) is None or eta_anni(s["eta_max"]) >= 18]
    st.session_state["studi"] = studi
    with col_info:
        if fonte == "diretta":
            st.html(f"<div class='dv-avviso'>✔ <strong>{len(studi)} studi</strong> per {e(patologia['it'].lower())} "
                    f"entro 150 km, in diretta dal registro pubblico ClinicalTrials.gov.</div>")
        elif fonte == "copia":
            st.warning(f"Registro non raggiungibile: copia salvata il {quando} ({len(studi)} studi).")
        else:
            st.error("Registro e copia non disponibili: studi di ESEMPIO, non reali.")

    st.caption("Toccate una scheda per leggere tutte le informazioni, in italiano e in rumeno.")
    colonne = st.columns(3, gap="medium")
    for n, s in enumerate(studi[:12]):
        sede = s["sedi"][0]
        eta = frase_eta(s)
        with colonne[n % 3]:
            with st.container(border=True, key=f"card-{n}"):
                st.html(
                    f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>Vai al sito ufficiale ↗</a>"
                    f"<div class='dv-codice'>{e(s['nct'])}{' · ESEMPIO' if s['esempio'] else ''}</div>"
                    f"<div class='dv-card-testa'><span class='dv-icona'>{ICONA_FASE[s['fase']]}</span>"
                    f"<span class='dv-card-titolo'>{e(FASE_BREVE[s['fase']][0].capitalize())}</span></div>"
                    f"<p class='dv-card-riga'>📍 {e(sede['citta'])} · <strong>{sede['km']} km</strong> da casa</p>"
                    f"<p class='dv-card-riga'>👤 {e(eta['it'])}</p>"
                )
                if st.button("Apri tutte le informazioni", key=f"apri-{n}", use_container_width=True):
                    dettagli_studio(s)
    if len(studi) > 12:
        st.caption(f"Altri {len(studi) - 12} studi sul registro: cercate “{patologia['query']}” su clinicaltrials.gov.")

    st.subheader("Il viaggio di un farmaco")
    st.html(f"<div class='dv-avviso'><strong>{e(F['box_393']['it'])}</strong><br>{e(F['box_393']['ro'])}</div>")
    passi = []
    for n, t in enumerate(tappe, 1):
        qui = t.get("qui")
        sopra = f"<div class='dv-qui'>📍 {e(F['elena_qui']['it'])} / {e(F['elena_qui']['ro'])}</div>" if qui else ""
        passi.append(
            f"<div class='dv-tappa{' qui' if qui else ''}'><div class='dv-num'>{n}</div><div>{sopra}"
            f"<h4>{e(t['nome']['it'])}</h4><p>{e(t['it'])}</p><p class='ro'>{e(t['ro'])}</p></div></div>"
        )
    st.html(f"<div class='dv-timeline'>{''.join(passi)}</div>")

# =====================================================================
# 2. ORIENTARSI
# =====================================================================
with tab_orientarsi:
    studi = st.session_state.get("studi", [])
    if not studi:
        st.info("Nessuno studio vicino a casa per questa patologia: provate un'altra città o patologia.")
    else:
        k = st.selectbox("Quale studio volete discutere con il medico?", range(len(studi)),
                         format_func=lambda x: f"{studi[x]['nct']} · {FASE_BREVE[studi[x]['fase']][0]} · "
                                               f"{studi[x]['sedi'][0]['citta']} ({studi[x]['sedi'][0]['km']} km)")
        s = studi[k]
        sede = s["sedi"][0]

        st.subheader("Dove si trova")
        col_tab, col_map = st.columns([2, 3], gap="large")
        with col_tab:
            st.dataframe(pd.DataFrame([{"Centro": x["centro"], "Città": x["citta"], "km": x["km"]} for x in s["sedi"]]),
                         hide_index=True, use_container_width=True)
        with col_map:
            punti = [{"lat": x["lat"], "lon": x["lon"], "colore": "#B3261E"} for x in s["sedi"]]
            punti.append({"lat": lat_casa, "lon": lon_casa, "colore": "#3D4F63"})
            st.map(pd.DataFrame(punti), color="colore", size=900, height=320)
            st.caption("● rosso: sedi dello studio · ● blu scuro: casa")

        st.subheader("Domande da portare al medico")
        mn, mx = eta_leggibile(s["eta_min"]), eta_leggibile(s["eta_max"])
        valori = {
            l: {"nct": s["nct"], "fase": FASE_BREVE[s["fase"]][0 if l == "it" else 1], "centro": sede["centro"],
                "km": sede["km"], "min": mn[l] if mn else "", "max": mx[l] if mx else ""}
            for l in ("it", "ro")
        }
        condizioni = {"sempre": True, "eta": bool(mn and mx), "lontano": sede["km"] > 50, "lingua": lingua["codice"] != "it"}
        domande = [d for d in F["domande"] if condizioni[d["quando"]]]
        col_it, col_ro = st.columns(2, gap="large")
        with col_it:
            etichetta("Per il medico · in italiano")
            st.markdown("\n".join(f"{n}. {d['it'].format(**valori['it'])}" for n, d in enumerate(domande, 1)))
            st.markdown(f"*{F['fine_domande']['it']}*")
        with col_ro:
            riquadro_ro("domande",
                        [f"{n}. {d['ro'].format(**valori['ro'])}" for n, d in enumerate(domande, 1)]
                        + [F["fine_domande"]["ro"]], voce_ro, "Pentru Elena · întrebări pentru medic")

        st.subheader("Nota per il medico e contatto")
        nota = F["nota_medico"]["it"].format(casa=casa, km=km(lat_casa, lon_casa, centro["lat"], centro["lon"]))
        st.html(f"<div class='dv-avviso'>{e(nota)}</div>")
        oggetto = f"Domande sullo studio {s['nct']} – paziente Elena"
        corpo = (f"Gentile centro,\n\nmia madre Elena è seguita presso di voi. Abbiamo visto lo studio {s['nct']} "
                 f"({s['link']}) e vorremmo parlarne alla prossima visita.\n\n"
                 + "\n".join(f"- {d['it'].format(**valori['it'])}" for d in domande)
                 + f"\n\n{nota}\n\nGrazie,\nAndrei")
        st.write("")
        st.link_button(f"✉️ Scrivi al centro · {centro['email']}",
                       f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}", type="primary")

# =====================================================================
# 3. ORGANIZZARSI
# =====================================================================
with tab_organizzarsi:
    st.subheader("Rinnovo del piano terapeutico")
    # I casi demo partono dall'attesa del centro scelto, così il colore corrisponde sempre al nome.
    giorni_caso = {f"{x['colore']} – scade tra {centro['attesa_giorni'] + x['margine']} giorni":
                   centro["attesa_giorni"] + x["margine"] for x in casi}
    scelte = list(giorni_caso) + ["Inserisco io la data"]
    caso = st.radio("Caso di esempio", scelte, horizontal=True)
    if caso == scelte[-1]:
        scadenza = st.date_input("Data di scadenza del piano terapeutico", value=date.today() + timedelta(days=30),
                                 format="DD/MM/YYYY")
    else:
        scadenza = date.today() + timedelta(days=giorni_caso[caso])

    colore, margine, giorni = semaforo(scadenza, centro["attesa_giorni"])
    entro = data_prenotazione(scadenza, centro["attesa_giorni"])
    st.html(
        f"<div class='dv-semaforo' role='status'><div class='dv-luce' style='background:{COLORI_SEMAFORO[colore]}'></div>"
        f"<div><p class='titolo'>{e(F['semaforo'][colore]['it'])}</p>"
        f"<p class='sotto'>{e(F['semaforo'][colore]['ro'])}</p></div></div>"
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Giorni alla scadenza", giorni, help=f"Scadenza: {gg(scadenza)}")
    m2.metric("Attesa media del centro", f"{centro['attesa_giorni']} gg", help="Dato sintetico")
    m3.metric("Prenotate entro", gg(entro), help=f"Margine: {margine} giorni (rosso sotto 0, giallo sotto 15)")
    st.caption(f"Margine = giorni alla scadenza − attesa media del centro = {margine} giorni. "
               "Tempi d'attesa sintetici: il semaforo è un prototipo.")

    col_doc, col_viaggio = st.columns(2, gap="large")
    with col_doc:
        with st.container(border=True):
            st.markdown("**📄 Documenti da portare**")
            for n, d in enumerate(F["documenti"]):
                st.checkbox(d["it"], key=f"doc{n}")
    with col_viaggio:
        with st.container(border=True):
            if centro["citta"] != casa:
                st.markdown(f"**🚆 Viaggio {casa} → {centro['citta']}**")
                for n, v in enumerate(F["viaggio"]):
                    st.checkbox(v["it"].format(citta=centro["citta"]), key=f"viaggio{n}")
            else:
                st.markdown("**🚆 Viaggio**")
                st.write("Il centro è nella vostra città: nessun viaggio da organizzare.")

    col_a, col_b = st.columns(2)
    with col_a:
        ics = crea_ics(
            f"Prenotare il rinnovo del piano terapeutico – {centro['nome']}",
            entro,
            f"Il piano terapeutico di Elena scade il {gg(scadenza)}. Email del centro: {centro['email']}",
        )
        st.download_button("📅 Aggiungi il promemoria al calendario", ics, file_name="rinnovo-piano-terapeutico.ics",
                           mime="text/calendar", use_container_width=True, type="primary")
    with col_b:
        oggetto = "Rinnovo piano terapeutico – paziente Elena"
        corpo = (f"Gentile centro,\n\nil piano terapeutico di mia madre Elena scade il {gg(scadenza)}. "
                 f"Possiamo prenotare la visita di rinnovo?\nMia madre parla rumeno: è possibile avere un mediatore "
                 f"linguistico alla visita?\n\nGrazie,\nAndrei")
        st.link_button("✉️ Email pronta per il rinnovo", f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}",
                       use_container_width=True)

    st.write("")
    riquadro_ro("scheda", [
        F["semaforo"][colore]["ro"],
        F["scadenza"]["ro"].format(data=gg(scadenza)),
        F["prenota_entro"]["ro"].format(data=gg(entro)),
        F["documenti_titolo"]["ro"] + " " + "; ".join(d["ro"] for d in F["documenti"]) + ".",
    ], voce_ro)

# ---------- piè di pagina (su ogni pagina) ----------
st.html(
    f"<div class='dv-footer'><strong>{e(F['disclaimer']['it'])}</strong><br>{e(F['disclaimer']['ro'])}<br>"
    "Demo con dati sintetici e open data (ClinicalTrials.gov). Le frasi in rumeno sono una revisione IA, "
    "da verificare con una persona madrelingua. Nessun dato viene salvato.</div>"
)
