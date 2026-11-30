# ia52 — Lo "stato breve" del Voynich contro un accordo di NUMERO

Preregistrazione: `preregistrazioni/ia52.md`. Solo numeri: né la trascrizione né i testi delle lingue stanno qui. **Non è una decifrazione.** Le quattro prove di IA49 (parte A) sulle alternanze di numero. I valori del Voynich sono già pubblici da IA49: qui sono rifatti con lo stesso codice come termine di confronto. Campioni: "alla pari" 34403 parole (A3, A4), "grande" fino a 200000 (A1, A2); pagine finte di 25 righe.

## Controlli

| controllo | quota di semi che passa | medie |
|---|---|---|
| P1 stato libero (IA49): K(1) e K(2-3) > 0,05 / A3 <= 0,005 / A4 < 15% | 1.00 / 1.00 / 1.00 | K1 +0.217, K23 +0.100, A3 -0.002, A4 -0.023, A4_parola -0.027, A4_contesto +0.004 |
| P2 concordanza legata alla parola (IA49): K(1) > 0,05 / A3 >= 0,02 / A4 > 30% | 1.00 / 1.00 / 1.00 | K1 +0.324, K23 +0.050, A3 +0.101, A4 +0.590, A4_parola +0.561, A4_contesto +0.029 |
| N1 numero libero dalla parola, forme -o / -os, solo tronchi del paradigma: K / A3 <= 0,005 / A4 < 15% | 1.00 / 0.90 / 1.00 | K1 +0.217, K23 +0.089, A3 -0.015, A4 -0.030, eventi +14129.000 |
| N2 numero con forma preferita dal tronco, entrambe le forme presenti: A3 >= 0,02 / A4 > 30% | 1.00 / 1.00 | K1 -0.009, K23 -0.003, A3 +0.120, A4 +0.450, eventi +13321.400 |
| negativo sulle scelte di numero, K: \|z\| < 2 | 0.98 su 45 prove (massimo \|z\| 2.29) | |

Cancello: **ammesso**.

## Il Voynich rifatto contro IA49 (stesso codice, stesso seme)

- Voynich ZL: ok (scarto massimo 0.00000000 su 18 numeri)
- Voynich IT: ok (scarto massimo 0.00000000 su 18 numeri)

## A1 (profilo) e A2 (parole diverse)

| testo | insieme di scelte | eventi | coppie accanto | K a 1 parola (IC 95%) | K a 2-3 parole (IC 95%) | K distanza 4+ (z) | K distanza 2 / 3 |
|---|---|---|---|---|---|---|---|
| Vulgata | numero | 13817 | 1480 | +0.413 (+0.363 – +0.462) | +0.171 (+0.114 – +0.228) | +0.300 (z 12.6) | +0.256 / +0.238 |
| Vulgata | numero larga | 29395 | 5737 | +0.150 (+0.124 – +0.178) | +0.079 (+0.056 – +0.102) | +0.119 (z 11.1) | +0.075 / +0.071 |
| Plinio | numero | 13743 | 1403 | +0.194 (+0.136 – +0.252) | +0.165 (+0.111 – +0.217) | +0.194 (z 8.5) | +0.186 / +0.106 |
| Plinio | numero larga | 36000 | 8164 | +0.073 (+0.049 – +0.096) | +0.068 (+0.049 – +0.088) | +0.074 (z 8.0) | +0.080 / +0.038 |
| Voynich ZL | tre a mano (k/t, sh/ch, -ey/-dy) | 27473 | 8323 | +0.135 (+0.109 – +0.159) | +0.091 (+0.070 – +0.112) | +0.093 (z 7.3) | +0.129 / +0.116 |
| Voynich ZL | sola qo/o | 6931 | 1599 | +0.004 (-0.047 – +0.051) | +0.113 (+0.076 – +0.150) | +0.058 (z 1.8) | +0.078 / +0.075 |
| Voynich ZL | sola k/t | 10271 | 3518 | +0.134 (+0.094 – +0.171) | +0.101 (+0.065 – +0.134) | +0.109 (z 6.0) | +0.130 / +0.112 |
| Voynich ZL | sola sh/ch | 9625 | 2594 | +0.094 (+0.039 – +0.148) | +0.056 (+0.013 – +0.097) | +0.040 (z 1.4) | +0.074 / +0.116 |
| Voynich ZL | sola -ey/-dy | 7577 | 2211 | +0.173 (+0.126 – +0.217) | +0.107 (+0.064 – +0.150) | +0.120 (z 3.3) | +0.177 / +0.117 |
| Voynich IT | tre a mano (k/t, sh/ch, -ey/-dy) | 27494 | 8462 | +0.139 (+0.113 – +0.162) | +0.092 (+0.072 – +0.113) | +0.098 (z 7.6) | +0.131 / +0.109 |
| Voynich IT | sola qo/o | 6996 | 1627 | +0.010 (-0.038 – +0.058) | +0.111 (+0.075 – +0.144) | +0.053 (z 1.7) | +0.103 / +0.068 |
| Voynich IT | sola k/t | 10284 | 3593 | +0.147 (+0.107 – +0.184) | +0.105 (+0.071 – +0.139) | +0.122 (z 6.7) | +0.141 / +0.103 |
| Voynich IT | sola sh/ch | 9631 | 2652 | +0.105 (+0.051 – +0.161) | +0.060 (+0.018 – +0.105) | +0.057 (z 2.0) | +0.082 / +0.099 |
| Voynich IT | sola -ey/-dy | 7579 | 2217 | +0.171 (+0.125 – +0.218) | +0.106 (+0.070 – +0.146) | +0.107 (z 3.3) | +0.172 / +0.123 |
| swahili NT | numero | 8217 | 751 | +0.678 (+0.601 – +0.748) | +0.360 (+0.274 – +0.438) | +0.522 (z 15.6) | +0.425 / +0.591 |
| Spagnolo NT | numero | 20374 | 2061 | +0.730 (+0.695 – +0.764) | +0.194 (+0.162 – +0.229) | +0.351 (z 22.8) | +0.292 / +0.394 |
| Spagnolo NT | numero larga | 36838 | 7562 | +0.339 (+0.314 – +0.365) | +0.124 (+0.106 – +0.142) | +0.188 (z 21.6) | +0.145 / +0.237 |
| Diodati | numero | 26210 | 4637 | +0.618 (+0.591 – +0.646) | +0.187 (+0.160 – +0.216) | +0.363 (z 29.9) | +0.262 / +0.318 |
| Diodati | numero larga | 70979 | 31822 | +0.121 (+0.112 – +0.130) | +0.032 (+0.025 – +0.040) | +0.065 (z 18.6) | +0.098 / +0.048 |

## A3 (la scelta è della parola?) e A4 (quanto è libera?)

| testo | scelta | eventi | risparmio vero (bit) | catena: massimo di 5 | **A3** | A4 parola | A4 contesto | **A4 insieme** |
|---|---|---|---|---|---|---|---|---|
| Vulgata | numero | 3246 | +0.0087 | +0.0071 | **+0.0015** | 0.189 | 0.054 | **0.241** |
| Vulgata | numero larga | 6803 | +0.1238 | -0.0152 | **+0.1390** | 0.331 | 0.012 | **0.349** |
| Vulgata | -us/-i | 1317 | -0.0185 | -0.0167 | **-0.0018** | 0.023 | 0.011 | **0.042** |
| Vulgata | -a/-ae | 1230 | -0.0116 | +0.0097 | **-0.0213** | 0.184 | 0.108 | **0.288** |
| Plinio | numero | 3261 | +0.0097 | -0.0122 | **+0.0219** | 0.120 | 0.010 | **0.129** |
| Plinio | numero larga | 8681 | +0.1023 | -0.0136 | **+0.1159** | 0.198 | 0.005 | **0.204** |
| Plinio | -us/-i | 638 | -0.0614 | +0.0070 | **-0.0684** | 0.145 | -0.011 | **0.140** |
| Plinio | -a/-ae | 2190 | +0.0072 | -0.0273 | **+0.0345** | 0.097 | 0.029 | **0.124** |
| Voynich ZL | qo/o | 8702 | -0.0106 | -0.0155 | **+0.0050** | 0.026 | 0.090 | **0.104** |
| Voynich ZL | k/t | 13634 | -0.0226 | -0.0208 | **-0.0017** | 0.035 | 0.021 | **0.049** |
| Voynich ZL | sh/ch | 13215 | -0.0210 | -0.0182 | **-0.0028** | 0.013 | 0.014 | **0.022** |
| Voynich ZL | -ey/-dy | 9579 | -0.0096 | -0.0127 | **+0.0032** | 0.223 | 0.042 | **0.260** |
| Voynich IT | qo/o | 8735 | -0.0140 | -0.0183 | **+0.0043** | 0.022 | 0.090 | **0.100** |
| Voynich IT | k/t | 13624 | -0.0256 | -0.0238 | **-0.0018** | 0.031 | 0.020 | **0.044** |
| Voynich IT | sh/ch | 13222 | -0.0194 | -0.0172 | **-0.0023** | 0.022 | 0.016 | **0.033** |
| Voynich IT | -ey/-dy | 9573 | -0.0026 | -0.0130 | **+0.0104** | 0.232 | 0.042 | **0.267** |
| swahili NT | m-/wa- | 2541 | -0.0034 | +0.0011 | **-0.0045** | 0.139 | 0.029 | **0.166** |
| swahili NT | ki-/vi- | 406 | -0.0249 | +0.0144 | **-0.0392** | 0.055 | -0.024 | **0.038** |
| Spagnolo NT | numero | 6042 | +0.0433 | -0.0219 | **+0.0652** | 0.206 | 0.171 | **0.346** |
| Spagnolo NT | numero larga | 10759 | +0.1171 | -0.0225 | **+0.1397** | 0.310 | 0.100 | **0.396** |
| Spagnolo NT | -o/-os | 3795 | +0.0226 | -0.0139 | **+0.0365** | 0.249 | 0.168 | **0.381** |
| Spagnolo NT | -a/-as | 2017 | -0.0135 | -0.0277 | **+0.0142** | 0.185 | 0.301 | **0.394** |
| Diodati | numero | 7549 | +0.1049 | -0.0290 | **+0.1339** | 0.207 | 0.121 | **0.320** |
| Diodati | numero larga | 20232 | +0.2267 | -0.0167 | **+0.2434** | 0.483 | 0.022 | **0.502** |
| Diodati | -o/-i | 3890 | +0.0693 | -0.0117 | **+0.0810** | 0.188 | 0.200 | **0.351** |
| Diodati | -a/-e | 3027 | +0.1288 | -0.0206 | **+0.1494** | 0.253 | 0.149 | **0.356** |

## Esiti (soglie di IA49)

Principale: scelta unita di numero con i soli tronchi del paradigma (per lo swahili le due scelte di IA49). Secondario: ogni parola che finisce così, regola completa di IA49 (2.000 coppie accanto). Le scelte singole (-o/-i, -a/-e ...) sono solo descrittive.

| lingua | scelte | esito | A3 massimo | A4 massimo | A2 (z) | coppie accanto | scelte con ≥ 2.000 eventi |
|---|---|---|---|---|---|---|---|
| Plinio | numero | **di un altro genere** | +0.022 | 0.129 | 8.5 | 1403 | numero |
| Plinio | numero larga | **di un altro genere** | +0.116 | 0.204 | 8.0 | 8164 | numero larga |
| Vulgata | numero | **non si distinguono** | +0.002 | 0.241 | 12.6 | 1480 | numero |
| Vulgata | numero larga | **di un altro genere** | +0.139 | 0.349 | 11.1 | 5737 | numero larga |
| Diodati | numero | **di un altro genere** | +0.134 | 0.320 | 29.9 | 4637 | numero |
| Diodati | numero larga | **di un altro genere** | +0.243 | 0.502 | 18.6 | 31822 | numero larga |
| Spagnolo NT | numero | **di un altro genere** | +0.065 | 0.346 | 22.8 | 2061 | numero |
| Spagnolo NT | numero larga | **di un altro genere** | +0.140 | 0.396 | 21.6 | 7562 | numero larga |
| swahili NT | numero | **non si distinguono** | -0.005 | 0.166 | 15.6 | 751 | m-/wa- |

Lettura d'insieme, quattro lingue europee, scelta principale (almeno 3 su 4 con lo stesso esito): **di un altro genere** ({'non si distinguono': 1, 'di un altro genere': 3} su 4 testi valutati).

Voynich ZL (scelte a mano, come IA49): A3 massimo +0.005, A4 massimo 0.260; resta ai suoi valori (A3 < 0.010 e A4 < 36%): sì.

**Lettura per il paper (regola scritta prima):** «non è un accordo di genere né un accordo di numero come quello delle lingue europee provate»; non scrivere «non è un accordo»: A3 e A4 non separano il numero swahili (m-/wa-), il solo libero dalla parola.
