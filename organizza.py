# Due Voci – sezione Organizzarsi: semaforo, date, promemoria .ics.
from datetime import date, datetime, timedelta, timezone


def semaforo(scadenza, attesa_giorni, oggi=None):
    """Margine = giorni alla scadenza − attesa media del centro.
    ROSSO se < 0, GIALLO se < 15, VERDE altrimenti. Restituisce (colore, margine, giorni_alla_scadenza)."""
    oggi = oggi or date.today()
    giorni = (scadenza - oggi).days
    margine = giorni - attesa_giorni
    if margine < 0:
        colore = "ROSSO"
    elif margine < 15:
        colore = "GIALLO"
    else:
        colore = "VERDE"
    return colore, margine, giorni


def data_prenotazione(scadenza, attesa_giorni, oggi=None):
    """Ultimo giorno utile per prenotare (con 7 giorni di sicurezza), mai prima di oggi."""
    oggi = oggi or date.today()
    return max(oggi, scadenza - timedelta(days=attesa_giorni + 7))


def _esc(testo):
    return testo.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def crea_ics(titolo, giorno, descrizione, avviso_giorni=3):
    """Evento di un giorno intero con promemoria (RFC 5545)."""
    adesso = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    righe = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Due Voci//Demo//IT",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:{giorno:%Y%m%d}-{abs(hash(titolo))}@due-voci.demo",
        f"DTSTAMP:{adesso}",
        f"DTSTART;VALUE=DATE:{giorno:%Y%m%d}",
        f"DTEND;VALUE=DATE:{giorno + timedelta(days=1):%Y%m%d}",
        f"SUMMARY:{_esc(titolo)}",
        f"DESCRIPTION:{_esc(descrizione)}",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{_esc(titolo)}",
        f"TRIGGER:-P{avviso_giorni}D",
        "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(righe) + "\r\n"
