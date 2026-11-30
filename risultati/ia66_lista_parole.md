# IA66 (ia66) — copiare le parole da una lista crea il legame scelta-parola?

Preregistrazione: `preregistrazioni/ia66.md`. Misura di IA51-IA64 (risparmio in bit sapendo la parola meno il massimo di 5 riscritture con la catena del libro), soglia 0.010. Dosi 0, 50, 100% delle parole note ripescate intere da una lista; 3 copie per dose 50 e 100. Solo numeri.

## Controlli

- C1_dose0_reti_uguale_a_ia64: superato
- C2_dose0_riscritti_uguale_a_ia64: superato
- C3_forma_delle_copie: superato
- C4_naibbe_semplice_sopra_soglia: superato

## Esito (regola scritta prima)

- **in parte** (reti): salita +0.0111 (da -0.0030 a +0.0080), 3 libri su 8 sopra soglia a dose 100 (richiesti 7)
- **in parte** (riscritti): salita +0.0139 (da -0.0064 a +0.0075), 1 libri su 3 sopra soglia a dose 100 (richiesti 3)
- **la lista crea il legame** (nb0): salita +0.0152 (da +0.0400 a +0.0552), 3 libri su 3 sopra soglia a dose 100 (richiesti 3)

## Medie per scelta e dose (differenza dal massimo delle riscritture)

| gruppo | scelta | dose 0 | dose 50 | dose 100 | sopra soglia a dose 0 / 50 / 100 |
|---|---|---|---|---|---|
| reti | qo/o | +0.0099 | +0.0151 | +0.0186 | 5 / 7 / 8 |
| reti | k/t | -0.0030 | +0.0050 | +0.0080 | 0 / 0 / 3 |
| reti | sh/ch | -0.0067 | -0.0002 | +0.0052 | 0 / 0 / 0 |
| reti | -ey/-dy | +0.0134 | +0.0218 | +0.0234 | 7 / 8 / 8 |
| riscritti | qo/o | -0.0126 | -0.0021 | +0.0016 | 0 / 0 / 0 |
| riscritti | k/t | -0.0064 | +0.0027 | +0.0075 | 0 / 0 / 1 |
| riscritti | sh/ch | -0.0084 | +0.0025 | +0.0016 | 0 / 0 / 0 |
| riscritti | -ey/-dy | -0.0071 | +0.0034 | +0.0048 | 0 / 0 / 0 |
| nb0 | qo/o | +0.0249 | +0.0314 | +0.0378 | 3 / 3 / 3 |
| nb0 | k/t | +0.0400 | +0.0510 | +0.0552 | 3 / 3 / 3 |
| nb0 | sh/ch | +0.0312 | +0.0512 | +0.0543 | 3 / 3 / 3 |
| nb0 | -ey/-dy | +0.0600 | +0.0722 | +0.0759 | 3 / 3 / 3 |

## Per libro, k/t (dose 0 | dose 50 media (min, max delle copie) | dose 100 media (min, max))

| gruppo | libro | dose 0 | dose 50 | dose 100 |
|---|---|---|---|---|
| reti | tar_t100_1 | -0.0073 | +0.0044 (+0.0007, +0.0080) | +0.0102 (+0.0071, +0.0159) |
| reti | tar_t100_2 | -0.0067 | +0.0061 (+0.0039, +0.0085) | +0.0043 (+0.0028, +0.0063) |
| reti | tar_t100_3 | +0.0025 | +0.0041 (+0.0018, +0.0074) | +0.0059 (-0.0007, +0.0096) |
| reti | tar_t100_4 | -0.0043 | +0.0039 (+0.0005, +0.0073) | +0.0126 (+0.0102, +0.0166) |
| reti | tar_t100_5 | -0.0067 | +0.0048 (+0.0001, +0.0090) | +0.0061 (+0.0023, +0.0082) |
| reti | tar_t100_6 | -0.0035 | +0.0066 (+0.0037, +0.0096) | +0.0083 (+0.0058, +0.0128) |
| reti | tar_t100_7 | -0.0000 | +0.0079 (+0.0064, +0.0088) | +0.0106 (+0.0079, +0.0135) |
| reti | tar_t100_8 | +0.0019 | +0.0019 (-0.0058, +0.0073) | +0.0064 (+0.0048, +0.0083) |
| riscritti | NS_0_riscritto | -0.0085 | +0.0037 (+0.0017, +0.0073) | +0.0087 (+0.0035, +0.0164) |
| riscritti | NS_1_riscritto | -0.0052 | +0.0021 (-0.0005, +0.0049) | +0.0101 (+0.0078, +0.0124) |
| riscritti | NS_2_riscritto | -0.0056 | +0.0021 (-0.0009, +0.0054) | +0.0038 (+0.0012, +0.0052) |
| nb0 | NB0_1 | +0.0405 | +0.0504 (+0.0467, +0.0533) | +0.0570 (+0.0549, +0.0601) |
| nb0 | NB0_2 | +0.0361 | +0.0459 (+0.0444, +0.0481) | +0.0529 (+0.0459, +0.0600) |
| nb0 | NB0_3 | +0.0435 | +0.0568 (+0.0544, +0.0598) | +0.0557 (+0.0528, +0.0575) |
