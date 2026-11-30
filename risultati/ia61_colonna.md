# IA61 — La prova della colonna (chiusura dell'ipotesi D)

Preregistrazione: `preregistrazioni/ia61.md`. Solo numeri e nomi di tavole; nessun testo delle fonti. Le tavole E1, C2, N1, M1 sono **ricostruite col calcolo, non trascritte**; V-F, V-L, V-K, F-N sono **tavole vere** (Project Gutenberg n. 29622, 1912). Misura dell'e3a29 (colonne 2, 3, 4 e penultima; coppie di righe con almeno 5 parole), nullo esatto, regola sul rapporto con la soglia di Bonferroni (z ≥ 3.23, coda ≤ 0.000625).

## Il Voynich rifatto con il codice dell'e3a29 (riproduzione)

Coppie di righe: 2200 (e3a29: 2200). **Riprodotta**.

| chiave · colonna | osservata | nullo | rapporto | z | esito | scarto rapporto | scarto z |
|---|---|---|---|---|---|---|---|
| stessi primi 2 segni · colonna 2 | 0.1118 | 0.0896 | 1.25 | 3.6 | ripete nella stessa colonna | 0.0000 | 0.000 |
| stessi primi 2 segni · colonna 3 | 0.0995 | 0.0895 | 1.11 | 1.7 | indifferente | 0.0000 | 0.000 |
| stessi primi 2 segni · colonna 4 | 0.0995 | 0.0894 | 1.11 | 1.7 | indifferente | 0.0000 | 0.000 |
| stessi primi 2 segni · colonna penultima | 0.0923 | 0.0893 | 1.03 | 0.5 | indifferente | 0.0000 | 0.000 |
| parola uguale · colonna 2 | 0.0177 | 0.0129 | 1.37 | 2.1 | indifferente | 0.0000 | 0.000 |
| parola uguale · colonna 3 | 0.0109 | 0.0131 | 0.83 | -0.9 | indifferente | 0.0000 | 0.000 |
| parola uguale · colonna 4 | 0.0173 | 0.0131 | 1.32 | 1.7 | indifferente | 0.0000 | 0.000 |
| parola uguale · colonna penultima | 0.0127 | 0.0128 | 0.99 | -0.1 | indifferente | 0.0000 | 0.000 |

Rapporti del Voynich nel file dell'e3a29: da 0.83 a 1.37 (nessuno ≥ 2 o ≤ 0,5).

## Le tavole

| tavola | origine | righe | caselle | coppie | etichetta | caselle segnalate |
|---|---|---|---|---|---|---|
| E1 tavola pasquale con l'epatta classica | calcolata | 532 | 6248 | 530 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete*; stessi primi 2 segni · colonna 3 · ripete*; stessi primi 2 segni · colonna 4 · ripete*; stessi primi 2 segni · colonna penultima · ripete*; parola uguale · colonna 2 · non ripete*; parola uguale · colonna 3 · non ripete*; parola uguale · colonna 4 · non ripete* |
| C2 calendario perpetuo a 12 mesi | calcolata | 31 | 1295 | 29 | **colonne forti** | stessi primi 2 segni · colonna penultima · ripete*; parola uguale · colonna 4 · ripete* |
| N1 tavola pasquale, sole colonne di numeri | calcolata | 532 | 2660 | 530 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete*; stessi primi 2 segni · colonna 3 · ripete*; stessi primi 2 segni · colonna 4 · non ripete*; stessi primi 2 segni · colonna penultima · non ripete*; parola uguale · colonna 2 · non ripete*; parola uguale · colonna 3 · non ripete*; parola uguale · colonna 4 · non ripete*; parola uguale · colonna penultima · non ripete* |
| M1 moti medi di sole e luna, un anno per riga | calcolata | 532 | 6916 | 530 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete*; stessi primi 2 segni · colonna 3 · ripete*; stessi primi 2 segni · colonna penultima · non ripete*; parola uguale · colonna 2 · ripete*; parola uguale · colonna 3 · ripete*; parola uguale · colonna 4 · non ripete*; parola uguale · colonna penultima · non ripete* |
| V-F feste mobili 1912-1961 | vera | 50 | 1000 | 48 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete*; stessi primi 2 segni · colonna penultima · ripete*; parola uguale · colonna penultima · ripete* |
| V-L tavola delle letture | vera | 419 | 4575 | 269 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete; stessi primi 2 segni · colonna penultima · ripete*; parola uguale · colonna 2 · ripete*; parola uguale · colonna penultima · ripete* |
| V-K calendario 1912 (numeri e lettere) | vera | 365 | 749 | 0 | **non misurabile** | – |
| F-N feste mobili 1912-1961, soli numeri | vera | 50 | 550 | 48 | **colonne forti** | stessi primi 2 segni · colonna 2 · ripete* |

### Valori colonna per colonna

| tavola | chiave | colonna | osservate | attese | rapporto | z di riga | esito |
|---|---|---|---|---|---|---|---|
| E1 | stessi primi 2 segni | colonna 2 | 283 | 53.5 | 5.29 | 31.6 | ripete (forte) |
| E1 | stessi primi 2 segni | colonna 3 | 336 | 53.5 | 6.28 | 39.0 | ripete (forte) |
| E1 | stessi primi 2 segni | colonna 4 | 379 | 53.5 | 7.08 | 44.9 | ripete (forte) |
| E1 | stessi primi 2 segni | colonna penultima | 147 | 53.5 | 2.75 | 12.9 | ripete (forte) |
| E1 | parola uguale | colonna 2 | 0 | 13.0 | 0.00 | -3.6 | non ripete (forte) |
| E1 | parola uguale | colonna 3 | 0 | 13.0 | 0.00 | -3.6 | non ripete (forte) |
| E1 | parola uguale | colonna 4 | 0 | 13.0 | 0.00 | -3.6 | non ripete (forte) |
| E1 | parola uguale | colonna penultima | 4 | 13.0 | 0.31 | -2.5 | indifferente |
| C2 | stessi primi 2 segni | colonna 2 | 0 | 4.2 | 0.00 | -2.1 | pochi dati |
| C2 | stessi primi 2 segni | colonna 3 | 7 | 4.2 | 1.66 | 1.4 | pochi dati |
| C2 | stessi primi 2 segni | colonna 4 | 9 | 4.2 | 2.13 | 2.4 | pochi dati |
| C2 | stessi primi 2 segni | colonna penultima | 18 | 4.2 | 4.26 | 6.8 | ripete (forte) |
| C2 | parola uguale | colonna 2 | 0 | 1.1 | 0.00 | -1.1 | pochi dati |
| C2 | parola uguale | colonna 3 | 1 | 1.1 | 0.94 | -0.1 | pochi dati |
| C2 | parola uguale | colonna 4 | 9 | 1.1 | 8.42 | 7.9 | ripete (forte) |
| C2 | parola uguale | colonna penultima | 0 | 1.1 | 0.00 | -1.1 | pochi dati |
| N1 | stessi primi 2 segni | colonna 2 | 336 | 145.0 | 2.32 | 18.1 | ripete (forte) |
| N1 | stessi primi 2 segni | colonna 3 | 379 | 145.0 | 2.61 | 22.2 | ripete (forte) |
| N1 | stessi primi 2 segni | colonna 4 | 0 | 145.0 | 0.00 | -13.7 | non ripete (forte) |
| N1 | stessi primi 2 segni | colonna penultima | 0 | 145.0 | 0.00 | -13.7 | non ripete (forte) |
| N1 | parola uguale | colonna 2 | 0 | 26.9 | 0.00 | -5.7 | non ripete (forte) |
| N1 | parola uguale | colonna 3 | 0 | 26.9 | 0.00 | -5.7 | non ripete (forte) |
| N1 | parola uguale | colonna 4 | 0 | 26.9 | 0.00 | -5.7 | non ripete (forte) |
| N1 | parola uguale | colonna penultima | 0 | 26.9 | 0.00 | -5.7 | non ripete (forte) |
| M1 | stessi primi 2 segni | colonna 2 | 528 | 73.3 | 7.20 | 54.6 | ripete (forte) |
| M1 | stessi primi 2 segni | colonna 3 | 494 | 73.3 | 6.74 | 50.5 | ripete (forte) |
| M1 | stessi primi 2 segni | colonna 4 | 48 | 73.3 | 0.65 | -3.0 | indifferente |
| M1 | stessi primi 2 segni | colonna penultima | 34 | 73.3 | 0.46 | -4.7 | non ripete (forte) |
| M1 | parola uguale | colonna 2 | 526 | 19.5 | 26.97 | 112.5 | ripete (forte) |
| M1 | parola uguale | colonna 3 | 401 | 19.5 | 20.56 | 84.8 | ripete (forte) |
| M1 | parola uguale | colonna 4 | 0 | 19.5 | 0.00 | -4.3 | non ripete (forte) |
| M1 | parola uguale | colonna penultima | 0 | 19.5 | 0.00 | -4.3 | non ripete (forte) |
| V-F | stessi primi 2 segni | colonna 2 | 22 | 2.3 | 9.42 | 12.4 | ripete (forte) |
| V-F | stessi primi 2 segni | colonna 3 | 0 | 2.3 | 0.00 | -1.5 | pochi dati |
| V-F | stessi primi 2 segni | colonna 4 | 0 | 2.3 | 0.00 | -1.5 | pochi dati |
| V-F | stessi primi 2 segni | colonna penultima | 31 | 2.3 | 13.27 | 18.0 | ripete (forte) |
| V-F | parola uguale | colonna 2 | 0 | 1.8 | 0.00 | -1.3 | pochi dati |
| V-F | parola uguale | colonna 3 | 0 | 1.8 | 0.00 | -1.3 | pochi dati |
| V-F | parola uguale | colonna 4 | 0 | 1.8 | 0.00 | -1.3 | pochi dati |
| V-F | parola uguale | colonna penultima | 31 | 1.8 | 16.99 | 21.0 | ripete (forte) |
| V-L | stessi primi 2 segni | colonna 2 | 85 | 46.3 | 1.84 | 6.0 | ripete |
| V-L | stessi primi 2 segni | colonna 3 | 44 | 46.3 | 0.95 | -0.4 | indifferente |
| V-L | stessi primi 2 segni | colonna 4 | 40 | 46.3 | 0.86 | -1.0 | indifferente |
| V-L | stessi primi 2 segni | colonna penultima | 150 | 46.3 | 3.24 | 16.0 | ripete (forte) |
| V-L | parola uguale | colonna 2 | 68 | 31.1 | 2.19 | 6.5 | ripete (forte) |
| V-L | parola uguale | colonna 3 | 39 | 31.1 | 1.25 | 1.4 | indifferente |
| V-L | parola uguale | colonna 4 | 25 | 31.1 | 0.80 | -1.1 | indifferente |
| V-L | parola uguale | colonna penultima | 148 | 31.1 | 4.76 | 20.5 | ripete (forte) |
| V-K | stessi primi 2 segni | colonna 2 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | stessi primi 2 segni | colonna 3 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | stessi primi 2 segni | colonna 4 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | stessi primi 2 segni | colonna penultima | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | parola uguale | colonna 2 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | parola uguale | colonna 3 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | parola uguale | colonna 4 | 0 | 0.0 | – | 0.0 | pochi dati |
| V-K | parola uguale | colonna penultima | 0 | 0.0 | – | 0.0 | pochi dati |
| F-N | stessi primi 2 segni | colonna 2 | 22 | 1.9 | 11.72 | 15.0 | ripete (forte) |
| F-N | stessi primi 2 segni | colonna 3 | 0 | 1.9 | 0.00 | -1.4 | pochi dati |
| F-N | stessi primi 2 segni | colonna 4 | 0 | 1.9 | 0.00 | -1.4 | pochi dati |
| F-N | stessi primi 2 segni | colonna penultima | 0 | 1.9 | 0.00 | -1.4 | pochi dati |
| F-N | parola uguale | colonna 2 | 0 | 1.6 | 0.00 | -1.3 | pochi dati |
| F-N | parola uguale | colonna 3 | 0 | 1.6 | 0.00 | -1.3 | pochi dati |
| F-N | parola uguale | colonna 4 | 0 | 1.6 | 0.00 | -1.3 | pochi dati |
| F-N | parola uguale | colonna penultima | 0 | 1.6 | 0.00 | -1.3 | pochi dati |

## Controlli

- **Negativo** (caselle interne rimescolate dentro la riga): E1 0/40 semi con segnalate, |z medio| max 0.27, passa; C2 0/40 semi con segnalate, |z medio| max 0.28, passa; N1 0/40 semi con segnalate, |z medio| max 0.25, passa; M1 1/40 semi con segnalate, |z medio| max 0.20, passa; V-F 0/40 semi con segnalate, |z medio| max 0.34, passa; V-L 0/40 semi con segnalate, |z medio| max 0.23, passa; V-K non misurabile; F-N 0/40 semi con segnalate, |z medio| max 0.28, passa
- **Dose zero** (solo sacco): zipf 0/40 semi con segnalate, passa; vulgata 0/40 semi con segnalate, passa
- **Coerenza** (una tavola con colonne è visibile al 100% nel sacco): E1 sì; C2 sì; N1 sì; M1 sì; V-F sì; V-L sì; F-N sì

**Cancello:** aperto.

## Il tetto: righe di tavola nascoste senza essere viste (sacco con la struttura del manoscritto, 2200 coppie)

Quota di semi in cui almeno una casella è segnalata, per dose di coppie di tavola piantate (blocchi di 25 righe consecutive). Visibile = almeno il 90%.

### Sacco a Zipf (tassi tarati sui nulli dell'e3a29)

| tavola | 100% | 50% | 25% | 10% | 5% | 2% | 1% | tetto |
|---|---|---|---|---|---|---|---|---|
| E1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.10 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| C2 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.13 | 0.00 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| N1 | 1.00 | 1.00 | 1.00 | 1.00 | 0.63 | 0.10 | 0.07 | la dose piu' alta non visibile e' 5% (circa 110 coppie) |
| M1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.70 | la dose piu' alta non visibile e' 1% (circa 22 coppie) |
| V-F | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.90 | 0.20 | la dose piu' alta non visibile e' 1% (circa 22 coppie) |
| V-L | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.43 | 0.13 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| V-K | – | – | – | – | – | – | – | – |
| F-N | 1.00 | 1.00 | 1.00 | 1.00 | 0.50 | 0.03 | 0.00 | la dose piu' alta non visibile e' 5% (circa 110 coppie) |

### Sacco di latino (Vulgata a caso)

| tavola | 100% | 50% | 25% | 10% | 5% | 2% | 1% | tetto |
|---|---|---|---|---|---|---|---|---|
| E1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.90 | 0.20 | la dose piu' alta non visibile e' 1% (circa 22 coppie) |
| C2 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.40 | 0.10 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| N1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.40 | 0.00 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| M1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | visibile a tutte le dosi provate (tetto sotto 1%) |
| V-F | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | la dose piu' alta non visibile e' 1% (circa 22 coppie) |
| V-L | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.30 | 0.10 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |
| V-K | – | – | – | – | – | – | – | – |
| F-N | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.10 | 0.00 | la dose piu' alta non visibile e' 2% (circa 44 coppie) |

### Che quota di righe di tavola basterebbe a dare la sola casella debole del Voynich?

Dose che porta il rapporto medio di «stessi primi 2 segni, colonna 2» a 1,25 (il valore dell'e3a29), per interpolazione fra le dosi provate (sacco a Zipf): E1 5.4%; C2 fuori dalle dosi provate; N1 7.5%; M1 2.3%; V-F 5.1%; V-L 17.9%; V-K fuori dalle dosi provate; F-N 4.8%.

## Testi con senso tagliati come il manoscritto (descrittivo, fuori dal cancello)

| testo | parole | coppie | etichetta | rapporto minimo – massimo | caselle segnalate |
|---|---|---|---|---|---|
| Historical - Latin - Literary - NT (Vulgate) | 34863 | 2200 | nessuna colonna | 0.88 – 1.21 | – |
| Historical - English - Literary - NT (KJV) | 34863 | 2200 | nessuna colonna | 0.82 – 1.06 | – |
| Historical - Italian - Literary - NT - Diodati | 34863 | 2200 | nessuna colonna | 0.71 – 1.35 | – |
| Historical - Sanskrit - Literary - Mahabharata | 34863 | 2200 | nessuna colonna | 0.47 – 1.30 | – |
| Historical - Latin - Technical - Pliny's Natural History | 34863 | 2200 | nessuna colonna | 0.56 – 0.98 | – |
| Historical - German - Technical - German Herbarium | 13015 | 922 | nessuna colonna | 0.86 – 1.72 | – |

## Esito

**la colonna separa il Voynich dalle tavole**.

Tavole che contano: E1; C2; N1; M1; V-F; V-L; F-N.

Limite: una tavola le cui colonne non hanno tipo fisso (caselle indipendenti) non si vedrebbe; e le tavole ricostruite col calcolo sono scelte da noi. Non è una decifrazione.

