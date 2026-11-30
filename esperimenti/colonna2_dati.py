# -*- coding: utf-8 -*-
"""IA62 (ia62): i testi della prova "colonna 2". Strutture di pagine e paragrafi (solo lunghezze), testi dei controlli e, solo nella fase V, il testo del manoscritto.

Una *struttura* e' una lista di paragrafi: (pagina, sezione, [lunghezze delle righe]). Un *testo* e' una lista di paragrafi: (pagina, sezione, [righe]), con
ogni riga = lista di parole (tuple di segni). Niente testo del manoscritto in uscita: le funzioni che lo leggono (`struttura_voynich_pagine`, `testo_voynich`) si
chiamano solo nella fase V, dopo il cancello. Per le prove di codice c'e' `struttura_sintetica_pagine` (lunghezze inventate).

Controlli (tutti sacchi di parole indipendenti con la struttura del manoscritto):
  - negativo: sacco a Zipf (quello di IA61, tarato sui tassi dell'e3a29);
  - posizione: come il negativo, ma la seconda parola di ogni riga ha una distribuzione sua (`SaccoPosizione`), tarata per dare 1,25 fra righe di fila;
  - vicinanza: come il negativo, ma una quota delle coppie e' fatta di paragrafi sostituiti da blocchi di righe di tavola (F-N o E1: in IA61 circa 1,25 al 5%);
  - misto (descrittivo): posizione piu' debole e meta' della quota di tavola;
  - negativo con lessico di pagina (descrittivo): ogni pagina ha una sua distribuzione di classi (le righe della stessa pagina condividono parole).
"""
import os
import random
import sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import colonna_misura as CM    # noqa: E402
import colonna_testi as CT     # noqa: E402

TAV_FN = 'F-N feste mobili 1912-1961, soli numeri'
TAV_E1 = 'E1 tavola pasquale con l\'epatta classica'


# --------------------------------------------------------------------------- strutture
def struttura_sintetica_pagine(seme=6201):
    """Per le prove: 225 pagine in 8 sezioni, paragrafi e righe inventati (circa 2.200 coppie di righe di fila). Nessun dato del manoscritto."""
    r = random.Random(seme)
    specifiche = (('H', 120, (1, 1), (7, 17)), ('B', 22, (2, 4), (4, 12)), ('P', 30, (1, 3), (3, 9)), ('S', 15, (3, 6), (1, 3)),
                  ('A', 10, (2, 4), (3, 8)), ('C', 8, (2, 4), (3, 8)), ('Z', 14, (2, 4), (3, 8)), ('T', 6, (1, 2), (8, 16)))
    out, k = [], 0
    for sez, npag, (p0, p1), (l0, l1) in specifiche:
        for _ in range(npag):
            k += 1
            pagina = 'p%03d' % k
            for _ in range(r.randint(p0, p1)):
                lung = [max(2, min(17, int(round(r.gauss(9.5, 3.2))))) for _ in range(r.randint(l0, l1))]
                out.append((pagina, sez, lung))
    return out


def struttura_voynich_pagine():
    """Pagina, sezione e lunghezze delle righe del manoscritto, paragrafo per paragrafo (stessa regola di `colonna_testi.struttura_voynich`). Solo numeri."""
    import sacco_dati as SD
    out, ultimo = [], None
    for l in SD.linee_trascrizione('ZL'):
        chiave = (l.pagina, l.par)
        if chiave != ultimo:
            out.append((l.pagina, l.sezione or '?', []))
            ultimo = chiave
        out[-1][2].append(len(l.parole))
    return out


def testo_voynich():
    """Il manoscritto: [(pagina, sezione, righe)]. Si legge solo nella fase V (dopo il cancello). Le parole restano in memoria."""
    import sacco_dati as SD
    out, ultimo = [], None
    for l in SD.linee_trascrizione('ZL'):
        chiave = (l.pagina, l.par)
        if chiave != ultimo:
            out.append((l.pagina, l.sezione or '?', []))
            ultimo = chiave
        out[-1][2].append(list(l.parole))
    return out


def coppie_di_fila(struttura):
    """Numero di coppie di righe di fila (regola dell'e3a29) di una struttura."""
    return sum(CM.paia(l) for _, _, l in struttura)


def lunghezze_coppie(struttura):
    """(n_riga_i, n_riga_i-1) di ogni coppia di fila: serve alla taratura analitica del controllo "posizione"."""
    out = []
    for _, _, l in struttura:
        for i in range(2, len(l)):
            if l[i] >= CM.MIN_PAROLE and l[i - 1] >= CM.MIN_PAROLE:
                out.append((l[i], l[i - 1]))
    return np.array(out, dtype=float)


# --------------------------------------------------------------------------- sacchi
def _tupla(sacco, c, t):
    w = sacco._w.get((c, t))
    if w is None:
        g1, g2 = divmod(c, 20)
        d1, resto = divmod(t, 400)
        d2, d3 = divmod(resto, 20)
        w = tuple('abcdefghijklmnopqrst'[x] for x in (g1, g2, d1, d2, d3))
        sacco._w[(c, t)] = w
    return w


class SaccoPosizione:
    """Il sacco a Zipf di IA61, ma la seconda parola di ogni riga ha la classe d'inizio estratta da q2 = (1 - lam) q + lam s, con s uniforme su `K` classi di rango medio.
    La parte finale della parola (la coda) e' quella del sacco. Le altre posizioni sono quelle del sacco."""
    nome = 'posizione'

    def __init__(self, base, lam, K=6, rango0=5):
        self.base, self.lam = base, lam
        s = np.zeros(base.C)
        s[rango0:rango0 + K] = 1.0 / K
        self.s = s
        self.q2 = (1 - lam) * base.q + lam * s

    def seconde(self, n, rng):
        cs = rng.choice(self.base.C, size=n, p=self.q2)
        ts = rng.choice(self.base.T, size=n, p=self.base.r)
        return [_tupla(self.base, c, t) for c, t in zip(cs.tolist(), ts.tolist())]


def rapporto_atteso_posizione(base, lam, lung, K=6, rango0=5):
    """Rapporto atteso (osservate / attese) di "stessi primi 2 segni, colonna 2" fra righe di fila, nel sacco con seconda parola speciale. Conto esatto sulle coppie
    di lunghezze `lung` (array n x 2): osservate = N sum q2^2; attese = somma di m, con m = sum_k p_a(k) p_b(k) e p = (q2 + (n-3) q) / (n-2) in media."""
    s = np.zeros(base.C)
    s[rango0:rango0 + K] = 1.0 / K
    q, q2 = base.q, (1 - lam) * base.q + lam * s
    s22, s2q, sqq = float((q2 ** 2).sum()), float((q2 * q).sum()), float((q ** 2).sum())
    na, nb = lung[:, 0], lung[:, 1]
    m = (s22 + (nb - 3) * s2q + (na - 3) * s2q + (na - 3) * (nb - 3) * sqq) / ((na - 2) * (nb - 2))
    return s22 / float(m.mean())


def lam_per_rapporto(base, lung, bersaglio=1.25):
    """Il lam per cui il rapporto atteso di colonna 2 vale `bersaglio` (bisezione)."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if rapporto_atteso_posizione(base, mid, lung) < bersaglio:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# --------------------------------------------------------------------------- testi
def _a_righe(struttura, parole):
    out, k = [], 0
    for pagina, sez, lung in struttura:
        righe = []
        for n in lung:
            righe.append(list(parole[k:k + n]))
            k += n
        out.append((pagina, sez, righe))
    return out


def testo_sacco(struttura, sacco, rng, posizione=None):
    """Un testo a sacco con la struttura data. `posizione` (un SaccoPosizione) cambia la seconda parola di ogni riga."""
    tot = sum(sum(l) for _, _, l in struttura)
    testo = _a_righe(struttura, sacco.parole(tot, rng))
    if posizione is not None:
        nrighe = sum(len(r) for _, _, r in testo)
        sp = posizione.seconde(nrighe, rng)
        k = 0
        for _, _, righe in testo:
            for r in righe:
                if len(r) >= 2:
                    r[1] = sp[k]
                k += 1
    return testo


def testo_vicinanza(struttura, righe_tavola, dose, sacco, rng, posizione=None):
    """Testo a sacco in cui una quota `dose` delle coppie di fila e' di righe di tavola: si scelgono paragrafi a caso (con almeno 3 righe) e li si sostituisce con un blocco
    di righe consecutive della tavola (stesso numero di righe, al massimo quante ne ha la tavola); pagine e sezioni restano come sono. Ritorna (testo, coppie_di_tavola)."""
    testo = testo_sacco(struttura, sacco, rng, posizione)
    N0 = coppie_di_fila(struttura)
    n_t = int(round(dose * N0))
    tot = 0
    if n_t > 0:
        for i in rng.permutation(len(testo)).tolist():
            pg, sz, righe = testo[i]
            L = len(righe)
            if L < 3:
                continue
            Lb = min(L, len(righe_tavola))
            ini = int(rng.integers(0, len(righe_tavola) - Lb + 1))
            blocco = [list(r) for r in righe_tavola[ini:ini + Lb]]
            p = CM.paia([len(r) for r in blocco])
            if p == 0:
                continue
            testo[i] = (pg, sz, blocco)
            tot += p
            if tot >= n_t:
                break
    return testo, tot


def testo_pagine(struttura, sacco, rng, sigma=1.0):
    """Negativo con lessico di pagina: ogni pagina inclina le classi d'inizio del sacco con un peso exp(sigma g) (g normale); le righe della stessa pagina condividono parole.
    Dentro ogni riga le parole restano indipendenti (nessuna posizione speciale): il nullo deve reggere."""
    per_pagina = OrderedDict()
    for pagina, _, lung in struttura:
        per_pagina[pagina] = per_pagina.get(pagina, 0) + sum(lung)
    parole_pagina = {}
    for pagina, n in per_pagina.items():
        p = sacco.q * np.exp(sigma * rng.standard_normal(sacco.C))
        p /= p.sum()
        cs = rng.choice(sacco.C, size=n, p=p)
        ts = rng.choice(sacco.T, size=n, p=sacco.r)
        parole_pagina[pagina] = [_tupla(sacco, c, t) for c, t in zip(cs.tolist(), ts.tolist())]
    out, usate = [], {p: 0 for p in per_pagina}
    for pagina, sez, lung in struttura:
        righe = []
        for n in lung:
            k = usate[pagina]
            righe.append(list(parole_pagina[pagina][k:k + n]))
            usate[pagina] = k + n
        out.append((pagina, sez, righe))
    return out
