# ia50 — Il legame fra disegni e vocabolario: residuo locale (pagine scritte insieme) o no?

Solo numeri e aggregati. Preregistrazione: `preregistrazioni/ia50.md`.

## Sintesi

- V0_r: 0.04459324643635998
- V0_scarto_da_ia29: 0.0
- V0_torna: True
- negativo_scenario: tempo
- negativo_V1_si_005: 0.16
- negativo_V3_si_005: 0.15
- negativo_V0_si_005: 0.14
- negativo_riuscito: False
- limite_latente_si_005: OrderedDict({'V0': 0.66, 'V1': 0.68, 'V2': 0.68, 'V3': 0.66})
- limite_zero_si_005: OrderedDict({'V0': 0.08, 'V1': 0.06, 'V2': 0.06, 'V3': 0.06})
- positivo2_V1: 1.0
- positivo2_V6: 0.95
- positivo2_V5: 0.0
- positivo2_riuscito: True
- potenza_fuchs_V0a: 0.6333333333333333
- potenza_fuchs_per_variante_001: OrderedDict({'V0a': 0.5666666666666667, 'V0': 0.5666666666666667, 'V1': 0.5333333333333333, 'V2': 0.5, 'V3': 0.5333333333333333, 'V4': 0.43333333333333335, 'V5': 0.9666666666666667, 'V6': 0.6666666666666666})
- V1_r: 0.04531279712029414
- V1_p: 0.0001
- V3_r: 0.04648808034935347
- V3_p: 0.0001
- V5_r: 0.019532852846888098
- V5_p: 0.0772
- V6_r: 0.03269428470752493
- V6_p: 0.0029
- V5_su_V1_r: 0.01273060453190918
- V6_su_V1_r: 0.03705197021027011
- V6_meno_V5_su_V1: 0.02432136567836093
- V1_iiif_r: 0.02735453634901294
- V1_iiif_p: 0.0544
- regola_seduta_e_impaginazione: False
- regola_residuo_fra_fascicoli: False
- previsione_del_mandato: seduta e impaginazione
- attesa_aggiornata_di_fable: V1-V3 vicine a V0, quindi non deciso
- controlli_mancati_seduta: []
- negativo_tempo_riuscito: False
- lettura: non deciso

## campione

```
{
 "pagine": 178,
 "fascicoli": 16,
 "fogli": 92,
 "bifogli": 50,
 "coppie_per_variante": {
  "V0": 15753,
  "V1": 14529,
  "V2": 15657,
  "V3": 15495,
  "V4": 15753,
  "V5": 15753,
  "V6": 15753,
  "V5_V1": 14529,
  "V6_V1": 14529
 },
 "parole_per_pagina_mediana": 103.0,
 "righe_per_pagina_mediana": 14.0,
 "quota_riquadri_mediana": 0.2130817610062893,
 "pagine_iiif": 149
}
```

## controllo_fuchs

```
{
 "unita_totali": 326,
 "unita_per_sottocampione": 178,
 "sottocampioni": 30,
 "permutazioni": 999,
 "per_variante": {
  "V0a": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.024197048222021483,
   "rilevazioni_001": 0.5666666666666667,
   "rilevazioni_005": 0.7666666666666667,
   "rilevazioni_001_libera": 0.6333333333333333
  },
  "V0": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.017128238815243155,
   "rilevazioni_001": 0.5666666666666667,
   "rilevazioni_005": 0.7333333333333333
  },
  "V1": {
   "coppie": 15525,
   "quota_coppie": 0.986,
   "r_mediana": 0.01723216354381121,
   "rilevazioni_001": 0.5333333333333333,
   "rilevazioni_005": 0.7333333333333333
  },
  "V2": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.017128238815243155,
   "rilevazioni_001": 0.5,
   "rilevazioni_005": 0.7333333333333333
  },
  "V3": {
   "coppie": 15721,
   "quota_coppie": 0.998,
   "r_mediana": 0.017065169669219518,
   "rilevazioni_001": 0.5333333333333333,
   "rilevazioni_005": 0.7333333333333333
  },
  "V4": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.016363897167351156,
   "rilevazioni_001": 0.43333333333333335,
   "rilevazioni_005": 0.6666666666666666
  },
  "V5": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.031224741663988462,
   "rilevazioni_001": 0.9666666666666667,
   "rilevazioni_005": 0.9666666666666667
  },
  "V6": {
   "coppie": 15753,
   "quota_coppie": 1.0,
   "r_mediana": 0.020476989304798812,
   "rilevazioni_001": 0.6666666666666666,
   "rilevazioni_005": 0.8
  }
 }
}
```

## negativo_sintetico

```
{
 "latente": {
  "repliche": 50,
  "modo": "latente",
  "sessione": 0.5,
  "deriva": 1.0,
  "beta": 0.11,
  "V0": {
   "si_005": 0.66,
   "si_005_intervallo95": [
    0.522,
    0.776
   ],
   "si_001": 0.4,
   "r_medio": 0.0193317727474392
  },
  "V1": {
   "si_005": 0.68,
   "si_005_intervallo95": [
    0.542,
    0.792
   ],
   "si_001": 0.36,
   "r_medio": 0.01957605472496452
  },
  "V2": {
   "si_005": 0.68,
   "si_005_intervallo95": [
    0.542,
    0.792
   ],
   "si_001": 0.5,
   "r_medio": 0.01922875612041536
  },
  "V3": {
   "si_005": 0.66,
   "si_005_intervallo95": [
    0.522,
    0.776
   ],
   "si_001": 0.44,
   "r_medio": 0.019230707829463747
  }
 },
 "tempo": {
  "repliche": 100,
  "modo": "tempo",
  "sessione": 0.5,
  "deriva": 1.0,
  "beta": 0.6,
  "V0": {
   "si_005": 0.14,
   "si_005_intervallo95": [
    0.085,
    0.221
   ],
   "si_001": 0.07,
   "r_medio": 0.04752123031957026
  },
  "V1": {
   "si_005": 0.16,
   "si_005_intervallo95": [
    0.101,
    0.244
   ],
   "si_001": 0.04,
   "r_medio": 0.04841164632485983
  },
  "V2": {
   "si_005": 0.16,
   "si_005_intervallo95": [
    0.101,
    0.244
   ],
   "si_001": 0.05,
   "r_medio": 0.047789382706003865
  },
  "V3": {
   "si_005": 0.15,
   "si_005_intervallo95": [
    0.093,
    0.233
   ],
   "si_001": 0.06,
   "r_medio": 0.047824235499212574
  }
 },
 "zero": {
  "repliche": 50,
  "modo": "latente",
  "sessione": 0.0,
  "deriva": 0.0,
  "beta": 0.11,
  "V0": {
   "si_005": 0.08,
   "si_005_intervallo95": [
    0.032,
    0.188
   ],
   "si_001": 0.04,
   "r_medio": 0.005442660187487059
  },
  "V1": {
   "si_005": 0.06,
   "si_005_intervallo95": [
    0.021,
    0.162
   ],
   "si_001": 0.04,
   "r_medio": 0.005539981559213446
  },
  "V2": {
   "si_005": 0.06,
   "si_005_intervallo95": [
    0.021,
    0.162
   ],
   "si_001": 0.02,
   "r_medio": 0.005494678700413604
  },
  "V3": {
   "si_005": 0.06,
   "si_005_intervallo95": [
    0.021,
    0.162
   ],
   "si_001": 0.04,
   "r_medio": 0.005506637816852803
  }
 }
}
```

## potenza_piantata

```
{
 "repliche_per_q": 100,
 "permutazioni": 499,
 "soglia_q": 0.02,
 "per_q": {
  "0.02": {
   "V0": {
    "r_mediana": 0.04691746781148662,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V1": {
    "r_mediana": 0.04716575530453393,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V3": {
    "r_mediana": 0.04879127885792727,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V5": {
    "r_mediana": 0.020293475644971217,
    "potenza_001": 0.0,
    "potenza_001_intervallo95": [
     0.0,
     0.037
    ],
    "potenza_005": 0.37
   },
   "V6": {
    "r_mediana": 0.03482777973807462,
    "potenza_001": 0.95,
    "potenza_001_intervallo95": [
     0.888,
     0.978
    ],
    "potenza_005": 1.0
   }
  },
  "0.03": {
   "V0": {
    "r_mediana": 0.05034920649305667,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V1": {
    "r_mediana": 0.050554712719524164,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V3": {
    "r_mediana": 0.052226885042442495,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V5": {
    "r_mediana": 0.021054169624020756,
    "potenza_001": 0.01,
    "potenza_001_intervallo95": [
     0.002,
     0.054
    ],
    "potenza_005": 0.5
   },
   "V6": {
    "r_mediana": 0.037801413416837286,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   }
  },
  "0.05": {
   "V0": {
    "r_mediana": 0.05952131346313954,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V1": {
    "r_mediana": 0.05835599911008365,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V3": {
    "r_mediana": 0.060317250816937146,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   },
   "V5": {
    "r_mediana": 0.02049195115351605,
    "potenza_001": 0.07,
    "potenza_001_intervallo95": [
     0.034,
     0.137
    ],
    "potenza_005": 0.46
   },
   "V6": {
    "r_mediana": 0.044538340331726524,
    "potenza_001": 1.0,
    "potenza_001_intervallo95": [
     0.963,
     1.0
    ],
    "potenza_005": 1.0
   }
  }
 }
}
```

## voynich

```
{
 "principale": {
  "V0": {
   "pagine": 178,
   "coppie": 15753,
   "quota_coppie": 1.0,
   "rango_covariate": 171,
   "r": 0.04459324643635998,
   "p_ciclica": 0.0002,
   "nulla_media": 0.003115978754187839,
   "nulla_sd": 0.01137586691689855
  },
  "V1": {
   "pagine": 178,
   "coppie": 14529,
   "quota_coppie": 0.922,
   "rango_covariate": 156,
   "r": 0.04531279712029414,
   "p_ciclica": 0.0001,
   "nulla_media": 0.0009644824998566252,
   "nulla_sd": 0.012926492385274069
  },
  "V2": {
   "pagine": 178,
   "coppie": 15657,
   "quota_coppie": 0.994,
   "rango_covariate": 171,
   "r": 0.04544544530671094,
   "p_ciclica": 0.0001,
   "nulla_media": 0.0029502904830662566,
   "nulla_sd": 0.011430226940493985
  },
  "V3": {
   "pagine": 178,
   "coppie": 15495,
   "quota_coppie": 0.984,
   "rango_covariate": 169,
   "r": 0.04648808034935347,
   "p_ciclica": 0.0001,
   "nulla_media": 0.002508807730490064,
   "nulla_sd": 0.011686739967103033
  },
  "V4": {
   "pagine": 178,
   "coppie": 15753,
   "quota_coppie": 1.0,
   "rango_covariate": 181,
   "r": 0.04986843807078781,
   "p_ciclica": 0.0001,
   "nulla_media": 0.0036026316732749187,
   "nulla_sd": 0.01181143663240632
  },
  "V5": {
   "pagine": 178,
   "coppie": 15753,
   "quota_coppie": 1.0,
   "rango_covariate": 171,
   "r": 0.019532852846888098,
   "p_ciclica": 0.0772,
   "nulla_media": 0.00011600231763996855,
   "nulla_sd": 0.013487220208756555
  },
  "V6": {
   "pagine": 178,
   "coppie": 15753,
   "quota_coppie": 1.0,
   "rango_covariate": 171,
   "r": 0.03269428470752493,
   "p_ciclica": 0.0029,
   "nulla_media": 0.0015160515151616196,
   "nulla_sd": 0.011019694326980153
  },
  "V5_V1": {
   "pagine": 178,
   "coppie": 14529,
   "quota_coppie": 0.922,
   "rango_covariate": 156,
   "r": 0.01273060453190918,
   "p_ciclica": 0.192,
   "nulla_media": 0.00027290285191649996,
   "nulla_sd": 0.014425461453540454
  },
  "V6_V1": {
   "pagine": 178,
   "coppie": 14529,
   "quota_coppie": 0.922,
   "rango_covariate": 156,
   "r": 0.03705197021027011,
   "p_ciclica": 0.0007,
   "nulla_media": 3.7758417742339954e-05,
   "nulla_sd": 0.012019037906289413
  }
 },
 "iiif": {
  "V0": {
   "pagine": 149,
   "coppie": 11026,
   "quota_coppie": 1.0,
   "rango_covariate": 119,
   "r": 0.02476098598296882,
   "p_ciclica": 0.0554,
   "nulla_media": 0.0018951003508688989,
   "nulla_sd": 0.01388982536461997
  },
  "V1": {
   "pagine": 149,
   "coppie": 10026,
   "quota_coppie": 0.909,
   "rango_covariate": 105,
   "r": 0.02735453634901294,
   "p_ciclica": 0.0544,
   "nulla_media": 0.002204598961210515,
   "nulla_sd": 0.015478973241411212
  },
  "V2": {
   "pagine": 149,
   "coppie": 10959,
   "quota_coppie": 0.994,
   "rango_covariate": 119,
   "r": 0.026964375522434837,
   "p_ciclica": 0.0415,
   "nulla_media": 0.0027273951606075586,
   "nulla_sd": 0.013863608391571379
  },
  "V3": {
   "pagine": 149,
   "coppie": 10841,
   "quota_coppie": 0.983,
   "rango_covariate": 118,
   "r": 0.02900370960820507,
   "p_ciclica": 0.0357,
   "nulla_media": 0.0031332823921801267,
   "nulla_sd": 0.014257803460960929
  },
  "V4": {
   "pagine": 149,
   "coppie": 11026,
   "quota_coppie": 1.0,
   "rango_covariate": 129,
   "r": 0.031340272578617386,
   "p_ciclica": 0.0206,
   "nulla_media": 0.002205365362077968,
   "nulla_sd": 0.014125821559242196
  },
  "V5": {
   "pagine": 149,
   "coppie": 11026,
   "quota_coppie": 1.0,
   "rango_covariate": 119,
   "r": 0.022868591250005586,
   "p_ciclica": 0.0935,
   "nulla_media": 0.002256390205989283,
   "nulla_sd": 0.015662619798646818
  },
  "V6": {
   "pagine": 149,
   "coppie": 11026,
   "quota_coppie": 1.0,
   "rango_covariate": 119,
   "r": 0.03750926994746291,
   "p_ciclica": 0.0011,
   "nulla_media": -0.0016982297017913701,
   "nulla_sd": 0.01320398451450847
  },
  "V5_V1": {
   "pagine": 149,
   "coppie": 10026,
   "quota_coppie": 0.909,
   "rango_covariate": 105,
   "r": 0.01860213198417174,
   "p_ciclica": 0.1669,
   "nulla_media": 0.002609139521688455,
   "nulla_sd": 0.016705869036644866
  },
  "V6_V1": {
   "pagine": 149,
   "coppie": 10026,
   "quota_coppie": 0.909,
   "rango_covariate": 105,
   "r": 0.041295689503364104,
   "p_ciclica": 0.0013,
   "nulla_media": -0.002420117470143282,
   "nulla_sd": 0.014109938932175946
  }
 }
}
```

