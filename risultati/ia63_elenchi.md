# IA63 — Gli elenchi veri: si comportano come il Voynich nella ripetizione accanto?

Preregistrazione: `preregistrazioni/ia63.md`. Solo numeri e nomi dei testi; nessuna parola delle fonti. Cinque elenchi veri e pubblici (nomi, inventario di libri, ingredienti, inventario di uffici e reparti, glossario); quattro elenchi di IA46 e una variante come descrittivi.

Misura e soglie di IA46 (O/E esatto dentro la riga, parole interne). **Fascia del Voynich:** O/E(1) centrale 0,77–1,20 con almeno 30 ripetizioni attese; **profilo piatto 2–6:** O/E(2–3) e O/E(4–6) in 0,85–1,20 e O/E(2–3) − O/E(4–6) con intervallo che contiene 0.

## Il Voynich (valori di IA46, non rimisurati)

| cella | O/E(1) | O/E(2–3) | O/E(4–6) | C |
|---|---|---|---|---|
| ZL, normale | 0.86 (0.74–0.98) | 1.11 (1.00–1.20) | 1.06 (0.98–1.16) | -0.05 (-0.23–0.09) |
| ZL, severa | 0.77 (0.55–0.97) | 1.06 (0.91–1.21) | 1.13 (0.93–1.36) | -0.17 (-0.54–0.15) |
| Takahashi, normale | 0.91 (0.79–1.05) | 1.10 (0.99–1.18) | 0.99 (0.91–1.10) | 0.04 (-0.13–0.17) |
| Takahashi, severa | 0.89 (0.65–1.12) | 0.99 (0.80–1.16) | 1.03 (0.82–1.27) | -0.08 (-0.48–0.26) |

Esito di IA46: incerto (le celle non concordano).

## Controlli

- **Vulgata:** O/E(1) 0.10 (0.05–0.19), attesi 250 → passa; in IA46 0.10, scarto 0.0000 (riprodotta).
- **Lingua di riferimento di IA46 (Historical - Sanskrit - Literary - Mahabharata):** O/E(1) 0.80 (0.51–1.11); in IA46 0.80, scarto 0.0000 (riprodotta).

| testo | positivo A: medie O/E 1, 2–3, 4–6 · semi ok | negativo A: O/E(1) medio · semi ok | positivo B | negativo B |
|---|---|---|---|---|
| N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica) | 1.07, 0.98, 0.94 · 34/40 passa | 0.00 · 40/40 passa | non misurabile | non misurabile |
| C1 inventario di libri (cataloghi di biblioteche medievali, Becker) | 0.99, 1.00, 1.00 · 34/40 passa | 0.00 · 40/40 passa | passa | passa |
| A1 ingredienti (antidotario di Cordus, 1553) | 0.94, 1.00, 1.03 · 35/40 passa | 0.00 · 40/40 passa | passa | passa |
| U1 uffici e reparti (Notitia Dignitatum) | 1.02, 0.99, 1.00 · 36/40 passa | 0.00 · 40/40 passa | passa | passa |
| G1 glossario latino-tedesco (Agricola, 1556) | 1.00, 0.97, 1.05 · 36/40 passa | 0.00 · 40/40 passa | passa | passa |

**Riproduzione dei quattro elenchi di IA46** (stesse funzioni e semi: devono ridare il loro O/E(1) entro 0.005):

| elenco di IA46 | parole | attese | O/E(1) | O/E(2–3) | O/E(4–6) | IA46 O/E(1) | scarto | riprodotto | classe |
|---|---|---|---|---|---|---|---|---|---|
| Alphita (glossario, XIII sec.) | 37414 | 122 | 0.05 (0.02–0.09) | 1.17 (1.05–1.29) | 1.37 (1.25–1.50) | 0.05 | 0.0000 | sì | evita |
| Sinonoma Bartholomei (glossario, XIV sec.) | 7922 | 11 | 0.09 (0.00–0.31) | 1.30 (1.02–1.66) | 1.25 (0.83–1.63) | 0.09 | 0.0000 | sì | pochi dati |
| Igino III (catalogo di stelle) | 3879 | 4 | 0.00 (0.00–0.00) | 1.31 (0.73–1.83) | 1.54 (0.92–2.22) | 0.00 | 0.0000 | sì | pochi dati |
| Hydatius, Fasti (liste di anni e consoli) | 6491 | 26 | 0.12 (0.00–0.23) | 1.10 (0.82–1.32) | 1.43 (1.19–1.77) | 0.12 | 0.0000 | sì | pochi dati |

**Cancello:** aperto.

## I testi

| testo | genere | righe stampate | parole | distinte | righe con ≥10 parole | stato |
|---|---|---|---|---|---|---|
| N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica) | elenco di nomi di persone | 5519 | 7021 | 3473 | 8 | pochi dati |
| C1 inventario di libri (cataloghi di biblioteche medievali, Becker) | inventario di libri | 8639 | 77570 | 15109 | 2467 | non come il Voynich |
| A1 ingredienti (antidotario di Cordus, 1553) | elenco di ingredienti | 11600 | 42229 | 19785 | 486 | non come il Voynich |
| U1 uffici e reparti (Notitia Dignitatum) | inventario di uffici e reparti | 2868 | 9730 | 2135 | 69 | non come il Voynich |
| G1 glossario latino-tedesco (Agricola, 1556) | glossario | 2744 | 20213 | 4537 | 594 | non come il Voynich |
| N1v tutto il libro delle liste di Durham (colonne affiancate dall'OCR) | elenco di nomi di persone | 12305 | 23622 | 8621 | 170 | (descrittivo, non conta) |

### Lettura A — righe finte lunghe come quelle del manoscritto (decide)

| testo | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica) | 187 | 24 | 0.13 (0.00–0.33) | 1.33 (1.16–1.49) | 1.41 (1.17–1.60) | -0.55 (-0.82–-0.20) | -0.09 (-0.41–0.26) | – | – | pochi dati |
| C1 inventario di libri (cataloghi di biblioteche medievali, Becker) | 2628 | 359 | 0.06 (0.04–0.09) | 0.96 (0.90–1.03) | 1.49 (1.41–1.57) | -0.87 (-0.98–-0.76) | -0.53 (-0.66–-0.40) | no | no | no |
| A1 ingredienti (antidotario di Cordus, 1553) | 1850 | 60 | 0.08 (0.02–0.17) | 1.33 (1.15–1.50) | 1.25 (1.10–1.40) | -0.40 (-0.64–-0.17) | 0.07 (-0.22–0.36) | no | no | no |
| U1 uffici e reparti (Notitia Dignitatum) | 277 | 64 | 0.00 (0.00–0.00) | 1.00 (0.72–1.28) | 1.62 (1.34–1.92) | -1.00 (-1.46–-0.56) | -0.62 (-1.17–-0.09) | no | no | no |
| G1 glossario latino-tedesco (Agricola, 1556) | 748 | 40 | 0.08 (0.00–0.20) | 0.81 (0.64–0.99) | 1.71 (1.46–1.97) | -1.17 (-1.53–-0.83) | -0.89 (-1.31–-0.50) | no | no | no |
| N1v tutto il libro delle liste di Durham (colonne affiancate dall'OCR) | 884 | 153 | 0.16 (0.08–0.26) | 1.30 (1.18–1.42) | 1.26 (1.16–1.37) | -0.39 (-0.55–-0.24) | 0.04 (-0.16–0.23) | no | no | no |

### Lettura B — righe stampate (solo righe con almeno 10 parole)

| testo | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 inventario di libri (cataloghi di biblioteche medievali, Becker) | 2467 | 624 | 0.04 (0.02–0.07) | 0.85 (0.79–0.92) | 1.38 (1.32–1.44) | -0.82 (-0.91–-0.74) | -0.53 (-0.62–-0.43) | no | no | no |
| A1 ingredienti (antidotario di Cordus, 1553) | 486 | 8 | 0.00 (0.00–0.00) | 0.85 (0.50–1.20) | 0.96 (0.51–1.37) | -0.42 (-0.94–0.12) | -0.11 (-0.68–0.50) | – | – | pochi dati |
| U1 uffici e reparti (Notitia Dignitatum) | 69 | 5 | 0.00 (0.00–0.00) | 0.88 (0.26–1.53) | 1.64 (1.09–2.34) | -1.09 (-2.08–-0.16) | -0.75 (-1.97–0.45) | – | – | pochi dati |
| G1 glossario latino-tedesco (Agricola, 1556) | 594 | 136 | 0.01 (0.00–0.04) | 0.26 (0.12–0.44) | 0.44 (0.23–0.72) | -0.26 (-0.48–-0.12) | -0.18 (-0.38–-0.03) | no | no | no |
| N1v tutto il libro delle liste di Durham (colonne affiancate dall'OCR) | 170 | 35 | 0.03 (0.00–0.07) | 1.03 (0.69–1.32) | 1.47 (1.23–1.97) | -0.80 (-1.50–-0.42) | -0.44 (-1.27–0.04) | no | no | no |

### Prova della colonna di IA61 (descrittiva): etichetta, coppie, caselle segnalate (* = forte)

| testo | forma i (testo tagliato come il manoscritto) | forma ii (righe stampate) | negativo ii |
|---|---|---|---|
| N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica) | nessuna colonna, 486 coppie | pochi dati, 31 coppie | passa (0/40 semi con una casella segnalata, z medio massimo in valore assoluto 0.12) |
| C1 inventario di libri (cataloghi di biblioteche medievali, Becker) | nessuna colonna, 2200 coppie | nessuna colonna, 6431 coppie | passa (0/40 semi con una casella segnalata, z medio massimo in valore assoluto 0.34) |
| A1 ingredienti (antidotario di Cordus, 1553) | nessuna colonna, 2200 coppie | nessuna colonna, 1823 coppie | passa (1/40 semi con una casella segnalata, z medio massimo in valore assoluto 0.41) |
| U1 uffici e reparti (Notitia Dignitatum) | nessuna colonna, 679 coppie | colonne forti, 299 coppie; stessi primi 2 segni · colonna 2 · ripete*, stessi primi 2 segni · colonna 3 · ripete*, stessi primi 2 segni · colonna 4 · ripete*, stessi primi 2 segni · colonna penultima · ripete, parola uguale · colonna 2 · ripete*, parola uguale · colonna 3 · ripete*, parola uguale · colonna 4 · ripete*, parola uguale · colonna penultima · ripete | passa (1/40 semi con una casella segnalata, z medio massimo in valore assoluto 0.21) |
| G1 glossario latino-tedesco (Agricola, 1556) | nessuna colonna, 1492 coppie | colonne forti, 821 coppie; stessi primi 2 segni · colonna 2 · ripete*, stessi primi 2 segni · colonna 3 · ripete*, stessi primi 2 segni · colonna 4 · ripete*, stessi primi 2 segni · colonna penultima · ripete*, parola uguale · colonna 2 · ripete*, parola uguale · colonna 3 · ripete*, parola uguale · colonna 4 · ripete*, parola uguale · colonna penultima · ripete* | passa (0/40 semi con una casella segnalata, z medio massimo in valore assoluto 0.20) |
| N1v tutto il libro delle liste di Durham (colonne affiancate dall'OCR) | nessuna colonna, 1695 coppie | nessuna colonna, 390 coppie | – |
| Alphita (glossario, XIII sec.) | nessuna colonna, 2200 coppie | – | – |
| Sinonoma Bartholomei (glossario, XIV sec.) | nessuna colonna, 545 coppie | – | – |
| Igino III (catalogo di stelle) | nessuna colonna, 288 coppie | – | – |
| Hydatius, Fasti (liste di anni e consoli) | nessuna colonna, 454 coppie | – | – |

## Esito

**il tratto separa il Voynich anche dagli elenchi**.

- N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica): pochi dati
- C1 inventario di libri (cataloghi di biblioteche medievali, Becker): non come il Voynich
- A1 ingredienti (antidotario di Cordus, 1553): non come il Voynich
- U1 uffici e reparti (Notitia Dignitatum): non come il Voynich
- G1 glossario latino-tedesco (Agricola, 1556): non come il Voynich
