import requests

import studi


def test_km_rieti_roma():
    assert 60 <= studi.km(42.4048, 12.8608, 41.9028, 12.4964) <= 75


def test_eta_leggibile():
    assert studi.eta_leggibile("18 Years") == {"it": "18 anni", "ro": "18 ani", "en": "18 years", "es": "18 años",
                                               "uk": "18 років"}
    assert studi.eta_leggibile("1 Year")["it"] == "1 anno"
    assert studi.eta_leggibile("1 Year")["uk"] == "1 року"
    assert studi.eta_leggibile("21 Years")["uk"] == "21 року"
    assert studi.eta_leggibile("6 Months")["ro"] == "6 luni"
    assert studi.eta_leggibile("6 Months")["es"] == "6 meses"
    assert studi.eta_leggibile("40 Years")["ro"] == "40 de ani"
    assert studi.eta_leggibile(None) is None


def test_fallback_su_copia_o_esempio(monkeypatch):
    def guasto(*a, **k):
        raise requests.Timeout("timeout simulato")

    monkeypatch.setattr(studi, "scarica", guasto)
    risultati, fonte, _ = studi.cerca_studi("psoriasis", 42.4048, 12.8608)
    assert fonte in ("copia", "esempio")
    assert risultati


def test_fallback_esempio_senza_copia(monkeypatch, tmp_path):
    monkeypatch.setattr(studi, "scarica", lambda *a, **k: (_ for _ in ()).throw(requests.ConnectionError()))
    monkeypatch.setattr(studi, "COPIA", tmp_path / "manca.json")
    risultati, fonte, _ = studi.cerca_studi("psoriasis", 42.4048, 12.8608)
    assert fonte == "esempio"
    assert all(s["esempio"] for s in risultati)


def test_milano_corretta_fuori_raggio():
    s = {"protocolSection": {
        "identificationModule": {"nctId": "NCTX"},
        "contactsLocationsModule": {"locations": [
            {"facility": "Ospedale", "city": "Milan", "geoPoint": {"lat": 42.78235, "lon": 12.59836}}]}}}
    assert studi.elabora(s, 42.4048, 12.8608) is None
