# -*- coding: utf-8 -*-
"""Supporto di ia47 (modulo, non e' un esperimento): le riscritture della catena, i controlli piantati, l'errore del vero per
bifoglio e la regola di lettura (z e verdetto).

- `catena` / `riscrivi`: la catena di segni di ordine 2 (spazio e fine riga compresi, e3a71) addestrata sul libro e fatta scrivere riga per
  riga con la stessa struttura di pagine e righe (come e3a78.riscrivi, ma su una lista piatta di righe).
- `pianta_attaccate`, `pianta_rari`: i due controlli positivi (parole unite, segni rari piantati nelle uniche).
- `sotto_libro`: il libro senza un gruppo di bifogli (per l'errore del vero, vedi `errore_jackknife`).
- `verdetto`: la regola del mandato R2 (|z| <= 2 rifatta; |z| >= 4 e scarto >= 20% del vero non rifatta; altrimenti incerta).
"""
import math
import os
import random
import sys
from collections import Counter, OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

ORDINE = 2


# ---------------------------------------------------------------- riscritture della catena

def catena(libro):
    import e3a71_catene_ordini as e3a71
    return e3a71.catena([ws for _, _, ws in libro], ORDINE)


def riscrivi(libro, tab, seme):
    """Un libro con le stesse pagine, gli stessi inizi di paragrafo e lo stesso numero di righe, ogni riga scritta dalla catena."""
    import e3a71_catene_ordini as e3a71
    rnd = random.Random(seme)
    out = []
    for p, ini, _ in libro:
        r = []
        while not r:
            r = e3a71.scrivi(tab, 1, ORDINE, rnd)
            r = r[0] if r else []
        out.append((p, ini, [tuple(w) for w in r]))
    return out


# ---------------------------------------------------------------- controlli piantati

def pianta_attaccate(libro, n, seme):
    """Controllo positivo 1: n coppie di parole vicine (nella stessa riga, mai due volte la stessa parola) si uniscono in una parola."""
    rnd = random.Random(seme)
    candidati = [(i, j) for i, (_, _, ws) in enumerate(libro) for j in range(len(ws) - 1)]
    rnd.shuffle(candidati)
    scelti, occupati, fatte = {}, set(), 0
    for i, j in candidati:
        if fatte >= n:
            break
        if (i, j) in occupati or (i, j + 1) in occupati or (i, j - 1) in occupati:
            continue
        scelti.setdefault(i, []).append(j)
        fatte += 1
        occupati.add((i, j))
        occupati.add((i, j + 1))
    out = []
    for i, (p, ini, ws) in enumerate(libro):
        js = set(scelti.get(i, ()))
        nuovo, k = [], 0
        while k < len(ws):
            if k in js:
                nuovo.append(ws[k] + ws[k + 1])
                k += 2
            else:
                nuovo.append(ws[k])
                k += 1
        out.append((p, ini, nuovo))
    return out, sum(len(v) for v in scelti.values())


def pianta_rari(libro, rari, quota, seme):
    """Controllo positivo 2: in una parola unica su `quota` un segno (a caso) diventa un segno raro (a caso fra quelli del libro di riferimento)."""
    rnd = random.Random(seme)
    rari = sorted(rari)
    freq = Counter(w for _, _, ws in libro for w in ws)
    H = sorted(w for w, n in freq.items() if n == 1)
    scelte = set(rnd.sample(H, int(round(quota * len(H)))))
    nuova = {}
    for w in sorted(scelte):
        i = rnd.randrange(len(w))
        r = rnd.choice([x for x in rari if x != w[i]])
        nuova[w] = w[:i] + (r,) + w[i + 1:]
    out = [(p, ini, [nuova.get(w, w) for w in ws]) for p, ini, ws in libro]
    return out, len(nuova)


# ---------------------------------------------------------------- errore del vero: gruppi di bifogli

def gruppi_bifoglio(libro, meta):
    """{chiave di bifoglio: [pagine]} nell'ordine del libro (le pagine senza bifoglio sono gruppi a se')."""
    out = OrderedDict()
    for p, _, _ in libro:
        v = meta.get(p) or {}
        k = (v.get('Q'), v.get('B')) if v.get('Q') else ('p', p)
        out.setdefault(k, set()).add(p)
    return out


def assegna_pieghe(libro, meta, n_pieghe, seme):
    """{pagina: piega}: i bifogli (gruppi) si distribuiscono a caso, in modo bilanciato, in n_pieghe parti."""
    g = list(gruppi_bifoglio(libro, meta).items())
    rnd = random.Random(seme)
    ordine = list(range(len(g)))
    rnd.shuffle(ordine)
    out = {}
    for pos, gi in enumerate(ordine):
        for p in g[gi][1]:
            out[p] = pos % n_pieghe
    return out


def sotto_libro(libro, pieghe, piega):
    """Il libro senza le pagine della piega data."""
    return [r for r in libro if pieghe[r[0]] != piega]


def errore_jackknife(valori):
    """Errore del valore con il metodo del gruppo tolto (delete-a-group jackknife): sqrt((G-1)/G * somma degli scarti al quadrato)."""
    G = len(valori)
    m = sum(valori) / G
    return math.sqrt((G - 1) / G * sum((v - m) ** 2 for v in valori))


# ---------------------------------------------------------------- la regola di lettura

def media_var(xs):
    """Media e varianza (ddof = 1) di un elenco di valori."""
    n = len(xs)
    m = sum(xs) / n
    return m, (sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0)


def verdetto(vero, media, var, errore):
    """Regola del mandato R2. z = (vero - media dei riferimenti) / sqrt(varianza fra riferimenti + errore del vero al quadrato).
    'rifatta' se |z| <= 2; 'non rifatta' se |z| >= 4 e lo scarto e' almeno il 20% del valore vero; altrimenti 'incerta'.
    Ritorna (z, scarto, etichetta)."""
    den = math.sqrt(var + errore * errore)
    scarto = vero - media
    if any(x != x for x in (vero, media, den)) or not den > 0:
        return float('nan'), scarto, 'non valutabile'
    z = scarto / den
    if abs(z) <= 2:
        et = 'rifatta'
    elif abs(z) >= 4 and abs(scarto) >= 0.2 * abs(vero):
        et = 'non rifatta'
    else:
        et = 'incerta'
    return z, scarto, et
