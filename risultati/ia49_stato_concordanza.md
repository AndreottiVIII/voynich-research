# ia49 — Lo "stato breve" e il raccordo del Voynich contro le lingue

Preregistrazione: `preregistrazioni/ia49.md`. Solo numeri: né la trascrizione né i testi delle lingue stanno qui; delle alternanze scelte dalla regola automatica si danno le coppie di segni. **Non è una decifrazione.** Campioni: "alla pari" 34403 parole (A3, A4), "grande" fino a 200000 parole (A1, A2, B); pagine finte di 25 righe per le lingue.

## Controlli

| controllo | quota di semi che passa | medie |
|---|---|---|
| P1 stato libero: K(1) e K(2-3) > 0,05 / A3 <= 0,005 / A4 < 15% | 1.00 / 1.00 / 1.00 | K1 +0.217, K23 +0.100, A3 -0.002, A4 -0.023, A4_parola -0.027, A4_contesto +0.004 |
| P2 concordanza: K(1) > 0,05 / A3 >= 0,02 / A4 > 30% | 1.00 / 1.00 / 1.00 | K1 +0.324, K23 +0.050, A3 +0.101, A4 +0.590, A4_parola +0.561, A4_contesto +0.029 |
| P3 raccordo finto (50%): effetto/incertezza >= 0,10 | 0.90 | eff +0.125, z +55.690, eventi +14732.400 |
| P3b raccordo finto più debole (35%): >= 0,03 | 1.00 | eff +0.056, z +31.648, eventi +12972.400 |
| negativo, K: |z| < 2 | 0.97 su 36 prove (massimo |z| 2.09) | |
| negativo, raccordo: |effetto| < 0,005 | True (massimo +0.0001 su 12 prove) | |

Controllo del metro, tutto Plinio (-us/-a), K corretto a 1, 2, 3 parole: +0.149, +0.104, +0.067 (e3c49: +0.148, +0.104, +0.064), entro 0,02: True.

Cancello: parte A **ammessa**, parte B **ammessa**.

## Controllo del metro sul Voynich (ZL)

- A1: K corretto accanto +0,10 / +0,15: sì
- A1: K corretto a 2-3 parole +0,07 / +0,11: sì
- A3 k/t <= +0,005: sì
- A4 fra 2% e 18% (massimo delle quattro): **NO**
- raccordo qo/o 0,058 +- 0,015: sì
- almeno una scelta di bordo automatica >= 0,03: sì
- Voynich, scelte a mano: A3 massimo +0.005, A4 massimo 0.260; resta ai suoi valori (A3 < 0.010 e A4 < 36%): sì
- Voynich, scelte automatiche di fine: A3 massimo -0.002, A4 massimo 0.042; resta ai suoi valori (A3 < 0.010 e A4 < 36%): sì

## Parte A — A1 (profilo) e A2 (parole diverse)

| testo | insieme di scelte | eventi | coppie accanto | K a 1 parola (IC 95%) | K a 2-3 parole (IC 95%) | K distanza 4+ (z) | K distanza 2 / 3 |
|---|---|---|---|---|---|---|---|
| Voynich IT | tre a mano (k/t, sh/ch, -ey/-dy) | 27494 | 8462 | +0.139 (+0.113 – +0.162) | +0.092 (+0.072 – +0.113) | +0.098 (z 7.6) | +0.131 / +0.109 |
| Voynich IT | sola qo/o | 6996 | 1627 | +0.010 (-0.038 – +0.058) | +0.111 (+0.075 – +0.144) | +0.053 (z 1.7) | +0.103 / +0.068 |
| Voynich IT | sola k/t | 10284 | 3593 | +0.147 (+0.107 – +0.184) | +0.105 (+0.071 – +0.139) | +0.122 (z 6.7) | +0.141 / +0.103 |
| Voynich IT | sola sh/ch | 9631 | 2652 | +0.105 (+0.051 – +0.161) | +0.060 (+0.018 – +0.105) | +0.057 (z 2.0) | +0.082 / +0.099 |
| Voynich IT | sola -ey/-dy | 7579 | 2217 | +0.171 (+0.125 – +0.218) | +0.106 (+0.070 – +0.146) | +0.107 (z 3.3) | +0.172 / +0.123 |
| Voynich IT | automatiche di fine | 17479 | 5008 | +0.074 (+0.029 – +0.118) | +0.084 (+0.031 – +0.139) | +0.052 (z 1.6) | +0.099 / +0.086 |
| Voynich ZL | tre a mano (k/t, sh/ch, -ey/-dy) | 27473 | 8323 | +0.135 (+0.109 – +0.159) | +0.091 (+0.070 – +0.112) | +0.093 (z 7.3) | +0.129 / +0.116 |
| Voynich ZL | sola qo/o | 6931 | 1599 | +0.004 (-0.047 – +0.051) | +0.113 (+0.076 – +0.150) | +0.058 (z 1.8) | +0.078 / +0.075 |
| Voynich ZL | sola k/t | 10271 | 3518 | +0.134 (+0.094 – +0.171) | +0.101 (+0.065 – +0.134) | +0.109 (z 6.0) | +0.130 / +0.112 |
| Voynich ZL | sola sh/ch | 9625 | 2594 | +0.094 (+0.039 – +0.148) | +0.056 (+0.013 – +0.097) | +0.040 (z 1.4) | +0.074 / +0.116 |
| Voynich ZL | sola -ey/-dy | 7577 | 2211 | +0.173 (+0.126 – +0.217) | +0.107 (+0.064 – +0.150) | +0.120 (z 3.3) | +0.177 / +0.117 |
| Voynich ZL | automatiche di fine | 17272 | 4925 | +0.075 (+0.026 – +0.124) | +0.061 (+0.016 – +0.105) | +0.065 (z 1.9) | +0.063 / +0.067 |
| Vulgata | a mano | 16528 | 2122 | +0.272 (+0.231 – +0.313) | +0.103 (+0.069 – +0.137) | +0.171 (z 10.5) | +0.154 / +0.184 |
| Vulgata | automatiche di fine | 86437 | 20526 | +0.111 (+0.099 – +0.124) | +0.039 (+0.029 – +0.049) | +0.070 (z 14.6) | +0.035 / +0.069 |
| sanscrito, Mahabharata | automatiche di fine | 3232 | 103 | -0.014 (-0.277 – +0.232) | +0.067 (-0.299 – +0.370) | +0.044 (z 0.4) | -0.131 / +0.232 |
| sanscrito, Charaka | automatiche di fine | 763 | 57 | +0.008 (-0.341 – +0.365) | +0.171 (-0.662 – +0.693) | +0.106 (z 0.4) | +0.285 / +0.014 |
| Plinio | a mano | 22412 | 3407 | +0.143 (+0.110 – +0.176) | +0.085 (+0.060 – +0.110) | +0.105 (z 9.6) | +0.072 / +0.135 |
| Plinio | automatiche di fine | 99829 | 23222 | +0.089 (+0.077 – +0.101) | +0.046 (+0.037 – +0.057) | +0.061 (z 13.3) | +0.008 / +0.117 |
| sanscrito, Charaka (caratteri) | automatiche di fine | 8597 | 2542 | +0.065 (-0.003 – +0.129) | +0.062 (+0.005 – +0.114) | +0.059 (z 2.3) | +0.013 / +0.198 |
| sanscrito, Mahabharata (caratteri) | automatiche di fine | 26469 | 5879 | +0.059 (+0.030 – +0.087) | +0.048 (+0.020 – +0.075) | +0.052 (z 4.3) | +0.057 / +0.084 |
| tagalog, tubercolosi | automatiche di fine | 1989 | 244 | +0.053 (-0.077 – +0.186) | +0.057 (-0.030 – +0.148) | +0.029 (z 0.5) | +0.063 / +0.171 |
| tagalog, tubercolosi | aggiunta | 277 | 19 | n.v. | | | |
| swahili NT | a mano | 8217 | 751 | +0.674 (+0.604 – +0.745) | +0.365 (+0.280 – +0.449) | +0.525 (z 15.6) | +0.424 / +0.577 |
| swahili NT | automatiche di fine | 75249 | 28287 | +0.001 (-0.006 – +0.007) | +0.001 (-0.005 – +0.006) | -0.000 (z -0.1) | +0.001 / +0.007 |
| Diodati | a mano | 35758 | 8695 | +0.321 (+0.302 – +0.339) | +0.067 (+0.052 – +0.082) | +0.162 (z 23.4) | +0.119 / +0.175 |
| Diodati | automatiche di fine | 73925 | 18345 | +0.201 (+0.187 – +0.214) | +0.052 (+0.043 – +0.062) | +0.106 (z 23.0) | +0.127 / +0.108 |
| tagalog NT | automatiche di fine | 44652 | 4357 | +0.006 (-0.008 – +0.021) | -0.000 (-0.011 – +0.011) | -0.004 (z -0.6) | -0.007 / +0.031 |
| tagalog NT | aggiunta | 26329 | 3811 | -0.223 (-0.261 – -0.185) | +0.069 (+0.043 – +0.095) | -0.041 (z -3.2) | -0.088 / +0.011 |

## Parte A — A3 (la scelta è della parola?) e A4 (quanto è libera?)

| testo | scelta | eventi | risparmio vero (bit) | catena: massimo di 5 | **A3** | A4 parola | A4 contesto | **A4 insieme** |
|---|---|---|---|---|---|---|---|---|
| Voynich IT | qo/o | 8735 | -0.0140 | -0.0183 | **+0.0043** | 0.022 | 0.090 | **0.100** |
| Voynich IT | k/t | 13624 | -0.0256 | -0.0238 | **-0.0018** | 0.031 | 0.020 | **0.044** |
| Voynich IT | sh/ch | 13222 | -0.0194 | -0.0172 | **-0.0023** | 0.022 | 0.016 | **0.033** |
| Voynich IT | -ey/-dy | 9573 | -0.0026 | -0.0130 | **+0.0104** | 0.232 | 0.042 | **0.267** |
| Voynich IT | fin l/r | 8832 | -0.0129 | -0.0180 | **+0.0051** | 0.050 | 0.003 | **0.053** |
| Voynich IT | fin o/y | 13716 | -0.0114 | -0.0101 | **-0.0013** | -0.094 | 0.016 | **-0.148** |
| Voynich IT | fin d/s | 1254 | -0.0025 | +0.0034 | **-0.0059** | 0.029 | 0.001 | **0.027** |
| Voynich IT | -l/-r | 10258 | -0.0113 | -0.0151 | **+0.0039** | 0.048 | 0.007 | **0.053** |
| Voynich ZL | qo/o | 8702 | -0.0106 | -0.0155 | **+0.0050** | 0.026 | 0.090 | **0.104** |
| Voynich ZL | k/t | 13634 | -0.0226 | -0.0208 | **-0.0017** | 0.035 | 0.021 | **0.049** |
| Voynich ZL | sh/ch | 13215 | -0.0210 | -0.0182 | **-0.0028** | 0.013 | 0.014 | **0.022** |
| Voynich ZL | -ey/-dy | 9579 | -0.0096 | -0.0127 | **+0.0032** | 0.223 | 0.042 | **0.260** |
| Voynich ZL | fin l/r | 8661 | -0.0220 | -0.0197 | **-0.0023** | 0.042 | -0.000 | **0.042** |
| Voynich ZL | fin o/y | 13674 | -0.0143 | -0.0105 | **-0.0038** | -0.086 | 0.007 | **-0.149** |
| Voynich ZL | fin d/s | 1216 | -0.0016 | -0.0193 | **+0.0177** | 0.045 | -0.002 | **0.039** |
| Voynich ZL | -l/-r | 10164 | -0.0188 | -0.0165 | **-0.0023** | 0.042 | 0.002 | **0.043** |
| Vulgata | -us/-a | 3844 | +0.1796 | -0.0150 | **+0.1945** | 0.478 | 0.026 | **0.490** |
| Vulgata | fin m/s | 11932 | +0.1970 | -0.0107 | **+0.2077** | 0.420 | 0.007 | **0.428** |
| Vulgata | fin i/o | 3970 | +0.0865 | -0.0055 | **+0.0920** | 0.314 | 0.059 | **0.373** |
| Vulgata | fin a/e | 4349 | +0.1870 | -0.0075 | **+0.1945** | 0.485 | 0.005 | **0.483** |
| sanscrito, Mahabharata | fin तः/तो | 927 | +0.0018 | -0.0082 | **+0.0101** | 0.021 | -0.087 | **-0.075** |
| sanscrito, Mahabharata | fin तं/ता | 940 | +0.0185 | +0.0003 | **+0.0182** | 0.113 | -0.036 | **0.071** |
| sanscrito, Mahabharata | fin यः/यो | 355 | -0.0496 | -0.0033 | **-0.0463** | -0.001 | -0.052 | **-0.057** |
| sanscrito, Charaka | fin यः/यो | 505 | +0.0081 | -0.0048 | **+0.0130** | 0.055 | 0.084 | **0.101** |
| sanscrito, Charaka | fin नं/ने | 497 | +0.0224 | -0.0030 | **+0.0254** | 0.090 | -0.019 | **-0.018** |
| sanscrito, Charaka | fin वः/वो | 104 | -0.0293 | +0.0139 | **-0.0432** | -0.056 | 0.014 | **-0.054** |
| Plinio | -us/-a | 5430 | +0.1499 | -0.0117 | **+0.1616** | 0.358 | 0.016 | **0.369** |
| Plinio | fin m/s | 11337 | +0.1627 | -0.0139 | **+0.1766** | 0.329 | 0.003 | **0.334** |
| Plinio | fin a/o | 5737 | +0.1493 | -0.0153 | **+0.1646** | 0.243 | 0.023 | **0.261** |
| Plinio | fin e/i | 6823 | +0.1709 | -0.0085 | **+0.1793** | 0.301 | -0.011 | **0.291** |
| sanscrito, Charaka (caratteri) | fin ः/ो | 4306 | +0.0049 | -0.0024 | **+0.0073** | 0.037 | -0.022 | **0.011** |
| sanscrito, Charaka (caratteri) | fin ं/ा | 6004 | +0.0559 | -0.0019 | **+0.0578** | 0.149 | 0.049 | **0.199** |
| sanscrito, Charaka (caratteri) | fin ि/ी | 2219 | +0.0118 | +0.0015 | **+0.0103** | 0.077 | 0.103 | **0.159** |
| sanscrito, Mahabharata (caratteri) | fin ं/ः | 10644 | +0.0901 | -0.0080 | **+0.0981** | 0.190 | 0.013 | **0.202** |
| sanscrito, Mahabharata (caratteri) | fin ा/ो | 4948 | +0.0617 | -0.0088 | **+0.0706** | 0.229 | -0.007 | **0.225** |
| sanscrito, Mahabharata (caratteri) | fin ि/ी | 2602 | +0.0470 | +0.0008 | **+0.0462** | 0.124 | 0.034 | **0.140** |
| tagalog, tubercolosi | fin n/s | 820 | +0.0879 | -0.0115 | **+0.0994** | 0.405 | -0.035 | **0.375** |
| tagalog, tubercolosi | fin a/o | 1140 | +0.0980 | +0.0021 | **+0.0959** | 0.569 | -0.030 | **0.536** |
| tagalog, tubercolosi | fin d/g | 1270 | -0.0078 | +0.0043 | **-0.0121** | 0.071 | -0.219 | **-0.213** |
| tagalog, tubercolosi | -ng/- | 430 | -0.0247 | +0.0148 | **-0.0396** | 0.113 | 0.010 | **0.113** |
| swahili NT | m-/wa- | 2541 | -0.0034 | +0.0011 | **-0.0045** | 0.139 | 0.029 | **0.166** |
| swahili NT | ki-/vi- | 406 | -0.0249 | +0.0144 | **-0.0392** | 0.055 | -0.024 | **0.038** |
| swahili NT | fin a/i | 18581 | +0.3417 | -0.0140 | **+0.3558** | 0.621 | 0.001 | **0.622** |
| swahili NT | fin e/o | 7559 | +0.2661 | -0.0149 | **+0.2810** | 0.664 | 0.001 | **0.663** |
| Diodati | -o/-a | 10228 | +0.2195 | -0.0183 | **+0.2377** | 0.448 | 0.089 | **0.504** |
| Diodati | fin i/o | 11182 | +0.1637 | -0.0162 | **+0.1798** | 0.485 | 0.085 | **0.535** |
| Diodati | fin a/e | 9050 | +0.1791 | -0.0167 | **+0.1958** | 0.493 | 0.046 | **0.510** |
| Diodati | fin à/ò | 852 | +0.0823 | +0.0018 | **+0.0805** | 0.496 | 0.026 | **0.496** |
| tagalog NT | fin a/o | 6448 | +0.2230 | -0.0130 | **+0.2360** | 0.739 | 0.008 | **0.730** |
| tagalog NT | fin t/y | 3240 | +0.4624 | -0.0149 | **+0.4773** | 0.764 | 0.042 | **0.753** |
| tagalog NT | fin d/s | 1367 | +0.0675 | +0.0010 | **+0.0665** | 0.556 | 0.028 | **0.544** |
| tagalog NT | -ng/- | 6464 | +0.1470 | -0.0116 | **+0.1587** | 0.281 | 0.027 | **0.296** |

## Esiti della parte A

Esito principale: le scelte a mano (e3b91, e3b93). Esito secondario: le tre alternanze automatiche di fine parola. Sotto le 2.000 coppie accanto l'esito è "non valutabile" e i valori sono solo descrittivi.

| lingua | scelte | esito | A3 massimo | A4 massimo | A2 (z) | coppie accanto |
|---|---|---|---|---|---|---|
| Plinio | a mano | **di un altro genere** | +0.162 | 0.369 | 9.6 | 3407 |
| Plinio | automatiche di fine | **di un altro genere** | +0.179 | 0.334 | 13.3 | 23222 |
| Vulgata | a mano | **di un altro genere** | +0.195 | 0.490 | 10.5 | 2122 |
| Vulgata | automatiche di fine | **di un altro genere** | +0.208 | 0.483 | 14.6 | 20526 |
| Diodati | a mano | **di un altro genere** | +0.238 | 0.504 | 23.4 | 8695 |
| Diodati | automatiche di fine | **di un altro genere** | +0.196 | 0.535 | 23.0 | 18345 |
| swahili NT | a mano | **non valutabile** | -0.005 | 0.166 | 15.6 | 751 |
| swahili NT | automatiche di fine | **di un altro genere** | +0.356 | 0.663 | -0.1 | 28287 |

Lettura d'insieme, scelte a mano (principale) (almeno 3 lingue su 4 con lo stesso esito): **di un altro genere** ({'di un altro genere': 3} su 3 lingue valutate).

Lettura d'insieme, scelte automatiche di fine (secondario) (almeno 3 lingue su 4 con lo stesso esito): **di un altro genere** ({'di un altro genere': 4} su 4 lingue valutate).

## Riga descrittiva: la stessa parola accanto (O/E, atteso esatto, parole interne, tutto il testo)

Fuori dai criteri e dal cancello. Come in IA46 (`sacco_misura.py`): una parola per lato tolta, righe finte, blocchi di 25 righe.

| testo | parole | righe tenute | identica, accanto: O / E (O/E, IC 95%) | identica, 2-3 parole | una modifica, accanto |
|---|---|---|---|---|---|
| sanscrito, Mahabharata | 69074 | 3263 | 41 / 42.4 (0.97; 0.70 – 1.23) | 42 / 70.1 (0.60; 0.44 – 0.77) | 18 / 16.5 (1.09; 0.65 – 1.57) |
| sanscrito, Charaka | 20745 | 754 | 8 / 11.3 (0.71; 0.25 – 1.28) | 12 / 18.3 (0.66; 0.33 – 1.02) | 9 / 5.5 (1.65; 0.81 – 2.46) |
| tagalog, tubercolosi | 6148 | 146 | 1 / 19.5 (0.05; 0.00 – 0.16) | 28 / 31.3 (0.89; 0.67 – 1.14) | 0 / 0.7 (0.00; 0.00 – 0.00) |
| tagalog NT | 189321 | 8777 | 15 / 1297.1 (0.01; 0.01 – 0.02) | 1971 / 2132.7 (0.92; 0.89 – 0.96) | 111 / 155.5 (0.71; 0.59 – 0.83) |

## Parte B — il raccordo

Alternanze scelte dalla regola automatica (coppie di segni, coppie minime):

- Voynich IT: fine l/r o/y d/s (184, 84, 30); inizio ch/sh o/y k/t (127, 111, 57)
- Voynich ZL: fine l/r o/y d/s (182, 82, 31); inizio ch/sh o/y d/k (130, 113, 55)
- Vulgata: fine m/s i/o a/e (554, 194, 76); inizio d/s a/o m/p (24, 19, 19)
- sanscrito, Mahabharata: fine तः/तो तं/ता यः/यो (37, 21, 18); inizio त/य अ/ना पू/स (17, 8, 5)
- sanscrito, Charaka: fine यः/यो नं/ने वः/वो (9, 6, 6); inizio त/य धा/हे न/स (6, 2, 2)
- Plinio: fine m/s a/o e/i (664, 470, 243); inizio m/p c/d f/s (51, 36, 34)
- sanscrito, Charaka (caratteri): fine ः/ो ं/ा ि/ी (53, 31, 2); inizio त/य न/स क/श (13, 6, 3)
- sanscrito, Mahabharata (caratteri): fine ं/ः ा/ो ि/ी (189, 80, 15); inizio त/य ग/म क/व (28, 13, 11)
- tagalog, tubercolosi: fine n/s a/o d/g (4, 1, 1); inizio m/n d/s a/i (6, 2, 1)
- swahili NT: fine a/i e/o (28, 28); inizio a/u h/k w/y (102, 92, 34)
- Diodati: fine i/o a/e à/ò (411, 255, 21); inizio d/l s/v m/p (33, 24, 23)
- tagalog NT: fine a/o t/y d/s (18, 8, 5); inizio m/n k/p d/r (265, 13, 10)

| testo | scelta | tipo | dove | eventi | quota forma 1 | effetto / incertezza | z |
|---|---|---|---|---|---|---|---|
| Voynich IT | fin l/r | automatica | fine | 8178 | 0.49 | **+0.039** | 18.5 |
| Voynich IT | fin o/y | automatica | fine | 12315 | 0.95 | **+0.027** | 8.7 |
| Voynich IT | fin d/s | automatica | fine | 1070 | 0.62 | **+0.000** | 0.1 |
| Voynich IT | ini ch/sh | automatica | inizio | 7642 | 0.34 | **+0.001** | 2.2 |
| Voynich IT | ini o/y | automatica | inizio | 6605 | 0.15 | **+0.002** | 1.9 |
| Voynich IT | ini k/t | automatica | inizio | 1481 | 0.35 | **+0.010** | 5.3 |
| Voynich IT | qo/o | a mano | inizio | 8053 | 0.49 | **+0.059** | 27.4 |
| Voynich IT | -l/-r | aggiunta | fine | 9471 | 0.51 | **+0.056** | 27.3 |
| Voynich ZL | fin l/r | automatica | fine | 7991 | 0.49 | **+0.038** | 18.0 |
| Voynich ZL | fin o/y | automatica | fine | 12261 | 0.95 | **+0.032** | 9.8 |
| Voynich ZL | fin d/s | automatica | fine | 1042 | 0.61 | **+0.001** | 0.2 |
| Voynich ZL | ini ch/sh | automatica | inizio | 7691 | 0.34 | **+0.002** | 2.7 |
| Voynich ZL | ini o/y | automatica | inizio | 6449 | 0.14 | **+0.000** | 0.4 |
| Voynich ZL | ini d/k | automatica | inizio | 3332 | 0.31 | **+0.011** | 4.5 |
| Voynich ZL | qo/o | a mano | inizio | 8008 | 0.49 | **+0.059** | 27.0 |
| Voynich ZL | -l/-r | aggiunta | fine | 9366 | 0.51 | **+0.058** | 28.3 |
| Vulgata | fin m/s | automatica | fine | 62322 | 0.52 | **-0.000** | -0.8 |
| Vulgata | fin i/o | automatica | fine | 20891 | 0.39 | **+0.000** | 2.2 |
| Vulgata | fin a/e | automatica | fine | 23007 | 0.60 | **+0.000** | 1.4 |
| Vulgata | ini d/s | automatica | inizio | 24749 | 0.58 | **+0.000** | 3.5 |
| Vulgata | ini a/o | automatica | inizio | 15428 | 0.27 | **+0.000** | 1.0 |
| Vulgata | ini m/p | automatica | inizio | 18079 | 0.56 | **-0.000** | -2.4 |
| Vulgata | -us/-a | a mano | fine | 20236 | 0.46 | **+0.000** | 0.9 |
| sanscrito, Mahabharata | fin तः/तो | automatica | fine | 1636 | 0.33 | **+0.041** | 5.5 |
| sanscrito, Mahabharata | fin तं/ता | automatica | fine | 1673 | 0.46 | **+0.003** | 1.6 |
| sanscrito, Mahabharata | fin यः/यो | automatica | fine | 673 | 0.38 | **+0.032** | 2.4 |
| sanscrito, Mahabharata | ini त/य | automatica | inizio | 3409 | 0.32 | **+0.004** | 2.7 |
| sanscrito, Mahabharata | ini अ/ना | automatica | inizio | 1726 | 0.32 | **+0.003** | 1.3 |
| sanscrito, Mahabharata | ini पू/स | automatica | inizio | 2687 | 0.92 | **+0.006** | 2.2 |
| sanscrito, Charaka | fin यः/यो | automatica | fine | 446 | 0.40 | **+0.060** | 3.2 |
| sanscrito, Charaka | fin नं/ने | automatica | fine | 423 | 0.25 | **+0.001** | 1.0 |
| sanscrito, Charaka | fin वः/वो | automatica | fine | 89 | n.v. | | |
| sanscrito, Charaka | ini त/य | automatica | inizio | 805 | 0.37 | **+0.002** | 0.2 |
| sanscrito, Charaka | ini धा/हे | automatica | inizio | 80 | n.v. | | |
| sanscrito, Charaka | ini न/स | automatica | inizio | 796 | 0.90 | **+0.000** | 0.0 |
| Plinio | fin m/s | automatica | fine | 58623 | 0.56 | **+0.000** | 1.5 |
| Plinio | fin a/o | automatica | fine | 29148 | 0.41 | **+0.000** | 0.9 |
| Plinio | fin e/i | automatica | fine | 34991 | 0.32 | **+0.000** | 1.6 |
| Plinio | ini m/p | automatica | inizio | 22393 | 0.59 | **+0.000** | 2.0 |
| Plinio | ini c/d | automatica | inizio | 22272 | 0.31 | **-0.000** | -1.2 |
| Plinio | ini f/s | automatica | inizio | 20265 | 0.68 | **-0.000** | -1.4 |
| Plinio | -us/-a | a mano | fine | 27540 | 0.62 | **+0.000** | 2.0 |
| sanscrito, Charaka (caratteri) | fin ः/ो | automatica | fine | 3756 | 0.23 | **+0.076** | 9.7 |
| sanscrito, Charaka (caratteri) | fin ं/ा | automatica | fine | 5242 | 0.30 | **+0.001** | 2.0 |
| sanscrito, Charaka (caratteri) | fin ि/ी | automatica | fine | 1924 | 0.12 | **-0.001** | -1.1 |
| sanscrito, Charaka (caratteri) | ini त/य | automatica | inizio | 1659 | 0.36 | **+0.013** | 3.1 |
| sanscrito, Charaka (caratteri) | ini न/स | automatica | inizio | 2798 | 0.80 | **+0.000** | 1.0 |
| sanscrito, Charaka (caratteri) | ini क/श | automatica | inizio | 2355 | 0.42 | **+0.000** | 1.0 |
| sanscrito, Mahabharata (caratteri) | fin ं/ः | automatica | fine | 18997 | 0.44 | **+0.007** | 7.9 |
| sanscrito, Mahabharata (caratteri) | fin ा/ो | automatica | fine | 8999 | 0.31 | **+0.003** | 2.8 |
| sanscrito, Mahabharata (caratteri) | fin ि/ी | automatica | fine | 4559 | 0.16 | **+0.000** | 0.8 |
| sanscrito, Mahabharata (caratteri) | ini त/य | automatica | inizio | 7361 | 0.28 | **+0.006** | 4.0 |
| sanscrito, Mahabharata (caratteri) | ini ग/म | automatica | inizio | 4444 | 0.74 | **+0.000** | 1.0 |
| sanscrito, Mahabharata (caratteri) | ini क/व | automatica | inizio | 8682 | 0.53 | **+0.000** | 1.8 |
| tagalog, tubercolosi | fin n/s | automatica | fine | 720 | 0.40 | **+0.003** | 1.7 |
| tagalog, tubercolosi | fin a/o | automatica | fine | 956 | 0.27 | **-0.000** | -1.0 |
| tagalog, tubercolosi | fin d/g | automatica | fine | 1071 | 0.95 | **+0.001** | 0.4 |
| tagalog, tubercolosi | ini m/n | automatica | inizio | 1007 | 0.28 | **+0.001** | 1.0 |
| tagalog, tubercolosi | ini d/s | automatica | inizio | 268 | 0.68 | **+0.000** | 1.0 |
| tagalog, tubercolosi | ini a/i | automatica | inizio | 767 | 0.33 | **+0.003** | 1.0 |
| tagalog, tubercolosi | -ng/- | aggiunta | fine | 364 | 0.56 | **+0.126** | 6.2 |
| swahili NT | fin a/i | automatica | fine | 65618 | 0.32 | **+0.000** | 1.7 |
| swahili NT | fin e/o | automatica | fine | 26707 | 0.48 | **+0.000** | 0.5 |
| swahili NT | ini a/u | automatica | inizio | 14365 | 0.27 | **+0.000** | 0.2 |
| swahili NT | ini h/k | automatica | inizio | 25485 | 0.70 | **+0.001** | 4.8 |
| swahili NT | ini w/y | automatica | inizio | 18792 | 0.32 | **+0.000** | 0.7 |
| swahili NT | m-/wa- | a mano | inizio | 8693 | 0.63 | **-0.000** | -0.8 |
| swahili NT | ki-/vi- | a mano | inizio | 1396 | 0.40 | **+0.000** | 0.1 |
| Diodati | fin i/o | automatica | fine | 47378 | 0.58 | **-0.000** | -0.5 |
| Diodati | fin a/e | automatica | fine | 39776 | 0.59 | **+0.000** | 1.0 |
| Diodati | fin à/ò | automatica | fine | 3611 | 0.48 | **-0.000** | -0.4 |
| Diodati | ini d/l | automatica | inizio | 15037 | 0.28 | **-0.000** | -0.2 |
| Diodati | ini s/v | automatica | inizio | 16508 | 0.30 | **+0.001** | 3.7 |
| Diodati | ini m/p | automatica | inizio | 15675 | 0.69 | **+0.000** | 1.9 |
| Diodati | -o/-a | a mano | fine | 44041 | 0.37 | **+0.001** | 7.7 |
| tagalog NT | fin a/o | automatica | fine | 32859 | 0.31 | **-0.000** | -1.5 |
| tagalog NT | fin t/y | automatica | fine | 15856 | 0.57 | **-0.000** | -1.9 |
| tagalog NT | fin d/s | automatica | fine | 6399 | 0.69 | **+0.000** | 1.0 |
| tagalog NT | ini m/n | automatica | inizio | 29446 | 0.47 | **+0.029** | 31.7 |
| tagalog NT | ini k/p | automatica | inizio | 22628 | 0.38 | **-0.000** | -0.1 |
| tagalog NT | ini d/r | automatica | inizio | 5508 | 0.07 | **+0.069** | 11.8 |
| tagalog NT | -ng/- | aggiunta | fine | 32486 | 0.34 | **+0.112** | 55.1 |

## Esiti della parte B

| testo | esito | massimo effetto / incertezza | scelte come il Voynich |
|---|---|---|---|
| Voynich IT | **raccordo come il Voynich** | +0.039 | fin l/r |
| Voynich ZL | **raccordo come il Voynich** | +0.038 | fin l/r, fin o/y |
| Vulgata | **come gli scribi** | +0.000 | – |
| sanscrito, Mahabharata | **in mezzo** | +0.041 | – |
| sanscrito, Charaka | **in mezzo** | +0.060 | – |
| Plinio | **come gli scribi** | +0.000 | – |
| sanscrito, Charaka (caratteri) | **raccordo come il Voynich** | +0.076 | fin ः/ो |
| sanscrito, Mahabharata (caratteri) | **come gli scribi** | +0.007 | – |
| tagalog, tubercolosi | **come gli scribi** | +0.003 | – |
| swahili NT | **come gli scribi** | +0.001 | – |
| Diodati | **come gli scribi** | +0.001 | – |
| tagalog NT | **raccordo come il Voynich** | +0.069 | ini d/r |

Per lingua (basta un testo o una segmentazione "come il Voynich"; "come gli scribi" solo se tutti lo sono):

| lingua | esito | testi (esiti) |
|---|---|---|
| latino | **come gli scribi** | come gli scribi; come gli scribi |
| sanscrito | **raccordo come il Voynich** | in mezzo; in mezzo; raccordo come il Voynich; come gli scribi |
| tagalog | **raccordo come il Voynich** | come gli scribi; raccordo come il Voynich |
| swahili | **come gli scribi** | come gli scribi |
| italiano | **come gli scribi** | come gli scribi |

## Negativo sul Voynich (scelte rimescolate fra le occorrenze della stessa parola nella pagina)

| testo | rimescolamento | z K(1) | z K(2-3) | z K(4+) | raccordo effetto / incertezza |
|---|---|---|---|---|---|
| Voynich ZL | 1 | +0.29 | -1.45 | +0.52 | +0.0000 |
| Voynich ZL | 2 | +0.81 | -1.05 | -0.01 | -0.0013 |
| Voynich ZL | 3 | +0.57 | -0.07 | -0.35 | +0.0011 |
| Voynich IT | 1 | +0.30 | +0.75 | +0.21 | +0.0026 |
| Voynich IT | 2 | +1.19 | +0.24 | +0.91 | +0.0006 |
| Voynich IT | 3 | -0.00 | -1.66 | -0.57 | -0.0009 |
