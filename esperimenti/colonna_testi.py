# -*- coding: utf-8 -*-
"""IA61 (ia61): i testi della prova della colonna: le otto tavole di ia58 e ia59 (righe vere), la struttura di righe e paragrafi del manoscritto
(solo lunghezze), i testi a sacco e la costruzione del testo con righe di tavola piantate.

Le tavole sono ricostruzioni o viste di tavole vere gia' in cache (Project Gutenberg n. 29622: nessun download). Niente testo di fonti in uscita.
"""
import json
import os
import sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import colonna_misura as CM  # noqa: E402

RIF_E3A29 = os.path.join(RADICE, 'risultati', 'e3a29_colonne_interne.json')
BLOCCO = 25                                              # righe consecutive per blocco di tavola piantata

# nome -> origine
TAVOLE = OrderedDict([
    ('E1 tavola pasquale con l\'epatta classica', 'calcolata'),
    ('C2 calendario perpetuo a 12 mesi', 'calcolata'),
    ('N1 tavola pasquale, sole colonne di numeri', 'calcolata'),
    ('M1 moti medi di sole e luna, un anno per riga', 'calcolata'),
    ('V-F feste mobili 1912-1961', 'vera'),
    ('V-L tavola delle letture', 'vera'),
    ('V-K calendario 1912 (numeri e lettere)', 'vera'),
    ('F-N feste mobili 1912-1961, soli numeri', 'vera'),
])

_MEM = {}


def tavola(nome):
    """Le righe della tavola (liste di parole = tuple di segni)."""
    if nome not in _MEM:
        import tavole_costruzione as TC
        import tavole_fonti as TF
        import tavole2_costruzione as T2C
        import tavole2_fonti as T2F
        TC.imposta_sottrattivo(False)
        if nome.startswith('E1'):
            t = T2C.tavola_pasquale2('E1')
        elif nome.startswith('C2'):
            t = TC.calendario_perpetuo()
        elif nome.startswith('N1'):
            t = T2C.tavola_pasquale2('N1')
        elif nome.startswith('M1'):
            t = T2C.moti_medi_anni()
        elif nome.startswith('V-F'):
            t = TF.feste_mobili()
        elif nome.startswith('V-L'):
            t = TF.letture()
        elif nome.startswith('V-K'):
            t = TF.calendario(con_testo=False)
        elif nome.startswith('F-N'):
            t = T2F.feste_mobili_numeri()
        else:
            raise KeyError(nome)
        _MEM[nome] = [list(r) for r in t]
    return _MEM[nome]


def sigla(nome):
    """Il nome breve di una tavola (E1, C2, N1, M1, V-F, V-L, V-K, F-N)."""
    return nome.split()[0]


def paragrafi_tavola(nome):
    """Una tavola e' un paragrafo solo."""
    return [tavola(nome)]


def forma(nome):
    t = tavola(nome)
    lung = [len(r) for r in t]
    return OrderedDict([('righe', len(t)), ('caselle', int(sum(lung))), ('caselle_distinte', len({w for r in t for w in r})),
                        ('righe_con_almeno_5_caselle', int(sum(1 for n in lung if n >= CM.MIN_PAROLE))), ('coppie', CM.paia(lung))])


# --------------------------------------------------------------------------- struttura del manoscritto (solo lunghezze)
def struttura_sintetica():
    """Per le prove: paragrafi di 3-14 righe con lunghezze inventate (da 2 a 17 parole), circa 2.200 coppie. Nessun dato del manoscritto."""
    import random
    r = random.Random(6101)
    out, tot = [], 0
    while tot < 2200:
        n = r.randint(3, 14)
        lung = [max(2, min(17, int(round(r.gauss(9.5, 3.2))))) for _ in range(n)]
        out.append(lung)
        tot += CM.paia(lung)
    return out


def struttura_voynich():
    """Le lunghezze delle righe del manoscritto, paragrafo per paragrafo (ZL): solo numeri di parole per riga."""
    import sacco_dati as SD
    out, par = [], None
    for l in SD.linee_trascrizione('ZL'):
        if (l.pagina, l.par) != par:
            out.append([])
            par = (l.pagina, l.par)
        out[-1].append(len(l.parole))
    return out


# --------------------------------------------------------------------------- testi a sacco
def tassi_voynich():
    """I due tassi attesi dell'e3a29 (media dei nulli delle quattro colonne, dal suo file): stessi primi 2 segni, parola uguale."""
    d = json.load(open(RIF_E3A29, encoding='utf-8'))['misure']
    return OrderedDict((n, float(np.mean([c['nullo'] for c in x.values()]))) for n, x in d.items())


def _pesi(n, e):
    w = 1.0 / np.arange(1, n + 1) ** e
    return w / w.sum()


def _esponente(n, bersaglio):
    """Esponente di Zipf per cui la somma dei quadrati delle probabilita' (la probabilita' che due parole a caso siano uguali) vale `bersaglio`."""
    lo, hi = 0.0, 8.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if (_pesi(n, mid) ** 2).sum() < bersaglio:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


class SaccoZipf:
    """Parole a caso, indipendenti: C classi di inizio (due segni) a Zipf e T code a Zipf dentro la classe, con i due tassi di coincidenza dati."""
    nome = 'zipf'

    def __init__(self, tasso_2, tasso_parola, C=400, T=300):
        self.C, self.T = C, T
        self.q = _pesi(C, _esponente(C, tasso_2))
        self.r = _pesi(T, _esponente(T, tasso_parola / tasso_2))
        self.tassi = OrderedDict([('stessi primi 2 segni', float((self.q ** 2).sum())), ('parola uguale', float((self.q ** 2).sum() * (self.r ** 2).sum()))])
        self._w = {}

    def parole(self, n, rng):
        cs = rng.choice(self.C, size=n, p=self.q)
        ts = rng.choice(self.T, size=n, p=self.r)
        out = []
        for c, t in zip(cs.tolist(), ts.tolist()):
            w = self._w.get((c, t))
            if w is None:
                g1, g2 = divmod(c, 20)
                d1, resto = divmod(t, 400)
                d2, d3 = divmod(resto, 20)
                w = tuple('abcdefghijklmnopqrst'[x] for x in (g1, g2, d1, d2, d3))
                self._w[(c, t)] = w
            out.append(w)
        return out


class SaccoVulgata:
    """Le parole della Vulgata (non Voynich), estratte a caso con rimpiazzo: un sacco di latino."""
    nome = 'vulgata'

    def __init__(self):
        import sacco_dati as SD
        _, flusso = SD.carica_B(('meaningful', 'Historical - Latin - Literary - NT (Vulgate).txt'))
        self.flusso = [tuple(w) for w in flusso]
        from collections import Counter
        c2, cw = Counter(w[:2] for w in self.flusso), Counter(self.flusso)
        n = len(self.flusso)
        self.tassi = OrderedDict([('stessi primi 2 segni', sum((v / n) ** 2 for v in c2.values())), ('parola uguale', sum((v / n) ** 2 for v in cw.values()))])

    def parole(self, n, rng):
        return [self.flusso[i] for i in rng.integers(0, len(self.flusso), size=n).tolist()]


def sacco(nome):
    if nome not in _MEM:
        if nome == 'zipf':
            t = tassi_voynich()
            _MEM[nome] = SaccoZipf(t['stessi primi 2 segni'], t['parola uguale'])
        elif nome == 'vulgata':
            _MEM[nome] = SaccoVulgata()
        else:
            raise KeyError(nome)
    return _MEM[nome]


# --------------------------------------------------------------------------- il testo con righe di tavola piantate
def _prefisso(lung, bisogno):
    """Piu' piccolo numero di righe iniziali di `lung` che contiene esattamente `bisogno` coppie."""
    n = 0
    for i in range(len(lung)):
        if i >= 2 and lung[i] >= CM.MIN_PAROLE and lung[i - 1] >= CM.MIN_PAROLE:
            n += 1
            if n == bisogno:
                return i + 1
    return len(lung)


def costruisci_misto(struttura, righe_tavola, dose, sacco_, rng, blocco=BLOCCO):
    """Testo a sacco con la struttura del manoscritto (stesso numero di coppie N0), in cui una quota `dose` delle coppie e' di righe di tavola
    (blocchi di `blocco` righe consecutive prese a caso nella tavola, ognuno un paragrafo). Ritorna (paragrafi, coppie_piantate) o None se la
    tavola non ha coppie."""
    N0 = sum(CM.paia(p) for p in struttura)
    n_t = int(round(dose * N0))
    paragrafi, tot = [], 0
    if n_t > 0:
        L = min(blocco, len(righe_tavola))
        falliti = 0
        while tot < n_t:
            inizio = int(rng.integers(0, len(righe_tavola) - L + 1))
            b = righe_tavola[inizio:inizio + L]
            lung = [len(r) for r in b]
            p = CM.paia(lung)
            if p == 0:
                falliti += 1
                if falliti > 40:
                    return None
                continue
            if tot + p > n_t:
                b = b[:_prefisso(lung, n_t - tot)]
                p = n_t - tot
            paragrafi.append([list(r) for r in b])
            tot += p
    bersaglio, tb, scelti = N0 - n_t, 0, []
    for ix in rng.permutation(len(struttura)).tolist():
        if tb >= bersaglio:
            break
        lung = struttura[ix]
        p = CM.paia(lung)
        if p == 0:
            continue
        if tb + p <= bersaglio:
            scelti.append(lung)
            tb += p
        else:
            scelti.append(lung[:_prefisso(lung, bersaglio - tb)])
            tb = bersaglio
    nparole = sum(sum(l) for l in scelti)
    w = sacco_.parole(nparole, rng) if nparole else []
    k = 0
    for lung in scelti:
        par = []
        for n in lung:
            par.append(w[k:k + n])
            k += n
        paragrafi.append(par)
    return paragrafi, tot


# --------------------------------------------------------------------------- testi con senso, tagliati come il manoscritto (controllo descrittivo)
LINGUE = ('Historical - Latin - Literary - NT (Vulgate).txt', 'Historical - English - Literary - NT (KJV).txt', 'Historical - Italian - Literary - NT - Diodati.txt',
          'Historical - Sanskrit - Literary - Mahabharata.txt', "Historical - Latin - Technical - Pliny's Natural History.txt", 'Historical - German - Technical - German Herbarium.txt')


def testo_in_paragrafi(flusso, struttura):
    """Taglia un flusso di parole (nell'ordine del testo) in righe e paragrafi con la struttura data (solo lunghezze); si ferma se il flusso finisce."""
    k, out = 0, []
    for lung in struttura:
        par = []
        for n in lung:
            if k + n > len(flusso):
                return out + ([par] if par else [])
            par.append(list(flusso[k:k + n]))
            k += n
        out.append(par)
    return out
