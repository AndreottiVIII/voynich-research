# ia48 — Margine sinistro e arco del paragrafo

Solo numeri e conteggi: nessuna parola né riga della trascrizione. Preregistrazione: `preregistrazioni/ia48.md`. 

## Controlli

- Modello "arco + evitamento": a = 0.487; quota di coppie con la stessa classe 0.131 (dal modello 0.131).
- Negativo (20 colonne senza catena): con il caso arco l'asimmetria ha |z| < 3 in 20 (z medio -0.05); la struttura in 19 (z medio 0.80, 95° percentile 2.53). Con il caso vecchio l'asimmetria supera z 4 in 0 colonne (media 0.67).
- Positivo (catena 0.12, 10 colonne): con il caso arco l'asimmetria ha z ≥ 5 in 10 (z medio 15.59; con il caso vecchio 16.70).

| forza della catena | z ≥ 5 su 10 | z medio, caso arco | z medio, caso vecchio |
|---|---|---|---|
| 0.04 | 1 | 2.63 | 3.23 |
| 0.08 | 7 | 7.51 | 8.50 |
| 0.12 | 10 | 15.59 | 16.70 |
| 0.16 | 10 | 21.62 | 23.15 |

Celle dell'arco (testo): {"righe_valide": 2963, "righe_unita": 2981, "celle": 65, "coppie": 2455, "quota_righe_in_celle_sotto_10": 0.03678704016199798, "mediana_righe_per_cella": 19.0, "paragrafi": 499}

Cancello: {"A_negativo": true, "A_positivo": true, "B_positivo": null, "B_negativo": null}

Controlli B: non fatta: coppie sul margine 67 (meno di 100) o nessun gettone

## Parte A

Esito: **sequenza vera**.

### ZL

Righe valide 2963 su 2981, 499 paragrafi, 65 celle, 2455 coppie; quota di righe in celle con meno di 10 righe 0.037.

| classi | caso | struttura (z) | asimmetria (z) | S = uguali / attese (z) |
|---|---|---|---|---|
| famiglie e96 | vecchio | 11.2 | 11.2 | 0.63 (-11.6) |
| famiglie e96 | arco | 15.5 | 10.6 | 0.65 (-9.7) |
| famiglie e96 | largo | 18.9 | 10.9 | 0.71 (-7.3) |
| primo segno (e84) | vecchio | 12.1 | 9.8 | 0.54 (-11.5) |
| primo segno (e84) | arco | 15.4 | 8.9 | 0.54 (-10.3) |

Quote d'inizio riga per cella (famiglie e96; intervallo 95% ricampionando le pagine):

| cella | righe | qo- | ch- | o- | d r s |
|---|---|---|---|---|---|
| riga 2, prima ancora | 494 | 0.077 (0.054–0.100) | 0.036 (0.021–0.055) | 0.217 (0.178–0.256) | 0.379 (0.331–0.426) |
| riga 3, penultima | 143 | 0.161 (0.104–0.223) | 0.042 (0.014–0.076) | 0.119 (0.071–0.170) | 0.315 (0.232–0.393) |
| riga 3, prima ancora | 354 | 0.249 (0.201–0.299) | 0.034 (0.016–0.054) | 0.105 (0.073–0.138) | 0.251 (0.199–0.304) |
| riga 4 o piu, ultima | 497 | 0.087 (0.061–0.112) | 0.054 (0.035–0.077) | 0.155 (0.121–0.191) | 0.332 (0.289–0.378) |
| riga 4 o piu, penultima | 351 | 0.131 (0.096–0.169) | 0.048 (0.027–0.075) | 0.137 (0.099–0.173) | 0.288 (0.236–0.343) |
| riga 4 o piu, prima ancora | 1124 | 0.206 (0.176–0.233) | 0.038 (0.026–0.052) | 0.137 (0.113–0.164) | 0.289 (0.248–0.329) |
| ultima (dalla 3a) | 497 | 0.087 (0.061–0.112) | 0.054 (0.035–0.077) | 0.155 (0.121–0.191) | 0.332 (0.289–0.378) |
| penultima (dalla 3a) | 494 | 0.140 (0.111–0.170) | 0.047 (0.028–0.068) | 0.132 (0.101–0.162) | 0.296 (0.252–0.339) |
| prima ancora (dalla 3a) | 1478 | 0.216 (0.189–0.242) | 0.037 (0.025–0.050) | 0.129 (0.109–0.152) | 0.280 (0.242–0.317) |
| seconda riga | 494 | 0.077 (0.054–0.100) | 0.036 (0.021–0.055) | 0.217 (0.178–0.256) | 0.379 (0.331–0.426) |
| riga 3 e oltre, tutte | 2469 | 0.175 (0.154–0.193) | 0.043 (0.033–0.053) | 0.135 (0.119–0.153) | 0.294 (0.264–0.323) |

| differenza | valore (IC 95%) |
|---|---|
| ultima (dalla 3a) - prima ancora, quota qo | -0.129 (-0.164–-0.096) |
| ultima (dalla 3a) - prima ancora, quota ch | 0.017 (-0.004–0.040) |
| ultima (dalla 3a) - prima ancora, quota o | 0.026 (-0.014–0.067) |
| ultima (dalla 3a) - prima ancora, quota d r s | 0.052 (0.002–0.104) |
| penultima (dalla 3a) - prima ancora, quota qo | -0.076 (-0.115–-0.038) |
| penultima (dalla 3a) - prima ancora, quota ch | 0.009 (-0.012–0.032) |
| penultima (dalla 3a) - prima ancora, quota o | 0.002 (-0.032–0.037) |
| penultima (dalla 3a) - prima ancora, quota d r s | 0.015 (-0.034–0.069) |

### IT

Righe valide 2922 su 2936, 500 paragrafi, 64 celle, 2414 coppie; quota di righe in celle con meno di 10 righe 0.050.

| classi | caso | struttura (z) | asimmetria (z) | S = uguali / attese (z) |
|---|---|---|---|---|
| famiglie e96 | vecchio | 11.0 | 11.5 | 0.63 (-11.4) |
| famiglie e96 | arco | 14.6 | 10.3 | 0.65 (-9.0) |
| famiglie e96 | largo | 17.5 | 10.7 | 0.71 (-7.3) |
| primo segno (e84) | vecchio | 12.4 | 9.5 | 0.54 (-11.6) |
| primo segno (e84) | arco | 14.9 | 8.4 | 0.54 (-10.4) |

Quote d'inizio riga per cella (famiglie e96; intervallo 95% ricampionando le pagine):

| cella | righe | qo- | ch- | o- | d r s |
|---|---|---|---|---|---|
| riga 2, prima ancora | 497 | 0.076 (0.054–0.101) | 0.036 (0.021–0.054) | 0.219 (0.180–0.260) | 0.380 (0.336–0.425) |
| riga 3, penultima | 144 | 0.146 (0.086–0.213) | 0.042 (0.014–0.076) | 0.118 (0.071–0.166) | 0.319 (0.239–0.397) |
| riga 3, prima ancora | 353 | 0.266 (0.218–0.317) | 0.028 (0.011–0.048) | 0.102 (0.071–0.135) | 0.249 (0.201–0.299) |
| riga 4 o piu, ultima | 499 | 0.096 (0.070–0.121) | 0.050 (0.031–0.071) | 0.154 (0.122–0.188) | 0.325 (0.284–0.365) |
| riga 4 o piu, penultima | 353 | 0.136 (0.100–0.176) | 0.048 (0.026–0.073) | 0.139 (0.105–0.177) | 0.295 (0.243–0.343) |
| riga 4 o piu, prima ancora | 1076 | 0.213 (0.184–0.241) | 0.039 (0.026–0.053) | 0.138 (0.113–0.165) | 0.285 (0.246–0.325) |
| ultima (dalla 3a) | 499 | 0.096 (0.070–0.121) | 0.050 (0.031–0.071) | 0.154 (0.122–0.188) | 0.325 (0.284–0.365) |
| penultima (dalla 3a) | 497 | 0.139 (0.112–0.171) | 0.046 (0.027–0.068) | 0.133 (0.105–0.164) | 0.302 (0.257–0.343) |
| prima ancora (dalla 3a) | 1429 | 0.226 (0.199–0.253) | 0.036 (0.025–0.049) | 0.129 (0.108–0.152) | 0.276 (0.241–0.312) |
| seconda riga | 497 | 0.076 (0.054–0.101) | 0.036 (0.021–0.054) | 0.219 (0.180–0.260) | 0.380 (0.336–0.425) |
| riga 3 e oltre, tutte | 2425 | 0.181 (0.162–0.201) | 0.041 (0.031–0.052) | 0.135 (0.118–0.153) | 0.292 (0.264–0.320) |

| differenza | valore (IC 95%) |
|---|---|
| ultima (dalla 3a) - prima ancora, quota qo | -0.130 (-0.166–-0.094) |
| ultima (dalla 3a) - prima ancora, quota ch | 0.014 (-0.006–0.033) |
| ultima (dalla 3a) - prima ancora, quota o | 0.026 (-0.012–0.063) |
| ultima (dalla 3a) - prima ancora, quota d r s | 0.048 (-0.001–0.100) |
| penultima (dalla 3a) - prima ancora, quota qo | -0.087 (-0.124–-0.046) |
| penultima (dalla 3a) - prima ancora, quota ch | 0.010 (-0.011–0.032) |
| penultima (dalla 3a) - prima ancora, quota o | 0.004 (-0.027–0.037) |
| penultima (dalla 3a) - prima ancora, quota d r s | 0.025 (-0.024–0.074) |

### Quanto dello z "vecchio" spiega il modello a due pezzi (ZL)

| statistica | z vecchio (testo) | z vecchio (finti, media) | quota spiegata | z arco (testo) | quota che sparisce con il caso arco |
|---|---|---|---|---|---|
| struttura | 11.2 | 0.1 | 0.01 | 15.5 | -0.38 |
| asimmetria | 11.2 | 0.6 | 0.05 | 10.6 | 0.05 |

## Parte B

Esito: **poche coppie sul margine (67): solo il valore con intervallo**.

| trascrizione | gruppo | coppie efficaci | K corretto | IC 95% |
|---|---|---|---|---|
| ZL | prime parole | 67 | -0.803 | -1.034 – -0.588 |
| ZL | seconde parole | 76 | +0.033 | -0.226 – +0.282 |
| ZL | parole interne, stessa posizione relativa | 1485 | +0.080 | +0.023 – +0.143 |
| ZL | interne, tutte le posizioni (descrittivo) | 7293 | +0.061 | +0.029 – +0.094 |
| ZL | stessa riga, 2-3 parole (descrittivo) | 1971 | +0.084 | +0.040 – +0.131 |
| ZL | esito | | poche coppie sul margine (67): solo il valore con intervallo | |
| IT | prime parole | 70 | -0.717 | -0.941 – -0.504 |
| IT | seconde parole | 82 | -0.017 | -0.244 – +0.217 |
| IT | parole interne, stessa posizione relativa | 1503 | +0.067 | +0.013 – +0.125 |
| IT | interne, tutte le posizioni (descrittivo) | 7378 | +0.072 | +0.041 – +0.106 |
| IT | stessa riga, 2-3 parole (descrittivo) | 2036 | +0.106 | +0.062 – +0.150 |
| IT | esito | | poche coppie sul margine (70): solo il valore con intervallo | |
