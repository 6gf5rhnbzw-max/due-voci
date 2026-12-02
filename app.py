# Due Voci – app principale. La chat è in pages/.
# Flusso: 1) lingue del caregiver e del paziente (e difficoltà dell'anziano) → 2) chi sei? → vista caregiver o paziente.
# Avvio: uv run streamlit run app.py
import html
import json
from datetime import date, datetime, timedelta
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
U = F["ui"]
tappe = carica("tappe.json")["tappe"]
centri = carica("centri.json")["centri"]
casi = carica("casi_demo.json")["casi"]
AG = carica("agenda.json")
LINGUE = {l["codice"]: l for l in opzioni["lingue"]}

COLORI_SEMAFORO = {"ROSSO": "#B3261E", "GIALLO": "#E0A800", "VERDE": "#2E7D4F"}
ICONA_FASE = {"PHASE1": "🧪", "PHASE2": "🧪", "PHASE3": "💊", "PHASE4": "✅", "NA": "🩺", "OSSERVAZIONALE": "🔍"}
SCELTE_BASE = {"patologia_idx": 0, "casa": "Rieti", "centro_idx": 0}
LINGUE_BASE = {"caregiver": "it", "paziente": "ro", "anziano": False}
PIANO = DATI / "piano_demo.json"  # ponte demo tra la vista di Andrei e quella di Elena (anche in un'altra finestra)


def e(testo):
    return html.escape(str(testo))


def gg(d):
    return d.strftime("%d/%m/%Y")


def leggi_piano():
    try:
        return json.loads(PIANO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def salva_piano(aggiornamenti):
    piano = {**leggi_piano(), **aggiornamenti}
    PIANO.write_text(json.dumps(piano, ensure_ascii=False, indent=2), encoding="utf-8")


def scelte():
    """Scelte del profilo condivise tra le due viste (i widget nascosti perdono il loro stato)."""
    return {**SCELTE_BASE, **st.session_state.get("scelte", {})}


def etichetta(testo):
    st.html(f"<div class='dv-etichetta'>{e(testo)}</div>")


def chips(voci):
    """voci: lista di (testo, forte, link)."""
    parti = []
    for testo, forte, link in voci:
        cls = "dv-chip forte" if forte else "dv-chip"
        tag = f"<span class='{cls}'>{e(testo)}</span>"
        parti.append(f"<a href='{e(link)}' target='_blank' style='text-decoration:none'>{tag}</a>" if link else tag)
    st.html(f"<div class='dv-chips'>{''.join(parti)}</div>")


def due(d, l, altra):
    """Testo nella lingua `l`, con sotto quella `altra` se è diversa."""
    return d[l] if altra == l else f"{d[l]} · {d[altra]}"


def intestazione(l, altra=None):
    sotto = f"<br><span style='font-size:.88rem'>{e(U['sottotitolo'][altra])}</span>" if altra and altra != l else ""
    st.html("<div class='dv-header'><div class='dv-logo'>DV</div><div><h1>Due Voci</h1>"
            f"<p>{e(U['sottotitolo'][l])}{sotto}</p></div></div>")


def piede(l, altra=None):
    sotto = f"<br>{e(F['disclaimer'][altra])}" if altra and altra != l else ""
    st.html(f"<div class='dv-footer'><strong>{e(F['disclaimer'][l])}</strong>{sotto}<br>{e(U['nota_demo'][l])}</div>")


# =====================================================================
# PASSO 1: LE LINGUE (nessun account: solo lingue e bisogni)
# =====================================================================
if "lingue" not in st.session_state:
    salvate = {**LINGUE_BASE, **leggi_piano().get("lingue", {})}
    codici = list(LINGUE)
    intestazione("it")
    st.html(f"<h2 class='dv-chi'>{e(U['benvenuto']['it'])}</h2>"
            f"<p class='dv-grande'>{e(U['lingue_titolo']['it'])}</p>")
    with st.container(border=True, key="lingue"):
        col_c, col_p = st.columns(2, gap="large")
        with col_c:
            st.selectbox(f"🧑 {U['lingua_caregiver']['it']}", ["it"], format_func=lambda c: LINGUE[c]["nome"],
                         disabled=True, key="sel_lc")
            st.caption(U["lingua_caregiver_nota"]["it"])
        with col_p:
            lp = st.selectbox(f"🧓 {U['lingua_paziente']['it']}", codici, index=codici.index(salvate["paziente"]),
                              format_func=lambda c: LINGUE[c]["nome"] if c == "it"
                              else f"{LINGUE[c]['nome']} · {LINGUE[c]['nome_it']}", key="sel_lp")
            if lp != "it":
                st.caption(f"{U['lingua_paziente'][lp]}: {LINGUE[lp]['nome']}")
        anziano = st.toggle(f"👓 {due(U['anziano'], 'it', lp)}", value=salvate["anziano"], key="sel_anziano")
        st.caption(due(U["anziano_nota"], "it", lp))
        if lp == "it":
            st.info(U["stessa_lingua"]["it"])
        if st.button(due(U["continua"], "it", lp) + " →", type="primary", use_container_width=True, key="continua"):
            st.session_state["lingue"] = {"caregiver": "it", "paziente": lp, "anziano": anziano}
            salva_piano({"lingue": st.session_state["lingue"]})
            st.rerun()
    piede("it", lp)
    st.stop()

LP = st.session_state["lingue"]["paziente"]  # lingua del paziente
ANZIANO = st.session_state["lingue"]["anziano"]
VOCE = LINGUE[LP]["voce"]
RATE = 0.75 if ANZIANO else 0.9
STRANIERA = LP != "it"


def nome_lingua(in_lingua):
    """Come si dice la lingua del paziente in `in_lingua` (forma "parlo ___")."""
    return F["nomi_lingua"][LP][in_lingua]


def riquadro_paziente(chiave, frasi, titolo=None):
    """Riquadro grigio per il paziente: frasi grandi nella sua lingua + pulsante Ascolta."""
    with st.container(key=f"pz-{chiave}"):
        st.html(f"<div class='dv-etichetta'>{e(titolo or U['per_elena'][LP])}</div>"
                + "".join(f"<p class='dv-grande'>{e(t)}</p>" for t in frasi))
        etichetta_voce = f"🔊 {U['ascolta'][LP]}" + (f" / {U['ascolta']['it']}" if STRANIERA else "")
        pulsante_ascolta(" ".join(frasi), VOCE, chiave, etichetta=etichetta_voce, rate=RATE)


def frase_eta(s):
    mn, mx = eta_leggibile(s["eta_min"]), eta_leggibile(s["eta_max"])
    out = {}
    for l in {"it", LP}:
        if mn and mx:
            out[l] = F["eta"]["tra"][l].format(min=mn[l], max=mx[l])
        elif mn:
            out[l] = F["eta"]["da"][l].format(min=mn[l])
        elif mx:
            out[l] = F["eta"]["fino"][l].format(max=mx[l])
        else:
            out[l] = F["eta"]["tutte"][l]
    return out


def domande_studio(s):
    """Domande al medico per lo studio `s`, già compilate in italiano e nella lingua del paziente."""
    sede = s["sedi"][0]
    mn, mx = eta_leggibile(s["eta_min"]), eta_leggibile(s["eta_max"])
    cond = {"sempre": True, "eta": bool(mn and mx), "lontano": sede["km"] > 50, "lingua": STRANIERA}
    out = []
    for d in F["domande"]:
        if cond[d["quando"]]:
            out.append({l: d[l].format(nct=s["nct"], fase=F["fase_breve"][s["fase"]][l], centro=sede["centro"],
                                       km=sede["km"], min=mn[l] if mn else "", max=mx[l] if mx else "")
                        for l in {"it", LP}})
    return out


def timeline(l, segnaposto, altra):
    passi = []
    for n, t in enumerate(tappe, 1):
        qui = t.get("qui")
        sopra = f"<div class='dv-qui'>📍 {e(segnaposto[l])}</div>" if qui else ""
        seconda = f"<p class='ro'>{e(t[altra])}</p>" if altra != l else ""
        passi.append(
            f"<div class='dv-tappa{' qui' if qui else ''}'><div class='dv-num'>{n}</div><div>{sopra}"
            f"<h4>{e(t['nome'][l])}</h4><p>{e(t[l])}</p>{seconda}</div></div>"
        )
    st.html(f"<div class='dv-timeline'>{''.join(passi)}</div>")


def bottone_cambia(l):
    _, col_l, col_r = st.columns([3, 1, 1])
    if col_l.button(U["indietro_lingue"][l], key="indietro-lingue", use_container_width=True):
        st.session_state.pop("lingue", None)
        st.session_state.pop("ruolo", None)
        st.rerun()
    if col_r.button(U["cambia"][l], key="cambia", use_container_width=True):
        st.session_state.pop("ruolo", None)
        st.rerun()


# Modalità per il paziente anziano: testo molto grande ovunque nella sua vista e nelle sue schede.
if ANZIANO:
    grande = """
    .dv-grande { font-size:1.75rem !important; line-height:1.5 !important; }
    .dv-ev-tit { font-size:1.5rem !important; } .dv-ev-sub { font-size:1.25rem !important; }
    .dv-card-riga { font-size:1.2rem !important; } .dv-card-titolo { font-size:1.4rem !important; }
    .dv-saluto { font-size:2.3rem !important; } .dv-msg.grande .dv-msg-testo { font-size:1.75rem !important; }
    """
    if st.session_state.get("ruolo") == "paziente":
        grande += """
        [data-testid="stMarkdownContainer"] p, [data-testid="stCheckbox"] p { font-size:1.3rem !important; }
        .stButton button p, .stDownloadButton button p { font-size:1.2rem !important; }
        .stTabs [role="tab"] p { font-size:1.3rem !important; }
        """
    st.html(f"<style>{grande}</style>")


# =====================================================================
# PASSO 2: CHI SEI?
# =====================================================================
if "ruolo" not in st.session_state:
    intestazione("it", LP)
    st.html(f"<h2 class='dv-chi'>{e(U['chi_sei']['it'])}"
            + (f" <span>· {e(U['chi_sei'][LP])}</span>" if STRANIERA else "") + "</h2>")
    col_c, col_p = st.columns(2, gap="large")
    with col_c:
        with st.container(border=True, key="ruolo-caregiver"):
            st.html(f"<div class='dv-ruolo-icona'>🧑‍🤝‍🧑</div><h3>{e(U['caregiver_titolo']['it'])}</h3>"
                    + (f"<p class='dv-ruolo-altra'>{e(U['caregiver_titolo'][LP])}</p>" if STRANIERA else "")
                    + f"<p>{e(U['caregiver_testo']['it'])}</p>")
            if st.button(U["caregiver_bottone"]["it"], type="primary", use_container_width=True, key="entra-caregiver"):
                st.session_state["ruolo"] = "caregiver"
                st.rerun()
    with col_p:
        with st.container(border=True, key="ruolo-paziente"):
            st.html(f"<div class='dv-ruolo-icona'>🧓</div><h3>{e(U['paziente_titolo'][LP])}</h3>"
                    + (f"<p class='dv-ruolo-altra'>{e(U['paziente_titolo']['it'])}</p>" if STRANIERA else "")
                    + f"<p>{e(U['paziente_testo'][LP])}</p>"
                    + (f"<p class='dv-ruolo-altra'>{e(U['paziente_testo']['it'])}</p>" if STRANIERA else ""))
            if st.button(due(U["paziente_bottone"], LP, "it"), type="primary", use_container_width=True,
                         key="entra-paziente"):
                st.session_state["ruolo"] = "paziente"
                st.rerun()
    _, col_l = st.columns([4, 1])
    if col_l.button(U["indietro_lingue"]["it"], key="indietro-da-chi", use_container_width=True):
        st.session_state.pop("lingue", None)
        st.rerun()
    piede("it", LP)
    st.stop()


# =====================================================================
# VISTA PAZIENTE (Elena): tutto nella sua lingua, testo grande, voce ovunque
# =====================================================================
def giorno_lungo(d):
    return f"{U['zile'][LP][d.weekday()]} {d.day} {U['luni'][LP][d.month - 1]}"


def eventi_agenda(piano, centro, scadenza, entro, colore, oggi, giorni=30):
    """Tutti gli impegni dei prossimi `giorni` giorni, in ordine di data. `t` = testo in tutte le lingue."""
    fine = oggi + timedelta(days=giorni)
    ev = []
    for v in AG["visite"]:
        luogo = centro["nome"] if v["luogo"] == "centro" else v["luogo"]
        giorno = oggi + timedelta(days=v["giorni"])
        giorno += timedelta(days=max(0, 7 - giorno.weekday())) if giorno.weekday() >= 5 else timedelta()  # niente weekend
        ev.append({"data": giorno, "ora": v["ora"], "t": v, "luogo": luogo, "icona": v["icona"],
                   "visita": v.get("visita", False)})
    for m in AG["farmaci"]:
        if m["ogni_giorni"] > 1:
            d = oggi + timedelta(days=m["inizio"])
            while d <= fine:
                ev.append({"data": d, "ora": m["quando"][LP], "t": m, "luogo": "", "icona": m["icona"], "visita": False})
                d += timedelta(days=m["ogni_giorni"])
    if colore != "VERDE" and entro >= oggi:
        ev.append({"data": entro, "ora": "", "t": U["prenota_evento"], "luogo": "", "icona": "📌", "visita": False,
                   "colore": COLORI_SEMAFORO[colore]})
    ev.append({"data": scadenza, "ora": "", "t": U["scadenza_evento"], "luogo": "", "icona": "⏳", "visita": False})
    for x in piano.get("visite_extra", []):
        tipo = AG["tipi_visita"][x["tipo"]] if "tipo" in x else {"it": x["tipo_it"], "ro": x["tipo_ro"]}
        ev.append({"data": date.fromisoformat(x["data"]), "ora": U["fasce"][x["fascia"]][LP], "t": tipo,
                   "luogo": x["centro"], "icona": "📨", "visita": True, "nota": U["richiesta"][LP]})
    return sorted((x for x in ev if oggi <= x["data"] <= fine), key=lambda x: (x["data"], x["ora"]))


def scheda_evento(x, oggi):
    bordo = f"border-left:5px solid {x['colore']};" if x.get("colore") else ""
    quando = U["oggi_breve"][LP] if x["data"] == oggi else U["zile"][LP][x["data"].weekday()]
    sotto = " · ".join(p for p in (quando, x["ora"], x["luogo"]) if p)
    nota = f"<div class='dv-ev-nota'>{e(x['nota'])}</div>" if x.get("nota") else ""
    traduzione = f"<div class='dv-ev-it'>{e(x['t'].get('it', ''))}</div>" if STRANIERA else ""
    return (f"<div class='dv-ev' style='{bordo}'><div class='dv-ev-data'><b>{x['data'].day}</b>"
            f"<span>{e(U['luni'][LP][x['data'].month - 1])}</span></div><div>"
            f"<div class='dv-ev-tit'>{x['icona']} {e(x['t'].get(LP, x['t'].get('it', '')))}</div>"
            f"<div class='dv-ev-sub'>{e(sotto)}</div>{traduzione}{nota}</div></div>")


@st.dialog(U["titolo_dialog"][LP], width="large")
def dettagli_studio_paziente(s):
    sede = s["sedi"][0]
    dove = F["sede"][LP].format(centro=sede["centro"], citta=sede["citta"], km=sede["km"])
    st.html(f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>{e(U['sito'][LP])}</a>"
            f"<div class='dv-codice'>{e(s['nct'])}</div>")
    riquadro_paziente(f"pdett-{s['nct']}", [F["fasi"][s["fase"]][LP], F["stato"]["RECRUITING"][LP],
                                            frase_eta(s)[LP] + ".", dove + ".", F["fine_domande"][LP]],
                      U["titolo_dialog"][LP])
    st.caption(f"“{s['titolo']}” — {F['testo_originale'][LP]}")


@st.dialog(U["prenota_titolo"][LP])
def prenota_visita():
    tipi = AG["tipi_visita"]
    t = st.selectbox(U["tipo_visita"][LP], range(len(tipi)), format_func=lambda k: tipi[k][LP])
    ci = st.selectbox(U["centro"][LP], range(len(centri)), index=scelte()["centro_idx"],
                      format_func=lambda k: centri[k]["nome"])
    d = st.date_input(U["data_pref"][LP], value=date.today() + timedelta(days=7), min_value=date.today(),
                      format="DD/MM/YYYY")
    f = st.radio(U["quando"][LP], [0, 1], format_func=lambda k: U["fasce"][k][LP], horizontal=True)
    if st.button(U["prepara"][LP], type="primary", use_container_width=True):
        extra = leggi_piano().get("visite_extra", [])
        extra.append({"data": d.isoformat(), "fascia": f, "tipo": t, "centro": centri[ci]["nome"]})
        salva_piano({"visite_extra": extra})
        st.session_state["prenotazione_ok"] = {"t": t, "ci": ci, "d": d.isoformat(), "f": f}
    ok = st.session_state.get("prenotazione_ok")
    if ok:
        tipo, centro_p, giorno = tipi[ok["t"]], centri[ok["ci"]], date.fromisoformat(ok["d"])
        st.success(U["richiesta_ok"][LP])
        testo = {}
        for l in {"it", LP}:
            testo[l] = U["email_anteprima"][l].format(tipo=tipo[l].lower(), data=gg(giorno), fascia=U["fasce"][ok["f"]][l])
            if STRANIERA:
                testo[l] += " " + U["email_mediatore"][l].format(lingua=nome_lingua(l))
        if STRANIERA:
            riquadro_paziente("p-email", [testo[LP]])
            etichetta(U["email_centro"][LP])
        corpo = f"Gentile centro,\n\nsono Elena, paziente seguita presso di voi. {testo['it']}\n\nGrazie,\nElena"
        st.info(corpo)
        st.link_button(U["invia_email"][LP],
                       f"mailto:{centro_p['email']}?subject={quote('Richiesta di visita – Elena')}&body={quote(corpo)}",
                       use_container_width=True, type="primary")
        if st.button(U["chiudi"][LP], use_container_width=True):
            st.session_state.pop("prenotazione_ok", None)
            st.rerun()


def vista_paziente():
    intestazione(LP, "it")
    bottone_cambia(LP)
    sc = scelte()
    piano = leggi_piano()
    oggi = date.today()
    centro = centri[piano.get("centro_idx", sc["centro_idx"])]
    if "scadenza" in piano:
        scadenza, entro = date.fromisoformat(piano["scadenza"]), date.fromisoformat(piano["entro"])
        colore = piano["colore"]
    else:
        scadenza = oggi + timedelta(days=centro["attesa_giorni"] - 10)
        colore, _, _ = semaforo(scadenza, centro["attesa_giorni"])
        entro = data_prenotazione(scadenza, centro["attesa_giorni"])

    st.html(f"<p class='dv-saluto'>{e(U['buna'][LP])} 👋</p>"
            f"<p class='dv-grande'>{e(U['azi'][LP].format(data=giorno_lungo(oggi)))}</p>")
    if piano.get("aggiornato"):
        st.caption(U["da_andrei"][LP].format(ora=piano["aggiornato"]))

    t1, t2, t3 = st.tabs([U["p_tab_agenda"][LP], U["p_tab_visita"][LP], U["p_tab_studi"][LP]])
    eventi = eventi_agenda(piano, centro, scadenza, entro, colore, oggi)
    visite = [x for x in eventi if x["visita"]]

    # ---- 1. La mia agenda ----
    with t1:
        col_sx, col_dx = st.columns([3, 2], gap="large")
        with col_dx:
            with st.container(border=True):
                st.markdown(f"**💊 {U['medicine_oggi'][LP]}**")
                di_oggi = [m for m in AG["farmaci"] if m["inizio"] == 0 or m["ogni_giorni"] == 1]
                if not di_oggi:
                    st.write(U["nessun_farmaco"][LP])
                for n, m in enumerate(di_oggi):
                    st.checkbox(f"{m['icona']} {m[LP]} – {m['quando'][LP]}", key=f"p-farmaco-{n}-{oggi}")
                st.caption(U["farmaci_nota"][LP])
            if st.button(f"➕ {U['prenota_bottone'][LP]}", type="primary", use_container_width=True, key="p-prenota"):
                st.session_state.pop("prenotazione_ok", None)
                prenota_visita()
        with col_sx:
            st.subheader(U["prossimi"][LP])
            if eventi:
                primo = eventi[0]
                titolo = primo["t"].get(LP, primo["t"].get("it", ""))
                cosa = titolo[0].lower() + titolo[1:]
                frase = U["prossimo"][LP].format(cosa=cosa, quando=giorno_lungo(primo["data"]).rstrip("."))
                riquadro_paziente("p-prossimo", [frase], U["adesso"][LP])
            st.html("".join(scheda_evento(x, oggi) for x in eventi[:10]))
            if piano.get("visite_extra") and st.button(U["svuota"][LP], key="p-svuota"):
                salva_piano({"visite_extra": []})
                st.rerun()

    # ---- 2. Per la visita ----
    with t2:
        if visite:
            v = visite[0]
            st.html(f"<div class='dv-etichetta'>{e(U['prossima_visita'][LP])}</div>" + scheda_evento(v, oggi))
            ics = crea_ics(v["t"].get(LP, v["t"]["it"]), v["data"], f"{v['t']['it']} – {v['luogo']} – {v['ora']}")
            st.download_button(f"📅 {U['ics_visita'][LP]}", ics, file_name="visita.ics", mime="text/calendar")
        else:
            st.info(U["nessuna_visita"][LP])

        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            with st.container(border=True):
                st.markdown(f"**📄 {U['cosa_portare'][LP]}**")
                for n in piano.get("documenti") or list(range(len(F["documenti"]))):
                    st.checkbox(F["documenti"][n][LP], key=f"p-porta-{n}")
                st.caption(U["lista_andrei"][LP])
        with col_b:
            s = piano.get("studio")
            if s:
                domande = domande_studio(s)
            else:
                domande = [{l: F["domande"][n][l] for l in {"it", LP}} for n in ((2, 5) if STRANIERA else (2,))]
            domande.append(U["domanda_extra"])
            riquadro_paziente("p-domande", [f"{n}. {d[LP]}" for n, d in enumerate(domande, 1)]
                              + [F["fine_domande"][LP]], U["domande"][LP])
        if STRANIERA:
            with st.container(border=True):
                etichetta(U["mostra_medico"][LP])
                st.markdown("\n".join(f"{n}. {d['it']}" for n, d in enumerate(domande, 1)))

    # ---- 3. Studi clinici ----
    with t3:
        patologie = opzioni["patologie"]
        nomi_citta = list(citta.keys())
        with st.container(key="profilo"):
            c1, c2 = st.columns(2)
            i = c1.selectbox(U["malattia"][LP], range(len(patologie)), index=sc["patologia_idx"],
                             format_func=lambda k: patologie[k][LP], key="p_patologia")
            casa = c2.selectbox(U["citta"][LP], nomi_citta, index=nomi_citta.index(sc["casa"]), key="p_casa")
        st.session_state["scelte"] = {**sc, "patologia_idx": i, "casa": casa}
        tutti, fonte, quando = studi_in_cache(patologie[i]["query"], citta[casa]["lat"], citta[casa]["lon"])
        studi = [s for s in tutti if eta_anni(s["eta_max"]) is None or eta_anni(s["eta_max"]) >= 18]
        if fonte == "copia":
            st.warning(U["copia"][LP].format(data=quando))
        elif fonte == "esempio":
            st.error(U["esempio"][LP])
        st.html(f"<p class='dv-grande'><strong>{e(U['studi_trovati'][LP].format(n=len(studi), casa=casa))}</strong></p>")
        st.caption(U["tocca"][LP])
        colonne = st.columns(3, gap="medium")
        for n, s in enumerate(studi[:12]):
            sede = s["sedi"][0]
            with colonne[n % 3]:
                with st.container(border=True, key=f"card-p{n}"):
                    st.html(
                        f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>{e(U['sito'][LP])}</a>"
                        f"<div class='dv-codice'>{e(s['nct'])}</div>"
                        f"<div class='dv-card-testa'><span class='dv-icona'>{ICONA_FASE[s['fase']]}</span>"
                        f"<span class='dv-card-titolo'>{e(F['fase_breve'][s['fase']][LP].capitalize())}</span></div>"
                        f"<p class='dv-card-riga'>📍 {e(sede['citta'])} · <strong>"
                        f"{e(U['km_casa'][LP].format(km=sede['km']))}</strong></p>"
                        f"<p class='dv-card-riga'>👤 {e(frase_eta(s)[LP])}</p>"
                    )
                    if st.button(U["apri"][LP], key=f"p-apri-{n}", use_container_width=True):
                        dettagli_studio_paziente(s)
        st.subheader(U["viaggio_farmaco"][LP])
        st.html(f"<div class='dv-avviso'><strong>{e(F['box_393'][LP])}</strong></div>")
        timeline(LP, U["sei_qui"], LP)

    piede(LP, "it")


if st.session_state["ruolo"] == "paziente":
    vista_paziente()
    st.stop()


# =====================================================================
# VISTA CAREGIVER (Andrei, in italiano) con le schede per Elena nella sua lingua
# =====================================================================
@st.dialog("Informazioni sullo studio", width="large")
def dettagli_studio(s):
    sede = s["sedi"][0]
    fase = F["fasi"][s["fase"]]
    eta = frase_eta(s)
    dove = {l: F["sede"][l].format(centro=sede["centro"], citta=sede["citta"], km=sede["km"]) for l in {"it", LP}}
    st.html(f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>Vai al sito ufficiale ↗</a>"
            f"<div class='dv-codice'>{e(s['nct'])}</div>")
    chips([(F["fase_breve"][s["fase"]]["it"], True, None), (f"{sede['km']} km da casa", False, None),
           (sede["citta"], False, None)] + ([("ESEMPIO", True, None)] if s["esempio"] else []))
    col_it, col_pz = st.columns(2, gap="large")
    with col_it:
        etichetta("Per Andrei · in italiano")
        st.markdown(f"**{fase['it']}**  \n{F['stato']['RECRUITING']['it']}  \n{eta['it']}.  \n{dove['it']}.")
    with col_pz:
        riquadro_paziente(f"dett-{s['nct']}", [fase[LP], F["stato"]["RECRUITING"][LP], eta[LP] + ".", dove[LP] + "."])
    if len(s["sedi"]) > 1:
        etichetta("Altre sedi vicine")
        st.markdown("\n".join(f"- {x['centro']}, {x['citta']} – {x['km']} km" for x in s["sedi"][1:6]))
    st.caption(f"Titolo originale: “{s['titolo']}”. " + due(F["testo_originale"], "it", LP))
    st.caption("Per le domande da portare al medico su questo studio, aprite la sezione ② Orientarsi.")


intestazione("it", LP)
bottone_cambia("it")

# ---------- profilo: i campi chiusi da cui parte tutto ----------
with st.container(key="profilo"):
    bisogni = f"lingua di Elena: {LINGUE[LP]['nome_it'].lower()}" + (" · anziana: testo grande e voce lenta" if ANZIANO else "")
    etichetta(f"La vostra situazione · persona della demo: Andrei (21 anni) e la madre Elena (50 anni) · {bisogni}")
    c1, c2, c3 = st.columns([1.1, 0.9, 1.8])
    patologie = opzioni["patologie"]
    sc = scelte()
    i = c1.selectbox("Patologia", range(len(patologie)), index=sc["patologia_idx"],
                     format_func=lambda k: patologie[k]["it"], key="patologia_idx")
    nomi_citta = list(citta.keys())
    casa = c2.selectbox("Città di casa", nomi_citta, index=nomi_citta.index(sc["casa"]), key="casa")
    c = c3.selectbox("Centro che segue Elena (sintetico)", range(len(centri)), index=sc["centro_idx"],
                     format_func=lambda k: centri[k]["nome"], key="centro_idx")
st.session_state["scelte"] = {"patologia_idx": i, "casa": casa, "centro_idx": c}

patologia, centro = patologie[i], centri[c]
lat_casa, lon_casa = citta[casa]["lat"], citta[casa]["lon"]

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

    st.caption("Toccate una scheda per leggere tutte le informazioni, in italiano e nella versione per Elena.")
    colonne = st.columns(3, gap="medium")
    for n, s in enumerate(studi[:12]):
        sede = s["sedi"][0]
        with colonne[n % 3]:
            with st.container(border=True, key=f"card-{n}"):
                st.html(
                    f"<a class='dv-ufficiale' href='{e(s['link'])}' target='_blank'>Vai al sito ufficiale ↗</a>"
                    f"<div class='dv-codice'>{e(s['nct'])}{' · ESEMPIO' if s['esempio'] else ''}</div>"
                    f"<div class='dv-card-testa'><span class='dv-icona'>{ICONA_FASE[s['fase']]}</span>"
                    f"<span class='dv-card-titolo'>{e(F['fase_breve'][s['fase']]['it'].capitalize())}</span></div>"
                    f"<p class='dv-card-riga'>📍 {e(sede['citta'])} · <strong>{sede['km']} km</strong> da casa</p>"
                    f"<p class='dv-card-riga'>👤 {e(frase_eta(s)['it'])}</p>"
                )
                if st.button("Apri tutte le informazioni", key=f"apri-{n}", use_container_width=True):
                    dettagli_studio(s)
    if len(studi) > 12:
        st.caption(f"Altri {len(studi) - 12} studi sul registro: cercate “{patologia['query']}” su clinicaltrials.gov.")

    st.subheader("Il viaggio di un farmaco")
    seconda = f"<br>{e(F['box_393'][LP])}" if STRANIERA else ""
    st.html(f"<div class='dv-avviso'><strong>{e(F['box_393']['it'])}</strong>{seconda}</div>")
    timeline("it", F["elena_qui"], LP)

# =====================================================================
# 2. ORIENTARSI
# =====================================================================
with tab_orientarsi:
    studi = st.session_state.get("studi", [])
    if not studi:
        st.info("Nessuno studio vicino a casa per questa patologia: provate un'altra città o patologia.")
    else:
        k = st.selectbox("Quale studio volete discutere con il medico?", range(len(studi)),
                         format_func=lambda x: f"{studi[x]['nct']} · {F['fase_breve'][studi[x]['fase']]['it']} · "
                                               f"{studi[x]['sedi'][0]['citta']} ({studi[x]['sedi'][0]['km']} km)")
        s = studi[k]
        sede = s["sedi"][0]
        st.session_state["studio_scelto"] = {x: s[x] for x in ("nct", "fase", "eta_min", "eta_max", "link")} | {"sedi": [sede]}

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
        domande = domande_studio(s)
        col_it, col_pz = st.columns(2, gap="large")
        with col_it:
            etichetta("Per il medico · in italiano")
            st.markdown("\n".join(f"{n}. {d['it']}" for n, d in enumerate(domande, 1)))
            st.markdown(f"*{F['fine_domande']['it']}*")
        with col_pz:
            riquadro_paziente("domande", [f"{n}. {d[LP]}" for n, d in enumerate(domande, 1)] + [F["fine_domande"][LP]],
                              U["per_elena_domande"][LP])

        st.subheader("Nota per il medico e contatto")
        parti = []
        if STRANIERA:
            parti.append(F["nota_lingua"]["it"].format(lingua=nome_lingua("it")))
        parti.append(F["nota_base"]["it"].format(casa=casa, km=km(lat_casa, lon_casa, centro["lat"], centro["lon"])))
        if ANZIANO:
            parti.append(F["nota_anziano"]["it"])
        nota = " ".join(parti)
        st.html(f"<div class='dv-avviso'>{e(nota)}</div>")
        oggetto = f"Domande sullo studio {s['nct']} – paziente Elena"
        corpo = (f"Gentile centro,\n\nmia madre Elena è seguita presso di voi. Abbiamo visto lo studio {s['nct']} "
                 f"({s['link']}) e vorremmo parlarne alla prossima visita.\n\n"
                 + "\n".join(f"- {d['it']}" for d in domande)
                 + f"\n\n{nota}\n\nGrazie,\nAndrei")
        st.write("")
        st.link_button(f"✉️ Scrivi al centro · {centro['email']}",
                       f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}", type="primary")

# =====================================================================
# 3. ORGANIZZARSI
# =====================================================================
with tab_organizzarsi:
    st.subheader("Rinnovo del piano terapeutico")
    st.caption("🔗 " + U["sincronizza"]["it"])
    # I casi demo partono dall'attesa del centro scelto, così il colore corrisponde sempre al nome.
    giorni_caso = {f"{x['colore']} – scade tra {centro['attesa_giorni'] + x['margine']} giorni":
                   centro["attesa_giorni"] + x["margine"] for x in casi}
    etichette_casi = list(giorni_caso) + ["Inserisco io la data"]
    caso = st.radio("Caso di esempio", etichette_casi, horizontal=True)
    if caso == etichette_casi[-1]:
        scadenza = st.date_input("Data di scadenza del piano terapeutico", value=date.today() + timedelta(days=30),
                                 format="DD/MM/YYYY")
    else:
        scadenza = date.today() + timedelta(days=giorni_caso[caso])

    colore, margine, giorni = semaforo(scadenza, centro["attesa_giorni"])
    entro = data_prenotazione(scadenza, centro["attesa_giorni"])
    sotto = f"<p class='sotto'>{e(F['semaforo'][colore][LP])}</p>" if STRANIERA else ""
    st.html(
        f"<div class='dv-semaforo' role='status'><div class='dv-luce' style='background:{COLORI_SEMAFORO[colore]}'></div>"
        f"<div><p class='titolo'>{e(F['semaforo'][colore]['it'])}</p>{sotto}</div></div>"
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
        richieste = []
        if STRANIERA:
            richieste.append(f"Mia madre parla {nome_lingua('it')}: è possibile avere un mediatore linguistico alla visita?")
        if ANZIANO:
            richieste.append(F["nota_anziano"]["it"])
        corpo = (f"Gentile centro,\n\nil piano terapeutico di mia madre Elena scade il {gg(scadenza)}. "
                 f"Possiamo prenotare la visita di rinnovo?\n" + "\n".join(richieste) + "\n\nGrazie,\nAndrei")
        st.link_button("✉️ Email pronta per il rinnovo", f"mailto:{centro['email']}?subject={quote(oggetto)}&body={quote(corpo)}",
                       use_container_width=True)

    st.write("")
    riquadro_paziente("scheda", [
        F["semaforo"][colore][LP],
        F["scadenza"][LP].format(data=gg(scadenza)),
        F["prenota_entro"][LP].format(data=gg(entro)),
        F["documenti_titolo"][LP] + " " + "; ".join(d[LP] for d in F["documenti"]) + ".",
    ])

# ---------- le scelte di Andrei diventano l'agenda di Elena ----------
salva_piano({
    "aggiornato": datetime.now().strftime("%H:%M"),
    "centro_idx": c,
    "scadenza": scadenza.isoformat(),
    "entro": entro.isoformat(),
    "colore": colore,
    "documenti": [n for n in range(len(F["documenti"])) if st.session_state.get(f"doc{n}")],
    "studio": st.session_state.get("studio_scelto"),
    "lingue": st.session_state["lingue"],
})
piede("it", LP)
