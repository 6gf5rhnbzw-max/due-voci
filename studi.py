# Due Voci – studi clinici da ClinicalTrials.gov (API v2) con fallback a 3 livelli.
# 1) diretta (timeout 5 s) → 2) copia salvata data/studi.json → 3) 2 studi di esempio.
import json
import os
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent
COPIA = BASE / "data" / "studi.json"
API = "https://clinicaltrials.gov/api/v2/studies"
TIMEOUT = 5


def km(lat1, lon1, lat2, lon2):
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return round(6371 * 2 * asin(sqrt(a)))


LINGUE = ("it", "ro", "en", "es", "uk")

# Per ogni unità: forma singolare e plurale in it, ro, en, es; in ucraino il genitivo
# (le frasi dicono "від 18 років" / "до 1 року"): (singolare, plurale).
_UNITA = {
    "year": {"it": ("anno", "anni"), "ro": ("an", "ani"), "en": ("year", "years"), "es": ("año", "años"),
             "uk": ("року", "років")},
    "month": {"it": ("mese", "mesi"), "ro": ("lună", "luni"), "en": ("month", "months"), "es": ("mes", "meses"),
              "uk": ("місяця", "місяців")},
    "week": {"it": ("settimana", "settimane"), "ro": ("săptămână", "săptămâni"), "en": ("week", "weeks"),
             "es": ("semana", "semanas"), "uk": ("тижня", "тижнів")},
    "day": {"it": ("giorno", "giorni"), "ro": ("zi", "zile"), "en": ("day", "days"), "es": ("día", "días"),
            "uk": ("дня", "днів")},
}


def _parola(n, lingua, forme):
    uno, molti = forme
    if lingua == "uk":  # genitivo: 1, 21, 31… → singolare (tranne 11)
        return uno if n % 10 == 1 and n % 100 != 11 else molti
    if lingua == "ro":
        return uno if n == 1 else de_ro(n) + molti
    return uno if n == 1 else molti


def eta_leggibile(testo):
    """'18 Years' -> {'it': '18 anni', 'ro': '18 ani', 'en': '18 years', ...}; valore mancante -> None."""
    if not testo:
        return None
    parti = testo.split()
    try:
        n = int(parti[0])
    except (ValueError, IndexError):
        return {l: testo for l in LINGUE}
    unita = parti[1].lower().rstrip("s") if len(parti) > 1 else "year"
    forme = _UNITA.get(unita, _UNITA["year"])
    return {l: f"{n} {_parola(n, l, forme[l])}" for l in LINGUE}


def de_ro(n):
    """In rumeno dopo 20 e oltre (ultime due cifre 00 o >= 20) serve "de": 40 de ani, 101 ani."""
    return "de " if n >= 20 and (n % 100 == 0 or n % 100 >= 20) else ""


def eta_anni(testo):
    """Età in anni (float) per i filtri; None se assente."""
    if not testo:
        return None
    parti = testo.split()
    try:
        n = float(parti[0])
    except (ValueError, IndexError):
        return None
    unita = parti[1].lower() if len(parti) > 1 else "years"
    if unita.startswith("month"):
        return n / 12
    if unita.startswith("week"):
        return n / 52
    if unita.startswith("day"):
        return n / 365
    return n


def chiave_fase(p):
    """Chiave per data/frasi.json -> fasi."""
    design = p.get("designModule", {})
    if design.get("studyType") == "OBSERVATIONAL":
        return "OSSERVAZIONALE"
    fasi = design.get("phases") or []
    if not fasi:
        return "OSSERVAZIONALE"
    return fasi[-1] if fasi[-1] in ("PHASE1", "PHASE2", "PHASE3", "PHASE4") else "NA"


# Errori noti di geocodifica nel registro: "Milan" viene messa in Italia centrale (42.78, 12.60).
CORREZIONI_GEO = {"milan": (45.4642, 9.1900), "milano": (45.4642, 9.1900)}


def elabora(studio, lat, lon, raggio_km=150):
    """Dal JSON del registro ai soli campi strutturati; None se nessuna sede è nel raggio."""
    p = studio.get("protocolSection", {})
    ident = p.get("identificationModule", {})
    elig = p.get("eligibilityModule", {})
    sedi, viste = [], set()
    for loc in p.get("contactsLocationsModule", {}).get("locations", []):
        geo = loc.get("geoPoint")
        if not geo:
            continue
        geo = dict(geo)
        corretta = CORREZIONI_GEO.get((loc.get("city") or "").lower())
        if corretta:
            geo["lat"], geo["lon"] = corretta
        d = km(lat, lon, geo["lat"], geo["lon"])
        nome = loc.get("facility") or loc.get("city") or "Sede"
        if d > raggio_km or nome in viste:
            continue
        viste.add(nome)
        sedi.append({"centro": nome, "citta": loc.get("city", ""), "lat": geo["lat"], "lon": geo["lon"], "km": d})
    if not sedi:
        return None
    sedi.sort(key=lambda s: s["km"])
    nct = ident.get("nctId", "")
    return {
        "nct": nct,
        "titolo": ident.get("briefTitle", ""),
        "stato": p.get("statusModule", {}).get("overallStatus", ""),
        "fase": chiave_fase(p),
        "eta_min": elig.get("minimumAge"),
        "eta_max": elig.get("maximumAge"),
        "sedi": sedi,
        "link": f"https://clinicaltrials.gov/study/{nct}",
        "esempio": studio.get("esempio", False),
    }


def scarica(query, lat=42.4048, lon=12.8608, raggio_km=150):
    """Chiamata in diretta: restituisce la lista grezza degli studi."""
    if os.environ.get("DUE_VOCI_OFFLINE") == "1":
        raise requests.ConnectionError("modalità offline (DUE_VOCI_OFFLINE=1)")
    r = requests.get(
        API,
        params={
            "query.cond": query,
            "filter.overallStatus": "RECRUITING",
            "filter.geo": f"distance({lat},{lon},{raggio_km}km)",
            "pageSize": 30,
        },
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return r.json().get("studies", [])


ESEMPI = [
    {
        "esempio": True,
        "protocolSection": {
            "identificationModule": {"nctId": "NCT00000001", "briefTitle": "Example study (sample data)"},
            "statusModule": {"overallStatus": "RECRUITING"},
            "designModule": {"studyType": "INTERVENTIONAL", "phases": ["PHASE3"]},
            "eligibilityModule": {"minimumAge": "18 Years", "maximumAge": "75 Years"},
            "contactsLocationsModule": {"locations": [
                {"facility": "Centro di esempio – Roma", "city": "Roma", "geoPoint": {"lat": 41.9028, "lon": 12.4964}}]},
        },
    },
    {
        "esempio": True,
        "protocolSection": {
            "identificationModule": {"nctId": "NCT00000002", "briefTitle": "Example observational study (sample data)"},
            "statusModule": {"overallStatus": "RECRUITING"},
            "designModule": {"studyType": "OBSERVATIONAL"},
            "eligibilityModule": {"minimumAge": "18 Years"},
            "contactsLocationsModule": {"locations": [
                {"facility": "Centro di esempio – Rieti", "city": "Rieti", "geoPoint": {"lat": 42.4048, "lon": 12.8608}}]},
        },
    },
]


def cerca_studi(query, lat, lon, raggio_km=150):
    """Restituisce (studi, fonte, data_download). fonte: 'diretta' | 'copia' | 'esempio'."""
    grezzi, fonte, quando = None, "diretta", None
    try:
        grezzi = scarica(query, lat, lon, raggio_km)
    except (requests.RequestException, ValueError):
        try:
            copia = json.loads(COPIA.read_text(encoding="utf-8"))
            grezzi = copia["per_query"][query]
            fonte, quando = "copia", copia.get("scaricato")
        except (OSError, KeyError, ValueError):
            grezzi, fonte = ESEMPI, "esempio"
    studi = [s for s in (elabora(g, lat, lon, raggio_km) for g in grezzi) if s]
    if not studi and fonte != "diretta":
        studi = [elabora(g, lat, lon, 10_000) for g in ESEMPI]
        fonte = "esempio"
    studi.sort(key=lambda s: s["sedi"][0]["km"])
    return studi, fonte, quando
