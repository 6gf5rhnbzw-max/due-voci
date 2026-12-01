# Due Voci – capire, orientarsi, organizzarsi
Beautiful Hack 2026 · Challenge A "Ultimo Miglio" (Lilly) · pilota Regione Lazio · versione delle 11:30

## In una frase
Lo stesso percorso di cura raccontato con due voci: una per il figlio che organizza (in italiano, con date e scadenze) e una per il genitore che si cura (nella sua lingua, scritta e letta ad alta voce). Due Voci mette in contatto caregiver, paziente e medico, ma le decisioni cliniche restano sempre al medico.

## Il problema (dati per il pitch)
- **391.000 ragazzi tra 15 e 24 anni** si prendono cura di un familiare: il 6,6% della fascia d'età, il doppio rispetto al 2015 (Istat 2020, citato dal Centro di Ateneo Studi e Ricerche sulla Famiglia, Università Cattolica).
- Molti sono figli di famiglie straniere e fanno anche da **interpreti** per i genitori.
- In Italia passano in media **393 giorni** tra il via libera dell'EMA e il momento in cui una nuova terapia è davvero disponibile; la media europea supera i 530 giorni (EFPIA Patients W.A.I.T. Indicator, survey 2025, pubblicata a maggio 2026).
- Il percorso è frammentato: registri degli studi in inglese, centri lontani da casa, piani terapeutici che scadono, moduli da capire.

## Persona per la demo (sintetica)
**Andrei**, 21 anni, studente. La madre **Elena**, 50 anni, parla rumeno, vive a **Rieti** e ha la **psoriasi** e un piano terapeutico da rinnovare in un centro di **Roma**.
Andrei vuole capire se esistono studi nuovi per la malattia della madre, come prepararsi alla visita e come non perdere la scadenza del rinnovo.
(La lingua si cambia in base a chi nel team può verificarla.)

## Le tre sezioni (= i tre punti del brief)

| Punto del brief | Sezione | Cosa vede l'utente |
|---|---|---|
| Spiegare studi aperti e tappe di una nuova terapia da registri e atti pubblici | **1. Capire** | Studi in reclutamento vicino a casa (ClinicalTrials.gov, in diretta) + timeline "il viaggio di un farmaco" con i 393 giorni |
| Orientare tra studi, centri e servizi, sempre insieme al medico | **2. Orientarsi** | Mappa dei centri con la distanza da casa + "Domande da portare al medico" + nota per il medico + email al centro |
| Alleggerire documenti, rinnovi, viaggi | **3. Organizzarsi** | Timeline dei rinnovi, checklist documenti, semaforo di urgenza, promemoria .ics, checklist di viaggio |

### 1. Capire
- La patologia si sceglie da un **elenco** (5–6 voci), non con testo libero: la demo non si rompe per un refuso e la query su ClinicalTrials.gov è sempre corretta.
- Studi **in reclutamento** con almeno una sede entro 150 km dalla città della famiglia, presi in diretta da ClinicalTrials.gov (API v2).
- Per ogni studio solo **campi strutturati**: fase, stato, centro, distanza da casa, codice NCT, link. Ogni campo ha una frase fissa in italiano e nella lingua del genitore (es. "Fase 3: il nuovo farmaco si confronta con le cure già in uso, su molte persone").
- Il titolo e il testo clinico restano in originale, con l'avviso: "Testo originale del registro: chiedi al medico di spiegartelo".
- Timeline **"il viaggio di un farmaco"**: ricerca → studi clinici → EMA → AIFA (prezzo e rimborso) → Regione (centri autorizzati) → piano terapeutico → farmacia → paziente. Box: "In Italia, in media 393 giorni dall'ok dell'EMA al paziente". Indicatore "Elena è qui" sulla tappa del piano terapeutico.

### 2. Orientarsi (il ponte con il medico)
- **Mappa** dei centri dello studio scelto (coordinate registrate su ClinicalTrials.gov) e dei centri prescrittori del Lazio (fittizi), con la distanza da casa.
- **"Domande da portare al medico"**, generate da modelli fissi a partire dai campi dello studio, in due lingue: in italiano per il medico, nella lingua del genitore per chi si cura. Non dice mai "sei idoneo", dice sempre "chiedi al medico se è adatto".
- **Nota per il medico**: lingua parlata e bisogni (mediatore linguistico, interprete LIS, documenti accessibili, accompagnatore).
- **Email pronta al centro** per prenotare o rinnovare (per iscritto, niente telefono: funziona anche per chi non sente).
- Servizi di supporto (mediazione linguistica ASL, associazioni di caregiver, assistenza sociale, trasporto): piccolo elenco **dichiarato come sintetico**. Solo se c'è tempo.

### 3. Organizzarsi (da rifare: la v4 non è recuperabile)
- Dati amministrativi del piano terapeutico (scadenza, centro, tipo di rinnovo) → timeline dei rinnovi, checklist dei documenti, semaforo di urgenza, promemoria .ics.
- Centro in un'altra città → checklist di viaggio: cosa portare, chi contattare, quando prenotare.

## Regola delle "due voci" (vale per tutte e tre le sezioni)
Ogni schermata ha due versioni: quella per il caregiver (italiano, completa) e la scheda per il genitore (nella sua lingua, frasi brevi, pulsante "Ascolta"). Se una sezione esiste solo in italiano, il nome dell'app perde senso: meglio meno contenuti, ma sempre in due lingue.

## Architettura (3 livelli)
1. **Regole certe**: campi chiusi (patologia, scadenza, centro, città, bisogni) → motore che calcola date, distanze e monta frasi da modelli. Funziona anche offline.
2. **Frasi fisse + dati aperti**: circa 60 frasi IT + RO. L'IA scrive le bozze e le rivede in due passaggi (registro formale); **non sono ancora verificate da una persona madrelingua**: lo dichiariamo e lo faremo prima del pilota. A runtime nessuna traduzione automatica. Studi clinici da ClinicalTrials.gov, con copia salvata come riserva.
3. **Semaforo di urgenza interpretabile**: margine = giorni alla scadenza − attesa media del centro (dato sintetico). Rosso se < 0, giallo se < 15 giorni, verde altrimenti. Dichiarato come prototipo.

## Cosa Due Voci NON fa
- Non dice se una persona è idonea a uno studio.
- Non traduce testo clinico e non dà dosaggi né consigli di cura.
- Nessun account, nessun database, nessun dato di pazienti veri (solo dati sintetici e open data).
- Su ogni schermata: "Parlane con il tuo medico o farmacista. Emergenza: 112".

## Fonti
- EFPIA Patients W.A.I.T. Indicator 2025 (pubblicato maggio 2026): Italia 393 giorni medi dall'autorizzazione EU alla disponibilità.
- Istat 2020 via Università Cattolica: 391.000 giovani caregiver 15–24 anni.
- ClinicalTrials.gov API v2 (dati pubblici, aggiornati in diretta).
