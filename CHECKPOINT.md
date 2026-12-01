# Due Voci – Checkpoint
Beautiful Hack 2026 · Challenge A "Ultimo Miglio" (Lilly) · pilota Regione Lazio · stato alle 12:00 del 01/12/2026

> **In una frase.** Lo stesso percorso di cura raccontato con due voci: una per il figlio che organizza (in italiano, con date e scadenze) e una per il genitore che si cura (nella sua lingua, scritta e letta ad alta voce). Due Voci mette in contatto caregiver, paziente e centro di cura, ma le decisioni cliniche restano sempre al medico.

---

## 1. Il problema
- **391.000 ragazzi tra 15 e 24 anni** in Italia si prendono cura di un familiare: il 6,6% della fascia d'età, il doppio rispetto al 2015 (Istat 2020, via Centro di Ateneo Studi e Ricerche sulla Famiglia, Università Cattolica).
- Molti sono figli di famiglie straniere e fanno anche da **interpreti** per i genitori.
- In Italia passano in media **393 giorni** tra l'autorizzazione europea (EMA) e la disponibilità reale di un nuovo farmaco per il paziente (EFPIA Patients W.A.I.T. Indicator, survey 2025, pubblicata a maggio 2026).
- Il percorso è frammentato: registri degli studi clinici in inglese, centri lontani da casa, piani terapeutici che scadono, moduli difficili da capire.

**Non possiamo accorciare quei 393 giorni, ma possiamo evitare che se ne aggiungano altri** per un rinnovo scaduto, una visita persa o una domanda non capita.

## 2. Per chi: la persona della demo (sintetica)
**Andrei**, 21 anni, studente, vive a **Rieti** con la madre **Elena**, 50 anni, che parla **rumeno** e ha la **psoriasi**. Elena si cura in un centro specialistico di **Roma** (circa 80 km) con un **piano terapeutico** da rinnovare periodicamente.
Andrei vuole sapere se esistono studi nuovi, come prepararsi alla visita e come non perdere la scadenza del rinnovo. Elena vuole capire che cosa succede, nella sua lingua.

Abbiamo scelto la psoriasi perché è una malattia cronica con terapie su piano terapeutico rinnovato periodicamente in centri specialistici, e perché oggi ci sono **14 studi in reclutamento entro 150 km da Rieti** su ClinicalTrials.gov (verificato in diretta il 01/12/2026). L'app non mostra nomi commerciali di farmaci.

## 3. La soluzione: tre sezioni + una chat, sempre in due lingue

| Punto del brief | Sezione | Cosa vede l'utente |
|---|---|---|
| Spiegare studi aperti e tappe di una nuova terapia da registri e atti pubblici | **1. Capire** | Studi in reclutamento vicino a casa (ClinicalTrials.gov, in diretta) spiegati con frasi semplici + timeline "il viaggio di un farmaco" con il box dei 393 giorni e l'indicatore "Elena è qui" |
| Orientare tra studi, centri e servizi, sempre insieme al medico | **2. Orientarsi** | Distanza da casa di ogni sede e mappa + "Domande da portare al medico" (IT per il medico, RO per Elena) + nota per il medico con i bisogni + email pronta al centro + servizi di supporto (sintetici) |
| Alleggerire documenti, rinnovi, viaggi | **3. Organizzarsi** | Timeline dei rinnovi, checklist documenti, **semaforo di urgenza** con parola e colore, promemoria `.ics` per il calendario, checklist di viaggio |
| Mettere in contatto caregiver, paziente e centro | **Chat con il centro** | Tre viste (Andrei, centro, Elena). Messaggi pronti che arrivano a Elena in rumeno e si possono ascoltare; il messaggio libero resta in italiano con l'avviso "chiedete ad Andrei o a un mediatore" |

**Regola delle due voci:** ogni schermata ha la versione per il caregiver (italiano, completa) e la scheda per il genitore (rumeno, frasi brevi, registro formale, pulsante "Ascultă"). Meno contenuti, ma sempre in due lingue.

### Esempi concreti
- **Fase 3** → IT: "Il nuovo farmaco si confronta con le cure già in uso, su molte persone, prima della richiesta di approvazione." · RO: "Noul medicament este comparat cu tratamentele existente, pe multe persoane, înainte de cererea de aprobare."
- **Domanda per il medico** → IT: "Le spese di viaggio sono rimborsate?" · RO: "Cheltuielile de călătorie sunt decontate?" (compare solo se il centro è a più di 50 km)
- **Semaforo** → margine = giorni alla scadenza − attesa media del centro. Piano che scade tra 20 giorni, centro con 30 giorni di attesa → **ROSSO: prenotate subito**.

## 4. Sicurezza: cosa Due Voci NON fa
- Non dice se una persona è idonea a uno studio: dice sempre "chiedete al medico se è adatto".
- Non traduce testo clinico, non dà dosaggi né consigli di cura. Titoli e testi del registro restano in originale con l'avviso "Testo originale del registro: chiedete al medico di spiegarvelo".
- **Nessuna traduzione automatica a runtime**: solo frasi fisse da file.
- Nessun account, nessun database, nessun dato di pazienti veri: solo dati sintetici e open data.
- Su ogni schermata: "Parlane con il tuo medico o farmacista. Emergenza: 112".
- Gestisce solo la parte amministrativa e informativa: per questo pensiamo che resti fuori dal Regolamento UE sui dispositivi medici (MDR 2017/745). **Lo stiamo verificando con gli esperti del settore.**

## 5. Architettura (3 livelli)
1. **Regole certe.** Campi chiusi (patologia da elenco, scadenza, centro, città, bisogni) → un motore Python calcola date, distanze (formula di Haversine) e compone le frasi da modelli. Funziona anche senza rete.
2. **Frasi fisse + dati aperti.** Circa 60 frasi IT/RO in file JSON. Le bozze in rumeno le ha scritte e riviste un'IA in due passaggi (registro formale, grammatica). **Non sono ancora verificate da una persona madrelingua**: lo dichiariamo nell'app e lo faremo prima del pilota. Gli studi arrivano in diretta da ClinicalTrials.gov, con una copia salvata come riserva.
3. **Semaforo di urgenza interpretabile.** Rosso se il margine è < 0, giallo se è < 15 giorni, verde altrimenti. I tempi d'attesa sono sintetici e il semaforo è dichiarato come prototipo.

### Fallback: la demo non si rompe mai
1. Chiamata in diretta a ClinicalTrials.gov con timeout di 5 secondi.
2. Se fallisce → `data/studi.json`, la copia scaricata durante l'hackathon, con la data mostrata a schermo.
3. Se manca anche quella → 2 studi di esempio, dichiarati come tali.
4. Voce: sintesi vocale del browser (voce rumena "Ioana" di macOS). Come riserva ci sono file audio registrati in anticipo con `say -v Ioana`.

## 6. Fonti dei dati
| Dato | Fonte | Tipo |
|---|---|---|
| Studi clinici, fasi, sedi, coordinate | ClinicalTrials.gov API v2 (pubblica, senza chiave) | Open data, in diretta |
| 393 giorni EMA → paziente | EFPIA Patients W.A.I.T. Indicator 2025 | Report pubblico |
| 391.000 giovani caregiver | Istat 2020 via Università Cattolica | Statistica ufficiale |
| Coordinate di 6 città del Lazio | Valori fissi (`data/citta.json`) | Pubblico |
| Centri prescrittori, tempi d'attesa, servizi di supporto | **Sintetici**, dichiarati tali | Demo |

## 7. Strumenti per costruire la demo

### Sviluppo con Claude Code
- **Claude Code** è l'ambiente di sviluppo principale: ognuno del team apre una sessione sul repo GitHub condiviso e lavora su file diversi, così i merge non vanno in conflitto.
- **`CLAUDE.md`** nella radice del repo contiene le regole comuni a tutte le sessioni: niente traduzione a runtime, frasi solo da JSON, disclaimer su ogni pagina, fallback a 3 livelli, niente nomi commerciali, registro formale in rumeno.
- **`06-prompt-claude-code.md`** contiene i prompt pronti, uno per ruolo e per priorità (P0 → P2).
- Commit piccoli e frequenti. `/code-review` prima di ogni merge su `main`. Si usano solo dati sintetici, mai dati veri.

### Stack tecnico
| Bisogno | Strumento |
|---|---|
| Linguaggio e ambiente | Python 3.12 gestito con **uv** (`uv run streamlit run app.py`) |
| Interfaccia | **Streamlit ≥ 1.37**: `st.tabs` per le 3 sezioni, `pages/` per la chat, `st.fragment(run_every=3)` per l'aggiornamento della chat |
| Studi clinici | **requests** verso ClinicalTrials.gov API v2, filtro `filter.geo=distance(lat,lon,150km)` + Haversine in Python |
| Tabelle e mappa | **pandas** + `st.map` (in alternativa pydeck) |
| Voce | **Web Speech API** del browser (`ro-RO`, `it-IT`) + audio di riserva generato con `say -v Ioana` / `say -v Alice` |
| Promemoria calendario | File **`.ics`** (iCalendar) generato a mano, scaricabile con `st.download_button` |
| Email al centro | Link `mailto:` con oggetto e testo già compilati |
| Scheda per il genitore | HTML stampabile + **qrcode** (P2) |
| Versionamento | **Git + GitHub** (`gh repo create`), licenza MIT |
| Pubblicazione | **Repo GitHub pubblico** (codice, dati, documenti, licenza MIT); la demo dal vivo gira in locale sul Mac, anche offline |
| Video | Registrazione schermo con ⌘+Shift+5 (QuickTime) |

### Struttura del repo
```
app.py                 3 tab: Capire · Orientarsi · Organizzarsi
studi.py               API ClinicalTrials.gov + distanza + fallback
scarica_studi.py       salva la copia di riserva in data/studi.json
organizza.py           date, semaforo, checklist, .ics
pages/2_Chat_con_il_centro.py
data/opzioni.json      patologie (IT → query EN)
data/citta.json        coordinate delle 6 città
data/tappe.json        timeline del farmaco IT/RO
data/frasi.json        fasi, stati, domande al medico IT/RO
data/frasi_chat.json   messaggi pronti della chat IT/RO
data/centri.json       centri prescrittori del Lazio (sintetici) + attese
data/casi_demo.json    3 casi: verde, giallo, rosso
data/servizi.json      servizi di supporto (sintetici, P2)
audio/                 audio di riserva
CLAUDE.md · README.md · LICENSE · requirements.txt
```

## 8. Stato attuale (onesto)
- ✅ Idea, scope, specifiche tecniche, pitch e video scritti (documenti 00–05).
- ✅ Pagina **Chat con il centro** scritta in Streamlit con 12 messaggi pronti IT/RO, già rivisti (registro formale).
- ✅ Query a ClinicalTrials.gov verificata in diretta: 14 studi sulla psoriasi in reclutamento entro 150 km da Rieti.
- 🔄 Da costruire oggi: l'app a 3 tab, `studi.py`, la sezione Organizzarsi (la versione precedente non è recuperabile e la rifacciamo), i file di dati.
- ⚠️ Frasi in rumeno: rivedute dall'IA, **non ancora verificate da una persona madrelingua** (dichiarato nell'app).

## 9. Piano fino alla consegna (stop alle nuove funzioni: 15:45)
| Ora | Cosa |
|---|---|
| 12:00–12:20 | Repo GitHub, `CLAUDE.md`, scaffold con uv, app a 3 tab, chat integrata |
| 12:20–13:30 | **P0**: studi vicino a casa + fallback · timeline 393 giorni · Organizzarsi (semaforo, checklist, .ics, 3 casi) · frasi IT/RO |
| 13:30 | **Controllo**: se siamo in ritardo si taglia nell'ordine indicato sotto |
| 13:30–15:45 | **P1/P2**: domande al medico + nota + email · distanza e mappa · layout · servizi · scheda QR · audio di riserva |
| 15:45 | Stop alle nuove funzioni. Prova completa senza rete sul Mac della demo |
| in parallelo, entro la consegna | README, repo GitHub pubblico, video, pitch provato 2 volte |
| prima della consegna | Form di consegna |

**Ordine di taglio se alle 13:30 siamo in ritardo:** 1) servizi di supporto · 2) scheda stampabile/QR · 3) mappa (resta la lista con i km) · 4) ultime domande al medico (ne bastano 4).
**Non si taglia mai:** le due lingue, il fallback offline, il disclaimer.

## 10. Rischi e come li gestiamo
| Rischio | Mitigazione |
|---|---|
| Rete assente o API lenta in sala | Timeout di 5 s → copia salvata con data → studi di esempio |
| La voce del browser non parte | Audio di riserva già registrati |
| Errori di traduzione | Solo frasi fisse; nessuna traduzione automatica; revisione IA dichiarata; verifica madrelingua prima del pilota |
| Chat su un file locale condiviso tra le 3 finestre | Dati solo sintetici, pulsante "Svuota la chat", avviso a schermo |
| Percezione di consiglio clinico | Mai "sei idoneo", sempre "chiedete al medico"; disclaimer + 112 su ogni pagina |
| Scope troppo ampio per il tempo | Ordine di taglio deciso in anticipo, controllo alle 13:30 |

## 11. Prossimi passi dopo l'hackathon
- Verifica di tutte le frasi da parte di una persona madrelingua e di un mediatore culturale.
- Aggiungere il registro europeo **CTIS** accanto a ClinicalTrials.gov: molti studi italiani sono registrati solo lì.
- Elenchi reali dei centri prescrittori della Regione Lazio, se pubblicati come open data.
- Pilota con un centro di Roma e un'associazione di giovani caregiver. La chat passerebbe dai canali del centro o della ASL (portale, Fascicolo Sanitario Elettronico), con accesso verificato.
- Per aggiungere una Regione basta il file dei centri; per una nuova lingua bastano circa 60 frasi verificate.

---

## Versione breve (da incollare nel form, circa 1.500 caratteri)
**Due Voci** aiuta i giovani caregiver, spesso figli di famiglie straniere che fanno da interpreti, a seguire il percorso di cura di un genitore. In Italia sono 391.000 i ragazzi tra 15 e 24 anni che assistono un familiare (Istat), e servono in media 393 giorni perché un farmaco approvato dall'EMA arrivi al paziente (EFPIA W.A.I.T. 2025). Noi evitiamo che se ne aggiungano altri per un rinnovo scaduto o una domanda non capita.
L'app ha tre sezioni. **Capire**: studi in reclutamento vicino a casa, in diretta da ClinicalTrials.gov, spiegati con frasi semplici, più la timeline del viaggio di un farmaco. **Orientarsi**: distanza dei centri e domande da portare al medico. **Organizzarsi**: scadenze del piano terapeutico, semaforo di urgenza, checklist e promemoria sul calendario. Una **chat** con il centro usa messaggi pronti.
Ogni schermata ha due voci: l'italiano per il figlio, la lingua del genitore (rumeno nella demo) scritta e letta ad alta voce. Non c'è nessuna traduzione automatica: si usano solo frasi fisse, rivedute e da verificare con una persona madrelingua prima del pilota. Due Voci non dà consigli clinici e non dice mai "sei idoneo". Non usa account e non salva dati veri, e funziona anche offline. Stack: Python, Streamlit, ClinicalTrials.gov API v2, Web Speech, sviluppata con Claude Code. Pilota: Regione Lazio, caso demo sulla psoriasi.
