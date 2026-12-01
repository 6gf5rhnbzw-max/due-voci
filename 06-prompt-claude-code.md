# Prompt pronti per Claude Code – Due Voci
Ognuno apre la propria sessione di Claude Code sul repo e incolla i prompt nell'ordine. `CLAUDE.md` viene letto in automatico: le regole non vanno ripetute nei prompt.
Dopo ogni prompt: provate l'app, fate un commit piccolo e un push. Prima del merge su `main`: `/code-review`.

---

## 0. Setup (A, una volta sola, 12:00–12:20)
> Crea lo scaffold del progetto in questa cartella: `requirements.txt` (streamlit>=1.37, requests, pandas, qrcode), `.gitignore` (.venv/, data/chat_demo.json, __pycache__/), licenza MIT, ambiente uv con Python 3.12. Sposta `due-voci-chat/pages/` e `due-voci-chat/data/frasi_chat.json` nella radice (`pages/` e `data/`). Crea `app.py` con titolo "Due Voci", 3 tab vuote (Capire · Orientarsi · Organizzarsi), una sidebar con patologia (da `data/opzioni.json`), città di casa (da `data/citta.json`, default Rieti) e lingua del genitore (solo rumeno per ora), e il disclaimer in fondo. Crea `data/citta.json` con le 6 città di 02-specifiche-tecniche.md. Poi inizializza git e crea il repo GitHub pubblico `due-voci` con `gh`. Avvia l'app e verifica che parta.

## A – Sviluppo
**A1 · Studi vicino a casa (P0, 45 min)**
> Scrivi `studi.py` seguendo le sezioni 1–4 di 02-specifiche-tecniche.md: una funzione `cerca_studi(query_en, lat, lon, raggio_km=150)` che chiama ClinicalTrials.gov API v2 (RECRUITING, filter.geo, pageSize 20, timeout 5 s), estrae i campi della tabella in sezione 2, tiene solo le sedi entro il raggio con Haversine e ordina per distanza. Se la chiamata fallisce usa `data/studi.json` e restituisce anche la data del download; se manca anche quello restituisci 2 studi di esempio marcati `esempio: True`. Scrivi anche `scarica_studi.py`, che salva la copia di riserva per tutte le patologie di `opzioni.json`, ed eseguilo. Nella tab Capire mostra ogni studio come scheda: fase e stato con le frasi di `data/frasi.json` (IT + RO), sede più vicina e km, codice NCT con link, titolo originale con l'avviso TESTO_ORIGINALE. Scrivi un test con pytest per la funzione Haversine e per il fallback (simula un timeout).

**A2 · Domande al medico + nota + email (P1, 30 min)**
> Nella tab Orientarsi: selectbox con gli studi trovati in Capire (salvali in `st.session_state`). Per lo studio scelto genera le domande al medico dai modelli in `data/frasi.json` (sezione 6 di 02), rispettando la colonna "Quando compare". Mostra due colonne: IT per il medico, RO per Elena con il pulsante Ascultă. Riusa la funzione voce della pagina chat spostandola in un modulo `voce.py`. Aggiungi la frase finale fissa "Solo il medico può dire se uno studio è adatto a voi". Sotto: la nota per il medico (lingua, mediatore, accompagnatore, viaggio) e un link `mailto:` al centro con oggetto e testo già pronti.

**A3 · Distanza e mappa (P1, 20 min)**
> Nella tab Orientarsi mostra una tabella con le sedi dello studio scelto ordinate per km da casa e uno `st.map` con le sedi e la casa (colore diverso). Se mancano le coordinate di una sede, mostra solo la riga della tabella.

## B – Lingua e contenuti
**B1 · Frasi nuove IT/RO (P0, 45 min)**
> Crea `data/frasi.json` con: le frasi per fase e stato e la frase TESTO_ORIGINALE (sezione 5 di 02), i 7 modelli di domande al medico (sezione 6) con il campo `quando`, il disclaimer e le etichette dell'interfaccia. Rumeno in registro formale (dumneavoastră). Correzioni da applicare: "Rugați-l pe medic să vă explice", "decontate" al posto di "rambursate". Campo `verificata_da`: "revisione IA – da verificare con madrelingua". Aggiungi una funzione `eta_leggibile("18 Years")` → `{"it": "18 anni", "ro": "18 ani"}` (gestisci Years/Months e il valore mancante). Rileggi ogni frase rumena e segnala in un commento le frasi di cui non sei sicuro.

**B2 · Opzioni e timeline (P0, 20 min)**
> Crea `data/opzioni.json` con 6 patologie (psoriasi per prima, poi artrite reumatoide, sclerosi multipla, emicrania, dermatite atopica, BPCO): etichetta IT, etichetta RO, query EN. Crea `data/tappe.json` con le 7 tappe della sezione 7 di 02, IT + RO, e il flag `qui: true` sulla tappa Piano terapeutico.

## C – Organizzarsi e UX
**C1 · Sezione Organizzarsi (P0, 60 min: è la v4 da rifare)**
> Crea `data/centri.json` con 4 centri prescrittori di Roma e del Lazio **sintetici** (nome fittizio, città, lat/lon, email fittizia, attesa media in giorni, documenti richiesti) e `data/casi_demo.json` con 3 casi: verde (scadenza tra 90 giorni, attesa 30), giallo (scadenza tra 40, attesa 30) e rosso (scadenza tra 20, attesa 30). Scrivi `organizza.py`: margine = giorni alla scadenza − attesa; rosso se < 0, giallo se < 15, verde altrimenti; data consigliata per prenotare; checklist dei documenti; checklist di viaggio se il centro non è nella città di casa; file .ics con il promemoria (scritto a mano, RFC 5545, con un evento VALARM). Nella tab Organizzarsi: selettore del caso demo, oppure inserimento manuale di scadenza e centro, semaforo grande con la parola (ROSSO / GIALLO / VERDE) e la spiegazione del calcolo, checklist e pulsante per scaricare il .ics. Scheda per Elena in RO con le frasi prese da `data/frasi.json` (chiedi a B le chiavi). Etichetta "Tempi d'attesa sintetici: prototipo".

**C2 · Timeline del farmaco (P0, 30 min)**
> Nella tab Capire, sotto gli studi, disegna la timeline "il viaggio di un farmaco" da `data/tappe.json`: 7 tappe in orizzontale (in verticale su schermi stretti), quella con `qui: true` evidenziata con "Elena è qui / Elena este aici". Aggiungi il box fisso "In Italia, in media 393 giorni dall'ok dell'EMA al paziente (EFPIA W.A.I.T. 2025)" in IT e RO.

**C3 · Audio di riserva e accessibilità (P1, 20 min)**
> Genera con `say -v Ioana` (RO) e `say -v Alice` (IT) i file audio in `audio/` per le frasi usate nella demo (fasi, domande al medico, messaggi della chat), convertiti in m4a con `afconvert`. Nel pulsante Ascultă, se il browser non ha la voce ro-RO, riproduci il file audio con `st.audio`. Controlla contrasto, testo grande nella scheda del genitore e semaforo leggibile senza colori.

## P2 (solo se alle 13:30 siamo in tempo)
**Servizi di supporto (15 min, C)**
> Crea `data/servizi.json` con 5–6 servizi **sintetici** (mediazione linguistica ASL, associazione di giovani caregiver, assistenza sociale, trasporto), IT + RO, e mostrali nella tab Orientarsi sotto il titolo "Servizi (esempi sintetici)".

**Scheda stampabile con QR (30 min, A o C)**
> Aggiungi un pulsante "Scheda per Elena" che genera una pagina HTML stampabile in RO (prossima visita, domande al medico, documenti da portare) con un QR code verso il link dello studio.

## D – Consegna (dalle 14:45)
**D1 · README**
> Scrivi `README.md` in italiano: cos'è Due Voci, screenshot, come avviarla con uv, fonti dei dati, cosa è sintetico, limiti (rumeno non verificato da madrelingua, tempi d'attesa sintetici), licenza MIT, crediti al team.

**D2 · Hugging Face Space**
> Prepara il deploy su Hugging Face Spaces (SDK Streamlit): front-matter YAML nel README per lo Space (`sdk: streamlit`, `app_file: app.py`), `requirements.txt` compatibile, la copia `data/studi.json` inclusa. Spiegami i comandi per fare push sullo Space.

**D3 · Prova finale**
> Fai una prova completa della demo seguendo la scaletta di 03-pitch-e-video.md: per ogni passaggio dimmi cosa funziona e cosa no, prima con la rete e poi senza (simula il fallimento dell'API). Non aggiungere funzioni nuove: correggi solo bug bloccanti.
