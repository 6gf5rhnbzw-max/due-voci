# Chat tra caregiver e centro – decisione delle 11:34

## Cosa facciamo
Una chat dentro Due Voci tra **Andrei (caregiver)** e il **centro** (medico o infermiere), con una terza vista per **Elena (paziente)**, che legge tutto in rumeno e può ascoltarlo.
- **Messaggi pronti** (6 per lato): si scelgono da un elenco, arrivano a Elena **in rumeno con frasi fisse** (revisione IA, registro formale, da verificare con madrelingua) e si possono ascoltare.
- **Messaggio libero**: solo in italiano, **non tradotto**. A Elena arriva l'avviso: "Chiedi ad Andrei o a un mediatore di spiegartelo".
- Nella vista del centro c'è una scheda con lingua e bisogni della paziente (mediatore, viaggio).

## Perché non una chat libera con traduzione automatica
- Un errore di traduzione su una data o su un'indicazione del medico può far perdere una visita o una cura.
- Servirebbero login, server e dati sanitari salvati: fuori dallo scope e da GDPR "facile".
- Con i messaggi pronti il centro risponde con **un clic**: è anche l'argomento per "il medico non ha tempo".

## Come si integra (5 minuti)
1. Copiate `due-voci-chat/pages/` accanto ad `app.py` (Streamlit crea da solo la pagina "Chat con il centro" nel menu a sinistra).
2. Copiate `due-voci-chat/data/frasi_chat.json` dentro `data/`.
3. `streamlit run app.py` → menu a sinistra → "Chat con il centro".
4. Aggiungete `data/chat_demo.json` al `.gitignore` (lo crea l'app al primo messaggio).
Serve Streamlit ≥ 1.37 per l'aggiornamento automatico ogni 3 secondi; con versioni più vecchie si aggiorna cambiando vista.

## Demo (3 finestre affiancate sul Mac)
Aprite `http://localhost:8501/Chat_con_il_centro` in 3 finestre: Andrei · Centro · Elena.
1. Andrei: "Il piano terapeutico di mia madre scade il …" → Invia.
2. Centro: "Visita confermata il …" e poi "Prenotiamo noi il mediatore linguistico".
3. Elena: premete **Actualizează**, poi **Ascultă**: la sala sente il messaggio in rumeno.
Prima della demo: "Svuota la chat (solo demo)".

## Frase per il pitch
"Andrei scrive al centro in italiano, il centro risponde con un clic, ed Elena legge e ascolta la risposta nella sua lingua. Nessuna traduzione automatica: solo frasi fisse, rivedute una volta per tutte."

## Nella versione reale (da dire alla giuria, da verificare con un esperto)
- La chat passerebbe dai canali del centro o della ASL (portale, Fascicolo Sanitario Elettronico), con accesso verificato.
- Dall'altra parte, più realisticamente, risponde la segreteria o l'infermiere case manager, non il medico in persona.
- Le frasi del centro le scrive il centro stesso, verificate una volta per lingua.

## Impatto sul piano
Tempo stimato: 30–40 minuti (integrazione, prova, verifica delle frasi RO).
Per farci stare la chat si tagliano **i servizi di supporto sintetici** e la **mappa** (resta la lista dei centri con i km).
