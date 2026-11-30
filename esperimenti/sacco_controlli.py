# -*- coding: utf-8 -*-
"""IA46 (ia46): i mondi di controllo e la valutazione dei controlli.

Mondi inventati (niente manoscritto): vocabolario di parole indipendenti con legge di Zipf tarata perche' la probabilita' che due
parole prese a caso siano uguali sia circa quella del manoscritto (1%), righe con le lunghezze date, parole di bordo (prima e
ultima) di due vocabolari propri che non compaiono mai dentro la riga (la "forma di bordo" del manoscritto).

Controlli (soglie scritte in preregistrazioni/ia46.md):
  positivo 1  memoria corta piantata: ogni parola, con probabilita' 0,03, e' la copia di una delle 3 precedenti della riga;
  positivo 2  evitamento: Vulgata latina in righe finte (O/E(1) basso);
  negativo 1  sacco: il manoscritto con le parole interne rimescolate dentro ogni riga, bordi fermi (qui: il mondo inventato);
  negativo 2  la misura vecchia (sacco_vecchia) sullo stesso testo rimescolato.
"""
import os
import random
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import sacco_dati as SD       # noqa: E402
import sacco_misura as SM     # noqa: E402

ALFABETO = 'abcdefghijklmn'
P_COPIA, K_COPIA = 0.03, 3
BERSAGLIO_RIPETIZIONE = 0.0105


# --------------------------------------------------------------------------- vocabolario
def _parole_tipo(rnd, n, bordo=''):
    out, visti = [], set()
    while len(out) < n:
        L = rnd.choice((2, 3, 3, 4, 4, 4, 5, 5, 6, 7))
        w = tuple(bordo) + tuple(rnd.choice(ALFABETO) for _ in range(L))
        if w not in visti:
            visti.add(w)
            out.append(w)
    return out


def pesi_zipf(V, bersaglio=BERSAGLIO_RIPETIZIONE):
    """Pesi p_r ~ r^-s con s scelto (bisezione) perche' somma p^2 sia il bersaglio."""
    r = np.arange(1, V + 1, dtype=float)
    lo, hi = 0.3, 2.0
    for _ in range(60):
        s = (lo + hi) / 2
        p = r ** -s
        p /= p.sum()
        if (p ** 2).sum() > bersaglio:
            hi = s
        else:
            lo = s
    return p


class Mondo:
    def __init__(self, seme, V=8000, V_bordo=300):
        rnd = random.Random(seme)
        self.rnd = rnd
        self.tipi = _parole_tipo(rnd, V)
        self.p = pesi_zipf(V)
        self.ini = _parole_tipo(rnd, V_bordo, 'Y')
        self.fin = _parole_tipo(rnd, V_bordo, 'Z')
        self.pb = pesi_zipf(V_bordo, 0.02)
        self.rng = np.random.default_rng(seme)

    def parole(self, n):
        return [self.tipi[i] for i in self.rng.choice(len(self.tipi), size=n, p=self.p)]

    def bordo(self, ini):
        v = self.ini if ini else self.fin
        return v[self.rng.choice(len(v), p=self.pb)]


def _linee(righe, par_ogni=8, per_pagina=25):
    """Mette le righe nel formato Linea: pagine di per_pagina righe, paragrafi di par_ogni righe."""
    out = []
    for i, r in enumerate(righe):
        pag = 'p%d' % (i // per_pagina)
        out.append(SD.Linea(pag, (i // par_ogni), r, '1' if (i // per_pagina) % 3 else '2', 'A' if (i // per_pagina) % 2 else 'B', 'H'))
    return out


def falso_manoscritto(seme, n_righe=5000, lunghezze=None):
    """Mondo 'sacco con bordi': interne indipendenti, prima e ultima parola da vocabolari di bordo."""
    m = Mondo(seme)
    lung = lunghezze or SD.lunghezze_sintetiche()
    rnd = random.Random(seme + 1)
    righe = []
    for i in range(n_righe):
        n = lung[rnd.randrange(len(lung))]
        if n < 3:
            righe.append(m.parole(n))
        else:
            righe.append([m.bordo(True)] + m.parole(n - 2) + [m.bordo(False)])
    return _linee(righe)


def memoria_corta(seme, n_righe=5000, lunghezze=None):
    """Positivo 1: parole indipendenti; ognuna, con probabilita' 0,03, e' la copia di una delle (fino a 3) precedenti della riga."""
    m = Mondo(seme)
    lung = lunghezze or SD.lunghezze_sintetiche()
    rnd = random.Random(seme + 2)
    righe = []
    for i in range(n_righe):
        n = lung[rnd.randrange(len(lung))]
        base = m.parole(n)
        r = []
        for k in range(n):
            if k and rnd.random() < P_COPIA:
                r.append(r[k - rnd.randint(1, min(K_COPIA, k))])
            else:
                r.append(base[k])
        righe.append(r)
    return _linee(righe)


def rimescola_interne(linee, seme, tolti=1):
    """Le parole interne di ogni riga (tolte `tolti` per lato) rimescolate dentro la riga; i bordi stanno fermi."""
    rnd = random.Random(seme)
    out = []
    for l in linee:
        ws = list(l.parole)
        if len(ws) - 2 * tolti >= 2:
            mid = ws[tolti:len(ws) - tolti]
            rnd.shuffle(mid)
            ws = ws[:tolti] + mid + ws[len(ws) - tolti:]
        out.append(l._replace(parole=ws))
    return out


def unita_sintetica(pagina):
    return ('s', int(pagina[1:]) // 2)


# --------------------------------------------------------------------------- misura di un mondo
def misura_linee(linee, unita_fn, tolti, boot, seme):
    righe = [l.parole for l in linee]
    unita = [unita_fn(l.pagina) for l in linee]
    ris, _ = SM.misura_righe(righe, unita, tolti, boot, seme)
    return ris


# --------------------------------------------------------------------------- soglie dei controlli (da preregistrazioni/ia46.md)
S_POS1_C, S_POS1_SEMI = 0.25, 9            # C >= +0,25 con intervallo sopra 0 in almeno 9 semi su 10
S_POS2_OE, S_POS2_HI = 0.6, 0.8            # Vulgata: O/E(1) <= 0,6 con estremo alto sotto 0,8
S_NEG1_BANDA = (0.95, 1.05)
S_NEG1_SEMI_LETTERA = 19                   # alla lettera del mandato: 19 semi su 20, ogni d nella banda e C che contiene 0
S_NEG1_SEMI_C = 17                         # versione calibrata: media dei semi per ogni d nella banda; C che contiene 0 in almeno 17 semi su 20
S_NEG2_RAPPORTO, S_NEG2_VALUTABILI = 0.5, 15   # calo (7-10 su 1-4): mediana dei semi sotto 0,5, con almeno 15 semi valutabili su 20


def pos1_passa(r):
    c = r['identica']['C']
    return c['v'] is not None and c['v'] >= S_POS1_C and c['lo'] is not None and c['lo'] > 0


def pos2_passa(r):
    x = r['identica']['d1']
    return x['v'] is not None and x['v'] <= S_POS2_OE and x['hi'] is not None and x['hi'] < S_POS2_HI


def neg1_seme(r):
    """Per un seme: (tutte le d nella banda, C contiene 0, O/E per d)."""
    oe = [r['identica']['d%d' % d]['v'] for d in range(1, 7)]
    banda = all(v is not None and S_NEG1_BANDA[0] <= v <= S_NEG1_BANDA[1] for v in oe)
    c = r['identica']['C']
    c0 = c['lo'] is not None and c['lo'] <= 0 <= c['hi']
    return banda, c0, oe


def valuta_neg1(per_seme):
    """per_seme: lista di risultati (uno per seme). Criterio alla lettera e criterio calibrato (preregistrazioni/ia46.md)."""
    n = len(per_seme)
    ris = [neg1_seme(r) for r in per_seme]
    oe = np.array([x[2] for x in ris], dtype=float)
    medie = {('d%d' % d): float(np.nanmean(oe[:, d - 1])) for d in range(1, 7)}
    n_banda = sum(1 for b, c, _ in ris if b)
    n_c0 = sum(1 for b, c, _ in ris if c)
    n_lettera = sum(1 for b, c, _ in ris if b and c)
    lettera = n_lettera >= S_NEG1_SEMI_LETTERA * n // 20
    calibrato = (all(S_NEG1_BANDA[0] <= v <= S_NEG1_BANDA[1] for v in medie.values())
                 and n_c0 >= S_NEG1_SEMI_C * n // 20)
    return {'semi': n, 'semi_banda_ogni_d': n_banda, 'semi_C_contiene_0': n_c0, 'semi_alla_lettera': n_lettera,
            'media_OE_per_d': medie, 'passa_alla_lettera': bool(lettera), 'passa_calibrato': bool(calibrato)}
