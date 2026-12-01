from datetime import date, timedelta

from organizza import crea_ics, data_prenotazione, semaforo

OGGI = date(2026, 12, 1)


def test_semaforo_tre_casi():
    assert semaforo(OGGI + timedelta(days=20), 30, OGGI)[0] == "ROSSO"
    assert semaforo(OGGI + timedelta(days=40), 30, OGGI)[0] == "GIALLO"
    assert semaforo(OGGI + timedelta(days=90), 30, OGGI)[0] == "VERDE"


def test_data_prenotazione_mai_nel_passato():
    assert data_prenotazione(OGGI + timedelta(days=20), 30, OGGI) == OGGI


def test_ics_valido():
    ics = crea_ics("Rinnovo piano, terapeutico", OGGI, "riga 1\nriga 2")
    assert ics.startswith("BEGIN:VCALENDAR") and "BEGIN:VALARM" in ics
    assert "SUMMARY:Rinnovo piano\\, terapeutico" in ics
