# IA51 (ia51): il Naibbe "da scriba" (solo numeri)

Famiglia NS aggiunta ai tre procedimenti di ia28 (CV, NB, VT); stesse 29 statistiche sui quarti del libro, stesso motore, stesse verifiche. Non e' una decifrazione. Modalita: testo vero. Tabella: 20000 testi NS (le altre famiglie: la tabella di ia28).

## Esito: **non leggibile**

controlli non superati: positivo 1: libri NS piantati ritrovati.

Misure mirate non raggiunte alla posteriore: ripetizione, legame_parola.

## Controlli

| controllo | esito |
|---|---|
| codice (prove interne) | superato |
| messaggio esatto (20 estrazioni) | superato |
| C1 NS ritrovata fra le 4 famiglie (>= 0,80) | superato |
| C2 parametri stimabili di NS nell'intervallo | superato |
| C3 verifica predittiva calibrata per NS | superato |
| C4 negativi: NS non vince | superato |
| positivo 1: libri NS piantati ritrovati | NON superato |
| NS(0,0,0) = NB (29 statistiche) | superato |
| positivo 2: la catena raggiunge giuntura e rho | superato |
| positivo 2: il Naibbe vero non raggiunge nessuna delle sei | superato |
| positivo 2: la giuntura a capo si vede se il raccordo continua a capo (> 0,02) | superato |

## Le sei misure mirate (media su 8 libri; soglia "raggiunta" fra parentesi)

| condizione | giuntura riga (>=0,10) | giuntura a capo (<=0,02) | rho (>=0,37) | raccordo (>=0,03) | ripetizione accanto (0,74-1,05) | O/E a 2-3 | K accanto, scelte >= +0,06 (>=2) | legame k/t sopra la catena (<=0,010) |
|---|---|---|---|---|---|---|---|---|
| NS | 0.273 | 0.004 | 0.577 | 0.046 | 1.609 | 0.991 | 2.00 | 0.057 |
| NSmax | 0.299 | 0.006 | 0.596 | 0.051 | 1.662 | 0.947 | 2.00 | 0.057 |
| NSVmax | 0.263 | 0.004 | 0.413 | 0.112 | 1.766 | 0.897 | 2.00 | 0.063 |
| NB0 | 0.002 | 0.004 | -0.036 | 0.001 | 0.698 | 1.075 | 0.00 | 0.031 |
| NSc | 0.271 | 0.276 | 0.545 | 0.045 | 1.373 | 1.018 | 2.00 | 0.061 |
| vero | 0.189 | -0.005 | 0.541 | 0.058 | 0.863 | 1.103 | 3.00 | -0.008 |
| catena | 0.202 | -0.001 | 0.495 | 0.053 | 0.893 | 0.984 | 0.00 | -0.007 |

Misure "raggiunte" (sulla media dei libri):

| condizione | giuntura | rho | raccordo | ripetizione | stato_K | legame_parola |
|---|---|---|---|---|---|---|
| NS | si | si | si | no | si | no |
| NSmax | si | si | si | no | si | no |
| NSVmax | si | si | si | no | si | no |
| NB0 | no | no | no | no | no | no |
| NSc | no | si | si | no | si | no |
| vero | si | si | si | si | si | si |
| catena | si | si | si | si | no | si |

## Verifica di ia28 e scelta fra le famiglie

Esito: famiglia NS preferita ma NON compatibile (verifica predittiva fallita). NS: verifica predittiva passata in 0 quarti su 4.

| famiglia | prob. media | quarti preferita | quarti con verifica passata | rms z medio |
|---|---|---|---|---|
| CV | 0.04 | 0 | 0 | 18.66 |
| NB | 0.06 | 0 | 0 | 32.34 |
| VT | 0.02 | 0 | 0 | 13.95 |
| NS | 0.88 | 4 | 0 | 15.77 |

## Parametri di NS (mediana e intervallo al 90%)

| parametro | mediana | q05 | q95 | R2 | stimabile |
|---|---|---|---|---|---|
| beta | 5.926 | 4.321 | 7.888 | 0.75 | si |
| pi | 0.545 | 0.448 | 0.631 | 0.78 | si |
| nu | 0.020 | 0.004 | 0.032 | 0.93 | si |
| conc | 15.110 | 5.592 | 30.000 | 0.69 | si |
| p_eco | 0.087 | 0.045 | 0.138 | 0.97 | si |
| q_tema | 0.236 | 0.053 | 0.405 | 0.85 | si |

## Misure tenute fuori (21): NS al vero in 0.38 su 21 (soglia 75%): no

Mancate: H4, H5, in_riga_d1, in_riga_d2, in_riga_d3, heaps, consecutive_meno_caso, GL, Q, copia_netta, lam, G9, D.

Le tre famiglie di ia28 (quota al vero): CV 0.19; NB 0.76; VT 0.48.

## Scansioni (altri parametri alle mediane della posteriore)

| punto | giuntura riga | giuntura a capo | rho | O/E accanto | O/E a 2-3 |
|---|---|---|---|---|---|
| scan_nu=0 | 0.286 | 0.004 | 0.584 | 0.911 | 1.134 |
| scan_nu=0.002 | 0.285 | 0.002 | 0.580 | 0.574 | 1.270 |
| scan_nu=0.005 | 0.278 | 0.004 | 0.548 | 0.854 | 1.170 |
| scan_nu=0.01 | 0.276 | 0.007 | 0.568 | 1.330 | 1.079 |
| scan_nu=0.02 | 0.277 | 0.003 | 0.584 | 1.990 | 0.857 |
| scan_nu=0.05 | 0.261 | 0.006 | 0.564 | 2.724 | 0.679 |
| scan_nu=0.1 | 0.242 | 0.005 | 0.551 | 3.315 | 0.486 |
| scan_nu=0.15 | 0.221 | 0.003 | 0.551 | 3.602 | 0.404 |
| scan_nu=0.25 | 0.187 | 0.005 | 0.545 | 3.828 | 0.332 |
| scan_nu=0.4 | 0.155 | 0.003 | 0.540 | 3.950 | 0.288 |
| scan_beta=0 | 0.003 | 0.002 | -0.034 | 2.031 | 0.824 |
| scan_beta=0.5 | 0.017 | 0.005 | 0.286 | 1.866 | 0.889 |
| scan_beta=1 | 0.046 | 0.003 | 0.450 | 1.925 | 0.866 |
| scan_beta=2 | 0.120 | 0.002 | 0.558 | 1.847 | 0.892 |
| scan_beta=4 | 0.228 | 0.002 | 0.560 | 1.811 | 0.930 |
| scan_beta=8 | 0.293 | 0.002 | 0.582 | 1.890 | 0.881 |

