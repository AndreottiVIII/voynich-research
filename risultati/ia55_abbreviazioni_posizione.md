# IA55: i segni che somigliano ad abbreviazioni latine, nella posizione che il latino direbbe?

Solo numeri. Non è una decifrazione. Quota = parte delle occorrenze del segno nella classe (ini/med/fin) in parole di 2+ segni; d = quota osservata meno quota attesa se il segno stesse a caso nella parola. p = rispetto a segni qualunque di frequenza simile (nullo A).

## Taratura sui manoscritti veri (Menota)

| gruppo | classe attesa | segni | quota | attesa a caso | tarata |
|---|---|---|---|---|---|
| us | fin | 811 | 0.912 | 0.227 | sì |
| con | ini | 44 | 1.000 | 0.397 | sì |
| rum | fin | 113 | 0.982 | 0.334 | sì |
| zsup | fin | 200 | 0.940 | 0.394 | sì |
| msup | fin | 42 | 1.000 | 0.280 | sì |
| pflour | ini | 24 | 0.833 | 0.246 | no |

## Cancello

| controllo | passa |
|---|---|
| K1 manoscritti Menota insieme: p < 0.01 con almeno 4 gruppi | sì |
| K2 piantato rho=1: >= 90% | sì |
| K2 piantato rho=0,5: >= 80% | sì |
| K2b classi opposte: falsi <= 3% | sì |
| K2c segni sbagliati: falsi <= 3% | sì |
| K3a lingue senza segni piantati: falsi <= 3% (ogni testo) | sì |
| K3b mondo a posizioni forti: falsi <= 3% | sì |
| K3b mondo a posizioni forti: rilevato a q=0,05 >= 80% | sì |

**Il cancello ammette.**

## Controlli

- K1 manoscritti Menota insieme: T 0.641, p 0.0002, 5 gruppi valutabili; per manoscritto (descrittivo) p: 0.053, –, 0.046, 0.027, 0.006, 0.124.
- K2 segni piantati nel latino, rilevati: rho 1.0: 1.00, rho 0.5: 1.00, rho 0.25: 0.45, rho 0.1: 0.00; classi opposte (falsi) 0.000; segni sbagliati (falsi) 0.000.
- K3a falsi positivi senza segni piantati: Plinio 0.007, Vulgata 0.013, Diodati 0.007, swahili NT 0.007.
- K3b mondo a posizioni forti: falsi 0.007; rilevati q 0.02: 0.80, q 0.05: 1.00, q 0.1: 1.00.

## Voynich

### Voynich ZL (33277 parole di 2+ segni)

| voce | segno | classe | occorrenze | quota | attesa a caso | d | p voce | Holm 0,05 |
|---|---|---|---|---|---|---|---|---|
| P1 | y | fin | 15663 | 0.880 | 0.230 | 0.649 | 0.1429 | no |
| P2 | y | ini | 15663 | 0.094 | 0.230 | -0.136 | 0.7143 | no |
| P3 | r | fin | 6275 | 0.788 | 0.267 | 0.521 | 0.2000 | no |
| P4 | g | fin | 109 | n.v. | | | | |
| P5 | m | fin | 920 | 0.967 | 0.264 | 0.703 | 0.1250 | no |
| P6 | p | ini | 1271 | 0.406 | 0.187 | 0.219 | 0.3750 | no |

- Famiglia principale (coppie tarate): T 0.434, p 0.0057 (nullo: media 0.009, dev. 0.147), p_B 0.0494, gruppi 3 → **si**.
- Famiglia larga (tutte e 6 le coppie): T 0.391, p 0.0049.
- **A parte, il segno 9 (y):** solo -us in fine (P1): T 0.649, p 0.1425; le due coppie del 9 (P1 e P2): T 0.257, p 0.2161.
- **Senza il segno 9** (P1 e P2 tolte): T 0.612, p 0.0255, gruppi 2 → incerto. **Esito del testo (9 non decide da solo): si.**

### Voynich IT (33390 parole di 2+ segni)

| voce | segno | classe | occorrenze | quota | attesa a caso | d | p voce | Holm 0,05 |
|---|---|---|---|---|---|---|---|---|
| P1 | y | fin | 15768 | 0.877 | 0.230 | 0.647 | 0.1429 | no |
| P2 | y | ini | 15768 | 0.098 | 0.230 | -0.132 | 0.7143 | no |
| P3 | r | fin | 6349 | 0.779 | 0.265 | 0.513 | 0.2000 | no |
| P4 | g | fin | 63 | n.v. | | | | |
| P5 | m | fin | 982 | 0.958 | 0.265 | 0.693 | 0.1250 | no |
| P6 | p | ini | 1272 | 0.412 | 0.187 | 0.225 | 0.3750 | no |

- Famiglia principale (coppie tarate): T 0.430, p 0.0061 (nullo: media 0.004, dev. 0.147), p_B 0.0494, gruppi 3 → **si**.
- Famiglia larga (tutte e 6 le coppie): T 0.389, p 0.0050.
- **A parte, il segno 9 (y):** solo -us in fine (P1): T 0.647, p 0.1439; le due coppie del 9 (P1 e P2): T 0.258, p 0.2131.
- **Senza il segno 9** (P1 e P2 tolte): T 0.603, p 0.0256, gruppi 2 → incerto. **Esito del testo (9 non decide da solo): si.**

**Esito d'insieme (regola scritta prima):** sì: in entrambe le trascrizioni, anche senza il segno 9, i segni stanno dove direbbe il latino più della regola generale.
