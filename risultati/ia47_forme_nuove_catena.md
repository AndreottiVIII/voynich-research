# ia47 — Le forme nuove sono una popolazione a parte o la coda della stessa catena di segni?

Mandato R2 (rilettura di Fable, 30/11/2026). Preregistrazione: `preregistrazioni/ia47.md`. Vero = Voynich ZL (sulle parole che compaiono una volta sola); riscritture = 5, scritte dalla catena di segni di ordine 2 addestrata sul vero, stessa struttura di righe; errore del vero = jackknife per gruppi di bifogli (40 parti). z = (vero − media riscritture) / √(varianza fra riscritture + errore²); rifatta |z| ≤ 2; non rifatta |z| ≥ 4 e scarto ≥ 20% del vero. Solo numeri.

## Voynich ZL

Parole 34863, tipi 7022, uniche 4776 (errori 1403); forme nuove 3371 (≥ 3 segni) e 3090 (≥ 5 segni); bifogli per (g): 48.

| misura | vero | errore | riscritture (media ± sd) | z | verdetto |
|---|---|---|---|---|---|
| (a) a_nuove | 0.345 | 0.019 | 0.362 ± 0.010 | -0.8 | **rifatta** |
| (b) b_quota_segni | 0.357 | 0.019 | 0.373 ± 0.014 | -0.6 | **rifatta** |
| (b) b_uniche_con_raro | 0.337 | 0.009 | 0.310 ± 0.008 | 2.3 | **incerta** |
| (c) c_errori | 0.294 | 0.017 | 0.209 ± 0.007 | 4.5 | **non rifatta** |
| (d) d1_nuove | 0.487 | 0.027 | 0.485 ± 0.016 | 0.1 | **rifatta** |
| (d) d2_uniche | 0.809 | 0.016 | 0.790 ± 0.006 | 1.1 | **rifatta** |
| (d) d4_nuove | 0.165 | 0.018 | 0.159 ± 0.006 | 0.3 | **rifatta** |
| (d) d5_viste | 0.162 | 0.016 | 0.162 ± 0.006 | 0.0 | **rifatta** |
| (e) e_prima | 0.215 | 0.008 | 0.158 ± 0.006 | 5.9 | **non rifatta** |
| (e) e_ultima | 0.203 | 0.007 | 0.133 ± 0.004 | 8.9 | **non rifatta** |
| (e) e_togli_primo | 0.356 | 0.030 | 0.281 ± 0.009 | 2.4 | **incerta** |
| (e) e_togli_ultimo | 0.104 | 0.018 | 0.105 ± 0.011 | -0.1 | **rifatta** |
| (f) f_uniche_100 | 13.699 | 1.042 | 15.538 ± 0.261 | -1.7 | **rifatta** |
| (f) f_nuove_100 | 9.675 | 0.893 | 12.291 ± 0.259 | -2.8 | **incerta** |
| (g) g_rapporto_errori | 1.043 | 0.397 | 1.014 ± 0.350 | 0.1 | **rifatta** |
| (g) g_rapporto_nuove | 3.999 | 1.110 | 1.119 ± 0.266 | 2.5 | **incerta** |

Lettura complessiva (regola scritta prima): **misto**. Cancelli: positivo3 sì, negativo sì, cancello_a sì, cancello_b NO. (a) non rifatta: –; (b) non rifatta: –; (c)-(f) non rifatte: ['c_errori', 'e_prima', 'e_ultima'].

| lettera | lettura | prevista da Fable |
|---|---|---|
| (a) | rifatta | in parte |
| (b) | mista | non rifatta |
| (c) | non rifatta | rifatta |
| (d) | rifatta | rifatta |
| (e) | mista | rifatta |
| (f) | mista | rifatta |
| (g) | mista | non rifatta |

Altre misure (stesso metro):

| misura | vero | riscritture | z | verdetto |
|---|---|---|---|---|
| a_comuni | 0.074 | 0.066 | 0.2 | rifatta |
| a_differenza | 0.271 | 0.296 | -0.6 | rifatta |
| b_base | 0.183 | 0.239 | -4.0 | non rifatta |
| b_altre_con_raro | 0.224 | 0.222 | 0.2 | rifatta |
| d1_comuni | 0.763 | 0.867 | -2.0 | rifatta |
| d1_differenza | 0.276 | 0.382 | -1.9 | rifatta |
| d4_comuni | 0.325 | 0.331 | -0.1 | rifatta |
| d5_fondo | 0.089 | 0.075 | 1.6 | rifatta |
| d2_comuni | 0.992 | 0.994 | -0.4 | rifatta |
| d2_differenza | 0.183 | 0.203 | -1.3 | rifatta |
| d2b_uniche | 0.678 | 0.657 | 0.7 | rifatta |
| d2c_uniche | 0.581 | 0.564 | 0.7 | rifatta |
| d3_coppie | 0.088 | 0.077 | 2.2 | incerta |
| d3_uniche | 0.027 | 0.027 | -0.2 | rifatta |
| e_prima_altre | 0.108 | 0.114 | -1.4 | rifatta |
| e_ultima_altre | 0.109 | 0.102 | 1.5 | rifatta |
| e_togli_primo_mezzo | 0.228 | 0.152 | 4.7 | non rifatta |
| e_togli_ultimo_mezzo | 0.052 | 0.028 | 2.1 | incerta |
| f_uniche_tipi | 0.680 | 0.720 | -4.4 | incerta |
| g_rapporto_uniche | 3.777 | 1.071 | 2.6 | incerta |

Controllo del metro (valori del vero ricalcolati contro le voci, tolleranza 1%):

| voce | voce | ricalcolato | scarto | entro 1% |
|---|---|---|---|---|
| a_nuove | 0.345 | 0.345 | 0.0% | sì |
| a_comuni | 0.073 | 0.074 | 0.7% | sì |
| d1_nuove | 0.487 | 0.487 | 0.0% | sì |
| d1_comuni | 0.762 | 0.763 | 0.1% | sì |
| e_prima | 0.215 | 0.215 | 0.2% | sì |
| e_ultima | 0.203 | 0.203 | 0.0% | sì |
| g_rapporto_errori | 1.05 | 1.043 | 0.7% | sì |
| g_rapporto_nuove | 4.04 | 3.999 | 1.0% | NO |
| d2_uniche | 0.81 | 0.809 | 0.1% | sì |
| d3_coppie | 0.088 | 0.088 | 0.4% | sì |
| n_nuove363 | 3371 | 3371.000 | 0.0% | sì |
| n_nuove361 | 3090 | 3090.000 | 0.0% | sì |
| n_uniche | 4776 | 4776.000 | 0.0% | sì |
| d5_viste | 0.162 | 0.162 | 0.1% | sì |
| d5_fondo | 0.089 | 0.089 | 0.4% | sì |

Controlli:

Positivo 1 (parole unite piantate in una riscrittura; salita rispetto alla riscrittura non toccata, verdetto contro le 5 riscritture):

| coppie unite | a_nuove: salita (verdetto) | d1_nuove: salita (verdetto) | d2_uniche: salita (verdetto) | d4_nuove: salita (verdetto) | d5_viste: salita (verdetto) |
|---|---|---|---|---|---|
| 300 | +0.031 (rifatta) | +0.003 (rifatta) | -0.006 (rifatta) | +0.007 (rifatta) | +0.006 (rifatta) |
| 1000 | +0.093 (non rifatta) | +0.001 (rifatta) | -0.014 (rifatta) | +0.018 (rifatta) | +0.013 (rifatta) |
| 2000 | +0.158 (non rifatta) | +0.004 (rifatta) | -0.028 (rifatta) | +0.024 (rifatta) | +0.015 (rifatta) |

Dose minima che il controllo vede: (a) 1000; (d) {'d1_nuove': None, 'd2_uniche': None, 'd4_nuove': None, 'd5_viste': None}. Alla dose del mandato (300): NON passato. Cancello (a ≤ 2000): PASSATO. Dose equivalente del vero per (a): fuori dalla curva.

Positivo 2 (un segno raro piantato in una quota delle uniche):

| quota | b_quota_segni: salita (verdetto) | b_uniche_con_raro: salita (verdetto) |
|---|---|---|
| 0.05 | +0.030 (rifatta) | +0.035 (incerta) |
| 0.1 | +0.057 (incerta) | +0.072 (incerta) |
| 0.2 | +0.103 (incerta) | +0.142 (non rifatta) |

Dose minima che il controllo vede: None. Alla dose del mandato (0.05): NON passato. Cancello (≤ 0.2): NON passato. Dose equivalente del vero per (b): 0.046.

- positivo 3 (dispersione fra bifogli non rifatta): PASSATO; rapporti nelle riscritture {'g_rapporto_errori': 1.01, 'g_rapporto_nuove': 1.12, 'g_rapporto_uniche': 1.07}, nel vero {'g_rapporto_errori': 1.04, 'g_rapporto_nuove': 4.0, 'g_rapporto_uniche': 3.78}
- negativo (riscrittura contro riscrittura): 0 caselle non rifatte su 720 (0.0%; soglia 5%): PASSATO; una contro le altre quattro: 0.0%

## Replica Takahashi (IT)

Parole 34411, tipi 7069, uniche 4791 (errori 1444); forme nuove 3346 (≥ 3 segni) e 3082 (≥ 5 segni); bifogli per (g): 48.

| misura | vero | errore | riscritture (media ± sd) | z | verdetto |
|---|---|---|---|---|---|
| (a) a_nuove | 0.328 | 0.015 | 0.356 ± 0.008 | -1.7 | **rifatta** |
| (b) b_quota_segni | 0.350 | 0.020 | 0.368 ± 0.005 | -0.9 | **rifatta** |
| (b) b_uniche_con_raro | 0.331 | 0.010 | 0.306 ± 0.006 | 2.0 | **incerta** |
| (c) c_errori | 0.301 | 0.016 | 0.215 ± 0.001 | 5.3 | **non rifatta** |
| (d) d1_nuove | 0.459 | 0.028 | 0.472 ± 0.011 | -0.4 | **rifatta** |
| (d) d2_uniche | 0.775 | 0.021 | 0.772 ± 0.012 | 0.1 | **rifatta** |
| (d) d4_nuove | 0.152 | 0.022 | 0.154 ± 0.006 | -0.1 | **rifatta** |
| (d) d5_viste | 0.153 | 0.018 | 0.149 ± 0.004 | 0.2 | **rifatta** |
| (e) e_prima | 0.213 | 0.009 | 0.156 ± 0.005 | 5.5 | **non rifatta** |
| (e) e_ultima | 0.197 | 0.007 | 0.131 ± 0.006 | 7.2 | **non rifatta** |
| (e) e_togli_primo | 0.356 | 0.032 | 0.305 ± 0.020 | 1.3 | **rifatta** |
| (e) e_togli_ultimo | 0.117 | 0.014 | 0.109 ± 0.012 | 0.4 | **rifatta** |
| (f) f_uniche_100 | 13.923 | 1.164 | 15.983 ± 0.256 | -1.7 | **rifatta** |
| (f) f_nuove_100 | 9.727 | 0.998 | 12.540 ± 0.198 | -2.8 | **incerta** |
| (g) g_rapporto_errori | 1.028 | 0.371 | 1.031 ± 0.206 | -0.0 | **rifatta** |
| (g) g_rapporto_nuove | 3.452 | 0.867 | 1.224 ± 0.252 | 2.5 | **incerta** |

| lettera | lettura | prevista da Fable |
|---|---|---|
| (a) | rifatta | in parte |
| (b) | mista | non rifatta |
| (c) | non rifatta | rifatta |
| (d) | rifatta | rifatta |
| (e) | mista | rifatta |
| (f) | mista | rifatta |
| (g) | mista | non rifatta |

Altre misure (stesso metro):

| misura | vero | riscritture | z | verdetto |
|---|---|---|---|---|
| a_comuni | 0.084 | 0.048 | 2.2 | incerta |
| a_differenza | 0.244 | 0.308 | -2.6 | incerta |
| b_base | 0.182 | 0.242 | -3.9 | incerta |
| b_altre_con_raro | 0.216 | 0.217 | -0.1 | rifatta |
| d1_comuni | 0.745 | 0.838 | -1.5 | rifatta |
| d1_differenza | 0.287 | 0.366 | -1.3 | rifatta |
| d4_comuni | 0.377 | 0.317 | 0.6 | rifatta |
| d5_fondo | 0.087 | 0.074 | 1.4 | rifatta |
| d2_comuni | 0.973 | 0.980 | -0.5 | rifatta |
| d2_differenza | 0.198 | 0.208 | -0.6 | rifatta |
| d2b_uniche | 0.612 | 0.633 | -1.1 | rifatta |
| d2c_uniche | 0.545 | 0.541 | 0.1 | rifatta |
| d3_coppie | 0.065 | 0.062 | 0.6 | rifatta |
| d3_uniche | 0.022 | 0.024 | -0.8 | rifatta |
| e_prima_altre | 0.110 | 0.115 | -1.2 | rifatta |
| e_ultima_altre | 0.110 | 0.104 | 1.4 | rifatta |
| e_togli_primo_mezzo | 0.236 | 0.146 | 7.3 | non rifatta |
| e_togli_ultimo_mezzo | 0.053 | 0.032 | 2.0 | incerta |
| f_uniche_tipi | 0.678 | 0.721 | -5.0 | incerta |
| g_rapporto_uniche | 3.121 | 1.186 | 2.0 | incerta |

## Libri finti (colonne descrittive: media e intervallo delle misure principali)

| gruppo | libri | a_nuove | b_quota_segni | b_uniche_con_raro | c_errori | d1_nuove | d2_uniche | e_prima | e_ultima | e_togli_primo | e_togli_ultimo | f_uniche_100 | f_nuove_100 | g_rapporto_errori | g_rapporto_nuove |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vero | – | 0.345 | 0.357 | 0.337 | 0.294 | 0.487 | 0.809 | 0.215 | 0.203 | 0.356 | 0.104 | 13.699 | 9.675 | 1.043 | 3.999 |
| riscritture | 5 | 0.362 | 0.373 | 0.310 | 0.209 | 0.485 | 0.790 | 0.158 | 0.133 | 0.281 | 0.105 | 15.538 | 12.291 | 1.014 | 1.119 |
| v21 | 24 | 0.415 (0.387–0.439) | 0.417 (0.396–0.435) | 0.366 (0.357–0.375) | 0.206 (0.194–0.216) | 0.431 (0.413–0.451) | 0.717 (0.701–0.733) | 0.205 (0.194–0.214) | 0.202 (0.192–0.209) | 0.177 (0.159–0.207) | 0.064 (0.046–0.079) | 14.870 (14.244–15.681) | 11.813 (11.273–12.637) | 1.458 (0.775–2.000) | 3.515 (2.496–5.637) |
| sorgenti | 10 | 0.314 (0.284–0.351) | 0.414 (0.404–0.424) | 0.380 (0.371–0.384) | 0.191 (0.182–0.195) | 0.355 (0.344–0.362) | 0.679 (0.664–0.690) | 0.140 (0.135–0.144) | 0.178 (0.170–0.186) | 0.182 (0.164–0.209) | 0.035 (0.023–0.052) | 19.381 (19.071–19.698) | 15.678 (15.443–15.922) | 0.981 (0.571–1.451) | 0.973 (0.591–1.478) |
| m1_t100 | 10 | 0.337 (0.290–0.374) | 0.372 (0.361–0.386) | 0.338 (0.328–0.344) | 0.341 (0.327–0.360) | 0.478 (0.458–0.499) | 0.823 (0.816–0.836) | 0.205 (0.193–0.219) | 0.201 (0.187–0.210) | 0.351 (0.328–0.387) | 0.096 (0.079–0.111) | 13.577 (13.111–14.304) | 8.955 (8.425–9.571) | 0.907 (0.417–1.470) | 1.292 (0.968–1.624) |
| m1_t090 | 10 | 0.331 (0.288–0.369) | 0.303 (0.292–0.315) | 0.320 (0.303–0.334) | 0.382 (0.353–0.417) | 0.494 (0.481–0.507) | 0.822 (0.811–0.836) | 0.229 (0.218–0.240) | 0.207 (0.194–0.214) | 0.389 (0.342–0.448) | 0.096 (0.081–0.124) | 9.885 (9.401–10.572) | 6.114 (5.491–6.688) | 1.055 (0.667–1.674) | 1.518 (0.610–2.649) |
