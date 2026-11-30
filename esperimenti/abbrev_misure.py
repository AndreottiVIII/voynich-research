# -*- coding: utf-8 -*-
"""IA55 (ia55): le misure. Un segno sta all'inizio, in mezzo o in fondo alla parola? Quanto piu' del caso?

Si contano solo le parole di almeno 2 segni. Per ogni occorrenza di un segno in una parola di L segni:
  - classe 0 = inizio (posto 1), classe 2 = fine (posto L), classe 1 = in mezzo (tutti gli altri);
  - atteso se il segno stesse a caso nella parola: P(inizio) = P(fine) = 1/L, P(in mezzo) = (L-2)/L.
Per un segno s e una classe c:  d(s,c) = quota osservata in c - quota attesa in c  (da -1 a +1; indipendente dalla taglia).

Una "voce" e' (segno, classe attesa). La statistica della famiglia e' T = media di d sulle voci. Il termine di confronto (nullo A) e' la
"regola generale" del testo: ogni segno della famiglia e' sostituito da un segno qualunque del testo con frequenza simile (da 1/4 a 4 volte, almeno 8 segni),
tenendo la stessa classe attesa (il segno stesso fa parte dei possibili); i segni che hanno due voci (il "9" ha -us in fine e con- in principio) si sostituiscono insieme.
p = (1 + nulli >= osservato) / (n + 1). Il nullo B conta quante assegnazioni di classe (3^k) danno una T pari o maggiore: solo descrittivo.
"""
import math
from itertools import product

import numpy as np

CLASSI = ('ini', 'med', 'fin')
IC = {'ini': 0, 'med': 1, 'fin': 2}


class Profilo:
    """Conti di posizione di tutti i segni di un testo (parole di almeno 2 segni)."""

    def __init__(self, parole):
        N, E = {}, {}
        self.parole = 0
        for w in parole:
            L = len(w)
            if L < 2:
                continue
            self.parole += 1
            e = (1.0 / L, (L - 2.0) / L, 1.0 / L)
            for j, s in enumerate(w):
                c = 0 if j == 0 else (2 if j == L - 1 else 1)
                if s not in N:
                    N[s] = [0, 0, 0]
                    E[s] = [0.0, 0.0, 0.0]
                N[s][c] += 1
                x = E[s]
                x[0] += e[0]
                x[1] += e[1]
                x[2] += e[2]
        self.segni = sorted(N, key=lambda s: -sum(N[s]))
        self.N = {s: np.array(N[s], dtype=float) for s in N}
        self.E = {s: np.array(E[s], dtype=float) for s in N}
        self.n = {s: float(self.N[s].sum()) for s in N}

    def quota(self, s, c):
        return float(self.N[s][IC[c]] / self.n[s])

    def attesa(self, s, c):
        return float(self.E[s][IC[c]] / self.n[s])

    def d(self, s, c):
        return self.quota(s, c) - self.attesa(s, c)


def _pool(prof, segno, min_occ, fattore=4.0, minimo=8):
    """I segni con frequenza simile (da 1/4 a 4 volte, almeno 8 segni), COMPRESO il segno stesso (cosi' il valore osservato e' uno dei possibili:
    escluderlo gonfiava i falsi positivi al 3-7% a soglia 0,01; con il segno dentro sono sotto l'1%). Almeno `minimo` segni (i piu' vicini)."""
    cand = [s for s in prof.segni if prof.n[s] >= min_occ]
    if not cand:
        return []
    lg = math.log(prof.n[segno])
    cand.sort(key=lambda s: abs(math.log(prof.n[s]) - lg))
    dentro = [s for s in cand if abs(math.log(prof.n[s]) - lg) <= math.log(fattore)]
    return dentro if len(dentro) >= minimo else cand[:minimo]


def prova(prof, voci, rnd, n_nulla=20000, min_occ=200, con_B=True):
    """voci = [(id, segno, classe)]. Ritorna un dizionario di soli numeri.
    Una voce con segno assente o con meno di min_occ occorrenze non e' valutabile e non entra in T."""
    valide = [(i, s, c) for (i, s, c) in voci if s in prof.n and prof.n[s] >= min_occ]
    out = {'voci': {}, 'n_voci_valutabili': len(valide), 'n_voci': len(voci)}
    for (i, s, c) in voci:
        v = {'segno': s, 'classe': c, 'occorrenze': int(prof.n.get(s, 0)), 'valutabile': (i, s, c) in valide}
        if v['valutabile']:
            v.update({'quota': prof.quota(s, c), 'attesa': prof.attesa(s, c), 'd': prof.d(s, c)})
        out['voci'][i] = v
    if not valide:
        out.update({'T': None, 'p': None, 'gruppi': 0})
        return out
    gruppi = {}
    for (i, s, c) in valide:
        gruppi.setdefault(s, []).append((i, c))
    tot = float(len(valide))
    T_oss = sum(prof.d(s, c) for (_, s, c) in valide) / tot
    # nullo A
    somma = np.zeros(n_nulla)
    pool_info = {}
    for s, vs in gruppi.items():
        pool = _pool(prof, s, min_occ)
        pool_info[s] = len(pool)
        val = np.array([np.mean([prof.d(q, c) for (_, c) in vs]) for q in pool])
        idx = rnd.integers(0, len(pool), n_nulla)
        somma += (len(vs) / tot) * val[idx]
        for (i, c) in vs:
            dp = np.array([prof.d(q, c) for q in pool])
            out['voci'][i]['p_voce'] = float((dp >= prof.d(s, c) - 1e-12).sum() / len(pool))
            out['voci'][i]['pool'] = len(pool)
            tutti = np.array([prof.d(q, c) for q in prof.segni if prof.n[q] >= min_occ])
            out['voci'][i]['rango_tutti'] = float((tutti >= prof.d(s, c) - 1e-12).sum() / len(tutti))
    out['T'] = T_oss
    out['p'] = float((1 + (somma >= T_oss - 1e-12).sum()) / (n_nulla + 1))
    out['nullo_media'] = float(somma.mean())
    out['nullo_dev'] = float(somma.std())
    out['gruppi'] = len(gruppi)
    # nullo B: tutte le assegnazioni di classe alle voci valutabili (segni fissi)
    if con_B and len(valide) <= 8:
        base = [[prof.d(s, c) for c in CLASSI] for (_, s, _) in valide]
        ge = 0
        for ass in product(range(3), repeat=len(valide)):
            if sum(base[k][a] for k, a in enumerate(ass)) / tot >= T_oss - 1e-12:
                ge += 1
        out['p_B'] = ge / float(3 ** len(valide))
    return out


def senza_gruppo(prof, voci, segno, rnd, n_nulla=20000, min_occ=200):
    """La stessa prova senza le voci di un segno (per dire se regge solo grazie a quello)."""
    return prova(prof, [v for v in voci if v[1] != segno], rnd, n_nulla, min_occ, con_B=False)


def holm(ps, alfa=0.05):
    """ps = {id: p}. Ritorna {id: bool} (Holm-Bonferroni)."""
    ordine = sorted(ps, key=lambda k: ps[k])
    m = len(ordine)
    out = {k: False for k in ps}
    for r, k in enumerate(ordine):
        if ps[k] <= alfa / (m - r):
            out[k] = True
        else:
            break
    return out
