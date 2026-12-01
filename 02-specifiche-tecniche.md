# Specifiche tecniche – sezioni Capire e Orientarsi
Da provare subito con curl prima di scrivere codice. Se un parametro dà errore, toglietelo e filtrate in Python.

## 1. Query a ClinicalTrials.gov (API v2, pubblica, senza chiave)
Esempio: studi in reclutamento con almeno una sede entro 150 km da Rieti.
```bash
curl -s "https://clinicaltrials.gov/api/v2/studies?query.cond=psoriasis&filter.overallStatus=RECRUITING&filter.geo=distance(42.4048,12.8608,150km)&pageSize=20" | python3 -m json.tool | head -80
```
- `query.cond`: la patologia, in inglese (la mappa IT → EN sta in `data/opzioni.json`).
- `filter.overallStatus=RECRUITING`: solo studi che cercano partecipanti adesso.
- `filter.geo=distance(lat,lon,150km)`: restituisce gli studi con **almeno una** sede nel raggio. Attenzione: la lista `locations` contiene **tutte** le sedi del mondo, quindi in Python si tengono solo quelle entro il raggio.

## 2. Campi da leggere (percorsi nel JSON)
| Campo | Percorso |
|---|---|
| Codice | `protocolSection.identificationModule.nctId` |
| Titolo (resta in originale) | `protocolSection.identificationModule.briefTitle` |
| Stato | `protocolSection.statusModule.overallStatus` |
| Fase (lista) | `protocolSection.designModule.phases` (es. `["PHASE3"]`) |
| Età minima/massima | `protocolSection.eligibilityModule.minimumAge` / `maximumAge` |
| Sedi | `protocolSection.contactsLocationsModule.locations[]` → `facility`, `city`, `country`, `status`, `geoPoint.lat`, `geoPoint.lon` |
| Link | `https://clinicaltrials.gov/study/{nctId}` |

## 3. Distanza da casa (formula di Haversine)
```python
from math import radians, sin, cos, asin, sqrt
def km(lat1, lon1, lat2, lon2):
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return round(6371 * 2 * asin(sqrt(a)))
```
Coordinate delle città della famiglia (`data/citta.json`):
| Città | lat | lon |
|---|---|---|
| Roma | 41.9028 | 12.4964 |
| Latina | 41.4676 | 12.9037 |
| Frosinone | 41.6396 | 13.3510 |
| Viterbo | 42.4207 | 12.1077 |
| Rieti | 42.4048 | 12.8608 |
| Tivoli | 41.9637 | 12.7981 |

Mappa: `st.map(df)` con colonne `lat`, `lon` (sedi dello studio + casa).

## 4. Fallback (la demo non si rompe mai)
1. Chiamata in diretta con timeout di 5 secondi.
2. Se fallisce → `data/studi.json` (copia salvata con `scarica_studi.py` durante l'hackathon, con data del download mostrata a schermo).
3. Se manca anche quella → 2 studi di esempio dichiarati come "esempio".

## 5. Frasi fisse per fase e stato (revisione IA, registro formale → da verificare con una persona madrelingua prima del pilota)
| Chiave | Italiano | Rumeno (bozza) |
|---|---|---|
| PHASE1 | Si prova il farmaco su poche persone per capire se è sicuro. | Medicamentul este testat pe puține persoane pentru a vedea dacă este sigur. |
| PHASE2 | Si prova su un gruppo più grande per capire se funziona. | Este testat pe un grup mai mare pentru a vedea dacă funcționează. |
| PHASE3 | Il nuovo farmaco si confronta con le cure già in uso, su molte persone, prima della richiesta di approvazione. | Noul medicament este comparat cu tratamentele existente, pe multe persoane, înainte de cererea de aprobare. |
| PHASE4 | Il farmaco è già approvato: si continua a controllarlo nella vita reale. | Medicamentul este deja aprobat: este urmărit în continuare în viața reală. |
| RECRUITING | Lo studio sta cercando partecipanti adesso. | Studiul caută participanți acum. |
| TESTO_ORIGINALE | Testo originale del registro: chiedi al medico di spiegartelo. | Textul original din registru: rugați-l pe medic să vi-l explice. |

## 6. Domande da portare al medico (modelli; i campi tra graffe vengono dallo studio)
| # | Italiano (per il medico) | Rumeno (per il genitore, bozza) | Quando compare |
|---|---|---|---|
| 1 | Lo studio {nct} ({fase}) potrebbe essere adatto nel mio caso? | Studiul {nct} ({faza}) ar putea fi potrivit în cazul meu? | sempre |
| 2 | Lo studio è per persone tra {min} e {max}: vale anche per me? | Studiul este pentru persoane între {min} și {max}: se aplică și în cazul meu? | se ci sono i limiti d'età |
| 3 | Cosa cambierebbe rispetto alla cura che faccio adesso? | Ce s-ar schimba față de tratamentul pe care îl fac acum? | sempre |
| 4 | Quante volte dovrei andare al centro {centro}, a {km} km da casa? | De câte ori ar trebui să merg la centrul {centro}, la {km} km de casă? | sempre |
| 5 | Le spese di viaggio sono rimborsate? | Cheltuielile de călătorie sunt decontate? | se {km} > 50 |
| 6 | Posso avere un mediatore linguistico durante le visite? | Pot avea un mediator lingvistic în timpul vizitelor? | se la lingua non è l'italiano |
| 7 | Posso ritirarmi dallo studio quando voglio? | Mă pot retrage din studiu oricând doresc? | sempre |
In fondo alla scheda, sempre: "Solo il medico può dire se uno studio è adatto a te."

## 7. Timeline "il viaggio di un farmaco" (`data/tappe.json`)
| Tappa | Frase semplice (IT) |
|---|---|
| Ricerca | Gli scienziati cercano una nuova molecola. |
| Studi clinici | Il farmaco si prova sulle persone, in 3 fasi. |
| EMA | L'Agenzia europea controlla che sia sicuro ed efficace. |
| AIFA | L'Agenzia italiana decide prezzo e rimborso. |
| Regione | La Regione indica i centri che possono prescriverlo. |
| Piano terapeutico | Lo specialista di un centro autorizzato lo prescrive. ← "Elena è qui" |
| Farmacia | Il farmaco si ritira in farmacia (ospedaliera o sul territorio). |
Box fisso: "In Italia, in media 393 giorni dall'ok dell'EMA al paziente (EFPIA W.A.I.T. 2025)".

## 8. File nuovi o modificati
```
data/opzioni.json   + patologie (etichetta IT → query EN)
data/citta.json     coordinate delle 6 città
data/tappe.json     timeline del farmaco IT/RO
data/frasi.json     + fasi, stato, domande al medico
data/servizi.json   (P2) servizi di supporto sintetici
studi.py            chiamata API + filtro distanza + fallback
app.py              3 tab
```
