# IA57 (ia57): il Naibbe "da scriba" dopo la correzione del motore (solo numeri)

Non e' una decifrazione. Modalita: testo vero. Tabella: 20000 testi per famiglia, misurati con i gruppi delle loro pagine.

## Esito: **cade sulle ripetizioni**

giuntura raggiunta, ripetizione fuori soglia in tutti i libri della posteriore.

Misure mirate non raggiunte alla posteriore: ripetizione, legame_parola.

## Diagnosi: quali statistiche cambiano fra il testo da tabella e il libro come il vero

Libri piantati (40 libri, 160 quarti per caso; scarti di media in errori standard, soglia 3,5).

| caso | Q contro T | Qn contro T | Q contro Qn | TG contro T | Q contro TG |
|---|---|---|---|---|---|
| NS piantato 1 | 9 oltre soglia (max 61.6) | 7 oltre soglia (max 8.3) | 8 oltre soglia (max 61.9) | 8 oltre soglia (max 62.6) | 1 oltre soglia (max 3.8) |
| NS piantato 2 | 8 oltre soglia (max 57.0) | 4 oltre soglia (max 7.7) | 8 oltre soglia (max 59.4) | 8 oltre soglia (max 57.8) | 0 oltre soglia (max 2.3) |
| NS piantato 3 | 8 oltre soglia (max 61.4) | 5 oltre soglia (max 8.9) | 8 oltre soglia (max 64.9) | 8 oltre soglia (max 63.7) | 0 oltre soglia (max 2.5) |
| CV | 15 oltre soglia (max 46.7) | 12 oltre soglia (max 46.7) | 6 oltre soglia (max 35.1) | 6 oltre soglia (max 36.6) | 8 oltre soglia (max 46.7) |
| NB | 8 oltre soglia (max 57.6) | 5 oltre soglia (max 8.1) | 8 oltre soglia (max 55.9) | 8 oltre soglia (max 60.8) | 0 oltre soglia (max 3.1) |
| VT | 9 oltre soglia (max 42.9) | 4 oltre soglia (max 8.2) | 8 oltre soglia (max 41.1) | 8 oltre soglia (max 42.8) | 1 oltre soglia (max 3.5) |

T = testo lungo un quarto senza gruppi (come la tabella di ia28); Q = libro intero in quarti con i gruppi (come il vero); Qn = lo stesso libro senza gruppi; TG = testo T misurato con i gruppi.

## Positivo 1 (libri NS piantati): superato

Parametri stimabili dentro l'intervallo: 1.00 (soglia 0.80); quarti con verifica passata: 1.00 (soglia 0.80); libri con almeno 3 quarti su 4: 1.00 (soglia 0.75). Criterio letterale di IA51 sui primi tre libri: si.

| libro | beta | pi | nu | conc | p_eco | q_tema | quota dentro | quarti verifica ok | p per quarto |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.50 | 0.30 | 0.003 | 4.0 | 0.13 | 0.44 | 1.00 | 4 | 0.600 0.390 0.670 0.735 |
| 2 | 3.00 | 0.60 | 0.010 | 2.0 | 0.25 | 0.70 | 1.00 | 4 | 0.675 0.835 0.975 0.725 |
| 3 | 0.60 | 0.10 | 0.000 | 10.0 | 0.08 | 0.20 | 1.00 | 4 | 0.810 0.825 0.535 0.690 |
| 4 | 2.00 | 0.45 | 0.002 | 6.0 | 0.18 | 0.30 | 1.00 | 4 | 0.375 0.650 0.675 0.680 |
| 5 | 5.00 | 0.55 | 0.005 | 3.0 | 0.10 | 0.60 | 1.00 | 4 | 0.955 0.855 0.635 0.815 |
| 6 | 1.00 | 0.70 | 0.000 | 1.0 | 0.30 | 0.50 | 1.00 | 4 | 0.865 0.815 0.905 0.550 |
| 7 | 4.00 | 0.20 | 0.020 | 8.0 | 0.20 | 0.85 | 1.00 | 4 | 0.730 0.985 1.000 0.750 |
| 8 | 2.50 | 0.35 | 0.040 | 15.0 | 0.40 | 0.15 | 1.00 | 4 | 0.970 0.920 0.715 0.890 |

Errore con segno della mediana (scala [0,1], mediana sui libri): beta -0.001 (dentro 1.00); pi 0.002 (dentro 1.00); nu 0.088 (dentro 1.00); conc 0.003 (dentro 1.00); p_eco -0.024 (dentro 1.00); q_tema -0.020 (dentro 1.00).

## Controlli

| controllo | esito |
|---|---|
| codice (prove interne) | superato |
| messaggio esatto (20 estrazioni) | superato |
| C1 NS ritrovata fra le 4 famiglie (>= 0,80) | superato |
| C2 parametri stimabili di NS nell'intervallo | superato |
| C3 verifica predittiva calibrata per NS | superato |
| C4 negativi: NS non vince | superato |
| positivo 1: libri NS piantati ritrovati (8 libri, criterio dell'insieme) | superato |
| NS(0,0,0) = NB (29 statistiche) | superato |
| positivo 2: la catena raggiunge giuntura e rho | superato |
| positivo 2: il Naibbe vero non raggiunge nessuna delle sei | superato |
| positivo 2: la giuntura a capo si vede se il raccordo continua a capo (> 0,02) | superato |

## Verifica di ia28 e scelta fra le famiglie (con i gruppi)

Esito: famiglia NS preferita ma NON compatibile (verifica predittiva fallita). NS: verifica predittiva passata in 0 quarti su 4.

| famiglia | prob. media | quarti preferita | quarti con verifica passata | rms z medio |
|---|---|---|---|---|
| CV | 0.12 | 0 | 0 | 19.47 |
| NB | 0.06 | 0 | 0 | 31.54 |
| VT | 0.02 | 0 | 0 | 14.89 |
| NS | 0.80 | 4 | 0 | 15.75 |

| parametro di NS | mediana | q05 | q95 | R2 | stimabile |
|---|---|---|---|---|---|
| beta | 6.840 | 4.977 | 8.000 | 0.76 | si |
| pi | 0.475 | 0.312 | 0.594 | 0.79 | si |
| nu | 0.020 | 0.002 | 0.032 | 0.93 | si |
| conc | 1.433 | 0.778 | 3.411 | 0.74 | si |
| p_eco | 0.132 | 0.092 | 0.180 | 0.97 | si |
| q_tema | 0.252 | 0.079 | 0.413 | 0.85 | si |

## Le sei misure mirate (media su 8 libri; soglia "raggiunta" fra parentesi)

| condizione | giuntura riga (>=0,10) | giuntura a capo (<=0,02) | rho (>=0,37) | raccordo (>=0,03) | ripetizione accanto (0,74-1,05) | O/E a 2-3 | K accanto, scelte >= +0,06 (>=2) | legame k/t sopra la catena (<=0,010) |
|---|---|---|---|---|---|---|---|---|
| NS | 0.211 | 0.008 | 0.506 | 0.037 | 1.414 | 0.943 | 2.00 | 0.054 |
| NSmax | 0.231 | 0.009 | 0.494 | 0.043 | 1.441 | 0.975 | 2.00 | 0.060 |
| NSVmax | 0.191 | 0.005 | 0.372 | 0.083 | 1.458 | 0.945 | 2.12 | 0.068 |
| NB0 | 0.002 | 0.001 | -0.005 | 0.001 | 0.666 | 1.020 | 0.88 | 0.045 |
| NSc | 0.206 | 0.220 | 0.463 | 0.038 | 1.327 | 0.970 | 2.00 | 0.053 |
| vero | 0.189 | -0.005 | 0.541 | 0.058 | 0.863 | 1.103 | 3.00 | -0.008 |
| catena | 0.202 | -0.001 | 0.495 | 0.053 | 0.893 | 0.984 | 0.00 | -0.007 |
| NSnu=0 | 0.217 | 0.010 | 0.489 | 0.041 | 0.810 | 1.104 | 2.12 | 0.054 |
| NSnu=0.002 | 0.214 | 0.003 | 0.505 | 0.037 | 0.486 | 1.173 | 2.00 | 0.056 |
| NSnu=0.005 | 0.214 | 0.006 | 0.477 | 0.034 | 0.726 | 1.108 | 2.00 | 0.055 |

| condizione | giuntura | rho | raccordo | ripetizione | stato_K | legame_parola |
|---|---|---|---|---|---|---|
| NS | si | si | si | no | si | no |
| NSmax | si | si | si | no | si | no |
| NSVmax | si | si | si | no | si | no |
| NB0 | no | no | no | no | no | no |
| NSc | no | si | si | no | si | no |
| vero | si | si | si | si | si | si |
| catena | si | si | si | si | no | si |
| NSnu=0 | si | si | si | si | si | no |
| NSnu=0.002 | si | si | si | no | si | no |
| NSnu=0.005 | si | si | si | no | si | no |

## Famiglia NS con nu fissato (stessi libri della posteriore, nu = 0, 0,002, 0,005)

| nu | verifica predittiva (quarti passati) | ripetizione accanto | O/E a 2-3 | misure tenute fuori al vero | etichetta |
|---|---|---|---|---|---|
| NSnu=0 | 0 | 0.810 | 1.104 | 0.67 su 21 | cade sul legame con la parola |
| NSnu=0.002 | 0 | 0.486 | 1.173 | 0.57 su 21 | cade sulle ripetizioni |
| NSnu=0.005 | 0 | 0.726 | 1.108 | 0.57 su 21 | nessuna etichetta |

## Misure tenute fuori (21) sui libri NS: al vero in 0.62 su 21 (soglia 75%): no

Mancate: H4, H5, R_rel, Q, copia_netta, lam, G9, D.

## Scansioni (altri parametri alle mediane della posteriore)

| punto | giuntura riga | giuntura a capo | rho | O/E accanto | O/E a 2-3 |
|---|---|---|---|---|---|
| scan_nu=0 | 0.219 | 0.003 | 0.500 | 0.762 | 1.126 |
| scan_nu=0.002 | 0.224 | 0.001 | 0.493 | 0.493 | 1.181 |
| scan_nu=0.005 | 0.224 | 0.007 | 0.534 | 0.749 | 1.091 |
| scan_nu=0.01 | 0.216 | 0.004 | 0.516 | 1.065 | 1.044 |
| scan_nu=0.02 | 0.212 | 0.008 | 0.473 | 1.551 | 0.914 |
| scan_nu=0.05 | 0.205 | 0.005 | 0.504 | 2.331 | 0.741 |
| scan_nu=0.1 | 0.191 | 0.006 | 0.510 | 3.001 | 0.563 |
| scan_nu=0.15 | 0.176 | 0.006 | 0.488 | 3.242 | 0.515 |
| scan_nu=0.25 | 0.151 | 0.002 | 0.467 | 3.476 | 0.463 |
| scan_nu=0.4 | 0.124 | 0.008 | 0.468 | 3.686 | 0.405 |
| scan_beta=0 | 0.003 | 0.006 | -0.015 | 1.571 | 0.866 |
| scan_beta=0.5 | 0.013 | 0.007 | 0.299 | 1.559 | 0.907 |
| scan_beta=1 | 0.036 | 0.003 | 0.406 | 1.441 | 0.866 |
| scan_beta=2 | 0.090 | 0.005 | 0.433 | 1.483 | 0.915 |
| scan_beta=4 | 0.159 | 0.008 | 0.458 | 1.550 | 0.883 |
| scan_beta=8 | 0.232 | 0.006 | 0.520 | 1.562 | 0.891 |

## Per confronto: i numeri di ia28 (motore senza gruppi) per le tre famiglie vecchie

CV: verifica passata in 0 quarti, tenute fuori al vero 0.19; NB: verifica passata in 0 quarti, tenute fuori al vero 0.76; VT: verifica passata in 0 quarti, tenute fuori al vero 0.48.

