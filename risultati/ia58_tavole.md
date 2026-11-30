# IA58 — Tavole di numeri ed elenchi senza ordine: esiste un genere di testo umano che non evita di ripetere la parola accanto?

Preregistrazione: `preregistrazioni/ia58.md`. Solo numeri e nomi di tavole; nessun testo delle fonti. Le due tavole C1 e C2 sono **ricostruite col calcolo, non trascritte**; le tavole V sono **trascritte** (Project Gutenberg n. 29622, 1912).

Misura e soglie di IA46 (O/E esatto dentro la riga, parole interne). **Fascia del Voynich:** O/E(1) centrale 0,77–1,20 con almeno 30 ripetizioni attese; **profilo piatto 2–6:** O/E(2–3) e O/E(4–6) in 0,85–1,20 e O/E(2–3) − O/E(4–6) con intervallo che contiene 0.

## Il Voynich (valori di IA46, non rimisurati)

| cella | O/E(1) | O/E(2–3) | O/E(4–6) | C |
|---|---|---|---|---|
| ZL, normale | 0.86 (0.74–0.98) | 1.11 (1.00–1.20) | 1.06 (0.98–1.16) | -0.05 (-0.23–0.09) |
| ZL, severa | 0.77 (0.55–0.97) | 1.06 (0.91–1.21) | 1.13 (0.93–1.36) | -0.17 (-0.54–0.15) |
| Takahashi, normale | 0.91 (0.79–1.05) | 1.10 (0.99–1.18) | 0.99 (0.91–1.10) | 0.04 (-0.13–0.17) |
| Takahashi, severa | 0.89 (0.65–1.12) | 0.99 (0.80–1.16) | 1.03 (0.82–1.27) | -0.08 (-0.48–0.26) |

Esito di IA46: incerto (le celle non concordano). Lingua con senso più alta: O/E(1) 0.80.

## Controlli

- **Vulgata (positivo 2 di IA46):** O/E(1) 0.10 (0.05–0.19), attesi 250 → passa; in IA46 era 0.10, scarto 0.0000 (riprodotta).
- **Lingua di IA46 con O/E(1) più alto (deve restare dov'era):** Historical - Sanskrit - Literary - Mahabharata: O/E(1) 0.80 (0.51–1.11); in IA46 0.80, scarto 0.0000 (riprodotta).

| tavola | positivo A (caso): medie O/E 1, 2–3, 4–6 · semi ok | negativo A (evitamento): O/E(1) medio · semi ok | positivo B |
|---|---|---|---|
| C1 tavola pasquale di 532 anni | 0.98, 1.01, 1.00 · 37/40 passa | 0.00 · 40/40 passa | passa |
| C2 calendario perpetuo a 12 mesi | 1.02, 0.91, 1.04 · 30/40 NON passa | 0.00 · 40/40 passa | passa |
| V-F feste mobili 1912-1961 | 1.04, 1.09, 0.92 · 31/40 NON passa | 0.00 · 40/40 passa | NON passa |
| V-L tavola delle letture | 0.97, 1.01, 1.00 · 33/40 passa | 0.00 · 40/40 passa | passa |
| V-K calendario 1912 (numeri e lettere) | nan, nan, nan · 17/40 NON passa | 0.00 · 38/40 passa | non misurabile |
| V-K calendario 1912 (con le parole dei santi) | 1.01, 1.07, 0.96 · 22/40 NON passa | 0.00 · 37/40 passa | non misurabile |
| V-insieme (K numeri, F, L) | 1.03, 1.00, 1.00 · 35/40 passa | 0.00 · 40/40 passa | passa |

**Cancello:** aperto.

## Le tavole

| tavola | origine | caselle | distinte | righe con ≥10 caselle | caselle di un segno | stato |
|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | ricostruita col calcolo | 6248 | 578 | 532 | 0.15 | non come il Voynich |
| C2 calendario perpetuo a 12 mesi | ricostruita col calcolo | 1295 | 62 | 31 | 0.34 | non come il Voynich |
| V-F feste mobili 1912-1961 | vera trascritta | 1000 | 129 | 50 | 0.18 | pochi dati |
| V-L tavola delle letture | vera trascritta | 4575 | 196 | 277 | 0.33 | non come il Voynich |
| V-K calendario 1912 (numeri e lettere) | vera trascritta | 749 | 38 | 0 | 0.64 | pochi dati |
| V-K calendario 1912 (con le parole dei santi) | vera trascritta | 1200 | 206 | 6 | 0.40 | (descrittiva, non conta) |
| V-insieme (K numeri, F, L) | vera trascritta | 6324 | 293 | 327 | 0.34 | (descrittiva, non conta) |

### Lettura A — righe finte (come la parte B di IA46)

| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | 147 | 34 | 0.69 (0.30–1.05) | 1.65 (1.47–1.86) | 0.58 (0.40–0.82) | 0.70 (0.34–0.97) | 1.07 (0.76–1.38) | no | no | no |
| C2 calendario perpetuo a 12 mesi | 21 | 4 | 0.00 (0.00–0.00) | 0.51 (0.16–0.93) | 1.52 (0.61–2.59) | -1.21 (-2.49–-0.05) | -1.01 (-2.40–0.32) | – | – | pochi dati |
| V-F feste mobili 1912-1961 | 17 | 4 | 0.00 (0.00–0.00) | 1.97 (1.55–2.36) | 0.80 (0.38–1.28) | 0.41 (-0.32–1.07) | 1.16 (0.28–2.02) | – | – | pochi dati |
| V-L tavola delle letture | 91 | 10 | 0.10 (0.00–0.37) | 0.13 (0.00–0.35) | 2.11 (1.57–2.60) | -1.99 (-2.52–-1.37) | -1.98 (-2.53–-1.37) | – | – | pochi dati |
| V-K calendario 1912 (numeri e lettere) | 15 | 0 | – (–––) | – (–––) | – (–––) | – (–––) | – (–––) | – | – | pochi dati |
| V-K calendario 1912 (con le parole dei santi) | 19 | 0 | 0.00 (0.00–0.00) | 0.00 (0.00–0.00) | 3.00 (3.00–3.00) | -3.00 (-3.00–-3.00) | -3.00 (-3.00–-3.00) | – | – | pochi dati |
| V-insieme (K numeri, F, L) | 149 | 18 | 0.22 (0.00–0.49) | 0.77 (0.31–1.29) | 1.67 (1.25–2.15) | -1.12 (-1.85–-0.43) | -0.91 (-1.78–0.01) | – | – | pochi dati |

### Lettura B — righe vere della tavola (solo righe con almeno 10 caselle)

| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | 532 | 176 | 0.64 (0.40–0.90) | 1.99 (1.85–2.13) | 0.41 (0.34–0.48) | 1.07 (0.97–1.19) | 1.58 (1.44–1.74) | no | no | no |
| C2 calendario perpetuo a 12 mesi | 31 | 43 | 0.00 (0.00–0.00) | 0.48 (0.38–0.57) | 0.86 (0.77–0.96) | -0.54 (-0.69–-0.40) | -0.38 (-0.56–-0.20) | no | no | no |
| V-F feste mobili 1912-1961 | 50 | 15 | 0.13 (0.00–0.32) | 3.50 (3.42–3.61) | 0.97 (0.91–1.03) | 1.34 (1.22–1.47) | 2.54 (2.40–2.67) | – | – | pochi dati |
| V-L tavola delle letture | 277 | 66 | 0.03 (0.00–0.08) | 0.18 (0.09–0.27) | 1.58 (1.48–1.68) | -1.46 (-1.59–-1.32) | -1.40 (-1.56–-1.23) | no | no | no |
| V-insieme (K numeri, F, L) | 327 | 81 | 0.05 (0.00–0.12) | 0.83 (0.14–1.73) | 1.45 (1.27–1.63) | -0.90 (-1.51–-0.14) | -0.62 (-1.46–0.40) | no | no | no |

### Sensibilità: le caselle di un segno contano (solo identica)

| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | 147 | 37 | 0.79 (0.39–1.18) | 1.56 (1.38–1.78) | 0.58 (0.43–0.78) | 0.68 (0.38–0.91) | 0.98 (0.67–1.26) | sì | no | no |
| C2 calendario perpetuo a 12 mesi | 21 | 4 | 0.00 (0.00–0.00) | 0.60 (0.44–0.78) | 1.35 (0.55–2.17) | -0.98 (-1.88–-0.07) | -0.75 (-1.69–0.21) | – | – | pochi dati |
| V-F feste mobili 1912-1961 | 17 | 5 | 0.00 (0.00–0.00) | 1.86 (1.47–2.32) | 0.92 (0.46–1.35) | 0.23 (-0.44–0.97) | 0.95 (0.08–1.91) | – | – | pochi dati |
| V-L tavola delle letture | 91 | 39 | 0.03 (0.00–0.08) | 0.71 (0.56–0.89) | 1.83 (1.64–2.00) | -1.38 (-1.63–-1.10) | -1.12 (-1.40–-0.77) | no | no | no |
| V-K calendario 1912 (numeri e lettere) | 15 | 0 | – (–––) | – (–––) | – (–––) | – (–––) | – (–––) | – | – | pochi dati |
| V-K calendario 1912 (con le parole dei santi) | 19 | 0 | 0.00 (0.00–0.00) | 0.00 (0.00–0.00) | 3.00 (3.00–3.00) | -3.00 (-3.00–-3.00) | -3.00 (-3.00–-3.00) | – | – | pochi dati |
| V-insieme (K numeri, F, L) | 149 | 58 | 0.07 (0.00–0.15) | 0.93 (0.77–1.15) | 1.57 (1.41–1.69) | -0.97 (-1.18–-0.69) | -0.64 (-0.92–-0.30) | no | no | no |

### Sensibilità: numeri romani sottrattivi (IV, IX), lettura A

| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | 147 | 34 | 0.69 (0.30–1.07) | 1.65 (1.46–1.88) | 0.58 (0.39–0.81) | 0.70 (0.35–0.98) | 1.07 (0.74–1.38) | no | no | no |
| C2 calendario perpetuo a 12 mesi | 21 | 4 | 0.00 (0.00–0.00) | 0.51 (0.17–0.91) | 1.52 (0.67–2.55) | -1.21 (-2.42–-0.10) | -1.01 (-2.42–0.33) | – | – | pochi dati |

### Sensibilità: numeri romani sottrattivi, lettura B

| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 tavola pasquale di 532 anni | 532 | 176 | 0.64 (0.42–0.87) | 1.99 (1.87–2.12) | 0.41 (0.34–0.48) | 1.07 (0.96–1.18) | 1.58 (1.44–1.74) | no | no | no |
| C2 calendario perpetuo a 12 mesi | 31 | 43 | 0.00 (0.00–0.00) | 0.48 (0.37–0.58) | 0.86 (0.77–0.97) | -0.54 (-0.70–-0.41) | -0.38 (-0.57–-0.21) | no | no | no |

### O/E per ogni distanza 1…6 (lettura A, identica; coppie per distanza nella riga "unità")

- C1 tavola pasquale di 532 anni: unità 31, coppie 1131, 984, 837, 690, 543, 396
- C2 calendario perpetuo a 12 mesi: unità 6, coppie 160, 139, 118, 97, 76, 55
- V-F feste mobili 1912-1961: unità 6, coppie 129, 112, 95, 78, 61, 44
- V-L tavola delle letture: unità 22, coppie 689, 598, 507, 416, 325, 234
- V-K calendario 1912 (numeri e lettere): unità 6, coppie 115, 100, 85, 70, 55, 40
- V-K calendario 1912 (con le parole dei santi): unità 6, coppie 144, 125, 106, 87, 68, 49
- V-insieme (K numeri, F, L): unità 31, coppie 1146, 997, 848, 699, 550, 401

## Esito

**il tratto separa il Voynich anche dalle tavole**.

- C1 tavola pasquale di 532 anni: non come il Voynich
- C2 calendario perpetuo a 12 mesi: non come il Voynich
- V-F feste mobili 1912-1961: pochi dati
- V-L tavola delle letture: non come il Voynich
- V-K calendario 1912 (numeri e lettere): pochi dati
