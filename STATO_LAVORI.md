# Stato dei lavori

Fotografia aggiornata a mano a ogni cambio importante. I dettagli e i numeri sono nel `QUADERNO.md`.

## Numeri degli esperimenti (4/10, notte)

La ricerca ha esaurito i suoi numeri (e307–e399). Gli esperimenti dal 400 in su sono dell'altra chat (indicazione di
Davide, 4/10 notte). **Dal 4/10 la ricerca usa la serie e3a01, e3a02, … e3a99, poi e3b01, …** (esegui.py la accetta,
come per e300b). Nessun esperimento di ricerca usa numeri da 400 in su.

## Paper "Voynich e IA" (18/11) — passato a una chat nuova il 20/11

- Decisione di Davide del 18/11: nuovo paper su Voynich e IA; tema preciso ancora aperto.
- 20/11: il filone passa a una chat nuova con la sua cartella di progetto fuori dal repo (regole, diario `JOURNAL.md`,
  messaggio di passaggio); `paper_ia/DIARIO.md` è chiuso. Gli esperimenti restano in questo repo.
- Esperimenti numerati da 1 (Davide): IA1 giudice neurale, IA2 parole mai viste, IA3 quanto contesto serve, IA4
  cervello di una lingua, IA5 reti più grandi, IA6 traduzioni dei grandi modelli, IA7 Voynich ricreato da un'IA
  locale (idea di Davide, con e senza messaggio). Codici `ia01`–`ia07`. Preparati, rivisti da tre revisori e
  corretti; preregistrazioni e codice **non ancora committati né lanciati** (Davide: aspettare).
- 20/11: **IA1 fatto** (Davide: prima solo IA1). Giudice A "sorpresa" AUC 0,751 contro il v21 (paper 0,55–0,60):
  la rete vede picchi di sorpresa e inizi di parola che i giudici del paper non vedevano. Giudice B non valido (C+
  0,819). Messaggio: nessuna traccia (0,518). Commit 599b225, voce nel QUADERNO.
  Verifica dopo la corsa: 0,752 dentro piega, il caso al massimo 0,626 (46cc0a7).
- 20/11: **IA2 fatto** (uno alla volta, Davide). R_rel del Voynich 0,997: una parola mai vista costa come una vista,
  come nei generatori (solo regole); la rete inventa parole vere del manoscritto (Q 0,081 contro 0,003–0,034 delle
  lingue). Naibbe uguale (0,990): non esclude un significato. Commit 638485c.
- IA7 aggiornato col giudice A (decisione di Davide), non committato; IA8 "perché la rete vede il v21" in
  preparazione. IA3–IA7 fermi: si va uno alla volta.
- 20/11: **IA8 fatto** (perché la rete vede il v21): parole inventate peggio (non di più) e scelta della parola
  successiva meno legata; il contatto ultimo→primo glifo è copiato.
- 20/11: **IA3 fatto**: al Voynich bastano 2–3 segni di contesto (k90 2,3, lingue 4–54), la riga sopra non aiuta (GR
  0,029), i pezzi ripetuti a distanza aiutano poco (GL 0,049, minimo delle lingue; Timm e Schinner 0,154). In preparazione
  IA9 (dove sta la sintassi, grammatica o copia) e IA10 (famiglie di parole); IA11 (rifarlo) dopo.
- 20/11: **IA9 e IA10 fatti.** Sintassi del Voynich = regole locali + eco della pagina (quota di copia 0,70, un quarto
  locale, un ottavo di Timm e Schinner) + grammatica debole di famiglie (g 0,041, più netta nella lingua B). Il v21 ha
  metà dell'eco (mai locale) e segue l'ordine delle famiglie vere al 59%.
- 20/11: **IA7 fatto.** Il Voynich della rete è più lontano dal vero del v21 per i giudici del paper (0,79 e 0,86: pagine
  "medie", senza vocabolario proprio), più vicino per il giudice A (0,675 contro 0,746, non conclusivo: giudice amico);
  messaggio quattro volte più grande del v21, nessuna traccia, nessuna copia. Vetrina: 0 righe copiate, 4 pagine in
  immagine in `dati/cache/ia07_vetrina/pagine/` (pubblicazione da decidere con Davide).
- 20/11: **IA11 fatto: la prova del nove non riesce.** I ritocchi al v21 (eco, ordine delle famiglie) lo rendono più
  riconoscibile (A 0,806, K 0,803, paper in salita); manipolazione non riuscita (eco non locale, ordine che rompe il
  contatto fra parole): "non leggibile". I tre strati vanno costruiti dentro il generatore, non aggiunti dopo.
  (Seguono gli esiti della notte 20–21/11, notte autonoma su indicazione di Davide.)
- 21/11: **IA5** le letture di e3c95 reggono con tutte le reti e col transformer. **IA4** il cervello giusto riconosce i
  cifrati semplici (13/13); sul Voynich nessuna lingua aiuta in modo distinto (non leggibile). **IA13** la rete usa la parola
  prima (68%) e le sue ultime due lettere; bordi della riga con regole loro, mancati dal v21. **IA12** mani 2 e 3 (B)
  indistinguibili sulla rete. **IA15** quasi tutto non leggibile; **IA15b** eco mista (tema di pagina + eco locale di
  varianti), uguale nel v21; nessuna continuità fra pagine. **IA14** nessun procedimento semplice si avvicina; **IA19** le
  combinazioni avvicinano (verboso + eco raggiunge ρ) ma restano lontane, k90 mai. **IA16** l'imitatore con memoria della
  pagina impara il vocabolario della pagina ma i giudici lo riconoscono più del v21 (contatto indebolito).
- 21/11 mattina: **IA18** cancello non passato (vantaggio del preaddestramento generico: aiuta anche il testo
  rimescolato), Voynich non eseguito. **IA17** l'imitatore usa le parole simili già scritte (soprattutto varianti a una
  lettera) e la sua memoria utile sta nella riga sopra; mappe di attenzione senza eco (con riserva: sensibilità non provata).
  IA6 in standby (accesso del programma claude al PC).
  Mandato per la chat del v22 in `ClaudeTower/voynich-ia/MANDATO_V22.md` (da aprire da Davide al PC).
- 21/11 pomeriggio: **IA20** l'imitatore a gradini non batte il v21 (migliore M5: 0,78/0,80/K 0,80); l'ingrediente
  "copia e ritocca" porta l'eco (anche troppa) ma ogni ingrediente con eco rompe contatto e ordine delle famiglie; mai al
  vero il vocabolario della pagina (G9) e la forma delle parole inventate. **IA21** l'allievo inganna il suo
  esaminatore (0,93 -> 0,60) ma non i giudici tenuti da parte, e perde l'eco della pagina; meglio del cieco; controllo
  positivo non riuscito (latino e locale al soffitto, sintetico 0,027 su 0,03): lettura con riserva.
- 21/11 sera: **IA22** nessun imitatore con eco e legame tutti al vero; E2 (copia pesata dal contatto) tiene copia netta,
  contatto e D, ma l'eco di tutti e' troppo locale (Lambda 0,36-0,41 contro 0,21); G9 e forma mai al vero; nel Voynich le
  varianti d'eco non cambiano l'inizio per agganciarsi alla parola prima (fase 0: regola assente).
- 22/11 notte: **IA23** riprendere da tutta la pagina porta Lambda al vero (P2) o il tema di pagina (P1, P3), ma la copia
  supera il vero e il contatto si rompe; nessuno con eco, legame e G9 insieme; K riconosce i P piu' degli E.
- 22/11 mattina: **IA24** nessun imitatore porta al vero la forma delle parole nuove (migliore W1 3,67, vero 3,48); le
  parole nuove vere non sono piu' ritocchi del lessico di quelle della rete; lo scarto sta nel secondo e terzo glifo; W1 fa
  scendere solo K (0,664: giudice amico).
- 22/11 pomeriggio: **IA25** (verifiche della revisione esterna): scarto di forma delle parole nuove = effetto della
  temperatura 1; Naibbe vero (anche con eco) raggiunge k90, distanza dominata da Lambda (correzione di ia14/ia19); k90 regge
  a tutte le trascrizioni, copia/Lambda/contatto no con Claston; vero contro vero: 34 verdetti 'al vero' di ia20-ia24
  diventano si'; parte sulla sezione non leggibile. In corso IA26 e IA28; in coda IA27, IA30, poi IA29, IA31.
- 22/11 pomeriggio: **IA28** nessuna famiglia di procedimenti compatibile; il Naibbe vero ha bisogno dell'eco e con l'eco
  porta al vero il 76% delle misure tenute fuori (non eco, copia, famiglie); giudici del paper li vedono tutti (AUC 1).
- 22/11 pomeriggio: **IA27** modello a cinque sorgenti peggio delle reti di 0,13-0,15 bit/segno; sorgenti: sezione 40%,
  inventate 28%, lessico 22%, ricopiate al piu' 8-11%; contatto e sezione contano piu' della ricopiatura; si ricopiano parole
  frequenti, appena scritte o circa nella stessa posizione della riga sopra; libri del modello riconosciuti da tutti.
- 22/11 pomeriggio: **IA29** lettura preregistrata 'legame presente' fra disegni e vocabolario (r 0,045, doppio di un
  erbario vero), ma fragile: cornice vuota p 0,063, immagini IIIF non significative, erbario da solo no: dipendenza residua
  di origine non stabilita, non contenuto.
- 22/11 sera: **IA30** negli imitatori il contatto passa dalle ultime due lettere (circa 80%), l'eco da quali parole sono
  nella riga sopra; negativo 'senza regola' non riuscito (sensibilita' generica). **IA31** la macchina minima delle parole del
  Voynich ha 16-24 stati, come lingue e cifrari; le caselle non bastano. In corso: IA26 (mondi tec e calibrato, poi sintesi).
- 23/11 notte: **IA26** righello: v21 il piu' vicino per tutti i giudici, anche nuovi (distanza 1,90; imitatori 2,6-3,4;
  cifrari e lingue oltre 5); imitatori lontani sui processi noti quanto sul Voynich: limite degli imitatori. Lettura formale non
  valida (positivo markov2). In preparazione **IA32**: un'IA che si allena a prove ed errori finche' non rifa' il Voynich.
- 23/11 mattina: **IA32** l'IA che si allena a prove ed errori non riesce, ma sul giudice nuovo N arriva al livello del v21
  (0,608 contro 0,599); fuori parole nuove, copia, G9, Lambda, D; controllo positivo (markov2) non riuscito.
- 23/11: **IA33 finita**: oracolo irraggiungibile con un solo libro (con 4× testo sì); controllo positivo riuscito; sul Voynich giudici al livello dell'oracolo (b 0,564), fuori Λ, bordi di fine, k90: non riuscito. Correzione a IA32: giudice b non valido (corretto 0,688).
- 23/11: **IA34 finita**: piano del libro non usato (vocabolario di sezione spento in entrambi i mondi, sul Voynich vince IA33); controllo positivo non riuscito; scarto residuo: vocabolario condiviso fra pagine della stessa sezione, inizio paragrafo.
- 24/11: **IA35 finita**: la rete che sa la sezione predice un po’ meglio ma non impara il vocabolario di sezione (z −5,4); sul Voynich 8 misure tenute fuori su 10 al vero e giudici al livello dell’oracolo, ma controllo positivo non riuscito (esito formale non leggibile).
- 25/11: **IA36 finita**: le guardie nuove scartano il punto patologico di IA35 nel mondo di prova, ma il controllo positivo non riesce (5 su 10); memoria di sezione quasi spenta, `sezione` non migliora (terzo tentativo); sul Voynich 7 su 10, il punto di IA35 rifatto conferma 8 su 10: non riuscito.
- 25/11: **IA37 finita**: frequenze per sezione utili nel mondo di prova (`sezione` da −5,0 a −2,2) ma spente dal ciclo sul Voynich; la rete da sola ha quasi la differenza fra sezioni del vero, le correzioni per i giudici la tagliano del 40%; controllo positivo non riuscito, Voynich 6 su 10: non riuscito.
- 25/11: **IA38 finita**: con la differenza fra sezioni nell’obiettivo il ciclo sul Voynich sceglie di nuovo il punto di IA37; frontiera giudici/sezioni (compromesso sui candidati); controllo positivo non riuscito: non riuscito. **IA39** (rete a premio) in pausa. **IA40** (tavola a dosi forzate) in corsa dalle 21:31. Regola di fine: al massimo due corse lunghe, poi la tabella per il paper; revisione di Fable dopo ogni esperimento.
- 25/11: **IA40 finita** (tavola a dosi forzate): al punto di IA35 con `a_sez` 1 e ripiego K 30 `sezione` −1,2 e giudice b 0,58, 8 delle altre 9 misure al vero (ripetuta con K 100). Nessun compromesso: il freno era l’ottimizzatore. Da confermare con un esame sigillato nuovo.
- 26/11: **IA41 finita** (esame sigillato, 4 divisioni nuove): `sezione` regge su pagine mai viste (−1,5 contro −4,3), il guadagno sul giudice b no (0,663 contro 0,652; v21 0,555); il finto esagera il profilo di sezione. Esito: IA40 legata alla prima divisione per b.
- 26/11: **IA42 finita** (controllo B): sul libro v21 come vero l’imitatore prende lo stesso b che sul Voynich (0,633 contro 0,66; gemelli 0,50): limite del metodo, non del Voynich; resta solo la dispersione fra pagine (−2,2 sul Voynich, −1,3 sul v21). Fine della serie: si scrive la tabella finale.
- 26/11: **Serie IA32-IA42 chiusa** (regola di fine). Tabella finale in `voynich-ia/TABELLA_FINALE.md`: l’IA rifà la pagina (8 misure su 10) e, se insegnato, il vocabolario di sezione; non inganna il giudice su pagine mai viste (b 0,66), ma è un limite del metodo con un libro solo (0,633 su testo a regola nota; copia perfetta 0,653 in IA33). Restano pagine troppo uguali fra loro e il filo fra pagine vicine (non deciso). Il paper si scrive solo quando lo dice Davide.
- 26/11: **Strade di Fable per tentare la decifrazione** (`voynich-ia/PROPOSTE_DECIFRARE_FABLE.md`, scelta di Davide: strade 1 e 2). **IA44 finita**: nessuno dei tre schemi noti (qualità per pagina nell’erbario A, divisioni dei segni, tavole dei gradi di Lilly) c’è nel Voynich, con strumenti che li ritrovano al 100% quando piantati. **IA43 finita** (tetto al messaggio, corsa lunga 1 di 2): nel v21 la batteria vede il 5% di parole estranee, messaggio o no (controllo z uguale); il Voynich esce dalla fascia dei v21 perché il v21 non è il Voynich: nessun indizio di messaggio, tetto non trasferibile. **IA45** (colonne di segni a margine, strada 1 senza IA) in preparazione.
- 27/11: **IA45 finita** (colonne di segni a margine): né elenco convenzionale condiviso né segni d’inizio delle righe accanto; sono del genere che apre le righe; l’anello di f57v ripete una sequenza con passo 16-17. **Rilettura completa di Fable** in corso (`voynich-ia/RILETTURA_FABLE/`).
- 30/11: **Rilettura completa di Fable finita** (`voynich-ia/RILETTURA_FABLE/`: QUADRO, 19 proposte, mandati R1-R6). **IA46** (R1): la riga è quasi un sacco (O/E accanto 0,86-0,91; lingue e scribi misurabili tutti sotto 0,80, mediana 0,09; solo i generatori vicino a 1); **IA47** (R2): le uniche sono la coda della stessa catena, ma più varianti a un segno, più ai bordi, concentrate in alcuni bifogli; **IA48** (R3): la sequenza fra inizi di riga è vera anche contro l’arco. IA49 (R4) e IA50 (R5) in preparazione, poi IA51 (R6, Naibbe da scriba).
- 30/11: **IA49-IA52 finite; fase "tentare la decifrazione e capire il testo" (26-30/11) chiusa.** Tabella in `voynich-ia/TABELLA_FINALE_2.md`. In breve: nessuna decifrazione; nel Voynich la scelta fra forme equivalenti non appartiene alla parola (lo separa da genere, numero di italiano e spagnolo e da ogni variante del Naibbe, non da un’alternanza libera); raccordo con parenti in sanscrito e tagalog; riga quasi un sacco; regola fra inizi di riga; legame disegni-parole non deciso. Prossimo passo solo su decisione di Davide.
- 20/11: **IA6 in standby** finché Davide non fa l'accesso (si fa solo al PC). IA4, IA5, IA7 in corso dalle 13:30.
- **Azione per Davide:** accesso del programma `claude` da riga di comando (`strumenti/Accesso claude.bat`, serve
  all'IA6).

## White paper v2 (8/10) — LEGGERE PRIMA

- **Revisione esterna** della v1 ricevuta e verificata: `white_paper/revisione/` (note del revisore, verifica punto per
  punto, piano `PIANO_V2.md`, scheda tecnica del voynichizzatore, registro completo degli esperimenti).
- **Decisioni di Davide (8/10):**
  - paper centrato sul voynichizzatore (misure → pagella → generatore), generatore in primo piano;
  - Claude non più autore: autore solo Davide, uso dell'IA descritto nel metodo (§4.5), senza frasi su responsabilità;
  - repo da aprire;
  - codice "letto", nessuna dichiarazione in più;
  - solo inglese.
- **Rianalisi fatte (e3c84–e3c92), tutte preregistrate:**
  - confronti per lingua;
  - nullo con la grammatica della parola: la "catena" cade, la giuntura no;
  - intervalli per bifoglio;
  - raccordo a parità di posizione;
  - ripetizioni osservate/attese: "non evitata", non "oltre il caso";
  - riga e margine a 10.000 parole;
  - potenza negli scribi (corretta: deriva 20/29) e Holm A 10;
  - confronti multipli.
- **Bozza v2:** `white_paper/en/` (36 pagine; figure rifatte da `figure/genera_figure.py`; bibliografia
  `references.bib`). Titolo "Hiding a Message in a Voynich-like Book".
- **Fatto il 9/10:**
  - e419 nel §9 (con e senza messaggio: classificatore diretto 0,506);
  - controllo dei numeri (due agenti): 13 numeri e 24 formulazioni corretti;
  - e3c93 voynich-fingerprint (giuntura sì, riga chiusa e margine no) e e3c94 controllo sulle immagini (nessuna q
    nascosta dopo il disegno);
  - abstract riscritto (procedimento, esperimenti, pagella, generatore; "può portare un messaggio" come dimostrazione
    ripetuta dopo il Naibbe di Greshko, in condizioni più strette);
  - revisione tecnica della chat del voynichizzatore integrata (versioni v18–v20, chiavi, numeri);
  - appendice dei controlli interni tolta (richiesta di Davide); licenze MIT (codice) e CC BY 4.0 (resto).
- **Repo pubblico:** github.com/AndreottiVIII/voynich-research (creato da Davide il 9/10). Il repo di lavoro resta
  privato; la copia si fa con `strumenti/copia_pubblica.sh` (email anonima; esclusi da tutta la storia: note del
  revisore, `VERIFICA_NOTE_REVISORE.md`, `white_paper/zenodo`, `white_paper/linkedin`) in `../voynich-pubblico`; è
  deterministica, quindi si aggiorna senza riscrivere la storia pubblicata.
  - 17/11: messaggi di commit della copia senza firme dell'assistente (`strumenti/pulisci_messaggio.sh`); storia
    pubblica sostituita una volta (decisione di Davide). Aggiornamenti normali con
    `strumenti/copia_pubblica_aggiorna.sh`, poi push da `../voynich-pubblico`.
  - Il repo del voynichizzatore (sito) resta com'è: il paper cita il suo commit 4b1383c (Davide, 17/11: "non toccare
    cose vecchie").
- **17/11, e3c95 (imparabilità, idea di Davide):** un GRU minuscolo addestrato da zero su ogni testo.
  - Il Voynich ha G (struttura prevedibile) alto ma dentro le lingue; la impara 3–4 volte più in fretta delle lingue
    con G simile, e senza quasi niente da memorizzare, come i generatori che lo imitano (v21, Timm e Schinner,
    Naibbe).
  - Non dice nulla sul significato.
  - Ambiente PyTorch a parte in `dati/cache/.venv_lm`. Per il paper decide Davide.
- **Materiali di pubblicazione fuori dal repo** (decisione di Davide): scheda Zenodo, articolo LinkedIn e PDF da
  caricare in `C:\Users\davide\voynich_pubblicazione\`, consegnati a Davide il 9/10.
- **Dopo:** DOI di Zenodo nella prima pagina del PDF (se Davide lo prenota); avvisare la chat del sito (nuovo PDF, titolo,
  autore solo Davide).

## White paper (4/10 sera) — versione 1, superata dalla v2

- **Italiano:** `white_paper/white_paper_it.md` (bozza di lavoro). **Inglese:** `white_paper/en/` (LaTeX, compilato con
  Tectonic, `C:\Users\davide\tools\tectonic\tectonic.exe --keep-logs main.tex` dentro `white_paper/en`); PDF
  `white_paper/en/main.pdf`, 23 pagine, "Preprint, version 1". Davide l'ha approvato come versione da usare.
- Autori Davide Caniatti e Claude (affiliazioni: Independent researcher; Anthropic). Contributi: Andrea Lanterna
  (computational setup), Giulia Gandellini (support). **Niente note su ruoli degli autori o sull'IA** (indicazione di
  Davide); la divisione del lavoro sta nel §3.4 "How the two authors worked", chiesto da Davide.
- Tolte su richiesta di Davide: la nota sugli autori, le note sulla verifica dei riferimenti, la datazione al
  radiocarbonio nell'abstract (spostata nel §1.1).
- **Pubblicazione (v1):** scheda per Zenodo, ora fuori dal repo (il caricamento lo fa Davide; se prenota
  il DOI, va aggiunto nella prima pagina del PDF). Articolo LinkedIn, ora fuori dal repo
  (`[LINK ZENODO]` da sostituire).
- **Licenza: CC BY 4.0**, confermata da Davide (4/10 sera); scritta nella prima pagina del PDF e nella scheda Zenodo.
- Il PDF è anche sul sito pubblico, pagina Research (lo cura la chat del sito): quando cambia il PDF o arriva il DOI,
  avvisare quella chat.
- Calcolo impiegato: circa 2,8 miliardi di token nella chat di ricerca (1,1 sul vecchio PC, stima di Davide; 1,70 su
  questo PC, dai registri delle chat); con le chat del voynichizzatore e del sito circa 3,2.

## Ricerca della notte del 3–4/10 (e360–e399): il quadro

Lavoro autonomo notturno, solo ricerca (il voynichizzatore è dell'altra chat). Dettagli nel QUADERNO e nel dossier
(§15.11, punti in fondo).

- **Serie e3a (dalle 0:00 del 4/10):**
  - lo scriba **guarda avanti di una parola**: per -*l*/-*r* si adatta la finale della parola prima, per *qo*-/*o*-
    l'inizio della parola dopo (e3a01, e3a02);
  - **nessun legame oltre la parola accanto** (e3a03, e3a07): le lingue ne hanno uno piccolo (34 su 42), il Voynich no;
  - il legame fra vicine passa quasi tutto dal segno di bordo; resta un legame fra parole intere pari a un quarto di
    quello delle lingue (e3a08, e3a10, e3a14);
  - **robustezza:** giuntura e raccordo reggono in tutte le sezioni (e3a04) e con la terza trascrizione, Glen Claston
    (e3a05); eccezione: le 6 pagine "solo testo", dove c'è un legame a capo che però non è il raccordo (e3a06);
  - la regola di raccordo è uguale in tutte le sessioni (e3a16); le parole uniche la rispettano per due terzi (e3a12);
  - -*m* di fine riga è più rara nell'ultima riga del paragrafo (e3a09); le etichette finiscono come le righe (e3a11);
  - le scelte di grafia: *qo*/*o* e -*l*/-*r* seguono la vicina; *ch*/*sh* e *k*/*t* hanno solo un effetto della
    prima riga del paragrafo; -*ey* cresce scendendo nella pagina (e3a15, e3a18, e3a20). La copia dalla riga sopra è
    costante lungo il paragrafo, dopo l'apertura (e3a19, e3a20);
  - tabella di sintesi nel dossier, §15.12.
  - **e3a21–e3a29:**
    - la crescita di -*ey* scendendo nella pagina sta soprattutto nelle ricette (e3a21);
    - l'apertura del paragrafo pende verso il lato B dell'asse, sfumando nella seconda riga (e3a22);
    - la giuntura è piena anche ai bordi della riga (e3a23);
    - le righe non rimano (e3a24);
    - **legame verticale sul margine sinistro:** lo scriba evita di cominciare una riga come la precedente (*qo*-, *o*-,
      *d*-, *ch*-, *y*-); se la riga sopra comincia con *qo*-, la riga sotto prende *o*- (17 coppie *qo*/*qo* contro 67
      attese). Regge con Takahashi e in lingua A e B. Nelle colonne interne niente del genere (e3a25–e3a29, e3a33; il
      nullo di e3a26/e3a27/e3a31 era difettoso, corretto con l'e3a33);
    - l'alternanza "vocale/consonante" di Sukhotin al confine è come nelle lingue e si comporta come la giuntura
      (e3a30, e3a32);
    - nei testi in cerchio *qo*- è raro come nelle etichette (esplorativo).
  - **e3a30–e3a50:**
    - **lo spazio è un confine debole:** le preferenze fra la fine di una parola e l'inizio della seguente ricalcano
      quelle dentro le parole più che in tutte le 71 lingue (ρ 0,47; lingue sotto 0,39), con tutte e tre le
      trascrizioni (e3a49, e3a50). La regola -*l*/-*r* è la stessa dentro e fra le parole (e3a48); le parti attaccate
      senza spazio rispettano il raccordo (e3a47);
    - alternanza "vocale/consonante" di Sukhotin al confine come nelle lingue più legate, chiusa nella riga (e3a30,
      e3a32);
    - l'evitamento degli inizi ripetuti riguarda l'inizio della riga (non un bordo visivo: e3a44), solo dentro il
      paragrafo (e3a40), non c'è nel gibberish umano ed è raro nelle lingue (e3a35);
    - le scelte *qo*-/*o*- e -*l*/-*r* restano per l'80–90% libere anche conoscendo contesto e parola (e3a36, e3a37);
    - due classi di iniziali secondo la finale della parola prima (e3a41);
    - le etichette consecutive si copiano con piccole modifiche (e3a38);
    - gli "errori" sono dello scriba, non dei trascrittori (e3a39);
    - lo scriba guarda avanti: regge con Takahashi (e3a34); tutte le proprietà principali reggono nelle due metà del libro
      (e3a43);
    - un po' di continuità di lessico fra paragrafi consecutivi (e3a42).
  - **e3a51–e3a68 (vocabolario e spazi):**
    - nessun legame a distanza 2, ma neanche nel cifrario Naibbe (e3a51); la catena c'è anche in U3, senza chiusura
      della riga (e3a52); la catena regge senza spazi incerti e senza parole corte, in A, in B e per ogni mano (e3a53,
      e3a54);
    - **la frequenza delle parole segue la forma** (ρ 0,58; lingue 0,11), con tre trascrizioni, in A/B e per mano, e
      non per la bassa entropia (e3a55–e3a57);
    - **il vocabolario riempie le forme probabili** (43%; lingue 4%) (e3a61);
    - **lo spazio si indovina dai segni vicini** (F1 0,86; lingue 0,64) e **gli spazi incerti cadono dove la regola è
      incerta**; Takahashi li mette 2 volte su 3 (e3a58, e3a60); a fine riga un po' meno spazi facoltativi (e3a64);
      la frequenza degli spazi facoltativi cambia un poco da mano a mano (e3a66);
    - **rifacendo gli spazi con la regola, metà dei pezzi sbagliati sono parole vere** (lingue 6%) (e3a67);
    - spazi, forme e tagli reggono con Takahashi e Glen Claston (e3a68);
    - memoria di due segni attraverso lo spazio: nella stessa direzione ma debole (e3a59);
    - il piccolo legame fra parole intere: zero in Naibbe, uguale al Voynich in Timm e Schinner (e3a62), ma nel Voynich
      non viene dalla copia dalla riga sopra (e3a63);
    - in queste misure di vocabolario e spazi il Voynich sta con i generatori, non con le lingue né col gibberish umano;
      figura `risultati/figure/spazi.png`.
  - **e3a69–e3a81 (sintesi):** il Voynich riscritto dalla propria catena di segni non cambia (e3a69, e3a71); il
    meccanismo delle parole è quasi di ordine 1 (e3a76, e3a77); **una catena di segni per riga riproduce le sei
    proprietà orizzontali, non le quattro verticali** (copia dalla riga sopra, margine sinistro, apertura del
    paragrafo, -ey scendendo) (e3a78, e3a80, e3a81; figura `catena_spiega.png`). Correzioni: e3a65 da e3a72 (il calo
    col paragrafo era meccanico), e3a69 da e3a71; e3a73 abbandonato (Naibbe non fa da controllo).
  - **e3a82–e3b10 (ripresa e spazi):** la ripresa nella riga è di memoria corta (si spegne in 6–7 parole), propria del
    Voynich, adattata al raccordo (e3a86–e3a97); lo spazio facoltativo dipende dai segni vicini e dalla lunghezza della
    parola in corso, non dalla parola (e3a99, e3b01–e3b05); **le "scelte di riga" dell'e206b sono memoria corta delle
    scelte di grafia** (2–3 parole, anche in parole diverse, assente nei generatori) (e3b06–e3b10). *("Azzerata all'a
    capo" corretto dall'e3b66: passa per circa metà.)*
  - **e3b11–e3b24 (memoria corta):** separata per ogni scelta (e3b18); vale per qo/o, sh/ch, ee/e, -ey/-dy, k/t, non per
    il numero di i (e3b19); si consuma con le lettere scritte (e3b20); dura di più in B e nelle sezioni a testo fitto
    (e3b14, e3b21–e3b24); resta a parità di raccordo (e3b13); in bit è piccola, scelte libere oltre il 90% (e3b15);
    unire le varianti non fa emergere una lingua (e3b17); la -m in mezzo alla riga non segna pause (e3b16); compressione
    a fine riga confermata (e3b12); pinyin non utilizzabile come controllo a sillabe (e3b11).
  - **e3b25–e3b36 (controlli di solidità):** ripetizioni immediate dieci volte le lingue (e3b25); copia dalla riga sopra
    sparsa, che non passa paragrafo né pagina (e3b27–e3b29, e3b36); repliche con Takahashi riuscite per compressione a
    fine riga, azzeramento all'a capo, consumo con le lettere, spazi per mano (e3b35, e3b36). **Correzioni:** la memoria
    più lunga in B non è dimostrata (e3b33, e3b34); le forme rare riprese di più sono solo una tendenza (e3b32); la
    memoria ha una piccola parte comune fra le classi (e3b35); qo/o a parità di raccordo è solo un indizio (e3b36).
    Relazione per Davide riscritta in forma ordinata (`RELAZIONE_NOTTE_4_OTTOBRE.md`).
  - **e3b37–e3b47 (pagine di solo testo, verifiche):** memoria corta anche nei cerchi (e3b37). **Nelle 6 pagine di
    solo testo (f1r, f66r, f76r, f85r1, f86v5, f86v6) la memoria corta passa l'a capo**, altrove si azzera (e3b38 ZL,
    e3b39 IT); non nelle ricette (e3b41); non viene da una pagina (e3b42); la stessa mano 2 passa l'a capo nelle sue
    pagine di solo testo e lo azzera nelle altre (e3b42); regge con la prova per pagina, p 0,021 e mano 2 p 0,002, e
    non dipende dalla lunghezza dei paragrafi (e3b44). Lì forme di bordo, margine e copia dalla riga sopra ci sono come
    altrove (e3b40, e3b43); raccordo fra righe: dati insufficienti (e3b45). **Correzioni:** bootstrap per paragrafo e
    non per pagina nelle e3b41/e3b42 (dichiarato, rifatto nell'e3b44); "la copia porta gli spazi" (e3a74) non regge
    come meccanismo (e3b46) e non c'è deriva della spaziatura (e3b47). Figura `solo_testo.png`.
  - **e3b48–e3b57 (scelte e scribi veri):** le etichette ripartono da capo (e3b48); le scelte non sono legate alla
    parola oltre i segni vicini, salvo un debole legame per qo/o e -ey/-dy con Takahashi (e3b49, e3b50; ridimensiona
    l'e201). **Controllo naturale trovato nel corpus:** þ/ð dei Hatton Gospels. Con il nullo che tiene ferme le parole
    e l'esclusione corretta (e3b56): memoria oltre le parole Voynich ZL +0,054, IT +0,049; scriba anglosassone þ/ð a
    inizio parola +0,100; generatori nessuna (U3 debole) (e3b57). **La memoria corta è un tratto umano normale, non
    una firma del Voynich.** Nelle pagine di solo testo passa l'a capo la continuità delle parole, non dimostrata la
    memoria delle scelte (e3b55). Difetto di metodo trovato e corretto (esclusione delle coppie simili, e3b55/e3b56).
  - **e3b58–e3b63 (quadro finale della notte sulla memoria):** con il nullo largo (rimescolamento fra le occorrenze della
    stessa parola nella mano; e3b62) la memoria delle scelte oltre le parole è +0,086 ZL, +0,076 IT, in tutte e quattro
    le scelte e **uguale in tutte le mani** (la differenza A/B dell'e3b59/e3b60 era un difetto del metodo); azzerata
    all'a capo (+0,001 a cavallo, e3b63); nessun generatore la ha. Scriba anglosassone: memoria per þ/ð a inizio parola
    (+0,10), non per i/y. Il raccordo dello scriba anglosassone è otto volte più debole di quello del Voynich (e3b58).
    Figura `memoria_scribi.png`. Relazione della notte riscritta (terza parte).
  - **e3b64–e3b66 (a capo, correzione importante):** con l'atteso giusto (fine riga accoppiata all'inizio della riga
    sopra o di due righe sotto) **la memoria delle scelte passa l'a capo per circa metà** (D +0,039 ZL, +0,041 IT,
    intervalli sopra 0). L'"azzeramento" delle e3b10/e3b35/e3b63 era un effetto delle forme di bordo. All'a capo
    ripartono raccordo e giuntura. Errore di codice nell'e3b64 (prima esecuzione) e difetto del nullo parola per parola
    per le domande sui confini, dichiarati.
    La memoria passa anche il salto del disegno, per intero (e3b67: D +0,068 ZL, +0,077 IT).
    Anche la ripetizione di parole passa l'a capo per circa un quarto (e3b68); al salto incerto.
  - **e3b69–e3b70 (controlli finali sulla memoria):** sul Voynich riscritto dalla catena la misura dà circa zero (non è
    spostata); con intervalli per pagine intere la memoria del Voynich regge (ZL +0,086, IT +0,076), le mani non
    differiscono, i generatori non la hanno, **lo scriba anglosassone non è dimostrato** (+0,10, IC con lo zero). I p
    del nullo largo erano troppo ottimisti.
    Pagine di solo testo: per la memoria come le altre (e3b71); resta la giuntura che passa l'a capo (e3a06), ritrovata
    con Takahashi e assente con la riga sopra (e3b72).
    Fine paragrafo: memoria stimata circa zero, non dimostrato; cambio di pagina: troppo pochi dati (e3b73).
    Secondo scriba vero: Codex Marianus, и/ꙇ a inizio parola, effetto −0,090 (e3b75), ma tutto nella congiunzione
    (convenzione probabile; e3b76): non informativo. Etichette: dati insufficienti sulle modifiche (e3b74).
    Metodo specifico: numero di i e -l/-r senza memoria (e3b77).
    Scriba anglosassone separando le parole grammaticali: non regge (e3b78). Controllo con scribi veri: aperto.
    Crescita di -ey scendendo e apertura del paragrafo replicate con Takahashi, intervalli per pagina (e3b79).
    La memoria si consuma con le lettere, confermato col metodo finale e due trascrizioni (e3b80).
    Memoria in numeri semplici: circa 10 punti percentuali (e3b82). Nei cerchi: stima simile, non dimostrata (e3b83).
    La parola ripresa dalla riga sopra non ne copia le scelte: le rifà secondo la memoria del momento (e3b84, e3b85).
    La stessa parola ha la stessa grafia nella stessa sessione (paragrafo) più che fra pagine (e3b86), ma anche in U2,
    U3, Timm e Schinner e nel Marianus: non distingue (e3b87).
    Raccordo qo/o: assente in tutti i generatori (e3b88), debole nello scriba anglosassone (e3b58).
    All'a capo, senza la prima parola della riga nuova, passa il 60–70% della memoria (e3b89).
    Fine paragrafo anche senza la prima parola: circa zero, non dimostrato (e3b90).
    **Cautela (e3b91): l'accordo grammaticale delle lingue (-o/-a, -us/-a) dà un effetto della stessa grandezza della
    memoria del Voynich.** La memoria non distingue fra abitudine dello scriba e accordo fra parole.
    Il consumo con le lettere distingue un poco: nel Voynich +0,066, nelle lingue media +0,015 (e3b92).
    Swahili (accordo di prefisso): memoria +0,236, quasi il triplo del Voynich; lettere: dati insufficienti (e3b93).
    Togliere le parole più frequenti non distingue accordo e memoria (e3b94).
    **La forma del calo distingue** (e3b95, e3b96): accordo delle lingue concentrato fra parole accanto (d3/d1 0,13–0,40),
    memoria del Voynich quasi piatta fra 1 e 3 parole (0,79; 0,64–0,66 con il filtro più severo, e3b97). Figura `profilo_distanza.png`.
    Su 26 testi del corpus (e3b98, classe generica): nessuno dei 16 con accordo chiaro arriva a 0,64, ma il Volapük fa 0,62.
    Consumo con le lettere sugli stessi 16 (e3b99): mediana +0,0005 (Voynich +0,066), Volapük −0,003: i due tratti insieme solo nel Voynich.
    Alternanze interne scelte dai dati (e3c01): memoria nel Voynich (k/t, a/o, ch/e: +0,056/+0,044), in 25 testi su 26 no; eccezione il Corano
    (+0,064, persona del discorso -kum/-hum). Generatori con la stessa regola (e3c02): incerto, Naibbe +0,029 (debole, senza
    accordo accanto), gli altri zero. Corano e Naibbe non hanno la forma del Voynich (e3c03: zero fra parole accanto,
    picco a 2 parole il Corano, livello piatto Naibbe). Testi piccoli, erbari compresi (e3c04): nessuna memoria; i/y del NT
    fiammingo da solo +0,055 (da verificare). Figura `alternanze_automatiche.png`.
    Terza trascrizione GC in v101 (e3c05): la regola sceglie h/k, a/o, 7/8; memoria +0,039, stessa forma: replica.
    A parità di lettere, più parole in mezzo danno più accordo (e3c06, −0,057/−0,060): era un errore di metodo (divisione alla
    mediana sbilanciata, anche nell'e3b80). Con la divisione bilanciata (e3c07) il consumo con le lettere regge: +0,060/+0,052
    con i bordi, +0,040/+0,037 senza (ZL al limite). Prossimo: e3c08 (lingue con la divisione corretta).
    Regressione su tutte le coppie (e3c09): ogni lettera in mezzo toglie ~0,003 di accordo, una parola in più niente; ZL
    significativo, IT per un soffio no: esito incerto, direzione uguale in tutte e quattro le stime. La regressione lineare
    può però essere ingannata dalla curvatura del calo: sostituita nell'e3c10 da confronti dentro strati esatti.
    Lingue con il metodo corretto (e3c08): nessuna su 21 si consuma con le lettere (mediana +0,002): il tratto distingue.
    Consumo con le lettere per mano (e3c11): negativo in tutte e tre le mani, nessuna differenza trovata (intervalli larghi).
    Pendenze dentro strati esatti (e3c10): Voynich come e3c09 (incerto per IT al limite); lingue: pendenza per lettera ≈ 0
    (±0,001) in 20 su 21 contro −0,003 del Voynich; la mia attesa "le lingue calano con le parole" era sbagliata (la misura non
    vede il crollo fra d=1 e d=2).
    **Correzione (e3c12):** il consumo con le lettere sta soprattutto in sh/ch (−0,006 per lettera; scelte robuste −0,002, non
    dimostrato): potrebbe essere l'inchiostro sul trattino di sh. La memoria invece non è un effetto di lettura (c'è nelle
    scelte robuste, resta sulle parole lette uguali da ZL e IT).
    **Proprietà nuova (e3c13):** dentro la riga, a parità di parola, qo, k, sh, -ey calano tutte verso destra (2–3,5 punti
    ogni 10 segni): non è l'inchiostro su sh. **Correzione (e3c14):** con un nullo che conserva la posizione la memoria è
    +0,062 ZL e +0,051 IT (prima +0,086/+0,076): circa un terzo era posizione nella riga. La forma piatta regge senza deriva
    e senza bordi (e3c15: R 0,82 ZL, 0,87 IT, estremi bassi 0,65/0,66 > 0,45 delle lingue).
    Alternanze automatiche senza la posizione (e3c16): IT +0,041, ZL +0,033 (appena), GC +0,030 (tocca 0): regge in 2 su 3;
    le lingue restano ≈ 0 tranne il Corano. Il tratto più solido contro le lingue resta la forma del calo.
    Deriva lungo la riga (e3c17): c'è in ogni mano e in A e B; tre volte più forte in B (−0,035 ogni 10 segni) che in A (−0,011).
    Memoria per mano senza posizione (e3c19): mani 2 e 3 sopra 0, mano 1 stessa grandezza ma intervallo che tocca 0; nessuna differenza.
    Nessun generatore ha la deriva lungo la riga (e3c18: tutti fra −0,002 e +0,003 ogni 10 segni).
    La deriva è più ripida nella prima metà della riga (e3c20: −0,036 contro −0,017 ogni 10 segni): riparte a ogni riga.
    Dopo un disegno non riparte; le parole che toccano il disegno hanno meno forme marcate (e3c21: −0,05/−0,07; incerto).
    Bordi (e3c22): prima parola della riga sulla deriva (≈0), ultima −0,025; accanto al disegno −0,05/−0,07 da tutte e due le
    parti: dove lo spazio è stretto, varianti semplici (lettura da verificare).
    **e3c23:** accanto al disegno sparisce soprattutto la q (qo −0,23; altre scelte non dimostrato). La deriva invece è uguale
    in tutte le classi. Figura `deriva_riga.png`. **e3c24:** la q cade solo nella parola dopo il disegno (−0,33), non prima:
    non è spazio pianificato; scrittura o lettura (q attaccata al disegno), non si decide senza immagini. e3c25: ZL e IT non
    discordano di più dopo il disegno (1/94 contro 0,9%), ma i dati sono pochi (incerto).
    **Correzione (e3c26, e3c27):** senza le parole ai bordi e con l'atteso dalla stessa parola la memoria vale ~4 punti in ZL
    (IC sopra 0) e ~2,5 in IT (IC tocca 0), concentrata in qo/o e -ey/-dy; k/t debole, sh/ch non dimostrata. Parte della
    memoria delle misure precedenti passava dai bordi. **Forma alla pari (e3c28):** lingue in righe finte della lunghezza
    del Voynich, stessa misura per tutti: Voynich R 0,82–0,85 (IC basso 0,61–0,64), lingue al massimo 0,42: regge.
    L'accordo fra parole accanto nel Voynich è +0,17–0,18 e resta alto fino a 6–7 parole (perciò vicine-contro-6–10 lo sottostima).
    Generatori con la stessa misura (e3c29): nessuno ha l'accordo del Voynich (U2 +0,056 al massimo).
    **Indebolimento (e3c30):** dentro le sole righe lunghe (vicine e lontane dalle stesse righe) il Voynich ha R78 0,71–0,76
    ma con IC 0,26–1,17: non separato dalle lingue. Le righe lunghe del Voynich si accordano meno (+0,11 contro +0,17):
    parte della forma piatta dell'e3c28 può venire dalla lunghezza delle righe. e3c31 (righe ≥9 parole, lontane 5–6): Voynich
    R56 0,61–0,73 (IC fino a 0,20), lingue al massimo 0,31: più piatto come stima, non separato. Accordo accanto dentro le
    stesse righe +0,09–0,10, nella media delle lingue. **e3c32:** righe corte e lunghe hanno lo stesso accordo (correzione: la
    differenza veniva dalla base 8–12 contro 5–6). Tolta la preferenza di pagina, dentro la riga l'accordo è quasi piatto a
    1, 2, 3 parole (+0,07–0,12): sembra una preferenza di riga più che una memoria che si consuma (verifica e3c33).
    **e3c33:** non è preferenza di riga (oltre 4 parole ≈ 0). Profilo: uguale a 1, 2, 3 parole, poi crolla ("finestra" di ~3
    parole); nelle lingue cala già fra 1 e 2 (Volapük eccezione). K(3)/K(1): Voynich 0,86–0,88, lingue 0,07–0,36. Verifica
    su righe di 5–10 parole non usate (e3c34). **e3c34 (incerto):** con le classi a mano R0 0,77–0,86 (solo Volapük sopra la
    soglia); con le classi automatiche (k/t, a/o, ch/e) il Voynich cala come le lingue (R0 0,07–0,26) in tutte e tre le
    trascrizioni. **e3c35:** k/t, sh/ch, -ey/-dy hanno accordo accanto +0,12–0,15 che a 3 parole resta al 56–74%; qo/o ha
    accordo solo da 2 parole in su (accanto decide il raccordo); a/o quasi niente (per questo le classi automatiche sembravano
    da lingua). Lingue naturali: a 3 parole al più 46% (Plinio), di solito 0–20%. **e3c36:** la finestra (k/t, sh/ch, -ey/-dy)
    è chiara in B (R0 0,60–0,65, IC basso 0,38–0,43) in tutte e due le trascrizioni; in A pochi dati (IT sì, ZL incerto).
    **e3c37:** generatori con la misura pulita: nessuno ha la finestra; U3 (+0,053) e Timm e Schinner (+0,047) un piccolo
    accordo accanto, ma a 2–3 parole quasi zero (Voynich +0,08–0,10 a 3 parole). **e3c38:** in GC le gallows (h/k) hanno la
    stessa finestra di k/t in EVA (K +0,104 / +0,074 / +0,088); a/o come in EVA: replica con altro trascrittore e alfabeto.
    **e3c39:** con la misura pulita il passaggio all'a capo non è dimostrato (ZL non passa, IT incerto); stima 0,44–0,51 come
    prima, ma poche coppie e controllo rumoroso. **e3c40:** sul Voynich riscritto dalla catena di segni la misura pulita dà
    zero a 1, 2, 3 parole (Voynich +0,130 / +0,076 / +0,076): l'accordo non viene dalla catena. **e3c41:** nessun accordo
    verticale (riga sotto +0,04 contro controllo +0,02–0,04; accanto +0,14): conta la sequenza della scrittura.
    **e3c42:** nessuna preferenza di paragrafo (a 2–4 righe ≈ 0 sia nello stesso paragrafo sia fra paragrafi diversi).
    **e3c43:** l'accordo sta dentro ogni scelta (+0,095/+0,098); fra scelte diverse niente (−0,02, come la distorsione nota).
    **e3c44:** in GC sh/ch (2/1) e -ey/-dy (c9/89) hanno la finestra, qo/o (4o/o) accordo solo a 2–3 parole: con le gallows
    (e3c38) tutte e quattro le scelte replicano nella terza trascrizione. **e3c45 (incerto):** con la misura pulita alcune
    lingue hanno accordo accanto nelle alternanze interne (Marianus ъ/ь +0,140, Corano +0,124, greco +0,064), ma crolla a 2–3
    parole (tranne il Corano, picco a 2): il tratto del Voynich è l'accordo che dura fino a 3 parole. Correzione dell'e3c01.
    **e3c46:** lo scriba anglosassone (Hatton, þ/ð a inizio parola) ha la stessa finestra, più forte (+0,58/+0,27/+0,34):
    primo scriba vero con il comportamento del Voynich. Marianus и/ꙇ non interpretabile (scelta quasi fissa per parola).
    **e3c48 (correzione della distorsione):** la finestra del Voynich regge anche con blocchi di 5 righe (K corretto +0,124 /
    +0,080 / +0,074 ZL); **ritrattato l'e3c46**: per Hatton þ/ð la misura era gonfiata (+0,25 col rimescolamento); corretta,
    accordo accanto sì ma a 2–3 parole no. **e3c49 (corretto):** Voynich r 0,66–0,68, Plinio 0,57–0,60, francese 0,45–0,49:
    il Voynich sta in cima alla gamma delle lingue, non fuori (esito incerto). Nessun generatore ha la finestra (Timm e
    Schinner accanto +0,077). Volapük e molte classi generiche corrette sono a zero (era distorsione).
    **e3c50:** due scribi islandesi veri (Menota, righe e pagine vere): nessun accordo fra parole vicine nelle forme di
    lettera (ꝩ/v, u/v, c/k, accento) né nell'abbreviare; le loro forme di lettera sono quasi fisse per parola. **e3c51:**
    in GC le forme pure (7/8 = due *d*, c/C = due *e*) senza accordo chiaro; gallows e finali con la finestra; *sh*/*ch* in
    GC non più chiara dopo la correzione. **e3c52:** in EVA *k*/*t* e -*ey*/-*dy* hanno la finestra ciascuna da sola;
    *sh*/*ch* al limite; *qo*/*o* solo a 2–3 parole (+0,138 a 3). **e3c53:** nessuna lingua artificiale (anche le piccole:
    Interlingua, Klingon, LOLCat, Lojban) ha la finestra; gibberish dei volontari non misurabile con la misura corretta
    (parole quasi tutte nuove). **e3c54:** finestra uguale in lingua A e B, chiara in biologia, farmacia, ricette; incerta
    (poche parole) in erbario e astronomia. **Quadro:** la finestra è di tutto il manoscritto e riguarda quale parola si
    scrive, non come si traccia la lettera; non si trova in scribi veri, lingue artificiali, generatori.
    **e3c55:** l'accordo vale quasi uguale fra parole molto diverse (+0,09) e simili (+0,13): è uno "stato" di 2 – 3 parole,
    non copia di parole vicine (Timm e Schinner, che copia, ha accordo solo fra parole simili).
    **e3c57:** la finestra non viene dalla posizione nella riga (nullo con la posizione: +0,11 accanto, +0,08 a 2–3).
    **e3c58 – e3c59:** altri quattro scribi Menota: 11 scelte su 12 senza accordo, ma la s lunga/tonda di AM 302 fol ha
    una finestra come il Voynich e supera le stesse prove: **uno scriba vero può averla** (ritirata la lettura "quale
    parola, non come si traccia la lettera"). **e3c60:** raccordo negli scribi in 2 scelte su 11, quattro volte più debole
    del Voynich. **e3c61:** il copista del cifrario Copiale **alterna** gli omofoni fra parole accanto (−0,18): l'opposto
    del Voynich. **Batteria scribi (e3c62 – e3c65):** deriva lungo la riga, margine sinistro, ripetizioni: niente di
    paragonabile negli scribi (da 3 a 100 volte più deboli o assenti); forme di bordo riga 4 – 7 volte più deboli.
    Tabella nel dossier (§15.13, "BATTERIA SCRIBI"). e3c56 non eseguito (lacuna dichiarata). **e3c66:** lo stato si
    spegne poco a poco (mezza vita circa 3 parole, a 4 – 6 parole ancora +0,055: corretta la "finestra di tre parole poi
    zero") ed è separato per ogni scelta. Proposto a Davide: corpus tedesco ReF (1350 – 1650) per scribi del
    Quattrocento centro-europei.
    **Strade di cifratura (e3c67 – e3c74):** nessun meccanismo storico riproduce il Voynich (dossier, tabella "STRADE DI
    CIFRATURA"); l'autochiave per riga chiude la riga ma rompe ripetizioni e vocabolario; nessuna impostazione per riga;
    c'è una componente lenta che attraversa le righe: **e3c75**, è uno stato lento (+0,05 fra righe consecutive, circa 0
    a 7 – 12 righe), non la tendenza alto-basso della pagina. **e3c76:** lo stato lento è normale negli scribi veri (5
    scelte su 17 grandi come il Voynich): non è un tratto proprio del Voynich. **ReF (scribi tedeschi 1350 – 1500, 73
    manoscritti):** e3c78 niente raccordo, margine, bordi, ripetizioni come il Voynich; **e3c77** niente finestra (0 scelte su 9, 3 con
    pochi dati) e niente deriva come il Voynich (al massimo 0,008 contro 0,030): batteria scribi completa.
    **e3c79:** la finestra dello scriba di AM 302 viene da parole simili (copia), non è uno stato. **e3c80:** ripetizioni
    non dovute al genere (testi tecnici tedeschi 7 – 30 volte meno). **e3c81:** stato uguale nelle mani 1, 2, 3: regola
    del sistema. e3c82 non eseguito (lacuna: lo stato breve passa l'a capo?). e3c67 non eseguito (senza potenza). DECODE
    bloccato (account e licenza).
- **Aggiunte dopo la mezzanotte (e389–e397):**
  - a fine riga -*m* prende il posto di -*r* (*dar* → *dam*); a inizio riga *y*-/*s*- prendono il posto di *ch*-/*k*-
    (e389);
  - le due regole di raccordo sono il 39% della giuntura; il resto ha lo stesso stampo: -*y* con *q*-, le altre finali
    con *ch*-/*sh*-/*o*-/*a*- (e390);
  - la giuntura c'è anche nei testi in cerchio e nei raggi (e391); è il doppio in lingua B (e393);
  - a inizio riga *qo*- è la forma normale e non guarda la riga sopra (e393);
  - la parola copiata dalla riga sopra ha la forma coordinata con la nuova vicina, non con la fonte (e392, e394); quando
    due copie non si accordano cambia la seconda, cioè si adatta la parola che si sta scrivendo (e396);
  - **tutto replicato con la trascrizione di Takahashi** (e395);
  - gli spazi si prevedono dai segni vicini per il 73%, più che in 70 lingue su 71 (e397).

- **Il confine fra parole (la "giuntura").** L'ultimo segno di una parola e il primo della seguente sono legati:
  - **forte come nelle lingue più legate:** solo 6 testi su 71 lo superano (arabo, sanscrito, tagalog, greco); il
    gibberish scritto a mano ne ha 13 volte meno (e377, e381);
  - sta fra parole vere, non solo nelle parole spezzate (e383);
  - oltre la giuntura le parole quasi non si scelgono le vicine: niente locuzioni come in una lingua (e375);
  - **vale solo fra segni scritti di seguito:** si rompe all'a capo (e384) e al salto di un disegno dentro la riga
    (e386). La riga, o il pezzo di riga scritto di fila, è un'unità chiusa.
- **Regola di raccordo** (e380, e387, e388):
  - *qo*- davanti alle gallows compare dopo una parola che finisce in -*y*, -*o*, -*d*; dopo -*n*, -*r*, -*s*, -*m*,
    e senza parola prima (etichette, dopo un disegno), si scrive *o*-;
  - -*r* davanti ad *a*-, -*l* davanti a *k*-, *t*-, *d*-, *l*-, *s*-, *q*-;
  - la seguono tutti gli scribi, in lingua A e B: è una regola del sistema.
- **Lo spazio a volte spezza le parole** dopo elementi corti (*s aiin* / *saiin*, *or aiin* / *oraiin*) (e379).
- **La ripresa è copia dalla riga subito sopra** (e382, e385): nelle lingue la ripresa viene dall'argomento e si
  spalma su 3–4 righe; nel Voynich sta tutta nella riga sopra. Il gibberish umano non riprende affatto.
- **Le sessioni:**
  - l'inventiva (forme nuove) è della sessione, non dello scriba (e376);
  - le proprietà delle sessioni variano indipendenti l'una dall'altra (e373).
- **Bordi della riga:** fortissimi nel Voynich, appena percettibili nel gibberish umano (e374).
- **Lingue A e B:** non sono la stessa lingua cifrata con due chiavi (e378); cambiano lessico e forma delle parole.
- **Errori miei, dichiarati nel Quaderno e corretti:**
  - parole spezzate nei testi di controllo arabi, sanscriti, klingon e lojban (corretto con l'e381);
  - unità sbagliate nell'e346 (corretto con l'e382);
  - soglia mal scelta nell'e374 e nell'e384 (esiti alla lettera dichiarati).

## Ricerca della sera e della notte del 3/10 (e302–e359): il quadro

Davide ha chiesto di lavorare tutta la notte in autonomia ("ogni volta che ti viene un esperimento o idea nuova fallo").
Dettagli nel QUADERNO e nel dossier (§15.5–15.11).

- **Il libro è stato scritto a bifogli:**
  - pagine dello stesso bifoglio condividono profilo (e308), parole rare e ripresa (e350, z 13,3), lingua (100%) e
    mano (94%) (e356);
  - le pagine affiancate di bifogli diversi no;
  - un bifoglio "B" (D-2) è cucito in un fascicolo "A" (e351).
- **La ripresa dalle righe appena scritte è vera:**
  - z 17,4 a parità di lessico del paragrafo (e340);
  - lo scriba guarda solo 1–2 righe indietro, mentre il generatore di Timm e Schinner arriva a 6 (e347);
  - la ripresa non segue la colonna (e340, e345) e si ferma al confine del paragrafo (e343, e344);
  - un cifrario di testo vero (Naibbe) non ce l'ha (e353).
- **Parole uniche:**
  - non nascono dalla ripresa (e348);
  - gli "errori" (varianti di una lettera di parole frequenti) sono uniformi fra le sessioni, come errori casuali;
  - le forme davvero nuove variano molto da sessione a sessione (e357).
- **Lingue A e B:** sono due famiglie di parole (e315, e321), confermate dal lessico pagina per pagina (e325), con una
  zona di passaggio nei fascicoli C, F, G.
- **Paragrafi:**
  - inizio marcato: gallows, soprattutto *p*, scelto per la posizione (e310, e316);
  - la prima parola è nuova anche rispetto alle righe sopra (e344);
  - fine marcata: meno *qo*- (e313);
  - nessun titolo (e320).
- **Posizione:** la posizione nella riga governa le scelte di grafia (e337); -*ey* cresce scendendo nella pagina in ogni
  pagina, ma non è un orologio (e333, e335).
- **Risultati negativi o incerti:**
  - continuità girando il foglio (e330, e331, e341, e358: z ≈ 2);
  - argomenti dei paragrafi (e334: rumore);
  - etichette legate al testo (e311, e352: no);
  - zodiaco come giorni (e339: no).
- **Correzioni dichiarate:**
  - la lettura A/B dell'e307 (corretta dall'e315);
  - "la riga sopra non conta" del primo modello (corretta dall'e338/e340).

## vz: bersagli per il generatore da IA1 (chat del paper "Voynich e IA", 20/11) — LEGGERE PRIMA

Davide (20/11) ha chiesto di passare questo elenco alla chat del voynichizzatore. Un giudice neurale (ia01, giudice A
"sorpresa": GRU di e3c95 addestrata sulle pagine vere, 14 misure del profilo di sorpresa, regressione logistica)
separa le pagine v21 (chiavi 13–22) dalle vere con **AUC 0,751** (IC 0,716–0,792), contro 0,554 e 0,601 dei giudici del
paper. Dove trova la differenza (generata meno vera, bit per segno; AUC della sola misura):
- **picchi di sorpresa:** 95° percentile +0,39 (0,733), deviazione +0,10 (0,732): pochi segni molto inattesi per pagina;
- **inizio parola** +0,19 (0,704); dentro la parola +0,13 (0,634); inizio riga +0,15 (0,610); fine riga +0,21
  (0,578); spazio +0,04 (0,574);
- per sezione: astronomica e cosmologica soprattutto sull'a capo (+0,99 e +0,93, poche pagine), stellare a inizio riga
  (+0,38); lingua B più di A a inizio parola (+0,24 contro +0,15).
Messaggio: nessuna traccia (0,518; la scala vede già il 10% di parole sostituite). Dettagli: QUADERNO, voce del 20/11, e
`risultati/ia01_giudice_neurale.md`. Che cosa farne lo decide Davide.
**Aggiornamento da IA8 (20/11, perché la rete vede il v21):** il v21 **non** inventa più parole del manoscritto (14,5%
contro 15,2%), ma le inventa con forme più strane (3,48 contro 3,02 bit per segno: circa un terzo della differenza, metà
dei picchi). Copia alla perfezione il legame fra ultimo glifo di una parola e primo della successiva (0,185 contro
0,188 bit), ma la scelta della parola che segue è meno legata a ciò che precede: la rete si sorprende all'inizio e
dentro le parole note (circa due terzi della differenza); il legame primo glifo → primo glifo delle parole vicine è più
debole (0,038 contro 0,052). Usa metà delle parole viste una volta sola (3,0% contro 6,1%). Bersagli: (a) forma delle
parole inventate; (b) scelta della parola successiva oltre il contatto fra glifi. Dettagli: QUADERNO, voce ia08.

**Aggiornamento da IA9 e IA10 (20/11):** il bersaglio (b) si precisa. (b1) **Eco della pagina**: nel Voynich le parole
tornano, uguali o a una modifica, dentro la pagina (copia netta 0,110 bit per parola contro 0,051 del v21), e un quarto
dell'eco viene dalle righe vicine (nel v21 quasi nulla). (b2) **Ordine delle famiglie di parole**: il modello delle
famiglie vere applicato al v21 vede il 59% dell'ordine. Dettagli: QUADERNO, voci ia09 e ia10.

## vz: stato del voynichizzatore (chat del voynichizzatore, 4/10 alle 9:50)

**Versione corrente e scelta per la pubblicazione: v17** = v14 + cifratura robusta (scrypt, SHAKE-256, HMAC) + gabbia
delle pagine estratta dalle statistiche (nessuna pagina ha la gabbia di una pagina vera). Su 12 chiavi, Isidoro nascosto:
AUC e231 0,563 ± 0,008, e266 0,601 ± 0,006, pagella 15,0 su 17 raggiungibili, materie aggiunte 5,8 su 8, cancello della
riga 11 su 12, testo esatto 12 su 12. v15 (gabbia vera) e v16 (gabbia di un'altra pagina) sono pari entro l'errore.

Il pacchetto da pubblicare è pronto in `pubblico/voynichizzatore/` (lo costruisce `strumenti/costruisci_pubblico.py`);
**non è stato pubblicato**. Che cosa manca e che cosa decidere: `voynichizzatore/PUBBLICAZIONE.md`, §8.

## vz: stato del voynichizzatore (chat del voynichizzatore, 4/10 alle 7:00)

Sostituisce i numeri delle due sezioni seguenti. **Versione migliore: v14** (predefinita nello strumento).

| v14, Isidoro nascosto nel sacco | AUC e231 | AUC e266 | pagella (massimo 17) | materie aggiunte | cancello della riga | testo esatto |
|---|---|---|---|---|---|---|
| 12 chiavi nuove, mai usate per scegliere | 0,584 ± 0,007 | 0,609 ± 0,005 | 15,2 | 5,8 su 8 | 10 su 12 | 12 su 12 |
| tutte le 24 chiavi | 0,575 ± 0,006 | 0,600 ± 0,005 | 15,2 | 6,0 su 8 | 19 su 24 | 24 su 24 |
| per confronto: v5 del 3/10 (3 semi) | 0,816 | 0,917 | 16,3 | 2,7 su 8 | 0 su 3 | 3 su 3 |

- Giudice dell'e231 sotto l'obiettivo; giudice dell'e266 sulla soglia (0,60–0,61), non sotto; pagella non piena.
- I numeri "al banco" a tre semi scritti sotto erano un po' favorevoli: valgono le stime a 12 e 24 chiavi.
- Passi del 4/10 mattina: e413 (v13: κ e γ sul sacco completo; coppie viste altrove a posto), e414 (v14: giuntura delle
  unioni). Dettagli: QUADERNO, voci "vz:"; punto di ripartenza: `voynichizzatore/DIARIO.md`, ultima sezione.

## vz: stato del voynichizzatore (chat del voynichizzatore, 4/10 all'1:10)

Sostituisce la sezione seguente per i numeri; il resto di quella sezione (impianto, metodo, proprietà) resta valido.

| versione al banco (Isidoro nascosto, semi 7–9) | AUC e231 | AUC e266 | pagella (massimo 51) | estesa | cancello della riga |
|---|---|---|---|---|---|
| v5, la migliore del 3/10 | 0,816 | 0,917 | 49/54 | 57/78 | 0 su 3 |
| v10 | 0,550 | 0,662 | 50/54 | 63/78 | 0 su 3 |
| v11 | 0,565 | 0,647 | 47/54 | 61/78 | 3 su 3 |
| **v12** (predefinita nello strumento) | **0,546** | **0,600** | 45/54 | 62/78 | 2 su 3 |

- Il testo torna esatto in tutte le versioni; il messaggio sta nella scelta delle parole note di ogni pagina.
- **Correzione (4/10, 1:35): le stime da usare sono quelle su 12 chiavi**, non quelle del banco a tre chiavi qui sopra:
  v10 0,572 / 0,690, pagella 16,7, cancello 0 su 12; v11 0,579 / 0,634, pagella 14,9, cancello 9 su 12;
  **v12 0,576 / 0,619, pagella 15,0, cancello 11 su 12**. Il giudice dell'e266 resta circa 0,02 sopra l'obiettivo.
  La v12 domina la v11; fra v10 e v12 c'è un compromesso (più materie contro cancello e giudice forte).
- I due giudici sono all'obiettivo (≤ 0,6) di misura con la v12; la pagella piena no. Con la pagella di questo progetto
  il Voynich stesso prende 17 materie su 18 (perde il "gradiente": difetto del metro, e411).
- Lacune dichiarate e idee per il seguito: `voynichizzatore/DIARIO.md`, ultima sezione. Nota per la pubblicazione:
  `voynichizzatore/PUBBLICAZIONE.md` (niente è stato pubblicato; licenza della trascrizione da controllare).

## vz: stato del voynichizzatore (chat del voynichizzatore, 3/10 a mezzanotte)

Dettagli nel `QUADERNO.md` (voci che iniziano con "vz:") e nel diario `voynichizzatore/DIARIO.md`.

- **Versione corrente: v10** (predefinita in `voynichizzatore/voynichizzatore.py`). Banco e293, Isidoro XVII nascosto,
  semi 7–9: decodifica esatta, pagella 50/54, pagella estesa 63/78, AUC **0,550** (e231) e **0,662** (e266).
  La v5 faceva 49/54, 57/78, 0,816 e 0,917.
- **Impianto nuovo, "a pezzi"** (e400–e410). Del Voynich vero usa l'impaginazione e le statistiche:
  - **sacco di pagina** (`sacco.py`, `parole_nuove.py`): parole note dal lessico della sezione e lingua, con un
    carattere nei segni prestato da un'altra pagina; parole nuove da un modello dei segni imparato sulle parole uniche,
    in parte come unioni di due parole della pagina;
  - **disposizione** (`disposizione.py`): ogni parola va in un posto secondo la sua forma (inizio, fine riga, prime
    righe) e pochi legami deboli fra vicine (bordi, unione, ultimo e primo segno, parola sopra), con i pesi regolati
    sui valori grezzi del testo, mai sui giudici;
  - **nascondiglio** (`canale_sacco.py`): il messaggio cifrato sceglie quante volte compare ogni parola nota in ogni
    pagina; le scelte di grafia non si riscrivono più. Capacità circa 80.000 bit per libro.
- **Metodo:** si sostituisce un pezzo alla volta nel Voynich vero e si misura il costo di quel solo pezzo, con le
  previsioni scritte prima; al secondo fallimento sulla stessa strada si dichiara la lacuna.
- **Che cosa manca per "indistinguibile":** giudice dell'e266 a 0,66 (obiettivo 0,6); cancello della riga perso
  (e410 in corso); materie aggiunte mancate: prime righe come registro, scelte di riga, concordanza delle desinenze,
  coppie viste altrove; profilo pagina; ordine delle righe nella pagina (le due metà della pagina sono troppo simili).
- **Proprietà del Voynich emerse lavorando** (per il dossier): i bordi della riga contano molto più dell'ordine
  interno e l'ordine delle righe quasi niente (e400); il posto di una parola nella riga si prevede dalla sua forma
  (e401); le parole uniche portano i segni rari e stanno ai bordi (e403); l'identità di una pagina è sezione, lingua e
  un profilo dei segni, non parole ripetute (e404, e404b); un terzo delle "unioni attestate" viene da parole uniche
  fatte di due parole attaccate (e407); i finali di parole vicine si legano pochissimo (e408).

## Decisione di Davide del 3/10, 19:45: il voynichizzatore passa a un'altra chat

- **Questa chat fa solo ricerca sul Voynich**, non più modellazione né generatore.
- Il voynichizzatore (generatore, modello, nascondiglio, banco e293) passa a una nuova chat. Il passaggio di consegne
  completo è in `PASSAGGIO_VOYNICHIZZATORE.md`: obiettivo, stato verificato (migliore: v5), proprietà del testo da
  riprodurre, lezioni di metodo, mappa del codice, materiale da leggere.
- **Convivenza:**
  - la ricerca usa gli esperimenti e307–e399 e fino a 6 processi;
  - il voynichizzatore usa e400–e499 e fino a 10 processi;
  - QUADERNO e finestra di stato in comune, solo in aggiunta; le righe del voynichizzatore iniziano con `vz:`.
- L'indicazione "migliorare il voynichizzatore in automatico" (sezione delle 17:15) vale ora per l'altra chat.
- **Per la ricerca la domanda aperta più utile** viene dal modello del Voynich: che cosa rende ogni pagina diversa
  dalle altre (tipi di pagina, ordine, mani, lingue).

## 3/10/2026 — trasloco su un PC più potente

Il vecchio PC (i5-7200U, 2 core, 8 GB) era saturo.

**Decisione di Davide (3/10, 15:00): il vecchio PC non si usa più.** Tutto il lavoro si fa sul nuovo PC. Il vecchio ha chiuso e committato e269, e270 ed e275. Le corse doppie fatte qui (e269 ed e275 complete; e270 interrotta) sono in `esecuzioni/repliche/`, non committate, e vanno solo confrontate.

**Coordinamento fra i due PC (superato):**
- **Vecchio PC:** finisce gli esperimenti già avviati e ne committa i risultati. Non avvia altro.
- **Nuovo PC:** prende tutto ciò che non è ancora partito.
- **Prima di ogni commit sul nuovo PC:** `git pull --rebase`. Il QUADERNO riceve aggiunte da entrambi
  finché il vecchio non ha finito.

**Ancora in corso sul vecchio PC al momento del trasloco:**

| esperimento | che cosa | note |
|---|---|---|
| e243 | piano 18/18, passo 1: riuso esplicito autoreferenziale | già fallito al seme 7 (8/18, AUC 0,975); finisce i semi |
| e249 | pezzi delle parole come simboli | — |
| e269 | decifrazione sulle sole parole non copiate | — |
| e270 | parole nuove delle piante (e190 con profili di bigrammi) | — |
| e275 | generatore appreso dalla mistura dell'e259b | — |

**Verifica del trasloco: fatta.** e277 ed e278 rieseguiti sul nuovo PC danno risultati identici byte per byte
(QUADERNO, voce "Trasloco sul nuovo PC").

**Decisione di Davide (3/10):** anche e249, e269, e270 ed e275 si rilanciano sul nuovo PC, a costo di ripeterli.
- Chi finisce per primo committa i risultati.
- La seconda corsa **non sovrascrive**: si confronta con quella committata (come in `verifica_replica.py`) e
  l'esito va nel QUADERNO come replica.

## In esecuzione sul nuovo PC (code staccate, avviate il 3/10 alle 12:51)

| coda | esperimenti | note |
|---|---|---|
| gemelle | e257 | |
| sezioni | e276 | base e241 (e243b chiuso, AUC e266 0,947) |
| decifra1 | e222 → e219 | `PROCESSI=4` |
| decifra2 | e223 → e216 → e212b | `PROCESSI=4`; e212b con `RIPARTENZE=2`, come preregistrato |
| vecchio1 | e249 → e270 | ripetuti dal vecchio PC; e249 con `PROCESSI=2` |
| vecchio2 | e269 → e275 | ripetuti dal vecchio PC; e269 con `PROCESSI=2` |

La catena di decifrazione è divisa in due code: gli esperimenti non dipendono dai risultati l'uno dell'altro
(e223 usa solo i corpora dell'e219).

- **Numerali nelle ricette (strada nuova 4): tolta per ora** (3/10, 17:10). Manca un controllo positivo valido: serve un
  ricettario vero con le dosi scritte (tipo *Antidotarium Nicolai*), che nella cache non c'è; i numeri nello zodiaco sono
  già esclusi dall'e262. Si riprende se si trova il testo.

## Indicazione permanente di Davide (3/10, 17:15): migliorare in automatico, senza fermarsi

- Il voynichizzatore si migliora **a giri successivi** (v3, v4, …) con il ciclo avversario: diagnosi di che cosa usano i
  discriminatori → correzione → prova sui semi di ricerca (1, 2) → verifica preregistrata sui semi 7, 8, 9 → nuova
  versione. **Non serve il permesso di Davide a ogni passo**: si va avanti finché l'AUC non scende a 0,6, avvisandolo
  dei risultati importanti.
- Restano le regole del progetto: preregistrazione prima di ogni esperimento con un esito, semi di verifica mai usati per
  scegliere, QUADERNO aggiornato, niente squadre di agenti (costano troppo).
- **Regola dei giri (dal 3/10, dopo l'e292):** sui semi 1–2 un ritocco conta solo se dà almeno +4 di pagella estesa
  (18 materie + 8 aggiunte, somma dei due semi) oppure −0,02 di AUC a pagella estesa non peggiore. Differenze più
  piccole sono rumore fra semi.
- **Dove siamo (3/10, 18:50):** registro delle versioni in `voynichizzatore/versioni.py`, strumento unico
  `voynichizzatore/voynichizzatore.py`. v4 = bordi legati nella riga + scelte di riga per selezione (corpo6);
  v5 = v4 + δ 0,2 (parole di base dal lessico globale). Sui semi 1–2: v3 34 punti, AUC 0,857/0,931; v4 39; v5 39,
  AUC 0,816/0,923. Banco sui semi 7–9 in corso; giro 7 (prova_v7) in corso.

## Obiettivo finale chiarito da Davide (3/10, 15:50)

- Il **voynichizzatore**: si dà in mano un testo normale e restituisce un manoscritto indistinguibile dal Voynich
  (pagella 18/18 e discriminatori ad AUC ≤ 0,6), da cui con la chiave il testo torna esatto. Due pezzi: il
  generatore (il corpo, il lavoro in corso) e la codifica (`rassegna/voynichizzatore_progetto.md`, §7 e §11).
- **Quando funziona**, Davide vuole pubblicarlo: su GitHub o come sito (si incolla il testo, esce il manoscritto).
  - Va fatto in un **repo pubblico separato**, con solo il programma e le statistiche necessarie: questo repo resta
    privato e i dati di `dati/cache` non si ridistribuiscono. Prima si controllano le licenze della trascrizione.

## Diagnosi del generatore (3/10, 15:30): perché il discriminatore lo riconosce ancora

Sintesi della lettura di tutti i risultati e231–e266 (agenti, solo lettura; dettagli nell'uscita del workflow).

- **Il "muro" a 0,86 è il gruppo G3 dell'e231**, sei misure di parola: tipi su parole nella pagina (e241 0,68,
  Voynich 0,76), occorrenze uniche nella pagina (0,54 contro 0,64), deviazione della lunghezza (1,66 contro 1,58),
  lunghezza media, hapax, quota fra le 100 più frequenti. G3 da solo non è mai sceso sotto 0,868 in circa 35
  configurazioni; da solo vale 0,896 sull'e241, più dell'AUC complessiva.
- **Cause nel codice di `e233.genera`:** basi pescate dalla pagina vera **con reimmissione** e da un **tema di 3
  parole** che copre il 30% dei posti (costanti mai regolate); `dopo` spezza le parole (+9% di parole, più
  corte); la prima parola di riga viene da un elenco globale e non si varia; χ copia la parola precedente
  (coppie identiche 2,3% contro 1,0%); `e145.riscrivi` sceglie ch/sh senza guardare il segno prima.
- **Per arrivare a 0,6 devono scendere anche:** G8 prime righe (0,87), G6 coppie (0,80), G4 bordi di riga (0,69),
  G7 (0,68), G9 (0,66), G2 coppie di segni (0,65), G1 (0,63).
- **Tabella di marcia proposta** (stime, non misure):
  - A, riuso di pagina senza tema concentrato e senza reimmissione → **e251b** (in corso);
  - H, serbatoio per posizione (prime righe, inizio e fine riga) → **e268** (in corso) e seguenti;
  - C, spazi decisi nella scelta invece che dopo; E1, ch/sh con il segno precedente; D, lunghezza stazionaria
    nelle varianti; F, finestra di riga al posto di χ;
  - B, controllo del "prestito" (quanto l'AUC scende solo perché si copia dalla pagina vera) → e284, da fare.
- Riferimento vero dell'e241 sui semi di verifica: 15/18, AUC 0,873 (e231) e 0,961 (e266).

## Decisione di Davide del 3/10, 15:25 (sostituisce quella delle 15:20): priorità al generatore

- **Generatore al primo posto:** catena e251 → e252 → e267/e268 → e253 → e254, sempre almeno un esperimento
  in corso. Dopo ogni passo due numeri sui semi 7–9: pagella e AUC e231/e266 (riferimento e241: 15/18,
  0,873 / 0,961).
- **Decifrazione:** niente più prove lingua per lingua con il risolutore (troppo calcolo, rendimento
  basso). Solo strade nuove, pratiche e leggere (test statistici, abbinamenti, generatori ibridi).
  - e281 (prime righe, risolutore in sei lingue): **sospeso** dopo due minuti, nessun risultato.
  - e212c (verifica dei tre candidati dell'e212b) si lascia finire: chiude i falsi candidati.

## (superata) Decisione di Davide del 3/10, 15:20: metà generatore, metà decifrazione

- Sempre almeno un esperimento in corso per ciascuna delle due strade.
- **Generatore:** una catena sola, e251 → e252 → e267/e268 → e253 → e254. Dopo ogni passo si riportano due
  numeri sui semi 7–9: proprietà della pagella e AUC dei discriminatori e231/e266. Riferimento e241: 15/18,
  0,873 / 0,961 (e276).
- **Decifrazione:** solo prove strutturalmente diverse dal risolutore di sostituzione (e279 scelte di
  grafia, e280 etichette, e282 codice per categorie; e281 prime righe in corso). Niente altre varianti
  dello stesso attacco, salvo idee nuove.
- Niente squadre di agenti per progettare: costano troppo. Claude scrive direttamente.

## Decisioni di Davide del 3/10 pomeriggio

- **Generatore:** "facciamo di tutto perché scenda sotto il 60%". L'obiettivo è AUC del discriminatore
  ≤ 0,6 (passo 5 del piano). Appena ci si arriva, se ne fa una **prima versione** con Davide
  (voynichizzatore, e225). Le regole del piano restano: preregistrazioni e semi di verifica 7, 8, 9 mai
  usati per regolare.
- **Quattro strade nuove di decifrazione**, tutte da tentare con i controlli:
  1. **e279, il messaggio nelle scelte.** Le scelte di grafia di ogni riga (forme lunghe e corte, e206b)
     come canale nascosto, sul modello del cifrario di Bacone. L'altra metà della strada sono le sole
     parole non copiate (e269, in corso).
  2. **e280, le etichette come vocabolario.** Abbinare le etichette agli oggetti identificati (piante,
     stelle, recipienti), come in un dizionario illustrato; metodo dell'e27.
  3. **e281, le prime righe da sole.** Decifrare solo le prime righe dei paragrafi, che sono un registro
     a parte (e273).
  4. **e282, codice per categorie con riempitivi.** L'ibrido di D'Imperio (`rassegna/lingue_filosofiche.md`,
     e39 mai fatto): parole di un codice per categorie alternate a copie.
- **e194:** Davide non può annotare a mano. Va riprogettato in modo automatico: controllo positivo con le
  etichette *ch*/*sh* della trascrizione, controllo a vista fatto da Claude sulle immagini.
- **Velocità:** Claude ottimizza il risolutore dell'e17 e il generatore nel worktree
  `C:\Users\davide\voynich_veloce` (ramo `velocita`). Le modifiche entrano in `main` solo se i risultati
  restano identici byte per byte e quando le code non hanno esperimenti in attesa.

## Da fare (in ordine)

1. ~~**e257** (righe gemelle).~~ In esecuzione.
2. ~~**Catena di decifrazione:** e222 → e219 → e223 → e216 → e212b.~~ In esecuzione.
3. ~~**e276** (κ e χ per sezione).~~ In esecuzione.
4. **Piano 18/18, passo 2 (e251).**
   - Il passo 1 è chiuso con la lacuna dichiarata (e243 ed e243b non superati).
   - Il codice attuale è costruito sul generatore dell'e243, che ha fallito.
   - Va rifatto sopra l'e241, con un'**integrazione alla preregistrazione**
     committata prima.
   - Poi **e252** (12 interruttori di riga).
5. **Da scrivere:**
   - **e267**, modulo etichette: le etichette sono un sistema a parte che copia le etichette vicine;
   - **e268**, registro delle prime righe: lessico d'apertura per sezione, *opch-*, *qopch-*, *pch-*
     (e273, e278).
6. **Poi:** e253 (taratura congiunta), e254 (ciclo avversario, obiettivo AUC ≤ 0,6), e225
   (voynichizzatore).
   - Da decidere fra la strada costruita a mano e quella appresa (e275).
7. **Piccoli:**
   - e278b: la stessa misura con gruppi di uguale grandezza;
   - semi in parallelo negli esperimenti sui generatori.
8. **Più avanti:** e194, ridisegno ch/sh ad alta risoluzione, insieme a Davide.

## Dove siamo, in breve

- **Generatore migliore:** e241 (pagella 16/18, AUC e231 0,874, AUC e266 0,937).
  - Mancano ancora: verticale, formule, R delle parole rare (Voynich 1,96, generatore ~50), registro delle
    prime righe, varietà di pagina, etichette.
  - Il discriminatore (e243b, e231) vede nel generatore:
    - lunghezze delle parole più disperse;
    - meno parole frequenti e meno parole diverse nella pagina;
    - parole vicine meno simili.
- **Decifrazione:** tutti gli attacchi danno "nessuna lettura". I candidati dell'e217 erano artefatti.
- **Procedimento accertato:**
  - copia "a vista" dalla riga sopra;
  - 12 scelte di grafia per riga;
  - parole spezzate e prefissi staccati;
  - registro d'apertura dei paragrafi, ma senza formule fisse (e278);
  - nessuna isola di testo diverso (e274);
  - ~11 bit per parola non spiegati dalla copia.
