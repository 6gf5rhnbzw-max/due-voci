# Due Voci – regole per Claude Code

Demo per un hackathon (stop alle nuove funzioni alle 15:45). Il prodotto è descritto in `00-idea-due-voci.md`, le specifiche in `02-specifiche-tecniche.md` e la chat in `05-chat-centro-caregiver.md`: leggili prima di scrivere codice.

## Comandi
- Setup: `uv venv --python 3.12 && uv pip install -r requirements.txt` (il python3 di sistema è 3.9: non usarlo).
- Avvio: `uv run streamlit run app.py` → http://localhost:8501
- Copia di riserva degli studi: `uv run python scarica_studi.py`
- Prova senza rete: spegni il Wi-Fi e ricarica. La pagina deve funzionare lo stesso.

## Regole di prodotto (non negoziabili)
1. **Nessuna traduzione automatica a runtime.** Tutti i testi per l'utente stanno in `data/*.json` con le chiavi `it`, `ro`, `en`, `es`, `uk` (lingue del paziente). Non scrivere frasi in altre lingue nel codice: la vista del caregiver resta in italiano.
2. **Due voci sempre.** Ogni schermata ha la parte per il caregiver (IT) e la scheda per il genitore nella sua lingua (frasi brevi, testo grande, pulsante "Ascolta" nella sua lingua). Se la lingua è la stessa, la seconda voce è la versione semplice e grande. Se una funzione esiste solo in italiano, non è finita.
3. **Registro formale** in tutte le lingue (*dumneavoastră*, *usted*, *Ви*). Mai il "tu".
4. **Nessun consiglio clinico.** Mai "sei idoneo" o "è adatto a te": sempre "chiedete al medico se è adatto". Niente dosaggi. Titoli e testi del registro restano in originale con l'avviso `TESTO_ORIGINALE`.
5. **Disclaimer su ogni pagina:** "Parlane con il tuo medico o farmacista. Emergenza: 112".
6. **Nessun nome commerciale di farmaci** (lo sponsor è un'azienda farmaceutica: restiamo neutrali).
7. **Solo dati sintetici o open data.** Niente account, database o dati veri. Centri, tempi d'attesa e servizi sono sintetici e lo dichiariamo a schermo.
8. **Traduzioni non verificate da madrelingua:** RO, EN, ES e UK sono una revisione IA. Non scrivere mai "verificato da madrelingua"; nei JSON il campo `verificata_da` resta "revisione IA – da verificare con madrelingua".
9. **Accessibilità:** il semaforo mostra sempre la parola oltre al colore, testo grande nella scheda del genitore, tutto disponibile anche per iscritto.

## Regole tecniche
- Streamlit ≥ 1.37; usa `st.tabs` per le 3 sezioni e `pages/` per la chat.
- Patologia scelta da elenco (`data/opzioni.json`, etichetta IT → query EN), mai testo libero.
- ClinicalTrials.gov API v2: timeout di 5 s → fallback `data/studi.json` (mostra la data del download) → 2 studi di esempio marcati "esempio". La lista `locations` contiene tutte le sedi del mondo: tieni solo quelle entro 150 km (Haversine).
- Età dal registro ("18 Years") → convertila in "18 anni" / "18 ani" prima di inserirla in una frase.
- Voce: Web Speech nel browser (codice voce in `data/opzioni.json` → `lingue`), rate 0.9, 0.75 se il paziente è anziano. Voci macOS: Alice (IT), Ioana (RO), Daniel (EN), Mónica (ES), Lesya (UK).
- Flusso: 1) lingue + "paziente anziano" → 2) "Chi sei?" → vista caregiver o paziente. Le lingue stanno in `st.session_state["lingue"]` e in `data/piano_demo.json`.
- Codice semplice e leggibile, nomi in italiano come nel codice esistente. Niente astrazioni inutili: è una demo.
- `data/chat_demo.json` e `.venv/` vanno in `.gitignore`.

## Chi tocca quali file (per evitare conflitti tra sessioni)
| Ruolo | File |
|---|---|
| A – Sviluppo | `app.py`, `studi.py`, `scarica_studi.py`, `pages/` |
| B – Lingua e contenuti | `data/frasi.json`, `data/frasi_chat.json`, `data/tappe.json`, `data/opzioni.json` |
| C – Organizzarsi e UX | `organizza.py`, `data/centri.json`, `data/casi_demo.json`, `data/servizi.json`, `audio/` |
| D – Consegna | `README.md`, `LICENSE`, documenti `.md`, repo GitHub pubblico |
Se devi modificare un file di un altro ruolo, fallo con un commit piccolo e avvisa.

## Ordine di taglio (se alle 13:30 siamo in ritardo)
servizi di supporto → scheda QR → mappa (resta la lista con i km) → ultime domande al medico. Non si tagliano mai: le due lingue, il fallback offline, il disclaimer.
