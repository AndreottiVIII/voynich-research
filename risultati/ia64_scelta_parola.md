# IA64 (ia64) — la scelta fra segni equivalenti dipende dalla parola? (con il v21)

Preregistrazione: `preregistrazioni/ia64.md`. Misura di IA51 e IA57 (risparmio in bit sapendo la parola, meno il massimo di 5 riscritture con la catena del libro), soglia 0.010. Solo numeri.

## Controlli

- C1_catena_sotto_soglia: superato
- C2_naibbe_semplice_sopra_soglia: superato
- C3_rimisura_di_libri_ia57: superato
- C4_ns_riscritto_dalla_catena: superato

## Esito (v21, k/t)

- **legato alla parola**
- il v21 lega la scelta alla parola, come il Naibbe: l'ipotesi A ha lo stesso buco dell'ipotesi B su questa riga (0 libri su 10 sotto soglia, media +0.0197; a: legato alla parola, b: legato alla parola)

## Libri misurati: differenza dal massimo delle riscritture (k/t)

| riga | libri | k/t sotto soglia | k/t media (min, max) | qo/o media | sh/ch media | -ey/-dy media | etichetta k/t |
|---|---|---|---|---|---|---|---|
| v21a | 10 (+0 senza scelta) | 0 | +0.0199 (+0.0106, +0.0286) | +0.0170 | +0.0155 | +0.0316 | legato alla parola |
| v21a_coda | 2 (+0 senza scelta) | 0 | +0.0230 (+0.0212, +0.0248) | +0.0141 | +0.0131 | +0.0264 | legato alla parola |
| v21b | 10 (+0 senza scelta) | 0 | +0.0197 (+0.0168, +0.0244) | +0.0145 | +0.0154 | +0.0293 | legato alla parola |
| v21b_coda | 2 (+0 senza scelta) | 0 | +0.0184 (+0.0155, +0.0214) | +0.0141 | +0.0160 | +0.0314 | legato alla parola |
| CV | 8 (+0 senza scelta) | 3 | +0.0169 (+0.0061, +0.0307) | -0.0004 | +0.0119 | +0.0049 | intermedio |
| NB28 | 8 (+0 senza scelta) | 0 | +0.0360 (+0.0290, +0.0433) | +0.0341 | +0.0303 | +0.0585 | legato alla parola |
| VT | 4 (+3 senza scelta) | 1 | +0.0220 (+0.0069, +0.0292) | +0.0070 | +0.0403 | -0.0158 | intermedio |
| e192 | 1 (+0 senza scelta) | 1 | -0.0005 (-0.0005, -0.0005) | -0.0069 | -0.0143 | -0.0175 | sciolto dalla parola |
| reti:tar_m20 | 8 (+0 senza scelta) | 8 | -0.0018 (-0.0089, +0.0047) | +0.0097 | -0.0053 | +0.0161 | sciolto dalla parola |
| reti:tar_m50 | 8 (+0 senza scelta) | 7 | +0.0056 (+0.0004, +0.0112) | +0.0254 | +0.0001 | +0.0236 | intermedio |
| reti:tar_neu | 8 (+0 senza scelta) | 8 | -0.0023 (-0.0066, +0.0025) | +0.0110 | +0.0007 | +0.0146 | sciolto dalla parola |
| reti:tar_s100k100 | 8 (+0 senza scelta) | 8 | -0.0008 (-0.0043, +0.0022) | +0.0155 | +0.0008 | +0.0190 | sciolto dalla parola |
| reti:tar_s100k100r | 8 (+0 senza scelta) | 8 | -0.0047 (-0.0103, +0.0022) | +0.0148 | -0.0049 | +0.0186 | sciolto dalla parola |
| reti:tar_s100k30 | 8 (+0 senza scelta) | 8 | -0.0049 (-0.0088, -0.0010) | +0.0155 | -0.0054 | +0.0180 | sciolto dalla parola |
| reti:tar_s100k300 | 8 (+0 senza scelta) | 8 | -0.0023 (-0.0095, +0.0009) | +0.0091 | -0.0038 | +0.0153 | sciolto dalla parola |
| reti:tar_s50k100 | 8 (+0 senza scelta) | 8 | -0.0047 (-0.0057, -0.0032) | +0.0056 | -0.0055 | +0.0146 | sciolto dalla parola |
| reti:tar_s50k30 | 8 (+0 senza scelta) | 8 | -0.0038 (-0.0078, -0.0005) | +0.0125 | -0.0056 | +0.0180 | sciolto dalla parola |
| reti:tar_s50k300 | 8 (+0 senza scelta) | 8 | -0.0020 (-0.0090, +0.0026) | +0.0130 | -0.0047 | +0.0187 | sciolto dalla parola |
| reti:tar_t000 | 8 (+0 senza scelta) | 4 | +0.0093 (+0.0034, +0.0140) | +0.0434 | +0.0040 | +0.0321 | intermedio |
| reti:tar_t025 | 8 (+0 senza scelta) | 8 | +0.0009 (-0.0053, +0.0084) | +0.0211 | -0.0023 | +0.0264 | sciolto dalla parola |
| reti:tar_t050 | 8 (+0 senza scelta) | 8 | -0.0006 (-0.0033, +0.0035) | +0.0193 | -0.0033 | +0.0201 | sciolto dalla parola |
| reti:tar_t075 | 8 (+0 senza scelta) | 8 | -0.0021 (-0.0054, +0.0020) | +0.0115 | -0.0027 | +0.0184 | sciolto dalla parola |
| reti:tar_t100 | 8 (+0 senza scelta) | 8 | -0.0030 (-0.0073, +0.0025) | +0.0099 | -0.0067 | +0.0134 | sciolto dalla parola |
| reti:tar_t100r | 8 (+0 senza scelta) | 8 | -0.0051 (-0.0103, +0.0009) | +0.0125 | -0.0072 | +0.0130 | sciolto dalla parola |

## Righe copiate da ia57 (senza ricalcolo)

| riga | libri | k/t sotto soglia | k/t media (min, max) | qo/o media | sh/ch media | -ey/-dy media |
|---|---|---|---|---|---|---|
| Voynich | 1 | 1 | -0.0079 (-0.0079, -0.0079) | +0.0226 | -0.0079 | +0.0076 |
| catena del libro (riscritture) | 3 | 3 | -0.0069 (-0.0090, -0.0039) | -0.0037 | -0.0000 | -0.0036 |
| Naibbe semplice | 8 | 0 | +0.0452 (+0.0336, +0.0604) | +0.0405 | +0.0393 | +0.0601 |
| Naibbe da scriba | 8 | 0 | +0.0542 (+0.0460, +0.0616) | +0.0713 | +0.0605 | +0.0593 |

Nota: nel Voynich la qo/o sta sopra soglia da sola (vedi tabella): la lettura principale e' sulla k/t, come in IA51 e IA57.

## Nelle tavole del Naibbe (descrittivo, senza Voynich)

| scelta | parole con la scelta | con gemella | gemella scambiabile | senza gemella |
|---|---|---|---|---|
| qo/o | 3313 | 3036 | 66 | 277 |
| k/t | 4736 | 3836 | 66 | 900 |
| sh/ch | 7487 | 5206 | 0 | 2281 |
| -ey/-dy | 1790 | 830 | 0 | 960 |

## Lingue (A3 di IA49 e IA52, copiate; misura diversa nei dettagli: tabella a parte)

| origine | testo | alternanza | occorrenze | A3 |
|---|---|---|---|---|
| ia49 | Voynich IT | qo/o | 8735 | +0.0043 |
| ia49 | Voynich IT | k/t | 13624 | -0.0018 |
| ia49 | Voynich IT | sh/ch | 13222 | -0.0023 |
| ia49 | Voynich IT | -ey/-dy | 9573 | +0.0104 |
| ia49 | Voynich IT | fin l/r | 8832 | +0.0051 |
| ia49 | Voynich IT | fin o/y | 13716 | -0.0013 |
| ia49 | Voynich IT | fin d/s | 1254 | -0.0059 |
| ia49 | Voynich IT | -l/-r | 10258 | +0.0039 |
| ia49 | Voynich ZL | qo/o | 8702 | +0.0050 |
| ia49 | Voynich ZL | k/t | 13634 | -0.0017 |
| ia49 | Voynich ZL | sh/ch | 13215 | -0.0028 |
| ia49 | Voynich ZL | -ey/-dy | 9579 | +0.0032 |
| ia49 | Voynich ZL | fin l/r | 8661 | -0.0023 |
| ia49 | Voynich ZL | fin o/y | 13674 | -0.0038 |
| ia49 | Voynich ZL | fin d/s | 1216 | +0.0177 |
| ia49 | Voynich ZL | -l/-r | 10164 | -0.0023 |
| ia49 | Vulgata | -us/-a | 3844 | +0.1945 |
| ia49 | Vulgata | fin m/s | 11932 | +0.2077 |
| ia49 | Vulgata | fin i/o | 3970 | +0.0920 |
| ia49 | Vulgata | fin a/e | 4349 | +0.1945 |
| ia49 | sanscrito, Mahabharata | fin तः/तो | 927 | +0.0101 |
| ia49 | sanscrito, Mahabharata | fin तं/ता | 940 | +0.0182 |
| ia49 | sanscrito, Mahabharata | fin यः/यो | 355 | -0.0463 |
| ia49 | sanscrito, Charaka | fin यः/यो | 505 | +0.0130 |
| ia49 | sanscrito, Charaka | fin नं/ने | 497 | +0.0254 |
| ia49 | sanscrito, Charaka | fin वः/वो | 104 | -0.0432 |
| ia49 | Plinio | -us/-a | 5430 | +0.1616 |
| ia49 | Plinio | fin m/s | 11337 | +0.1766 |
| ia49 | Plinio | fin a/o | 5737 | +0.1646 |
| ia49 | Plinio | fin e/i | 6823 | +0.1793 |
| ia49 | sanscrito, Charaka (caratteri) | fin ः/ो | 4306 | +0.0073 |
| ia49 | sanscrito, Charaka (caratteri) | fin ं/ा | 6004 | +0.0578 |
| ia49 | sanscrito, Charaka (caratteri) | fin ि/ी | 2219 | +0.0103 |
| ia49 | sanscrito, Mahabharata (caratteri) | fin ं/ः | 10644 | +0.0981 |
| ia49 | sanscrito, Mahabharata (caratteri) | fin ा/ो | 4948 | +0.0706 |
| ia49 | sanscrito, Mahabharata (caratteri) | fin ि/ी | 2602 | +0.0462 |
| ia49 | tagalog, tubercolosi | fin n/s | 820 | +0.0994 |
| ia49 | tagalog, tubercolosi | fin a/o | 1140 | +0.0959 |
| ia49 | tagalog, tubercolosi | fin d/g | 1270 | -0.0121 |
| ia49 | tagalog, tubercolosi | -ng/- | 430 | -0.0396 |
| ia49 | swahili NT | m-/wa- | 2541 | -0.0045 |
| ia49 | swahili NT | ki-/vi- | 406 | -0.0392 |
| ia49 | swahili NT | fin a/i | 18581 | +0.3558 |
| ia49 | swahili NT | fin e/o | 7559 | +0.2810 |
| ia49 | Diodati | -o/-a | 10228 | +0.2377 |
| ia49 | Diodati | fin i/o | 11182 | +0.1798 |
| ia49 | Diodati | fin a/e | 9050 | +0.1958 |
| ia49 | Diodati | fin à/ò | 852 | +0.0805 |
| ia49 | tagalog NT | fin a/o | 6448 | +0.2360 |
| ia49 | tagalog NT | fin t/y | 3240 | +0.4773 |
| ia49 | tagalog NT | fin d/s | 1367 | +0.0665 |
| ia49 | tagalog NT | -ng/- | 6464 | +0.1587 |
| ia52 | Vulgata | numero | 3246 | +0.0015 |
| ia52 | Vulgata | numero larga | 6803 | +0.1390 |
| ia52 | Vulgata | -us/-i | 1317 | -0.0018 |
| ia52 | Vulgata | -a/-ae | 1230 | -0.0213 |
| ia52 | Plinio | numero | 3261 | +0.0219 |
| ia52 | Plinio | numero larga | 8681 | +0.1159 |
| ia52 | Plinio | -us/-i | 638 | -0.0684 |
| ia52 | Plinio | -a/-ae | 2190 | +0.0345 |
| ia52 | Voynich ZL | qo/o | 8702 | +0.0050 |
| ia52 | Voynich ZL | k/t | 13634 | -0.0017 |
| ia52 | Voynich ZL | sh/ch | 13215 | -0.0028 |
| ia52 | Voynich ZL | -ey/-dy | 9579 | +0.0032 |
| ia52 | Voynich IT | qo/o | 8735 | +0.0043 |
| ia52 | Voynich IT | k/t | 13624 | -0.0018 |
| ia52 | Voynich IT | sh/ch | 13222 | -0.0023 |
| ia52 | Voynich IT | -ey/-dy | 9573 | +0.0104 |
| ia52 | swahili NT | m-/wa- | 2541 | -0.0045 |
| ia52 | swahili NT | ki-/vi- | 406 | -0.0392 |
| ia52 | Spagnolo NT | numero | 6042 | +0.0652 |
| ia52 | Spagnolo NT | numero larga | 10759 | +0.1397 |
| ia52 | Spagnolo NT | -o/-os | 3795 | +0.0365 |
| ia52 | Spagnolo NT | -a/-as | 2017 | +0.0142 |
| ia52 | Diodati | numero | 7549 | +0.1339 |
| ia52 | Diodati | numero larga | 20232 | +0.2434 |
| ia52 | Diodati | -o/-i | 3890 | +0.0810 |
| ia52 | Diodati | -a/-e | 3027 | +0.1494 |
