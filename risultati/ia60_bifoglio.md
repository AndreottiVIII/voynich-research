# IA60 — in che ordine furono scritte le quattro pagine di un bifoglio

Preregistrazione: `preregistrazioni/ia60.md`. Solo numeri; nessuna parola. **Non è una decifrazione.**

## 1. Forma del libro

| parole per pagina | bifogli completi | ammessi | principali (≥ 2 fogli in mezzo) | centrali | quasi centrali |
|---|---|---|---|---|---|
| 120 | 49 | 11 | 8 | 3 | 0 |
| 100 | 49 | 14 | 11 | 3 | 0 |
| 80 | 49 | 20 | 17 | 3 | 0 |
| 60 | 49 | 35 | 26 | 9 | 0 |

Soglia scelta (la prima con almeno 20 principali): **60** parole per pagina.

## 2. Taratura della forza della deriva

Somiglianza media dentro il bifoglio 0.4259, fra bifogli dello stesso fascicolo 0.3365, differenza G = 0.0894 (una misura che non guarda l'ordine delle pagine).

| ordine | passo della deriva | nota |
|---|---|---|
| in fila | 0.0967 | ok |
| un lato alla volta | 0.0713 | ok |
| annidato | 0.5000 | sopra |

## 3. Controlli sui libri di prova (cancello)

100 libri per cella, 1000 permutazioni. Un verdetto «giusto» è l'ordine piantato; un «falso allarme» è un verdetto diverso da «nessun ordine distinguibile».

| ordine piantato | passo | riconosciuto | falsi allarmi con le pagine rimescolate nel fascicolo | verdetti sui libri piantati |
|---|---|---|---|---|
| in fila | 0.0967 | 0.01 | 0.00 | nessun ordine distinguibile 0.99; in fila 0.01 |
| un lato alla volta | 0.0713 | 0.02 | 0.04 | nessun ordine distinguibile 0.98; un lato alla volta 0.02 |
| annidato | 0.5000 | 0.98 | 0.01 | annidato 0.98; in fila 0.02 |

Libri senza deriva: falsi allarmi 0.03 (nessun ordine distinguibile 0.97; in fila 0.01; un lato alla volta 0.01; misto 0.01).
Falsi allarmi in tutto: 8 su 400 libri senza ordine (0.020).

Livelli fissi di deriva (informativi, non entrano nel cancello; 30 libri per cella):

| ordine e passo | G media dei libri di prova | riconosciuto | verdetti |
|---|---|---|---|
| fila 0.100 | 0.101 | 0.03 | nessun ordine distinguibile 0.93; in fila 0.03; annidato 0.03 |
| fila 0.200 | 0.278 | 0.13 | nessun ordine distinguibile 0.87; in fila 0.13 |
| fila 0.400 | 0.585 | 0.87 | in fila 0.87; nessun ordine distinguibile 0.13 |
| lato 0.100 | 0.161 | 0.00 | nessun ordine distinguibile 0.97; misto 0.03 |
| lato 0.200 | 0.402 | 0.63 | un lato alla volta 0.63; misto 0.33; nessun ordine distinguibile 0.03 |
| lato 0.400 | 0.536 | 0.90 | un lato alla volta 0.90; misto 0.10 |
| annidato 0.100 | 0.001 | 0.03 | nessun ordine distinguibile 0.77; in fila 0.20; annidato 0.03 |
| annidato 0.200 | 0.003 | 0.77 | annidato 0.77; in fila 0.20; nessun ordine distinguibile 0.03 |
| annidato 0.400 | 0.019 | 0.97 | annidato 0.97; in fila 0.03 |

Soglie: riconosciuto ≥ 0.90 (per ordine); falsi allarmi ≤ 0.05 (sul totale dei libri senza ordine). Cancello: **NON passato**.

Esito: **cancello non passato: i contrasti del Voynich non sono stati calcolati**.
Tempo: 71 s.
