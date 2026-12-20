# Audit della consegna, 2026-12-20

Revisore: Claude (Opus 5.5), in una chat separata, in sola lettura, alle 23:15.
*b* e il test finale sono già aperti e definitivi: non ho ricalcolato niente.
Questo è l'ultimo controllo prima di caricare PDF, video, miniatura e testi del
modulo. Copre tutto ciò che è cambiato dall'ultimo audit (`2b035ec`) a `8e19010`,
più i file della consegna che non sono in git (`video/`).

## In breve

- **Niente blocca la consegna.** PDF, video e miniatura rispettano le regole del
  corso, e ogni numero del PDF e del video corrisponde ai risultati salvati.
- **Il repository è già pubblico.** Alle 23:10 GitHub lo mostra come `public`, con
  i commit fino a `52638cf`. Non c'è nessun problema: nella storia non ho trovato
  password, chiavi, email, percorsi personali, dati scaricati né file del corso.
  Mancano però 6 commit (7 con questo), vedi D3.
- **3 punti da correggere** (tutti piccoli), **9 facoltativi.**

Parole usate: **luck bound** = la distanza media (*average gap*) sotto cui sta un
modello perfetto, per pura fortuna, 95 volte su 100.

## D. Da correggere

### D1. PDF: lo 0,044 sembra in contraddizione con sé stesso

**Dove:** `writeup/writeup.pdf`, pagina 2, il testo accanto alla Figura 1
(`writeup/writeup.tex:84-86`).

**Cosa.** Il PDF dice che un modello perfetto, per fortuna, ha una distanza media
"up to 0.044" e che quindi il PM10 sopra 50 (0,028) è calibrato. Due righe dopo dice
che le distanze delle altre cinque soglie, "0.044 to 0.131, are larger than luck
explains". Chi legge vede lo stesso 0,044 prima "dentro la fortuna" e poi "oltre la
fortuna".

**I numeri sono giusti.** Ogni soglia ha il suo luck bound
(`analysis/AUDIT-2026-12-20-anno-di-test.md`, B3): 0,044 vale solo per il PM10 sopra
50. Per le altre cinque soglie va da 0,019 a 0,043. Il valore più basso, NO₂ sopra 25,
ha una distanza di 0,0437 e un luck bound di 0,019: quindi è davvero più grande. Il
PDF però non dice che il luck bound cambia da soglia a soglia.

**Perché conta.** Chi corregge può leggerlo come un errore, proprio nel punto in cui
il PDF parla di calibrazione.

**Correzione proposta.** In `writeup.tex`, riga 86, sostituire
"(EU and WHO limits) the gaps, \val{other gaps low} to \val{other gaps high}, are larger than luck explains"
con
"the gaps, \val{other gaps low} to \val{other gaps high}, are larger than luck explains at those limits (0.019 to 0.043)".
La lunghezza resta quasi la stessa. Poi bisogna rifare il PDF (comando in
`analysis/model/writeup.md`, "How the PDF is made"), controllare che resti di 2
pagine e caricarlo di nuovo. Se non entra in 2 pagine, si può lasciare così: è poco
chiaro, ma non è un errore.

**Gravità:** da correggere.

### D2. Modulo: nella frase del progetto manca "of"

**Dove:** il testo "Frase" del modulo.

**Cosa.** "…to weigh the effect cars and heating restrictions on air pollution":
manca "of". Il suggerimento che hai già ricevuto è giusto: "…to weigh the effect
**of car** and heating restrictions on air pollution" (108 caratteri).

**Perché conta.** È la prima frase che si legge nella vetrina del corso.

**Correzione proposta.** Usare quella frase. In alternativa, più corta e senza
ripetere "air": "I checked whether anti-smog restrictions on cars and heating lower
air pollution in the Po Valley." (98 caratteri).

**Gravità:** da correggere.

### D3. GitHub è pubblico, ma indietro di 6 commit

**Dove:** `git status`: "ahead of 'origin/main' by 6 commits" (7 dopo il commit di
questo rapporto).

**Cosa.** Su GitHub mancano le fonti delle frasi del video (`SOURCES.md`, "For the
video only"), l'ultima parte di `AI-NOTES.md` (miniatura, video, controlli finali) e
il `.gitignore` che esclude `video/`. Il PDF su GitHub è già quello consegnato
(stesso file, controllato con l'impronta `shasum`).

**Perché conta.** Il PDF manda il lettore su GitHub per "code, notes and all the
numbers". Il `.gitignore` nuovo serve anche a non pubblicare per sbaglio la cartella
`video/` con un futuro `git add .`.

**Correzione proposta.** Fare `git push` dopo questo audit. Ho controllato i 6
commit: non contengono niente di privato.

**Gravità:** da correggere.

## F. Facoltativi

### F1. Video: "the PM10 model appears to be calibrated" dice un po' più del PDF

**Dove:** `video/video.mp4`, da 44,2 a 58,0 s.

**Cosa.** Il parlato dice che il modello del PM10 "appears to be calibrated". Il PDF
dice che lo è sopra 50 µg/m³, ma che è *underconfident* sopra 45. Il titolo della
schermata ("Chance of PM10 above 50 µg/m³, in the test year") e la frase "goes over
the daily limit" restringono già il discorso alla soglia di 50, quindi non è sbagliato.

**Correzione proposta, se vuoi.** Aggiungere sotto la figura, in
`video/make_video.py` (funzione `calibration`), una riga come "Calibrated for this
limit; not for the other five limits in the PDF.", poi rifare il video. Il parlato
non cambia.

### F2. Testo sull'uso dell'AI: onesto, ma si può dire più chiaramente

**Dove:** il testo "Uso dell'AI" del modulo (295 caratteri: entra nel limite di 300).

**Cosa.** Confrontato con `AI-POLICY.md` e `AI-NOTES.md`, il testo è onesto: dice gli
strumenti, a cosa sono serviti e cosa è tuo. Tre cose però si leggono meglio se
dette apertamente:

- **il testo del PDF** l'ha scritto l'AI, e tu l'hai corretto riga per riga (circa 35
  correzioni). "writeup drafts" fa pensare che fossero solo bozze;
- **l'AI ha anche eseguito l'analisi** e i controlli, non solo scritto il codice;
- **la voce del video è tua.**

"Claude Code (Opus 5.5)" comprende anche l'aiutante Sonnet che Claude Code ha usato
una volta per cercare gli archivi dei provvedimenti (`AI-NOTES.md`, riga 100).

**Correzione proposta, se vuoi** (295 caratteri):
"Claude Code (Opus 5.5): code and analysis runs, data gathering/cleaning, decision
options, writeup text and layout, video editing. Mine: the question, guesses, main
decisions, some model ideas, line-by-line writeup edits, most of the video script and
my voice. Nano Banana 3 (Gemini): thumbnail."

### F3. `SOURCES.md`, "For the video only": le fonti non coprono più il video

**Dove:** `SOURCES.md:136-142`.

**Cosa.**
- **Le morti non sono nel video finale.** Il video comincia con "So I live in
  northern Italy…" e in nessun punto parla di morti. Le due righe su Stafoggia 2023 e
  sulle schede EEA non servono più al video.
- **"One of Europe's most polluted areas" non ha una fonte.** La pagina EEA citata
  (report 2026, PM10) dice che la Pianura Padana ha "specific meteorological and
  geographical conditions that favour the accumulation of air pollutants", e che
  l'Italia supera il limite del PM10. Non dice però che è fra le aree più inquinate
  d'Europa, e non nomina le montagne (l'ho letta oggi alle 23:12).

**Perché conta poco.** `SOURCES.md` non si consegna, e il fatto è molto conosciuto.
Però la regola del progetto è citare ogni fonte.

**Correzione proposta, se vuoi.** Segnare le due righe sulle morti come "not used in
the final video". Per "most polluted", aggiungere una fonte che lo dica davvero,
dopo averla letta, oppure scrivere nella riga EEA che la pagina sostiene solo la
parte sull'accumulo.

### F4. PDF: Copernicus "1.2 points", ma la tabella fa leggere 1,1

**Dove:** PDF, pagina 2, "Did the regions' forecast know more…".

**Cosa.** Il testo dice che le previsioni di Copernicus spostano *b* "by 1.2 points
at most" (PM2.5: 1,157 punti, arrotondato). Nella tabella però si legge 0,0% e −1,1%,
quindi chi fa la sottrazione trova 1,1. È solo un effetto degli arrotondamenti.

**Correzione proposta, se vuoi.** "by about 1 point at most". Non è necessario.

### F5. PDF: "Smaller changes: 0.5 points at most" non dice quali controlli

**Dove:** PDF, pagina 2, sotto la tabella "Is it solid?"; `analysis/figures.py`,
calcolo di `small`.

**Cosa.** Il lettore non sa di quali controlli si parla (solo meteo ricostruito, solo
giorni con tutto il meteo misurato, soglia 0,37, senza gli strumenti nuovi). Inoltre il
PDF usa il numero del solo PM10 (0,5). È il più grande dei tre (PM2.5 0,3, NO₂ 0,3),
quindi il numero è giusto, ma lo è per caso.

**Correzione proposta, se vuoi.** "Four other checks move *b* by 0.5 points at
most." Per il codice: prendere il massimo dei tre inquinanti. Il numero non cambia.

### F6. Il PDF non usa mai le parole esatte "locked test set"

**Dove:** PDF, "The test"; il modulo elenca "Locked test set" fra i concetti.

**Cosa.** Il PDF dice "I locked away a whole year…". È la stessa cosa, ma
`AGENTS.md` chiede di usare le parole del corso.

**Correzione proposta, se vuoi.** "I locked away a whole year, July 2025 to June
2026, as a locked test set, before…". Va fatto insieme a D1, se lo fai, così rifai il
PDF una volta sola.

### F7. Modulo, concetti del corso: due assenti che il PDF usa

**Cosa.** L'elenco è giusto. La regressione lineare con più variabili è nel libro
del corso (capitolo 5.8). Il PDF usa però anche il **bootstrap** (nel libro) e la
**massima verosimiglianza** ("the values with the highest score").

**Correzione proposta, se vuoi.** "Locked test set, linear regression, Normal
distribution, parameters and features, maximum likelihood (log10 likelihood),
bootstrap, calibration (average gap)."

### F8. Su GitHub manca una pagina che spieghi il progetto

**Cosa.** `README.md` è il file del corso ed è escluso da git, giustamente. Chi arriva
dal link del PDF vede solo un elenco di cartelle.

**Correzione proposta, se vuoi.** Un `README.md` di poche righe che dica cosa c'è:
il PDF in `writeup/`, il piano in `analysis/MODEL.md`, i risultati in
`analysis/results/`, la storia in `AI-NOTES.md`, e che i dati non sono pubblicati per
via delle licenze. Bisogna togliere `README.md` dal `.gitignore`.

### F9. Un link del PDF non è in `SOURCES.md`

**Cosa.** Il link EEA del PDF porta alla pagina "Air Quality download service"
(`…/datahubitem-view/778ef9f5…`). `SOURCES.md` cita lo stesso servizio con l'indirizzo
dell'API. La fonte è la stessa, cambia solo l'indirizzo.

**Correzione proposta, se vuoi.** Aggiungere quell'indirizzo nella riga EEA di
`SOURCES.md`.

## Controllato e trovato giusto

**Il test e *b* (commit `2b035ec..HEAD`)**

- Ogni scelta fatta prima di aprire ha l'ora giusta: Baceno fuori alle 14:08, soglie
  spostate di 0,5 alle 14:15, margine di 1 punto alle 14:23, *b* aperta alle 14:27, il
  test alle 14:42.
- Il test è stato aperto **una volta sola**. In tutta la storia c'è un solo file
  `final-test-…json`, fatto con il codice di `6716c6d` senza modifiche
  (`code_changed_since_commit: false`). `locked-test-set.json` dice
  `"opened": "2026-12-20 14:42"`. Dopo l'apertura `final_test.py`, `main_model.py` e
  `results.py` non sono cambiati.
- Le righe del test (24.652, 13.591 e 25.443) sono quelle scritte alle 14:08, prima
  dell'apertura: 24.846 − 194 e 25.645 − 202, per Baceno.

**Il PDF** (`writeup/writeup.pdf`, identico a quello del commit `52638cf` e a quello
su GitHub)

- 2 pagine A4, testo a 11 pt, titoli a 12,5 pt. Le figure sono inserite a grandezza
  naturale con scritte a 11 pt. Ci sono le sezioni del modello del corso, con nome e
  "Probability for AI, Fall 2026".
- **Ogni numero** l'ho confrontato con `fit-…1c135bf.json`,
  `forecasts-…b4fdec0.json`, `final-test-…6716c6d.json`, `fake-restrictions.json` e
  `numbers.tex`: *b* e intervalli, i 4 controlli della tabella, il giorno prima,
  Copernicus, i punteggi, le righe, le 6 distanze medie, 45% → 47%, 136/138/140,
  l'allargamento dell'8%. Tutti giusti (per l'1,2 vedi F4).
- Fatti presi dalle note, tutti giusti: le ipotesi (75%, 80%, 65%, scritte prima dei
  dati), 234 giorni in 24 ondate, 90 stazioni, 16 giorni senza dati (11 in Piemonte,
  5 in Emilia-Romagna), 219/157/221 parametri, "two weeks before" (7 giorni più la
  settimana prima), il modello semplice di confronto, l'anno chiuso prima di scaricare
  i dati, +2,4% → +0,2% con i provvedimenti finti, 6 gennaio 2023, le soglie
  UE e OMS.
- Le frasi sui risultati sono quelle scelte prima di aprire *b* (intervallo sotto
  zero per l'NO₂, intervallo con lo zero per PM10 e PM2.5), con la condizione sulla
  previsione.
- Parole del corso: *score* (log₁₀ likelihood, "higher is better"), *parameters*,
  *calibrated*, *overconfident* e *underconfident* usati secondo la posizione dei
  gruppi rispetto alla diagonale (per l'NO₂ sopra 50 tutti i gruppi sono sotto:
  *overconfident*), *average gap* spiegata in una riga, come media semplice dei
  gruppi (0,028, ricalcolato).
- Link: 14 su 15 rispondono. Quello di Bertrand et al. (DOI) rifiuta le visite
  automatiche (403), come era già scritto nelle note. Il link a GitHub ora funziona
  (repository pubblico).

**Il video** (`video/video.mp4`)

- 58,1 s, MP4 (H.264 e AAC), 1920 × 1080, 3,8 MB: dentro i limiti (≤ 60 s, ≤ 250 MB).
- I fatti detti e scritti corrispondono al PDF: 3 regressioni lineari, NO₂ circa 3%
  più basso, PM10 e PM2.5 non conclusivi, 45% → 47%, soglia di 50 µg/m³ per tre giorni,
  formula del modello, anno di test.
- Le frasi che lo studente non ha detto (la causa incerta dell'NO₂) sono sullo schermo
  e vengono dal PDF.
- La riga "Data: EEA, Arpa Piemonte, Arpae Emilia-Romagna, Open-Meteo (ERA5)" è
  sulle tre schermate con i dati. Quella dei provvedimenti cita le regole (bollettini
  Arpae, D.G.R. 26-3694, che è in `SOURCES.md`).
- Sottotitoli: i cambi di sottotitolo cadono nelle pause dell'audio, misurate con
  `ffmpeg` (12 su 12 a meno di 0,1 s). Ho guardato 14 fotogrammi: testo leggibile,
  nessuna schermata sbagliata. Solo due cambi (12,4 s e 52,3 s) sono a metà di una
  frase, stimati contando le sillabe.

**La miniatura** (`video/thumbnail.jpeg`): 2688 × 1512, cioè 16:9 esatto e più di
640 × 360. Nessuna parola scritta male. Non mostra numeri né grafici.

**I testi del modulo**: il titolo è uguale a quello del PDF. Il testo sull'uso
dell'AI ha 295 caratteri, nomina tutti gli strumenti trovati in `AI-NOTES.md`
(Claude Code, Nano Banana 3) e corrisponde a chi ha fatto cosa (per la chiarezza
vedi F2).

**Il repository pubblico**

- Autore di tutti i 100 commit: l'indirizzo `noreply` di GitHub, nessuna email
  personale.
- In tutte le versioni di tutti i file mai inviati, PDF compresi (anche dentro i loro
  dati compressi): nessun `/Users/`, nessuna email, password, chiave, token o login.
  Nome e account GitHub dello studente compaiono solo nel PDF, ed è voluto.
- Mai inviati: `data/`, `video/`, i file del corso (`AGENTS.md`, `README.md`,
  `AI-POLICY.md`, `app/`, `tools/` e gli altri), `.venv/`. Il `.gitignore` li esclude
  tutti. I file di dati in git sono tabelle fatte dal progetto (comuni, strumenti,
  date, risultati), non dati scaricati.
- `node tools/check.mjs` passa (sull'esempio del corso, che non si consegna).

## Non controllato

- **L'audio.** Non posso ascoltarlo e sul computer non c'è un programma di
  trascrizione. Quindi non so se le parole dei sottotitoli sono esattamente quelle
  dette, né come suonano volume e tagli. **Guarda il video una volta con l'audio,
  leggendo i sottotitoli.**
- Quale PDF è stato caricato nel modulo: deve essere `writeup/writeup.pdf`, non
  `writeup/writeup-lines.pdf` (quello con i numeri di riga).
- Il modulo di consegna stesso: ho controllato solo i testi che mi sono stati dati.
- Il resto della pagina EEA e una fonte alternativa per "most polluted" (F3).

## Ordine consigliato per stasera

1. D2: correggere la frase del modulo.
2. D1 (e, se vuoi, F6): una modifica a `writeup.tex`, rifare il PDF, controllare le
   2 pagine, caricarlo di nuovo.
3. Guardare il video con l'audio.
4. D3: `git push`.
5. I facoltativi solo se resta tempo.
