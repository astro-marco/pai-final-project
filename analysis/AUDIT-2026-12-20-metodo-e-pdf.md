# Audit del metodo e del piano del PDF, 2026-12-20

Revisore: Claude (Opus 5.5), in una chat separata, in sola lettura. Ho
controllato tutto ciò che è cambiato dalla revisione del 18 dicembre
(`d588723`) a `9ad9e7d`, tranne i dati e il codice dell'anno di test, che
controlla un'altra chat.

**Non ho visto nessuna *b* vera** e nessun valore di inquinamento dell'anno di
test. Dal file della prima stima ho letto solo `made`, `code_commit`,
`code_changed_since_commit` e `made_with`. Le prove nuove usano inquinamento
SIMULATO.

## In breve

- **La prima stima è valida.** Codice, tabella di addestramento e piano sono
  ancora quelli. Non ho trovato errori che cambiano *b*.
- **5 punti A, 6 punti B, 6 punti C.** Nessun A chiede di rifare la stima.
- **Si può aprire *b*** dopo aver scritto tre decisioni (A1, A2, A3) e
  confermato B1. Servono pochi minuti e nessun calcolo.
- **Per consegnare stasera** mancano ancora la miniatura, il video e un modo
  per fare il PDF (A5).

Parole usate: **intervallo** = il "95% range" allargato, quello del PDF;
**condizione** = "la previsione che ha fatto scattare i provvedimenti non
sapeva più del nostro modello".

## A. Da sistemare prima di aprire *b* o di scrivere il PDF

### A1. Manca la frase da scrivere se *b* è positiva, o chiaramente negativa

**Dove:** `analysis/model/writeup.md:13-27`.

**Cosa non va.** Il piano dice cosa scrivere quando l'intervallo contiene lo
zero, ma non negli altri due casi. Il rischio è usare due pesi: se *b* è
negativa si scrive "effetto", se è positiva si dà la colpa alle previsioni.
Dopo aver visto il numero, la scelta non sarebbe più imparziale.

**Come l'ho verificato.** Ho cercato i tre esiti in `writeup.md`,
`meaning-of-b.md` e `uncertainty.md`. Per *b* positiva c'è solo un accenno fra
i limiti (`writeup.md:50`, "or even like a rise").

**Correzione minima.** Scrivere ora le tre frasi. Proposta (X, L e H vengono
dal file della stima):

| Esito | Frase per il PDF | Risposta a "funzionano?" |
| --- | --- | --- |
| Tutto sotto zero | "On days with restrictions, PM10 was X% lower than the model expected (95% range L to H). This is the effect of one day of restrictions only if the forecast that switched them on knew no more than our model." | Sì, ma solo con la condizione |
| Contiene lo zero | "The range contains zero, so the data cannot tell. This does not mean that restrictions do nothing: under the same condition, falls larger than L% are unlikely, and a small fall could easily be missed." | I dati non bastano |
| Tutto sopra zero | "PM10 was X% higher than the model expected. We do not read this as restrictions raising pollution: they start when smog is forecast, so it is more likely that the forecast knew something our model does not. This method cannot measure the effect here." | Questo metodo non può dirlo |

Nel primo caso va aggiunto che la stessa spinta può esserci anche lì, così il
lettore vede che la regola è la stessa nei due sensi.

**Decisione dello studente:** (a) approvare le tre frasi, consigliata;
(b) cambiarle, ma prima di aprire; (c) lasciare il piano com'è.

### A2. "Vicina alla *b* principale" non ha una regola per cinque controlli

**Dove:** `analysis/model/columns.md:41`; `analysis/results.py:256-267`.

**Cosa non va.** Per i quadrati del meteo e per Copernicus il programma scrive
da solo il verdetto, con un margine di 1 punto. Per gli altri cinque controlli
dà solo il numero: stesso giorno, solo meteo ricostruito, solo giorni con tutto
il meteo misurato, soglia 0,37, senza gli strumenti nuovi. Il piano però dice
che se la *b* dello stesso giorno è "close", polvere del Sahara e stagione "did
not move the answer". "Close" sarebbe deciso a occhio, dopo aver visto *b*.

**Come l'ho verificato.** Nel codice `compare` è chiamata solo per i quadrati
e per le previsioni.

**Correzione minima.** Una riga nel piano, nessun codice.

**Decisione dello studente:** (a) per questi controlli si dà la differenza in
punti e si dice "close" solo se è sotto 1 punto, lo stesso margine degli altri,
consigliata; (b) solo i numeri, senza aggettivi; (c) calcolare il verdetto
anche per loro (serve codice nuovo, la sconsiglio oggi).

### A3. Copernicus: decidere ora cosa fare se il file 2021-22 non arriva

**Dove:** `analysis/check_forecasts.py:90` e `:185`;
`analysis/model/check-forecasts.md`; `analysis/model/writeup.md:33-34`.

**Cosa non va.** Il piano dà per fatto questo controllo. Alle 3:44 mancano
ancora i 365 giorni dal 2021-07-01 al 2022-06-30. Se si decide dopo aver visto
*b*, sembrerà che il controllo sia stato tenuto o tolto per il suo risultato.

**Su tre anni il programma non parte.** Si ferma perché "some days have no
forecast", e poi perché la *b* principale non sarebbe più quella della prima
stima. Servirebbero:

- una seconda *b* principale, calcolata su tre anni;
- finestre del bootstrap sui soli tre anni;
- la domanda 1 con due stagioni di addestramento invece di tre;
- un nuovo test SIMULATO e tutte queste regole scritte prima.

Si perderebbe circa il 27% delle righe con provvedimenti (PM10: 1.820 su
6.841). E già con quattro anni il controllo può non vedere differenze sotto
circa 4 punti.

**Decisione dello studente:** (a) se il file arriva entro un'ora fissata oggi,
si lancia il controllo così com'è (pochi minuti); se no resta fuori e il PDF lo
nomina in una riga fra le cose non fatte, **consigliata**; (b) toglierlo subito;
(c) adattarlo a tre anni, sconsigliata per stasera.

### A4. Il modello descritto in `MODEL.md` non è quello stimato

**Dove:** `analysis/MODEL.md:68-70` e tabella `:118-121`.

**Cosa non va.** La tabella dei parametri parla di 8 variabili del meteo più
altitudine × strato limite. Il modello della prima stima ne ha altre quattro:
temperatura, vento, pioggia e umidità **misurate** vicino alla stazione (la
"version C", spiegata solo in `data.md`). La tabella dà poi due possibilità per
il calendario e i giorni passati, mentre la gara è già decisa. Chi scrive il PDF
partendo da lì descriverebbe un altro modello.

**Come l'ho verificato.** Ho costruito le colonne con il codice e le ho contate:

| | PM10 | PM2.5 | NO₂ |
| --- | --- | --- | --- |
| Baseline + winter baseline | 91 + 91 | 56 + 56 | 88 + 88 |
| Meteo (8 ricostruite, 4 misurate, 1 con l'altitudine) | 13 | 13 | 13 |
| Calendario (3 stagioni, riscaldamento, domenica o festa, sabato) | 6 | 6 | 6 |
| Scuole chiuse e 1° gennaio | 4 | 4 | 4 |
| Giorni passati | 8 | 16 | 16 |
| Sciopero, trend, periodo COVID, *b* | 4 | 4 | 4 |
| *σ* | 2 | 2 | 2 |
| **Totale parametri** | **219** | **157** | **221** |
| Righe | 102.256 | 55.581 | 101.379 |
| Stazioni | 83 | 50 | 88 |

**Correzione minima.** Aggiornare le tre righe della tabella e aggiungere una
frase sul meteo misurato. Nessuna decisione.

### A5. Per consegnare mancano la miniatura, il video e un modo per fare il PDF

Questo punto non riguarda *b*, ma può bloccare la consegna di stasera.

**Dove:** `README.md`, "What you submit"; `video/VIDEO-SCRIPT.md`. In
`AI-NOTES.md` e nel piano, miniatura e video non sono mai nominati.

| Cosa | Stato |
| --- | --- |
| Miniatura 16:9, almeno 640 × 360 ("every project needs one") | Manca: c'è solo il modello del corso |
| Video di 60 secondi al massimo, MP4, WebM o MOV, fino a 250 MB | Manca. Chi ha meno di 18 anni non deve farlo |
| PDF di due pagine al massimo, 11 pt o più | Manca. Sul Mac non c'è un LaTeX funzionante: `/Library/TeX` è rimasta vuota |
| Testo sull'uso dell'AI: quali strumenti, per cosa, cosa è tuo | Manca: `AI-NOTES.md` ha circa 21.700 parole, serve un riassunto breve |
| Link a GitHub nel PDF | 6 commit non sono ancora su GitHub. Non ho controllato se il progetto è pubblico |
| Sito in `app/` | Non serve. `node tools/check.mjs` passa, ma sull'esempio del corso |

**Decisione dello studente, per il PDF:** (a) Overleaf, niente da installare,
consigliata per stasera; (b) installare Tectonic.

## B. Da correggere o da dichiarare

### B1. Il 6 gennaio 2023 in Piemonte non è contato nelle vacanze di Natale

**Dove:** `analysis/school-holidays.csv:7`, contro la regola di
`analysis/model/columns.md:162` ("every day... Sundays and holidays too").

**Cosa non va.** La delibera scrive "24 dicembre 2022 – 5 gennaio 2023", perché
il 6 è già festa nazionale. Negli altri anni il 6 gennaio c'è. Manca quindi un
giorno, in 31 righe di PM10, 19 di PM2.5 e 28 di NO₂, tutte senza
provvedimenti. Quel giorno è comunque contato come festa.

**Quanto conta.** Quasi niente: se le vacanze cambiano l'inquinamento del 10%,
*b* si sposta di circa 0,01 punti. L'ho calcolato senza leggere l'inquinamento
del giorno.

**Decisione dello studente, prima di aprire *b*:** (a) lasciare tutto com'è e
scriverlo nelle note, consigliata; (b) correggere e rifare la stima: per la
regola già decisa, il PDF dovrebbe allora riportare le due stime.

### B2. Il piano non entra in due pagine

**Dove:** `analysis/model/writeup.md`.

A 11 pt, con due figure affiancate, restano circa 1.150-1.300 parole. Il piano
ne chiede circa 1.600. È una stima fatta contando righe e parole: senza LaTeX
non ho potuto impaginare.

**Cosa tagliare, in quest'ordine** (tutto resta su GitHub):

1. gli intervalli con finestre di 7, 14 e 28 giorni;
2. la soglia di 0,37;
3. la riga sulle reti neurali;
4. i controlli "solo meteo ricostruito" e "solo giorni con tutto il meteo
   misurato";
5. la calibrazione divisa fra ottobre-marzo e aprile-settembre;
6. il dettaglio delle cose non fatte: basta una riga;
7. Copernicus, se il file non arriva.

**Al posto di "una riga per controllo"**, una tabellina: *b* prima
dell'allargamento, stesso giorno, quadrati del meteo, giorno prima; una colonna
per inquinante.

**Limiti da tenere:** i provvedimenti seguono una previsione; *b* vale per un
giorno solo e non conta i divieti sempre attivi; i comuni vicini; un
provvedimento dichiarato non è un provvedimento rispettato; solo quattro
inverni, e intervalli forse ancora un po' stretti.

### B3. La definizione di "average gap" non è confermata

**Dove:** `analysis/model/final-test.md:47-54`.

Il piano fa la media semplice dei gruppi: ogni gruppo conta uguale. I file del
corso nominano l'average gap senza definirlo, e nel testo del libro
l'espressione non compare (l'ho cercata). L'altra definizione comune pesa ogni
gruppo per il numero di giorni, e può dare un numero diverso, perché i giorni in
cui il modello è quasi sicuro sono molti (non l'ho misurato).

**Decisione dello studente, prima di aprire il test:** (a) guardare la lezione
sulla calibrazione e usare quella definizione, consigliata; (b) tenere la media
semplice e scrivere la definizione nel PDF, in una riga.

### B4. Nel piano del PDF mancano pezzi chiesti dal modello del corso

**Dove:** `analysis/model/writeup.md:10-42`, contro
`writeup/WRITEUP-TEMPLATE.md`. Vanno aggiunti:

- **la domanda dello studente per prima** ("funzionano, e di quanto?"), poi
  cosa misura *b*: in `MODEL.md` l'ordine è già giusto, qui no;
- a chi interessa la risposta;
- quante righe ha il test e **quando è stato aperto**;
- accanto al test: la regola cambiata in Piemonte il 2025-09-26, i dati del 2026
  non ancora verificati, i buchi riempiti dalle due agenzie;
- "cosa ti farebbe cambiare idea": per esempio, l'archivio delle previsioni di
  Arpae e Arpa Piemonte;
- le parole del corso: score, parameter, locked test set, average gap,
  calibrated. Per l'intervallo di PM10 prima dell'allargamento si può dire
  "a little overconfident".

Le ipotesi fatte prima di guardare i dati ci sono. Quella sul PM2.5 all'inizio
diceva "a distanza di max 7 giorni" ed è stata cambiata in "un giorno" prima
dei dati: il PDF deve usare la versione finale.

### B5. Se si usa Copernicus, la *b* "con le previsioni" non è quella giusta

**Dove:** `analysis/model/check-forecasts.md:64-70`.

Con verdetto "different" il PDF darebbe due *b*, e il lettore potrebbe prendere
la seconda come la versione corretta. Ho provato su dati SIMULATI (PM2.5, 24
serie) una previsione che vede solo una parte di ciò che manca al modello:

- la *b* principale sbagliava di 3-6 punti, quella con le previsioni ancora di
  2-5;
- il programma non ha mai detto "close" per errore: 21 volte "cannot tell",
  3 volte "different".

**Correzione minima.** Aggiungere: "the second number is not a corrected
answer: the forecast can remove only part of the problem".

### B6. `SOURCES.md` è rimasto indietro su Copernicus

**Dove:** `SOURCES.md:105-111`.

Dice che sono arrivati due file su quattro: sono tre (previsioni fatte dal
2022-06-30 al 2025-06-29). Se il controllo si fa, i dati vanno nella tabella
"Used"; se non si fa, basta dire che sono stati scaricati e non usati.

Tre fonti non hanno una licenza scritta sul loro sito, e il file lo dice già:
il portale Aria del Piemonte (`:36`), gli scioperi (`:44`) e l'archivio di
Arpae. Il PDF deve riportare i crediti richiesti da EEA, Arpa Piemonte, Arpae,
Open-Meteo, Copernicus e ISTAT.

## C. Piccole cose

1. **Cali che i dati possono vedere (7%, 8% e 3%).** I conti tornano, ma
   vengono dai provvedimenti finti, che coprono solo il 66-70% delle righe di
   quelli veri. Con rumore SIMULATO, la stima con i provvedimenti veri è più
   precisa del 4-13%. La parola "about" basta.
2. **`uncertainty.md:117` e `:232`** dicono ancora che PM10 usa finestre di 56
   giorni. Ora sono 14: è scritto più sotto, ma qui confonde.
3. **`data.md:205-209`** elenca come "da controllare" cose già fatte.
4. **`results.py:243`**: il commento dice che le due tabelle differiscono solo
   nelle righe toccate dalla soglia. Cambiano anche i giorni passati di altre
   righe. Il conteggio è giusto.
5. **`code-and-results.md`**: nella tabella dei file mancano `table.py`,
   `download.py` e i due test con i provvedimenti finti.
6. **`writeup.md:21`, "rule out":** con un intervallo al 95% è più prudente
   "make unlikely".

## Controllato e trovato giusto

**La prima stima e il modello**

- `main_model.py`, `uncertainty.py`, `results.py`, i due file dei test finti, la
  gara e il calendario scolastico sono identici a quelli del commit `1c135bf`.
- Ho ricostruito la tabella di addestramento da zero, con il codice di oggi: le
  due tabelle sono **identiche byte per byte** a quelle usate dalla stima.
- Ho riscritto da capo modello e bootstrap e li ho provati su inquinamento
  SIMULATO: stessa *b* (−0,023298) e stesse *σ*. L'incertezza è quasi uguale
  (0,0074 contro 0,0077, con sole 60 copie mie).
- Gli allargamenti tornano: 1,075, 1,081 e 1,006. Tornano anche i conteggi
  (136, 138 e 140 su 150; dopo l'allargamento 139, 139 e 140) e quelli del
  giorno prima (137, 138 e 142).
- Le date scolastiche del Piemonte 2021-24 corrispondono alle tre delibere, a
  parte B1.

**I controlli**

- *Quadrati del meteo:* il codice fa ciò che dice il piano, e una prova breve su
  dati SIMULATI passa (6 casi su 6).
- *Copernicus:* i tre file non hanno buchi né valori mancanti. Ogni previsione è
  quella fatta alle 00:00 GMT del giorno prima, con 8 ore, dalle 00 alle 21. Le
  90 stazioni cadono in 34 celle, al massimo 9 in una, nessuna sul bordo. Le
  unità (kg/m³, kg/kg) non contano, perché nel logaritmo diventano una costante.
  Il giorno è spostato di un'ora rispetto al nostro (GMT contro UTC+1): poco
  importante. Le date dei tre cambi di sistema sono giuste.

**Le fonti**

- I provvedimenti partono da una previsione in tutte e due le regioni: l'ho
  letto nella procedura di Arpae, nell'allegato 1 della D.D. 96/2021 e nella
  D.D. 706/2025. La regola è in tutti i 330 bollettini.
- Sono giusti l'errore delle previsioni di Arpae (0,62, 0,65 e 0,80), i 14
  giorni di misurazioni, il 43% e 23% del Piemonte e il cambio del 2025-09-26.
- I limiti giornalieri dal 2030 (PM10 45, PM2.5 25, NO₂ 50) sono quelli della
  direttiva 2024/2881.

**La divisione di `MODEL.md`**

- Su 230 paragrafi, 226 sono identici e 4 cambiano solo nei rimandi. Tutti i
  link funzionano e ogni sezione citata dal codice si trova.

## Non controllato

- La *b* vera e tutto l'anno di test.
- Se la condizione è vera: senza le previsioni delle due agenzie non si può
  sapere.
- Il testo della D.G.R. 33/2021 dell'Emilia-Romagna, che non si trova.
- Il calendario scolastico dell'Emilia-Romagna e quello del Piemonte 2024-25 su
  atti ufficiali: ho riletto solo le tre delibere del Piemonte.
- I valori guida dell'OMS alla fonte.
- I test lunghi: non li ho rifatti.
- Il modulo di consegna del corso: potrebbe chiedere altro oltre al `README.md`.

## Ordine consigliato per oggi

1. Decidere A1, A2, A3 e B1 e scriverlo nel piano, con la data, prima di aprire
   *b*.
2. Aprire *b*.
3. Controllare la definizione di average gap (B3) e aspettare l'audit dell'anno
   di test, poi aprire il test.
4. Scrivere il PDF con la tabella di A4 e i tagli di B2.
5. Fare miniatura, video e testo sull'uso dell'AI.
