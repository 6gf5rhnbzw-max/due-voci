# Due Voci

**Capire, orientarsi, organizzarsi: lo stesso percorso di cura raccontato con due voci.**
Una per il figlio che organizza (in italiano, con date e scadenze) e una per il genitore che si cura (nella sua lingua, scritta e letta ad alta voce).

Beautiful Hack 2026 · Challenge A "Ultimo Miglio" · pilota Regione Lazio · demo con dati sintetici e open data.

> Due Voci non dà consigli clinici e non dice mai "sei idoneo": dice sempre "chiedete al medico".
> **Parlane con il tuo medico o farmacista. Emergenza: 112.**

---

## Il problema
- In Italia **391.000 ragazzi tra 15 e 24 anni** si prendono cura di un familiare (Istat 2020, via Università Cattolica). Molti sono figli di famiglie straniere e fanno anche da interpreti.
- Passano in media **393 giorni** tra l'autorizzazione europea (EMA) e la disponibilità reale di un nuovo farmaco per il paziente italiano (EFPIA Patients W.A.I.T. Indicator 2025).
- Il percorso è frammentato: registri degli studi in inglese, centri lontani da casa, piani terapeutici che scadono, moduli difficili.

Non possiamo accorciare quei 393 giorni, ma possiamo evitare che se ne aggiungano altri per un rinnovo scaduto, una visita persa o una domanda non capita.

## La persona della demo (sintetica)
**Andrei**, 21 anni, studente, vive a Rieti. La madre **Elena**, 50 anni, parla rumeno, ha la psoriasi e un piano terapeutico da rinnovare in un centro di Roma.

## Cosa fa l'app

### Primo passo: le lingue (nessun account)
Si sceglie la **lingua del paziente** tra italiano, rumeno, inglese, spagnolo e ucraino; quella del caregiver per ora è l'italiano, la lingua dei servizi e dei centri.
Un interruttore indica se il **paziente è anziano o fa fatica a leggere e a sentire**: in tutte le sue schermate il testo diventa molto grande e la voce più lenta, e la nota per il medico lo segnala.
Se caregiver e paziente parlano la stessa lingua, la "seconda voce" è la versione semplice e grande per il paziente, e spariscono le parti sul mediatore linguistico.

### Secondo passo: "Chi sei?"
Si sceglie se si è il **caregiver** o il **paziente**. Le due viste mostrano lo stesso percorso in modo diverso, e si può cambiare profilo (o tornare alle lingue) in ogni momento.

### Vista caregiver (Andrei, in italiano)
| Sezione | Cosa vede |
|---|---|
| **① Capire** | Studi clinici **in reclutamento entro 150 km da casa**, in diretta da ClinicalTrials.gov, come schede con le informazioni base. Toccando una scheda si aprono tutti i dettagli in italiano e nella lingua di Elena, con il link al sito ufficiale. Sotto: il viaggio di un farmaco in 7 tappe, con "Elena è qui" e il dato dei 393 giorni. |
| **② Orientarsi** | Sedi dello studio con la distanza da casa e la mappa, **domande da portare al medico** (italiano per il medico, la lingua di Elena per lei, con la voce), nota per il medico ed email pronta al centro. |
| **③ Organizzarsi** | **Semaforo di urgenza** per il rinnovo del piano terapeutico, data entro cui prenotare, checklist dei documenti e del viaggio, promemoria `.ics` per il calendario, email pronta per il rinnovo, scheda per Elena nella sua lingua. |

### Vista paziente (Elena, nella sua lingua)
Quello che Andrei sceglie diventa l'**agenda di Elena**, a caratteri grandi e con il pulsante "Ascolta" nella sua lingua:
- **① La mia agenda**: il prossimo impegno, gli impegni dei prossimi giorni (visite, esami, iniezioni, rinnovo e scadenza del piano) e le medicine di oggi da spuntare, senza dosi ("come scritto dal medico nel piano terapeutico").
- **② Per la visita**: la prossima visita, cosa portare (la lista di Andrei) e le domande per il medico, nella sua lingua e in italiano da mostrare al medico.
- **③ Studi clinici**: gli studi vicini a casa, spiegati nella sua lingua.
- **"Prenoto da solo una visita"**: Elena può chiedere da sola una visita. La richiesta entra nella sua agenda e le viene preparata l'email per il centro in italiano, con l'anteprima nella sua lingua.

### Chat con il centro
Tre viste: Andrei, il centro ed Elena. Andrei e il centro scrivono con **messaggi pronti** (un tocco e il messaggio parte); Elena li legge nella sua lingua e li può ascoltare. Il messaggio libero resta in italiano e non viene tradotto: a Elena arriva l'avviso di chiedere ad Andrei o a un mediatore.

## Le regole che ci siamo dati
1. **Nessuna traduzione automatica a runtime.** Tutti i testi per l'utente sono frasi fisse in `data/*.json`, in italiano, rumeno, inglese, spagnolo e ucraino.
2. **Due voci sempre.** Ogni schermata esiste per chi organizza e per chi si cura.
3. **Nessun consiglio clinico.** Niente idoneità, niente dosi. Titoli e testi del registro restano in originale, con l'invito a farseli spiegare dal medico.
4. **Solo dati sintetici o open data.** Niente account, nessun dato di pazienti veri.
5. **La demo non si rompe mai.** Se ClinicalTrials.gov non risponde entro 5 secondi si usa la copia salvata (con la data a schermo), e se manca anche quella due studi di esempio dichiarati come tali.
6. **Accessibilità.** Testo grande nelle schermate del paziente, voce, semaforo con la parola oltre al colore, tutto anche per iscritto.

## Avvio
Serve [uv](https://docs.astral.sh/uv/) (su Mac: `brew install uv`).

```bash
git clone https://github.com/6gf5rhnbzw-max/due-voci.git
cd due-voci
uv venv --python 3.12
uv pip install -r requirements.txt
uv run streamlit run app.py
```

Poi aprite http://localhost:8501. La chat è nella pagina "Chat con il centro" (menu a sinistra).

Comandi utili:
```bash
uv run pytest -q                 # test
uv run python scarica_studi.py   # aggiorna la copia di riserva degli studi
DUE_VOCI_OFFLINE=1 uv run streamlit run app.py   # prova senza registro (usa la copia salvata)
```

**Per la demo con due finestre**: aprite l'app due volte, una come caregiver e una come paziente. Le scelte di Andrei compaiono nell'agenda di Elena ricaricando la pagina.
Prima di una nuova demo: "Svuota la chat (solo demo)" nella chat e "Ștergeți cererile (doar demo)" nell'agenda di Elena.

## Fonti dei dati
| Dato | Fonte | Tipo |
|---|---|---|
| Studi clinici, fasi, sedi, coordinate | [ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api) | Open data, in diretta |
| 393 giorni EMA → paziente | EFPIA Patients W.A.I.T. Indicator 2025 | Report pubblico |
| 391.000 giovani caregiver | Istat 2020, via Università Cattolica | Statistica ufficiale |
| Centri prescrittori, tempi d'attesa, agenda di Elena, messaggi della chat | **Sintetici**, inventati per la demo | Demo |

Nota: il registro geolocalizza alcune sedi di Milano in Italia centrale. L'app corregge queste coordinate (`studi.py`), altrimenti Milano risulterebbe a 47 km da Rieti.

## Limiti dichiarati
- **Le traduzioni (rumeno, inglese, spagnolo, ucraino) sono una revisione fatta con l'IA**, in registro formale. **Non sono ancora state verificate da persone madrelingua**: va fatto prima di un pilota.
- Tempi d'attesa e centri sono sintetici: il semaforo è un prototipo.
- La chat e l'agenda condivisa usano file locali (`data/chat_demo.json`, `data/piano_demo.json`): vanno bene per una demo su un computer, non per un servizio reale.
- Gestiamo solo la parte informativa e amministrativa; l'inquadramento rispetto al Regolamento UE sui dispositivi medici va verificato con esperti.

## Struttura
```
app.py                        app principale: "Chi sei?", vista caregiver, vista paziente
pages/2_Chat_con_il_centro.py chat a tre viste
studi.py                      ClinicalTrials.gov + distanza (Haversine) + fallback
scarica_studi.py              copia di riserva degli studi
organizza.py                  semaforo, data di prenotazione, promemoria .ics
voce.py                       pulsante "Ascolta" (sintesi vocale del browser)
stile.css, .streamlit/        tema neutro e stile
data/                         frasi IT/RO, patologie, città, tappe, centri, casi, agenda, copia degli studi
tests/                        test con pytest
```

## Prossimi passi
- Verifica di tutte le frasi da parte di una persona madrelingua e di un mediatore culturale.
- Registro europeo **CTIS** accanto a ClinicalTrials.gov.
- Elenchi reali dei centri prescrittori della Regione Lazio.
- Pilota con un centro di Roma e un'associazione di giovani caregiver; la chat passerebbe dai canali del centro o della ASL, con accesso verificato.
- Una nuova Regione richiede il file dei centri; una nuova lingua circa 60 frasi verificate.

## Licenza
[MIT](LICENSE). Sviluppato durante Beautiful Hack 2026 con [Claude Code](https://claude.com/claude-code).
