# IA46 — La riga è un sacco di parole? Ripetizione per distanza con un solo atteso, e chi non evita di ripetere

Preregistrazione: `preregistrazioni/ia46.md`. Solo numeri e nomi di testi pubblici; nessun testo della trascrizione.

O/E = coppie identiche osservate diviso coppie attese se le parole stanno in ordine a caso dentro la riga (atteso esatto, senza simulazioni). Parole di bordo tolte; righe con almeno 8 parole interne. Intervalli al 95% ricampionando i bifogli (per i testi di confronto blocchi di 25 righe).

## Controlli

- **Positivo 1 (memoria corta piantata):** C medio 0.60, passati 10 semi su 10 → passa.
- **Positivo 2 (Vulgata in righe finte):** O/E(1) 0.10 (0.05 – 0.19), attesi 250 → passa.
- **Negativo 1 (sacco: interne rimescolate, 20 semi):** media di O/E per d: d1 1.008, d2 1.002, d3 0.984, d4 0.999, d5 0.983, d6 1.021. Semi con tutte le d in 0,95–1,05: 0; semi con C che contiene 0: 20; alla lettera del mandato (tutte le d e C, 19 semi su 20): 0 semi → non passa; criterio calibrato (preregistrazione): passa.
- **Negativo 2 (la misura vecchia sullo stesso testo rimescolato):** rapporto del calo (eccesso a 7–10 su eccesso a 1–4) mediana 0.48; sotto 0,5 in 13 semi su 20 (valutabili 20). Eccesso medio 1–4 0.00597, 7–10 0.00292. **Artefatto dimostrato.**
- **Cancello dei controlli:** aperto.

## Parte A — manoscritto

Esito (ZL e Takahashi, normale e severa, devono concordare): **incerto (le celle non concordano)**.

| cella | righe | unità | coppie per d=1..6 | O/E(1) | O/E(2–3) | O/E(4–6) | C = O/E(1–3) − O/E(4–6) | esito |
|---|---|---|---|---|---|---|---|---|
| ZL, normale | 1653 | 49 | 13780, 12127, 10474, 8821, 7168, 5515 | 0.86 (0.74–0.98) | 1.11 (1.00–1.20) | 1.06 (0.98–1.16) | -0.046 (-0.227–0.093) | sacco |
| ZL, severa | 578 | 33 | 4629, 4051, 3473, 2895, 2317, 1739 | 0.77 (0.55–0.97) | 1.06 (0.91–1.21) | 1.13 (0.93–1.36) | -0.173 (-0.538–0.150) | incerto |
| Takahashi, normale | 1601 | 50 | 13142, 11541, 9940, 8339, 6738, 5137 | 0.91 (0.79–1.05) | 1.10 (0.99–1.18) | 0.99 (0.91–1.10) | 0.040 (-0.132–0.165) | sacco |
| Takahashi, severa | 509 | 31 | 4015, 3506, 2997, 2488, 1979, 1470 | 0.89 (0.65–1.12) | 0.99 (0.80–1.16) | 1.03 (0.82–1.27) | -0.079 (-0.477–0.259) | sacco |

Ripetizioni attese (E) e osservate (O) per gruppo, parole identiche, ZL normale:

| gruppo | O/E (IC) | O | E |
|---|---|---|---|
| d1 | 0.86 (0.74 – 0.98) | 129 | 150 |
| d2 | 1.17 (0.98 – 1.37) | 155 | 132 |
| d3 | 1.02 (0.86 – 1.18) | 117 | 114 |
| d4 | 1.08 (0.91 – 1.30) | 104 | 96 |
| d5 | 0.97 (0.75 – 1.19) | 76 | 79 |
| d6 | 1.15 (0.92 – 1.40) | 70 | 61 |
| d2-3 | 1.11 (1.00 – 1.20) | 272 | 246 |
| d4-6 | 1.06 (0.98 – 1.16) | 250 | 236 |

Coppie "a una modifica" (descrittivo, stesso disegno): d1: 0.97 (0.88–1.05); d2-3: 1.03 (0.99–1.07); d4-6: 1.03 (0.98–1.09).

### Descrittivo (ZL normale): lingua, mani, sezioni

| gruppo | righe | unità | E(1–6) | O/E(1) | O/E(2–3) | O/E(4–6) | C |
|---|---|---|---|---|---|---|---|
| lingua A | 283 | 27 | 112 | 0.85 | 1.00 | 1.17 | -0.228 (-0.719–0.396) |
| lingua B | 1358 | 20 | 513 | 0.87 | 1.12 | 1.04 | -0.016 (-0.175–0.098) |
| mano 1 | 241 | 26 | 102 | 0.84 | 1.01 | 1.15 | -0.198 (-0.744–0.495) |
| mano 2 | 540 | 11 | 246 | 0.75 | 1.14 | 1.07 | -0.074 (-0.437–0.140) |
| mano 3 | 784 | 8 | 255 | 0.94 | 1.08 | 1.04 | -0.013 (-0.157–0.065) |
| mano 4 | 12 | 2 | 7 | 0.66 | 1.97 | 0.78 | 0.695 (0.568–1.556) |
| mano 5 | 43 | 2 | 10 | 1.32 | 1.60 | 0.55 | 0.939 (0.922–0.972) |
| sezione A | 5 | 1 | 3 | 1.55 | 0.95 | 1.00 | 0.176 (0.176–0.176) |
| sezione B | 252 | 5 | 138 | 0.68 | 1.32 | 0.96 | 0.120 (-0.021–0.270) |
| sezione C | 17 | 3 | 9 | 0.48 | 1.44 | 0.57 | 0.513 (0.118–1.556) |
| sezione H | 328 | 31 | 101 | 0.98 | 0.88 | 1.20 | -0.281 (-0.637–0.126) |
| sezione P | 108 | 3 | 59 | 0.54 | 0.99 | 1.32 | -0.503 (-1.271–0.690) |
| sezione S | 792 | 7 | 258 | 0.96 | 1.07 | 1.04 | -0.006 (-0.143–0.063) |
| sezione T | 151 | 4 | 63 | 0.95 | 1.19 | 0.95 | 0.149 (-0.586–1.100) |

### Accanto: la misura vecchia (e3a87) sul manoscritto

Eccesso medio a 1–4 parole 0.00653, a 7–10 parole 0.00108, rapporto (calo) **0.17**. Sul testo rimescolato (negativo 2) il rapporto mediano è 0.48.

| d | coppie | quota vera | quota riscritta | eccesso |
|---|---|---|---|---|
| 1 | 26923 | 0.00929 | 0.00301 | 0.00628 |
| 2 | 23358 | 0.01053 | 0.00337 | 0.00716 |
| 3 | 19744 | 0.00998 | 0.00341 | 0.00656 |
| 4 | 16293 | 0.00970 | 0.00369 | 0.00601 |
| 5 | 13070 | 0.00719 | 0.00385 | 0.00335 |
| 6 | 10121 | 0.00820 | 0.00296 | 0.00524 |
| 7 | 7471 | 0.00482 | 0.00388 | 0.00094 |
| 8 | 5139 | 0.00486 | 0.00344 | 0.00143 |
| 9 | 3227 | 0.00403 | 0.00326 | 0.00077 |
| 10 | 1803 | 0.00444 | 0.00317 | 0.00127 |
| 11 | 931 | 0.00430 | 0.00342 | 0.00088 |
| 12 | 456 | 0.00658 | 0.00374 | 0.00284 |

## Parte B — chi non evita di ripetere

Testi tagliati in righe finte lunghe come quelle del manoscritto (fino a 60000 parole per testo); O/E(1) con le parole interne; "non evita" = O/E(1) ≥ 0,90 con intervallo che contiene 1 e almeno 30 ripetizioni attese; con meno, "pochi dati".

| categoria | testi | classi | O/E(1) min – mediana – max |
|---|---|---|---|
| lingue | 56 | evita 28, incerto 1, pochi dati 27 | 0.01 – 0.09 – 0.80 |
| versi | 2 | evita 1, pochi dati 1 | 0.24 – 0.24 – 0.24 |
| elenchi | 4 | evita 1, pochi dati 3 | 0.05 – 0.05 – 0.05 |
| preghiere | 6 | pochi dati 6 | – – – – – |
| ricette | 1 | pochi dati 1 | – – – – – |
| gibberish | 1 | pochi dati 1 | – – – – – |
| scribi | 82 | evita 8, pochi dati 74 | 0.02 – 0.06 – 0.12 |
| v21 | 24 | incerto 7, non evita 17 | 0.76 – 0.95 – 1.05 |
| generatori | 10 | evita 4, incerto 1, non evita 1, pochi dati 1, ripete piu del caso 3 | 0.48 – 0.79 – 2.47 |
| reti ia07 (con) | 20 | non evita 6, ripete piu del caso 14 | 1.10 – 1.23 – 1.43 |
| reti ia07 (senza) | 20 | non evita 6, ripete piu del caso 14 | 0.90 – 1.22 – 1.37 |
| reti ia20 (M1) | 10 | non evita 2, ripete piu del caso 8 | 1.15 – 1.24 – 1.36 |
| reti ia20 (M2) | 10 | non evita 5, ripete piu del caso 5 | 1.07 – 1.19 – 1.42 |
| reti ia20 (M3) | 10 | incerto 1, non evita 6, ripete piu del caso 3 | 0.84 – 1.04 – 1.30 |
| reti ia20 (M4) | 10 | incerto 1, non evita 5, ripete piu del caso 4 | 0.88 – 1.14 – 1.22 |
| reti ia20 (M5) | 10 | non evita 3, ripete piu del caso 7 | 0.94 – 1.19 – 1.27 |
| reti ia35 (vero, bestA) | 8 | non evita 1, ripete piu del caso 7 | 1.12 – 1.24 – 1.28 |
| reti ia35 (vero, best) | 16 | non evita 3, ripete piu del caso 13 | 1.07 – 1.24 – 1.36 |
| reti ia35 (vero, cas1) | 4 | non evita 3, ripete piu del caso 1 | 1.07 – 1.11 – 1.27 |
| reti ia35 (vero, cas2) | 4 | ripete piu del caso 4 | 1.14 – 1.21 – 1.30 |
| reti ia35 (vero, cas3) | 4 | non evita 1, ripete piu del caso 3 | 1.02 – 1.24 – 1.29 |
| reti ia35 (vero, cas4) | 4 | non evita 2, ripete piu del caso 2 | 1.12 – 1.17 – 1.30 |
| reti ia35 (vero, ia33A) | 8 | ripete piu del caso 8 | 1.25 – 1.31 – 1.36 |
| reti ia35 (vero, ia33C) | 8 | ripete piu del caso 8 | 1.30 – 1.38 – 1.45 |
| reti ia35 (vero, neuA) | 4 | non evita 2, ripete piu del caso 2 | 1.16 – 1.22 – 1.25 |
| reti ia35 (vero, neuC) | 4 | non evita 3, ripete piu del caso 1 | 1.15 – 1.15 – 1.27 |
| reti ia35 (struttura2, bestA) | 8 | non evita 8 | 0.91 – 1.01 – 1.13 |
| reti ia35 (struttura2, best) | 16 | non evita 15, ripete piu del caso 1 | 0.96 – 1.06 – 1.17 |
| reti ia35 (struttura2, cas1) | 4 | non evita 2, ripete piu del caso 2 | 0.90 – 1.17 – 1.49 |
| reti ia35 (struttura2, cas2) | 4 | non evita 1, ripete piu del caso 3 | 1.19 – 1.28 – 1.34 |
| reti ia35 (struttura2, cas3) | 4 | pochi dati 4 | – – – – – |
| reti ia35 (struttura2, cas4) | 4 | non evita 2, ripete piu del caso 2 | 1.09 – 1.23 – 1.30 |
| reti ia35 (struttura2, gem) | 16 | ripete piu del caso 16 | 1.47 – 1.59 – 1.76 |
| reti ia35 (struttura2, ia33A) | 8 | ripete piu del caso 8 | 1.27 – 1.34 – 1.56 |
| reti ia35 (struttura2, ia33C) | 8 | non evita 4, ripete piu del caso 4 | 1.05 – 1.27 – 1.49 |
| reti ia35 (struttura2, neuA) | 4 | non evita 3, ripete piu del caso 1 | 1.01 – 1.11 – 1.26 |
| reti ia35 (struttura2, neuC) | 4 | non evita 2, ripete piu del caso 2 | 1.02 – 1.23 – 1.31 |
| reti ia35 (struttura2, orac2) | 8 | ripete piu del caso 8 | 1.49 – 1.72 – 1.87 |
| reti ia35 (struttura2, orac) | 16 | ripete piu del caso 16 | 1.48 – 1.70 – 1.94 |

**Testi con senso che non evitano (o ripetono più del caso):** nessuno.
**Scritti a mano che non evitano:** nessuno.
**Mancanti o non letti:** nessuno.
**Testi di numeri (calendari, computi, tavole):** non c'è nel corpus nessun testo fatto di sole tabelle di numeri; il più vicino è la lista di anni e consoli dei Fasti di Idazio.

### Per testo (esclusi i libri delle reti, riassunti per gruppo nel file json)

| testo | categoria | righe | O/E(1) (IC) | attesi | classe | tutte le parole |
|---|---|---|---|---|---|---|
| Historical - Anglo-Saxon - Literary - NT - Hatton Gospels | lingue | 2628 | 0.27 (0.20–0.36) | 237 | evita | 0.25 |
| Historical - Anglo-Saxon - Technical - Leechbook | lingue | 17 | 0.00 (0.00–0.00) | 0 | pochi dati | 0.00 |
| Historical - Arabic - Literary - Quran | lingue | 2628 | 0.09 (0.03–0.15) | 93 | evita | 0.07 |
| Historical - Arabic - Technical - Avicenna | lingue | 2628 | 0.13 (0.08–0.20) | 150 | evita | 0.14 |
| Historical - English - Literary - NT (KJV) | lingue | 2628 | 0.04 (0.02–0.06) | 308 | evita | 0.04 |
| Historical - English - Technical - Secreta Alberti | lingue | 754 | 0.08 (0.02–0.15) | 92 | evita | 0.08 |
| Historical - Flemish - Literary - NT | lingue | 890 | 0.12 (0.03–0.27) | 81 | evita | 0.09 |
| Historical - Flemish - Technical - Cruydeboeck | lingue | 319 | 0.04 (0.00–0.14) | 25 | pochi dati | 0.03 |
| Historical - French - Literary - NT - Martin | lingue | 2628 | 0.04 (0.01–0.07) | 251 | evita | 0.04 |
| Historical - German - Literary - NT - Luther | lingue | 2628 | 0.07 (0.03–0.13) | 269 | evita | 0.06 |
| Historical - German - Technical - German Herbarium | lingue | 426 | 0.05 (0.00–0.17) | 21 | pochi dati | 0.04 |
| Historical - Greek - Literary - NT - Textus Receptus | lingue | 2628 | 0.07 (0.02–0.15) | 220 | evita | 0.07 |
| Historical - Greek - Technical - De odoribus | lingue | 125 | 0.00 (0.00–0.00) | 13 | pochi dati | 0.00 |
| Historical - Italian - Literary - NT - Diodati | lingue | 2628 | 0.05 (0.02–0.08) | 148 | evita | 0.05 |
| Historical - Italian - Technical - Della Pittura | lingue | 565 | 0.00 (0.00–0.00) | 20 | pochi dati | 0.00 |
| Historical - Latin (Abbreviated) - Literary - NT (Vulgate) | lingue | 2628 | 0.35 (0.13–0.64) | 57 | evita | 0.31 |
| Historical - Latin (Abbreviated) - Technical - Pliny's Natural History | lingue | 2628 | 0.02 (0.00–0.07) | 49 | evita | 0.03 |
| Historical - Latin - Literary - NT (Vulgate) | lingue | 2628 | 0.10 (0.04–0.19) | 250 | evita | 0.09 |
| Historical - Latin - Technical - Pliny's Natural History | lingue | 2628 | 0.01 (0.00–0.02) | 134 | evita | 0.01 |
| Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels | lingue | 498 | 0.09 (0.00–0.23) | 45 | evita | 0.09 |
| Historical - Mayan (Yucatec) - Technical - Chilam Balam | lingue | 17 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| Historical - Nahuatl - Literary - Nican Mopohua | lingue | 51 | 0.00 (0.00–0.00) | 11 | pochi dati | 0.00 |
| Historical - Nahuatl - Technical - Florentine Codex | lingue | 41 | 0.00 (0.00–0.00) | 9 | pochi dati | 0.00 |
| Historical - Portuguese - Technical - Coloquios dos simples | lingue | 110 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| Historical - Russian - Literary - NT - Codex Marianus | lingue | 2542 | 0.13 (0.06–0.21) | 92 | evita | 0.15 |
| Historical - Sanskrit - Literary - Mahabharata | lingue | 2628 | 0.80 (0.51–1.11) | 32 | incerto | 0.72 |
| Historical - Sanskrit - Technical - Charaka Samhita | lingue | 754 | 0.71 (0.25–1.29) | 11 | pochi dati | 0.57 |
| Historical - Spanish - Literary - NT - Sagradas Escrituras | lingue | 2628 | 0.07 (0.03–0.11) | 193 | evita | 0.07 |
| Historical - Spanish - Technical - De Materia Medica | lingue | 20 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| Modern - Arabic - Literary - NT | lingue | 2628 | 0.15 (0.08–0.25) | 130 | evita | 0.18 |
| Modern - Arabic - Technical - Voynich Wiki | lingue | 40 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| Modern - Chinese (Pinyin) - Literary - NT - Matthew | lingue | 1202 | 0.25 (0.15–0.36) | 101 | evita | 0.25 |
| Modern - Chinese (Pinyin) - Technical - Voynich Wiki | lingue | 40 | 0.87 (0.00–4.50) | 1 | pochi dati | 0.66 |
| Modern - English - Literary - NT | lingue | 2628 | 0.08 (0.03–0.14) | 263 | evita | 0.06 |
| Modern - English - Technical - Voynich Wiki | lingue | 214 | 0.13 (0.00–0.36) | 15 | pochi dati | 0.10 |
| Modern - French - Literary - NT | lingue | 2628 | 0.08 (0.04–0.13) | 230 | evita | 0.08 |
| Modern - French - Technical - Voynich Wiki | lingue | 216 | 0.07 (0.00–0.20) | 14 | pochi dati | 0.06 |
| Modern - German - Literary - NT | lingue | 2628 | 0.14 (0.07–0.24) | 249 | evita | 0.12 |
| Modern - German - Technical - Voynich Wiki | lingue | 136 | 0.24 (0.00–1.10) | 4 | pochi dati | 0.16 |
| Modern - Hebrew - Literary - NT | lingue | 2628 | 0.29 (0.18–0.43) | 132 | evita | 0.26 |
| Modern - Hebrew - Technical - Voynich Wiki | lingue | 24 | 0.00 (0.00–0.00) | 0 | pochi dati | 0.00 |
| Modern - Italian - Literary - NT | lingue | 2628 | 0.09 (0.03–0.17) | 131 | evita | 0.08 |
| Modern - Italian - Technical - Voynich Wiki | lingue | 47 | 0.00 (0.00–0.00) | 2 | pochi dati | 0.00 |
| Modern - Maori - Literary - NT | lingue | 2628 | 0.03 (0.02–0.06) | 320 | evita | 0.04 |
| Modern - Maori - Technical - Polandball Wiki | lingue | 23 | 0.36 (0.00–0.92) | 3 | pochi dati | 0.21 |
| Modern - Portuguese - Technical - Voynich Wiki | lingue | 47 | 0.00 (0.00–0.00) | 2 | pochi dati | 0.00 |
| Modern - Russian - Technical - Voynich Wiki | lingue | 143 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.00 |
| Modern - Spanish - Technical - Voynich Wiki | lingue | 187 | 0.00 (0.00–0.00) | 10 | pochi dati | 0.00 |
| Modern - Swahili - Literary - NT | lingue | 2628 | 0.14 (0.06–0.26) | 185 | evita | 0.14 |
| Modern - Swahili - Technical - Lung Cancer Wiki | lingue | 84 | 0.27 (0.00–0.58) | 11 | pochi dati | 0.18 |
| Modern - Tagalog - Literary - NT - Ang Dating Biblia | lingue | 2628 | 0.01 (0.00–0.03) | 374 | evita | 0.01 |
| Modern - Tagalog - Technical - Tuberculosis Wiki | lingue | 146 | 0.05 (0.00–0.16) | 19 | pochi dati | 0.04 |
| Modern - Turkish - Literary - NT | lingue | 2628 | 0.21 (0.12–0.34) | 107 | evita | 0.20 |
| Modern - Turkish - Technical - Middle Ages Wiki | lingue | 47 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| Modern - Wolof - Technical - Senegal Wiki | lingue | 85 | 0.34 (0.00–0.77) | 6 | pochi dati | 0.30 |
| Modern - Yoruba - Technical - Jupiter Wiki | lingue | 47 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.21 |
| Ovidio, Metamorfosi (versi) | versi | 2628 | 0.24 (0.12–0.36) | 59 | evita | 0.19 |
| Macer floridus (versi) | versi | 461 | 0.00 (0.00–0.00) | 7 | pochi dati | 0.00 |
| Alphita (glossario, XIII sec.) | elenchi | 1699 | 0.05 (0.02–0.09) | 122 | evita | 0.08 |
| Sinonoma Bartholomei (glossario, XIV sec.) | elenchi | 218 | 0.09 (0.00–0.31) | 11 | pochi dati | 0.17 |
| Igino III (catalogo di stelle) | elenchi | 68 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| Hydatius, Fasti (liste di anni e consoli) | elenchi | 163 | 0.12 (0.00–0.23) | 26 | pochi dati | 0.11 |
| preghiere: litania dei santi | preghiere | 20 | 0.00 (0.00–0.00) | 7 | pochi dati | 0.00 |
| preghiere: raccomandazione dell'anima | preghiere | 35 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| preghiere: salmi e cantici con ritornello | preghiere | 15 | 0.00 (0.00–0.00) | 2 | pochi dati | 0.00 |
| preghiere: preci del breviario | preghiere | 15 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| preghiere: rosario ricostruito | preghiere | 141 | 0.00 (0.00–0.00) | 5 | pochi dati | 0.00 |
| preghiere: tutte le preghiere insieme | preghiere | 285 | 0.00 (0.00–0.00) | 24 | pochi dati | 0.00 |
| Apicio, ricette di cucina | ricette | 211 | 0.06 (0.00–0.22) | 16 | pochi dati | 0.05 |
| gibberish umano (insieme) | gibberish | 285 | 0.45 (0.00–0.96) | 11 | pochi dati | 0.65 |
| nordico: AM-519a-4to | scribi | 2014 | 0.04 (0.00–0.11) | 48 | evita | 0.03 |
| nordico: AM-677-4to | scribi | 2230 | 0.08 (0.03–0.14) | 76 | evita | 0.07 |
| nordico: AM-60-4to | scribi | 2628 | 0.02 (0.00–0.04) | 154 | evita | 0.02 |
| nordico: AM-242-fol | scribi | 2628 | 0.06 (0.01–0.11) | 85 | evita | 0.06 |
| nordico: Holm-A-10 | scribi | 2488 | 0.06 (0.02–0.10) | 132 | evita | 0.06 |
| nordico: AM-302-fol | scribi | 2172 | 0.04 (0.01–0.08) | 110 | evita | 0.05 |
| nordici (6 manoscritti, insieme) | scribi | 5480 | 0.07 (0.04–0.11) | 186 | evita | 0.06 |
| tedesco: F001 | scribi | 145 | 0.00 (0.00–0.00) | 9 | pochi dati | 0.00 |
| tedesco: F002 | scribi | 146 | 0.00 (0.00–0.00) | 10 | pochi dati | 0.00 |
| tedesco: F004 | scribi | 47 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.00 |
| tedesco: F005 | scribi | 68 | 0.00 (0.00–0.00) | 8 | pochi dati | 0.00 |
| tedesco: F007 | scribi | 146 | 0.12 (0.00–0.36) | 8 | pochi dati | 0.16 |
| tedesco: F008 | scribi | 149 | 0.37 (0.00–0.99) | 8 | pochi dati | 0.28 |
| tedesco: F019 | scribi | 146 | 0.32 (0.00–0.84) | 6 | pochi dati | 0.24 |
| tedesco: F021 | scribi | 145 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| tedesco: F022 | scribi | 146 | 0.00 (0.00–0.00) | 11 | pochi dati | 0.00 |
| tedesco: F024 | scribi | 145 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| tedesco: F025 | scribi | 145 | 0.25 (0.00–0.50) | 4 | pochi dati | 0.29 |
| tedesco: F027 | scribi | 163 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.23 |
| tedesco: F040 | scribi | 110 | 0.00 (0.00–0.00) | 11 | pochi dati | 0.00 |
| tedesco: F045 | scribi | 145 | 0.67 (0.00–1.04) | 8 | pochi dati | 0.62 |
| tedesco: F046 | scribi | 146 | 0.22 (0.00–0.45) | 9 | pochi dati | 0.29 |
| tedesco: F048 | scribi | 145 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.19 |
| tedesco: F065 | scribi | 146 | 0.29 (0.00–0.75) | 7 | pochi dati | 0.21 |
| tedesco: F067 | scribi | 146 | 0.13 (0.00–0.44) | 8 | pochi dati | 0.08 |
| tedesco: F069 | scribi | 146 | 0.39 (0.00–0.91) | 5 | pochi dati | 0.29 |
| tedesco: F070 | scribi | 146 | 0.07 (0.00–0.25) | 14 | pochi dati | 0.05 |
| tedesco: F071 | scribi | 146 | 0.00 (0.00–0.00) | 8 | pochi dati | 0.00 |
| tedesco: F089 | scribi | 145 | 0.00 (0.00–0.00) | 7 | pochi dati | 0.00 |
| tedesco: F091 | scribi | 146 | 0.00 (0.00–0.00) | 8 | pochi dati | 0.00 |
| tedesco: F092 | scribi | 145 | 0.11 (0.00–0.36) | 9 | pochi dati | 0.18 |
| tedesco: F096 | scribi | 145 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| tedesco: F113 | scribi | 146 | 0.06 (0.00–0.24) | 16 | pochi dati | 0.11 |
| tedesco: F115 | scribi | 149 | 0.15 (0.00–0.48) | 7 | pochi dati | 0.25 |
| tedesco: F116 | scribi | 145 | 0.00 (0.00–0.00) | 14 | pochi dati | 0.00 |
| tedesco: F118 | scribi | 145 | 0.16 (0.00–0.58) | 6 | pochi dati | 0.13 |
| tedesco: F120 | scribi | 145 | 0.00 (0.00–0.00) | 10 | pochi dati | 0.00 |
| tedesco: F133 | scribi | 145 | 0.00 (0.00–0.00) | 8 | pochi dati | 0.00 |
| tedesco: F137 | scribi | 145 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| tedesco: F138 | scribi | 145 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| tedesco: F240 | scribi | 93 | 0.22 (0.00–0.68) | 5 | pochi dati | 0.15 |
| tedesco: F241 | scribi | 145 | 0.00 (0.00–0.00) | 9 | pochi dati | 0.00 |
| tedesco: F243 | scribi | 151 | 0.18 (0.00–0.64) | 6 | pochi dati | 0.15 |
| tedesco: F245 | scribi | 149 | 0.00 (0.00–0.00) | 9 | pochi dati | 0.00 |
| tedesco: F246 | scribi | 146 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| tedesco: F259 | scribi | 149 | 0.00 (0.00–0.00) | 10 | pochi dati | 0.00 |
| tedesco: F260 | scribi | 145 | 0.32 (0.00–0.61) | 9 | pochi dati | 0.36 |
| tedesco: F262 | scribi | 150 | 0.00 (0.00–0.00) | 5 | pochi dati | 0.00 |
| tedesco: F264 | scribi | 145 | 0.00 (0.00–0.00) | 7 | pochi dati | 0.10 |
| tedesco: F280 | scribi | 145 | 0.12 (0.00–0.46) | 8 | pochi dati | 0.08 |
| tedesco: F281 | scribi | 145 | 0.06 (0.00–0.20) | 18 | pochi dati | 0.04 |
| tedesco: F283 | scribi | 146 | 0.14 (0.00–0.51) | 7 | pochi dati | 0.09 |
| tedesco: F286 | scribi | 145 | 0.00 (0.00–0.00) | 5 | pochi dati | 0.00 |
| tedesco: F304 | scribi | 145 | 0.13 (0.00–0.49) | 8 | pochi dati | 0.09 |
| tedesco: F306 | scribi | 145 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.00 |
| tedesco: F308 | scribi | 147 | 0.11 (0.00–0.36) | 9 | pochi dati | 0.08 |
| tedesco: F309 | scribi | 47 | 0.00 (0.00–0.00) | 2 | pochi dati | 0.00 |
| tedesco: F310 | scribi | 145 | 0.14 (0.00–0.46) | 7 | pochi dati | 0.09 |
| tedesco: F312 | scribi | 145 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.00 |
| tedesco: F329 | scribi | 153 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| tedesco: F332 | scribi | 145 | 0.15 (0.00–0.42) | 7 | pochi dati | 0.11 |
| tedesco: F064 | scribi | 145 | 0.14 (0.00–0.54) | 7 | pochi dati | 0.09 |
| tedesco: F088 | scribi | 146 | 0.09 (0.00–0.28) | 11 | pochi dati | 0.07 |
| tedesco: F094 | scribi | 149 | 0.00 (0.00–0.00) | 10 | pochi dati | 0.08 |
| tedesco: F112 | scribi | 145 | 0.00 (0.00–0.00) | 11 | pochi dati | 0.00 |
| tedesco: F131 | scribi | 158 | 0.27 (0.00–0.72) | 8 | pochi dati | 0.22 |
| tedesco: F154 | scribi | 156 | 0.18 (0.00–0.50) | 11 | pochi dati | 0.23 |
| tedesco: F155 | scribi | 146 | 0.38 (0.13–0.64) | 10 | pochi dati | 0.31 |
| tedesco: F159 | scribi | 145 | 0.00 (0.00–0.00) | 4 | pochi dati | 0.00 |
| tedesco: F161 | scribi | 145 | 0.14 (0.00–0.42) | 7 | pochi dati | 0.10 |
| tedesco: F175 | scribi | 149 | 0.14 (0.00–0.30) | 14 | pochi dati | 0.18 |
| tedesco: F181 | scribi | 67 | 0.00 (0.00–0.00) | 3 | pochi dati | 0.00 |
| tedesco: F201 | scribi | 145 | 0.19 (0.00–0.64) | 5 | pochi dati | 0.10 |
| tedesco: F202 | scribi | 145 | 0.00 (0.00–0.00) | 5 | pochi dati | 0.00 |
| tedesco: F203 | scribi | 149 | 0.00 (0.00–0.00) | 11 | pochi dati | 0.13 |
| tedesco: F215 | scribi | 145 | 0.00 (0.00–0.00) | 13 | pochi dati | 0.00 |
| tedesco: F216 | scribi | 145 | 0.00 (0.00–0.00) | 2 | pochi dati | 0.00 |
| tedesco: F218 | scribi | 150 | 0.00 (0.00–0.00) | 9 | pochi dati | 0.00 |
| tedesco: F219 | scribi | 145 | 0.00 (0.00–0.00) | 6 | pochi dati | 0.00 |
| tedesco: F220 | scribi | 145 | 0.00 (0.00–0.00) | 5 | pochi dati | 0.00 |
| tedeschi (73 manoscritti, insieme) | scribi | 5480 | 0.12 (0.07–0.18) | 308 | evita | 0.11 |
| Copiale (cifrato a mano) | scribi | 475 | 0.00 (0.00–0.00) | 1 | pochi dati | 0.00 |
| Naibbe (Greshko 2025), a capo | generatori | 1646 | 0.48 (0.30–0.66) | 44 | evita | 0.42 |
| U2 (Whitehatnetizen 2026) | generatori | 905 | 0.55 (0.40–0.71) | 69 | evita | 0.51 |
| U3 (Whitehatnetizen 2026) | generatori | 905 | 0.93 (0.70–1.17) | 53 | non evita | 0.93 |
| Timm e Schinner, seme 1 | generatori | 1698 | 0.73 (0.62–0.83) | 176 | evita | 0.73 |
| Timm e Schinner, seme 2 | generatori | 1698 | 0.79 (0.66–0.90) | 209 | incerto | 0.75 |
| Timm e Schinner, seme 3 | generatori | 1700 | 0.68 (0.56–0.80) | 179 | evita | 0.70 |
| voynich-fingerprint, seme 7 | generatori | 1698 | 2.40 (2.14–2.68) | 60 | ripete piu del caso | 2.66 |
| voynich-fingerprint, seme 21 | generatori | 1700 | 2.47 (2.21–2.73) | 62 | ripete piu del caso | 2.76 |
| voynich-fingerprint, seme 44 | generatori | 1696 | 2.36 (2.09–2.62) | 59 | ripete piu del caso | 2.40 |
| voynich-fingerprint, manuale a mano | generatori | 519 | 1.32 (0.96–1.66) | 27 | pochi dati | 1.43 |

### Libri generati (v21 e reti): per gruppo

| gruppo | libri | O/E(1) min – mediana – max | classi |
|---|---|---|---|
| v21 | 24 | 0.76 – 0.95 – 1.05 | incerto 7, non evita 17 |
| reti ia07 (con) | 20 | 1.10 – 1.23 – 1.43 | non evita 6, ripete piu del caso 14 |
| reti ia07 (senza) | 20 | 0.90 – 1.22 – 1.37 | non evita 6, ripete piu del caso 14 |
| reti ia20 (M1) | 10 | 1.15 – 1.24 – 1.36 | non evita 2, ripete piu del caso 8 |
| reti ia20 (M2) | 10 | 1.07 – 1.19 – 1.42 | non evita 5, ripete piu del caso 5 |
| reti ia20 (M3) | 10 | 0.84 – 1.04 – 1.30 | incerto 1, non evita 6, ripete piu del caso 3 |
| reti ia20 (M4) | 10 | 0.88 – 1.14 – 1.22 | incerto 1, non evita 5, ripete piu del caso 4 |
| reti ia20 (M5) | 10 | 0.94 – 1.19 – 1.27 | non evita 3, ripete piu del caso 7 |
| reti ia35 (vero, bestA) | 8 | 1.12 – 1.24 – 1.28 | non evita 1, ripete piu del caso 7 |
| reti ia35 (vero, best) | 16 | 1.07 – 1.24 – 1.36 | non evita 3, ripete piu del caso 13 |
| reti ia35 (vero, cas1) | 4 | 1.07 – 1.11 – 1.27 | non evita 3, ripete piu del caso 1 |
| reti ia35 (vero, cas2) | 4 | 1.14 – 1.21 – 1.30 | ripete piu del caso 4 |
| reti ia35 (vero, cas3) | 4 | 1.02 – 1.24 – 1.29 | non evita 1, ripete piu del caso 3 |
| reti ia35 (vero, cas4) | 4 | 1.12 – 1.17 – 1.30 | non evita 2, ripete piu del caso 2 |
| reti ia35 (vero, ia33A) | 8 | 1.25 – 1.31 – 1.36 | ripete piu del caso 8 |
| reti ia35 (vero, ia33C) | 8 | 1.30 – 1.38 – 1.45 | ripete piu del caso 8 |
| reti ia35 (vero, neuA) | 4 | 1.16 – 1.22 – 1.25 | non evita 2, ripete piu del caso 2 |
| reti ia35 (vero, neuC) | 4 | 1.15 – 1.15 – 1.27 | non evita 3, ripete piu del caso 1 |
| reti ia35 (struttura2, bestA) | 8 | 0.91 – 1.01 – 1.13 | non evita 8 |
| reti ia35 (struttura2, best) | 16 | 0.96 – 1.06 – 1.17 | non evita 15, ripete piu del caso 1 |
| reti ia35 (struttura2, cas1) | 4 | 0.90 – 1.17 – 1.49 | non evita 2, ripete piu del caso 2 |
| reti ia35 (struttura2, cas2) | 4 | 1.19 – 1.28 – 1.34 | non evita 1, ripete piu del caso 3 |
| reti ia35 (struttura2, cas3) | 4 | – – – – – | pochi dati 4 |
| reti ia35 (struttura2, cas4) | 4 | 1.09 – 1.23 – 1.30 | non evita 2, ripete piu del caso 2 |
| reti ia35 (struttura2, gem) | 16 | 1.47 – 1.59 – 1.76 | ripete piu del caso 16 |
| reti ia35 (struttura2, ia33A) | 8 | 1.27 – 1.34 – 1.56 | ripete piu del caso 8 |
| reti ia35 (struttura2, ia33C) | 8 | 1.05 – 1.27 – 1.49 | non evita 4, ripete piu del caso 4 |
| reti ia35 (struttura2, neuA) | 4 | 1.01 – 1.11 – 1.26 | non evita 3, ripete piu del caso 1 |
| reti ia35 (struttura2, neuC) | 4 | 1.02 – 1.23 – 1.31 | non evita 2, ripete piu del caso 2 |
| reti ia35 (struttura2, orac2) | 8 | 1.49 – 1.72 – 1.87 | ripete piu del caso 8 |
| reti ia35 (struttura2, orac) | 16 | 1.48 – 1.70 – 1.94 | ripete piu del caso 16 |
