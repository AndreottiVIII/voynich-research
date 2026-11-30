# ia50 — Il legame fra disegni e vocabolario: residuo locale (pagine scritte insieme) o no?

Solo numeri e aggregati. Preregistrazione: `preregistrazioni/ia50.md`.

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

