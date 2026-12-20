# Controllo dei dati dell'anno di test e del codice del test finale

20 dicembre 2026, commit `9ad9e7d`. Controllo in sola lettura, fatto da una chat
diversa da quella che ha scritto il codice. Il test è ancora chiuso: nessun
valore di inquinamento tra il 1° luglio 2025 e il 30 giugno 2026 è stato
stampato, riassunto o confrontato (solo conteggi, date e codici). Il file con la
prima *b* non è stato aperto. Dove serviva l'inquinamento, è SIMULATO.

## In breve

- **Niente di quello che ho trovato rende il test non valido.** Non ho trovato
  fughe di dati dall'anno di test ai parametri. Punteggio, probabilità e distanza
  media (*average gap*) sono calcolati bene.
- **Due cose vanno sistemate o decise prima di aprire (A)**, perché dopo non si
  può più: il programma controlla il modello *dopo* aver letto l'anno di test, e
  all'NO₂ dell'Emilia-Romagna mancano 10 giorni interi che si possono riempire.
- **Quattro cose vanno corrette o scritte nel PDF (B)**, sei sono piccole (C).

## A. Da sistemare o decidere prima di aprire

### A1. `run` legge l'anno di test e solo dopo controlla se il modello è quello giusto

**Che cosa non va.** In `analysis/final_test.py:125` il programma legge
l'inquinamento vero del 2025-26. Solo alle righe 136-137 controlla che i due σ e
il numero di righe dell'addestramento siano quelli della prima analisi salvata.
Se il controllo non torna, si ferma: il test è stato letto, ma non c'è nessun
risultato salvato e `locked-test-set.json` dice ancora `"opened": false`. Un
secondo `run` partirebbe senza chiedere un motivo.

C'è anche un caso in cui si fermerebbe **sempre**. La riga 124 prende la prima
analisi *più vecchia*. Se stasera si trova un errore nel modello principale e si
rifà l'analisi, il confronto resta con quella vecchia.

**Come l'ho verificato.** Ho eseguito `run()` dall'inizio alla fine su
inquinamento SIMULATO, in una copia delle cartelle:

| Prova | Risultato |
| --- | --- |
| Tutto a posto | salva il file, scrive la data in `"opened"`, un secondo `run` chiede il motivo |
| Un σ diverso di 0,001 | `AssertionError`, nessun file salvato, `"opened": false`, un secondo `run` non chiede niente |

**Quanto è probabile oggi.** Poco. `table.parquet` e `measured-weather.parquet`
sono più vecchi della prima analisi, e `main_model.py`, `results.py` e
`contest.json` non sono cambiati dal suo commit (`1c135bf`). Anche la tolleranza
sugli arrotondamenti è giusta. Non ho potuto confrontare i numeri salvati, perché
quel file non si può aprire. Se si ferma, non stampa nessun risultato: riprovare
sarebbe onesto, ma andrebbe scritto.

**Correzione più piccola.**
1. Prima della riga 125, calcolare i due σ sulle sole righe di addestramento,
   confrontarli con la prima analisi (insieme al numero di righe) e fermarsi lì se
   non tornano.
2. Scrivere la data in `"opened"` *prima* di leggere l'anno di test, così
   un'apertura interrotta lascia traccia.
3. Se stasera si rifà l'analisi, confrontare con quella nuova.

### A2. All'NO₂ dell'Emilia-Romagna mancano 10 giorni interi: 1.434 righe

**Che cosa non va.** Nei file dell'EEA non verificati, il 7, 8, 9 e 24 febbraio e
dal 2 al 7 aprile 2026 nessuna stazione dell'Emilia-Romagna ha le 18 ore
necessarie. Per il Piemonte questi buchi sono stati riempiti con i dati di Arpa
Piemonte. Per l'Emilia-Romagna no: `analysis/download.py:398` chiede ad Arpae
l'NO₂ di **una sola stazione** (Parco Bertozzi). Ogni giorno mancante toglie anche
le righe dei giorni dopo, perché il modello usa i 7 giorni precedenti.

`analysis/model/final-test.md:109-113` dice che mancano solo "single days": non è
esatto.

**Quanto pesa** (contando solo date e stazioni):

| NO₂ | Righe |
| --- | --- |
| Adesso nel test | 24.223 |
| Perse per questi 10 giorni | 1.434 (577 a febbraio, 129 a marzo, 728 ad aprile) |
| Di queste, con un provvedimento attivo | 228 (oggi in Emilia-Romagna sono 1.139) |

Il test resta valido anche senza queste righe: mancano per un guasto dei file, non
per quanto era inquinata l'aria. Però dopo l'apertura non si possono più aggiungere.

**Correzione più piccola.** In `arpae_air()` chiedere l'NO₂ di tutte le stazioni
per quei 10 giorni (al massimo 4 giorni per richiesta: il limite è 5.000 righe).
Il resto è già pronto: `agency-sensors.csv` ha già le stazioni per l'NO₂. Prima va
controllato se Arpae scrive l'inizio o la fine dell'ora (vedi C1), su pochi giorni
di luglio e novembre 2026. **In alternativa:** non riempirli, e scrivere nel PDF e
in `final-test.md` che mancano.

## B. Da correggere, oppure da scrivere nel PDF

### B1. Baceno (PM10): non è dimostrato che lo strumento sia quello dell'addestramento

**Che cosa non va.** Da ottobre 2025 il PM10 di Baceno - Alpe Devero (`IT1961A`)
viene tutto da Arpa Piemonte, canale `PM10_B`, con la *baseline* del vecchio
strumento. Ma la storia del canale ha un buco di oltre un anno:

- le due fonti sono state confrontate solo su 97 giorni, da gennaio ad aprile 2024;
- l'ultimo valore del vecchio strumento all'EEA è di maggio 2024;
- da settembre a dicembre 2024 e da marzo a giugno 2025 il canale è vuoto anche
  all'agenzia, e riparte il 4 luglio 2025;
- a luglio e novembre 2026 l'EEA non ha dati validi per confrontarlo.

Può essere uno strumento nuovo con lo stesso nome di canale. È un sospetto, non
una certezza. Ma la regola del progetto chiede uno strumento *dell'addestramento*,
e qui la prova manca. È l'unico caso tra gli strumenti riconosciuti confrontando i
valori: per gli altri usati per riempire, il confronto regge anche nel 2025 o dopo
l'anno di test.

**Righe toccate:** 194 di PM10 (0,8%) e 202 di NO₂ della stessa stazione, che usano
quel PM10 come giorni precedenti. I provvedimenti non c'entrano: a Baceno *P* è
sempre 0.

**Correzione più piccola.** Togliere da `analysis/agency-sensors.csv` la riga
`PM10,IT1961A,...,PM10_B` (si perdono quelle righe), oppure tenerla e scrivere il
dubbio in `final-test.md`.

### B2. Le polveri sono numeri interi, e questo sposta un po' la calibrazione

**Che cosa non va.** I valori di PM10 e PM2.5 sono arrotondati all'unità in tutta
l'Emilia-Romagna e in quasi tutto il Piemonte (nell'addestramento 78 stazioni su 83
per il PM10, 45 su 50 per il PM2.5). "Sopra 15" vuol dire quindi "da 15,5 in su".
Il modello invece calcola la probabilità di superare 15,0
(`analysis/final_test.py:61` e `:108`). Così anche un modello perfetto sembra
prevedere troppi superamenti.

**Quanto pesa** (inquinamento SIMULATO da un modello perfetto, media di 6 prove):

| Soglia | Distanza media senza arrotondamento | Come fa il codice | Con la soglia a +0,5 |
| --- | --- | --- | --- |
| PM10 sopra 50 | 0,011 | 0,014 | 0,013 |
| PM10 sopra 45 | 0,012 | 0,015 | 0,011 |
| PM2.5 sopra 25 | 0,016 | 0,022 | 0,014 |
| PM2.5 sopra 15 | 0,011 | **0,023** | 0,009 |

**Correzione più piccola.** Per gli strumenti con valori interi, calcolare la
probabilità con la soglia + 0,5. È una scelta dello studente, da fare prima di
aprire. Oppure una frase nel PDF: "i valori sono arrotondati all'unità, e questo da
solo può aggiungere circa 0,01 alla distanza media del PM2.5".

### B3. Come leggere la distanza media: lo 0,02 delle prove è troppo ottimista

Tre cose da sapere prima di scrivere il numero nel PDF.

1. **Gli errori delle stazioni vanno insieme.** `final-test.md` dice che con un
   modello giusto la distanza media è al massimo 0,02. Ma quella prova dà a ogni
   stazione un errore indipendente. Nell'addestramento, nello stesso giorno e nella
   stessa regione, gli errori si somigliano (correlazione 0,44 per il PM10, 0,43
   per il PM2.5, 0,16 per l'NO₂). Tenendone conto, un modello **perfetto** dà:

   | Soglia | Distanza media tipica | In 95 prove su 100 sta sotto |
   | --- | --- | --- |
   | PM10 sopra 50 | 0,027 | 0,044 |
   | PM10 sopra 45 | 0,025 | 0,043 |
   | PM2.5 sopra 25 | 0,020 | 0,029 |
   | PM2.5 sopra 15 | 0,014 | 0,020 |
   | NO₂ sopra 50 | 0,018 | 0,029 |
   | NO₂ sopra 25 | 0,011 | 0,019 |

   Quindi 0,04 per il PM10 sopra 50 non basta per dire che il modello è calibrato
   male. (40 prove simulate per soglia, sulle righe del 2024-25.)

2. **Da aprile a settembre resta spesso un solo gruppo.** Per PM10 sopra 50 e NO₂
   sopra 50 quasi tutte le probabilità sono vicine a zero: i gruppi si uniscono in
   uno, e il numero viene 0,000 quasi per forza. Non è una prova di calibrazione:
   accanto al numero va scritto quanti gruppi ci sono (il file salvato li ha).

3. **La definizione non è nel libro del corso.** Ho cercato nel libro: "average
   gap" non compare, e "calibration" c'è solo per l'equità degli algoritmi. Le
   lezioni non sono nel progetto, quindi non le ho potute controllare. Il PDF deve
   spiegare in una riga come è calcolata.

### B4. Dal 29 marzo 2026 le ore dell'EEA sono spostate di un'ora

**Che cosa non va.** Nel progetto un giorno va da mezzanotte a mezzanotte in ora
solare. I file *non verificati* dell'EEA, quando c'è l'ora legale, segnano le ore
un'ora più tardi. Il giorno viene quindi tagliato un'ora prima. La frase di
`analysis/model/data.md:26` ("no hour is missing when the clocks change") vale per
l'addestramento, non per questi file.

**Come l'ho verificato.** Ho confrontato le ore di NO₂ del Piemonte con quelle
dell'agenzia, fuori dall'anno di test:

| Periodo | Ore uguali così come sono | Ore uguali spostando l'EEA di un'ora indietro |
| --- | --- | --- |
| Marzo-giugno 2025 (addestramento) | 97% | 25% |
| Luglio 2026 | **23%** | **95%** |
| Novembre 2026 | 95% | 21% |

Inoltre il 29 marzo 2026 all'EEA mancano 2 o 3 ore, mentre all'agenzia non ne
manca nessuna. Per l'Emilia-Romagna ho solo questo secondo indizio.

**Quanto pesa.** Circa 7.400 giorni-stazione di NO₂ e 1.200 di polveri (solo
Piemonte). L'effetto è minuscolo: a luglio 2026 la media del giorno cambia di
0,010-0,013 in log₁₀, contro un σ di 0,095. Sul punteggio dell'NO₂ vale al massimo
circa 0,001.

**Correzione più piccola.** Una riga in `final-test.md`. Non consiglio di cambiare
il codice stasera per questo.

## C. Piccole

1. **NO₂ di Parco Bertozzi** (`IT2209A`, 180 giorni da Arpae). Per le polveri
   Arpae scrive la *fine* del giorno. Per le ore dell'NO₂ il codice presume
   l'*inizio* (`analysis/agency_air.py:53-56`), ma nessuno l'ha controllato. Se è
   la fine, il giorno è spostato di un'ora, con un effetto piccolo come in B4.
2. **Pochi valori non validati.** Nel 2026, in Piemonte, 27 giorni-stazione di
   PM10, 17 di PM2.5 e 12 di NO₂ vengono dall'EEA ma non hanno un valore validato
   da Arpa Piemonte. Sono meno dell'1%.
3. **I rapporti non salvati bloccano `run`.** Finché questo file e quello
   dell'altro controllo non sono in un commit, `run` si ferma *prima* di aprire
   (`analysis/results.py`, `code_version`). È un blocco sicuro: basta saperlo.
4. **Alcune stazioni meteo dell'Emilia-Romagna sono cambiate un po'.** Nel 2025-26
   misurano in media 0,5 km/h di vento in meno e 2,9 punti di umidità in più del
   solito. Le previsioni si spostano in media di meno di 0,006 in log₁₀, e di 0,022
   nella stazione peggiore. Nessuna correzione.
5. **Sei strumenti partiti nel 2025** hanno una baseline imparata da pochi giorni.
   Il caso più debole è il PM2.5 di Alessandria - Volta, con 11 righe nei mesi
   caldi. Segue la regola del piano. Nessuna correzione.
6. **Scioperi:** il 28 novembre 2025 lo sciopero 373651 vale 18,59 ore invece di
   18. Non cambia niente, perché quel giorno c'è uno sciopero generale di 24 ore.

## Che cosa ho controllato e trovato giusto

**Nessuna fuga di dati**
- Le colonne del modello sono le stesse, nello stesso ordine, con o senza l'anno
  di test. Nessuna colonna serve solo nel test.
- Cambiando l'inquinamento dell'anno di test, le previsioni non si muovono
  (`simulate`: 2 × 10⁻¹³).
- Baseline, strumenti, coppie di stazioni meteo e vincitori del contest vengono
  solo dagli anni di addestramento. I sensori sono stati riconosciuti su giorni di
  addestramento e su luglio e novembre 2026.
- Al confine del 30 giugno 2025, i valori dal 17 al 30 giugno sono identici nei due
  download (1.085 di PM10, 664 di PM2.5, 1.125 di NO₂).
- `rehearse` ricostruisce il 2024-25 con le stesse righe e le stesse colonne.

**Buchi riempiti**
- Nell'addestramento, quando Arpa Piemonte ha un valore validato ce l'ha sempre
  anche l'EEA: 13.127 giorni su 13.127 per il PM10, 8.127 su 8.127 per il PM2.5,
  13.777 su 13.777 per l'NO₂. Quindi si riempie con valori che l'addestramento
  avrebbe tenuto.
- Nei 929 giorni che l'EEA segna "non valido" e che vengono riempiti, l'EEA non ha
  un numero vero ma un segnaposto: non si scavalca nessuna misura scartata.
- Arpae e il giorno delle polveri: 2.376 valori uguali su 2.376, quindi lo
  spostamento di un giorno e l'arrotondamento sono giusti.
- I 19 giorni in cui l'EEA ha un numero negativo e Arpae dà un valore: a luglio e
  novembre 2026, in casi così, Arpae scrive 0. Va bene.
- Torino Lingotto, Torino Rubino, Casale, Biella, le due stazioni di Novara e le due
  di Alessandria usano la baseline dello strumento giusto. La regola "lo strumento
  più nuovo vale per tutto il mese" toglie i doppioni, e non ne resta nessuno.

**Provvedimenti 2025-26**
- *Emilia-Romagna:* ho riletto i 77 bollettini e il risultato è identico. Nessun
  giorno con due bollettini in disaccordo. Manca solo il 1° ottobre 2025. Il
  bollettino non letto (29 dicembre) non ha le date ma è tutto verde, e i suoi
  giorni sono coperti da altri due.
- *Piemonte:* 213 giorni su 213, nessun buco, stessi comuni, stesse zone e stessi
  livelli (0, 1, 2) degli altri anni. La regola nuova cambia quando si accende il
  semaforo, non come si legge il record. Nella zona IT0119 i giorni attivi passano
  da 4-16 l'anno a 39: conviene dirlo accanto al punteggio.

**Scioperi.** Ho riletto i 72 scioperi e le loro note. **Non ne classificherei
nessuno in modo diverso.** I giorni e le ore nella tabella tornano.

**Meteo e calendari.** Unità, coordinate, altitudini e fuso orario sono uguali
all'addestramento. Ci sono tutte le ore, senza buchi, e le 2.160 ore del 30 giugno
2025 sono identiche nei due file. Non serve riempire lo strato limite con
Copernicus. I calendari scolastici 2025-26 corrispondono alla delibera del Piemonte
e alla pagina della Regione Emilia-Romagna.

**Punteggio e calibrazione.** Ho rifatto con un altro programma la formula in log₁₀
e la probabilità di superare la soglia, e su 50 casi simulati i gruppi e la distanza
media: stessi numeri. Il modello di riferimento ha le colonne scritte nel piano.
Niente stampa risultati prima del salvataggio, e i dati salvati bastano per la
figura della calibrazione.

## Che cosa non ho potuto controllare

- Se i σ e le righe della prima analisi salvata tornano con quelli di oggi: il file
  non si può aprire. Lo farebbe la correzione di A1.
- Se il PM2.5 dell'Emilia-Romagna viene dallo strumento dell'addestramento: in quei
  mesi l'EEA non lo ha quasi mai, e il legame è il numero ufficiale della stazione.
  Per 5 stazioni su 24 (`IT1915A`, `IT1919A`, `IT1924A`, `IT1927A`, `IT2209A`) quel
  numero non è stato verificato nemmeno sul PM10.
- Se il calendario degli scioperi scaricato è completo: ho riletto solo le pagine
  già scaricate.
- La definizione di "average gap" data a lezione.

## Si può aprire il test?

**Sì, dopo aver sistemato A1 e deciso A2.** A1 sono poche righe di codice. Per A2
bastano uno scaricamento di 10 giorni oppure una frase nel PDF. Conviene decidere
prima di aprire anche B1 e B2, perché cambiano le righe e la calibrazione. Dopo ogni
modifica: `rehearse`, `simulate`, commit, e solo allora `run`.
