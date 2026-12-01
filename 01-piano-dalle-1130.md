# Piano di lavoro dalle 11:30 – Due Voci
Consegna alle 16:00 → restano **4 h 30 min**. Stop alle nuove funzioni alle **14:45** → **3 h 15 min** di sviluppo.
Stato (aggiornato alle 11:50): la v4 non è recuperabile e la sezione Organizzarsi si rifà da zero (vedi 06-prompt-claude-code.md, C1). La novità è riorganizzare l'app in 3 sezioni e aggiungere Capire e Orientarsi. Non siamo in ritardo **se congeliamo lo scope adesso**.

## Priorità (in quest'ordine)
| P | Cosa | Tempo stimato | Chi |
|---|---|---|---|
| P0 | App a 3 tab (Capire · Orientarsi · Organizzarsi), la v4 dentro "Organizzarsi" | 20 min | A |
| P0 | Timeline "il viaggio di un farmaco" con il box dei 393 giorni (statica, da JSON) | 30 min | C |
| P0 | Studi in reclutamento vicino a casa da ClinicalTrials.gov + fallback su copia salvata | 45 min | A |
| P0 | Frasi IT/RO nuove: fasi, stato, tappe, domande al medico (~25 frasi) | 45 min | B |
| P1 | "Domande da portare al medico" da modelli + nota per il medico | 30 min | A |
| P1 | Distanza da casa per ogni sede + mappa (st.map) | 20 min | A o C |
| P2 | Servizi di supporto sintetici (5–6 voci) | 15 min | C |
| P2 | Scheda stampabile/QR per il genitore | 30 min | C |

## Timeline
- **11:30–11:45** – Tutti: leggete 00-idea-due-voci.md, scope congelato, scelta della patologia per la demo.
- **11:45–13:00** – A: tab + studi.py con filtro geografico. B: frasi nuove + revisione del rumeno (registro formale). C: timeline 393 giorni + accessibilità. D: storia di Andrei e scaletta del pitch.
- **13:00–14:00** (pranzo, si lavora) – A: domande al medico + distanza/mappa. C: prova con 2–3 persone vere. B: seconda passata sulle traduzioni. D: script del video.
- **14:00–14:45** – 3 casi demo definitivi (verde, giallo, rosso), fix, prova sul Mac della demo **anche senza rete**.
- **14:45** – STOP alle nuove funzioni.
- **14:45–15:40** – README, repo pubblico con licenza, video (⌘+Shift+5), pitch provato 2 volte.
- **15:40–16:00** – Form di consegna.

## Se alle 13:30 siamo in ritardo, si taglia in quest'ordine
1. Servizi di supporto sintetici.
2. Mappa (basta la lista dei centri con la distanza in km).
3. Scheda stampabile/QR.
4. Ultime 2–3 domande al medico (ne bastano 4).
Mai tagliare: le due lingue, il fallback offline, il disclaimer.

## Ruoli (con 3 persone: A · B+C · D)
- **A – Sviluppo**: app.py, studi.py, domande al medico, test.
- **B – Lingua e contenuti**: frasi.json, revisione del rumeno (non c'è un madrelingua nel team), fonti.
- **C – Accessibilità e UX**: timeline, testo grande, voce, prove con utenti.
- **D – Pitch, video, README, repo**.
