# -*- coding: utf-8 -*-
"""IA46 (ia46): la misura "osservato / atteso esatto" della ripetizione per distanza, dentro le righe.

Una riga e' una lista di parole; una parola e' una tupla di segni. Le "parole di bordo" si tolgono PRIMA (`tolti` per lato),
poi si guardano le coppie di posti a distanza d = 1..6 dentro la riga.

Atteso ESATTO (niente simulazioni): se le n parole che restano si mettono in ordine a caso, ogni coppia ordinata di posti
diversi tiene due parole che sono una qualunque coppia ordinata di posti diversi della riga, con la stessa probabilita'. Quindi
    P_riga = (coppie ordinate di posti che soddisfano il criterio) / (n (n - 1))
    E(d)   = (n - d) * P_riga
Criteri: "identica" (stessa parola, di almeno 2 segni) e "a una modifica" (una sostituzione, un'inserzione o una cancellazione,
parole di almeno 3 segni: la stessa definizione di e3a86.una_modifica). I posti con parole troppo corte contano come posti
(la distanza e' in parole) ma non fanno mai coppia.

Niente file qui dentro e niente testo: solo funzioni su liste di tuple.
"""
import numpy as np
from collections import Counter, defaultdict

DMAX = 6
TIPI = ('identica', 'una modifica')
# gruppi di distanze (indici d-1)
GRUPPI = {'d1': [0], 'd2': [1], 'd3': [2], 'd4': [3], 'd5': [4], 'd6': [5],
          'd2-3': [1, 2], 'd4-6': [3, 4, 5], 'd1-3': [0, 1, 2], 'd1-6': [0, 1, 2, 3, 4, 5]}
MIN_INTERNE = 8


def vicini(tipi):
    """{parola: insieme delle parole del vocabolario a una modifica}, solo parole di almeno 3 segni."""
    v = {w for w in tipi if len(w) >= 3}
    nb = defaultdict(set)
    sub = defaultdict(list)
    for w in v:
        L = len(w)
        for i in range(L):
            sub[(L, i, w[:i], w[i + 1:])].append(w)
            if L >= 4:
                a = w[:i] + w[i + 1:]
                if a in v:
                    nb[a].add(w)
                    nb[w].add(a)
    for lst in sub.values():
        if len(lst) > 1:
            for a in lst:
                for b in lst:
                    if a != b:
                        nb[a].add(b)
    return nb


def interne(riga, tolti):
    """La riga senza `tolti` parole per lato (0 = tutte)."""
    return riga[tolti:len(riga) - tolti] if tolti else list(riga)


def contributi(ws, nb):
    """Matrice (5, DMAX) per una riga di n >= 2 parole: righe 0 e 1 = osservate e attese "identica", 2 e 3 = "una modifica", 4 = coppie di posti.
    Colonna d-1 = coppie di posti a distanza d."""
    n = len(ws)
    out = np.zeros((5, DMAX))
    cnt = Counter(ws)
    s_id = sum(k * (k - 1) for w, k in cnt.items() if len(w) >= 2)
    s_q = 0
    for w, k in cnt.items():
        vs = nb.get(w)
        if vs:
            for u in vs:
                if u in cnt:
                    s_q += k * cnt[u]
    den = n * (n - 1)
    for d in range(1, min(DMAX, n - 1) + 1):
        m = n - d
        out[4, d - 1] = m
        out[1, d - 1] = m * s_id / den
        out[3, d - 1] = m * s_q / den
        o_id = o_q = 0
        for i in range(m):
            a, b = ws[i], ws[i + d]
            if a == b:
                if len(a) >= 2:
                    o_id += 1
            elif len(a) >= 3 and b in nb.get(a, ()):
                o_q += 1
        out[0, d - 1] = o_id
        out[2, d - 1] = o_q
    return out


def per_unita(righe, unita, nb, tolti, tolti_scelta=1, min_interne=MIN_INTERNE):
    """righe: liste di parole; unita: un'etichetta per riga (ricampionamento per unita').
    Si tengono le righe con almeno `min_interne` parole dopo aver tolto `tolti_scelta` parole per lato; la misura usa pero'
    `tolti` per lato (0 = tutte le parole: stesse righe, parole di bordo comprese).
    Ritorna (S, nomi): S = array (unita, 4, DMAX) e il numero di righe tenute per unita'."""
    idx, nomi, righe_per = {}, [], []
    acc = []
    for r, u in zip(righe, unita):
        if len(r) - 2 * tolti_scelta < min_interne:
            continue
        ws = interne(r, tolti)
        if u not in idx:
            idx[u] = len(nomi)
            nomi.append(u)
            acc.append(np.zeros((5, DMAX)))
            righe_per.append(0)
        acc[idx[u]] += contributi(ws, nb)
        righe_per[idx[u]] += 1
    S = np.array(acc) if acc else np.zeros((0, 5, DMAX))
    return S, np.array(righe_per)


def _valori(tot, t):
    """tot (..., 4, DMAX) -> dizionario gruppo -> O/E per il tipo t (0 identica, 1 una modifica)."""
    o, e = tot[..., 2 * t, :], tot[..., 2 * t + 1, :]
    out = {}
    with np.errstate(divide='ignore', invalid='ignore'):
        for g, ds in GRUPPI.items():
            out[g] = o[..., ds].sum(-1) / e[..., ds].sum(-1)
        out['C'] = out['d1-3'] - out['d4-6']
    return out


def attesi(tot, t):
    e = tot[2 * t + 1]
    return {g: float(e[ds].sum()) for g, ds in GRUPPI.items()}


def osservati(tot, t):
    o = tot[2 * t]
    return {g: float(o[ds].sum()) for g, ds in GRUPPI.items()}


def analisi(S, boot, rng, tipi=(0, 1)):
    """Valori e intervalli al 95% (percentili) ricampionando le unita' con reinserimento.
    Ritorna {tipo: {gruppo: {'v':, 'lo':, 'hi':, 'O':, 'E':}}} piu' 'unita' e 'righe'."""
    out = {'unita': int(len(S))}
    if len(S) == 0:
        return out
    tot = S.sum(0)
    out["coppie"] = [int(x) for x in tot[4]]
    for t in tipi:
        v = _valori(tot, t)
        o, e = osservati(tot, t), attesi(tot, t)
        bs = []
        U = len(S)
        fatti = 0
        while fatti < boot:
            k = min(250, boot - fatti)
            ii = rng.integers(0, U, (k, U))
            bs.append(_valori(S[ii].sum(1), t))
            fatti += k
        out[TIPI[t]] = {}
        for g in list(GRUPPI) + ['C']:
            b = np.concatenate([x[g] for x in bs])
            b = b[np.isfinite(b)]
            ok = len(b) > boot / 2
            out[TIPI[t]][g] = {'v': _f(v[g]), 'lo': float(np.percentile(b, 2.5)) if ok else None,
                               'hi': float(np.percentile(b, 97.5)) if ok else None,
                               'O': o.get(g), 'E': e.get(g)}
    return out


def _f(x):
    x = float(x)
    return x if np.isfinite(x) else None


def misura_righe(righe, unita, tolti, boot, seed, tolti_scelta=None):
    """Tutta la misura su una lista di righe (liste di tuple) con la loro unita': vocabolario dei vicini dalle stesse righe,
    contributi, ricampionamento. `tolti` = parole tolte per lato; le righe tenute sono quelle con almeno MIN_INTERNE parole
    dopo averne tolte `tolti_scelta` (per default `tolti`, ma almeno 1: la misura con tutte le parole usa le righe da 10)."""
    if tolti_scelta is None:
        tolti_scelta = max(tolti, 1)
    nb = vicini({w for r in righe for w in r})
    S, n_righe = per_unita(righe, unita, nb, tolti, tolti_scelta)
    ris = analisi(S, boot, np.random.default_rng(seed))
    ris['righe'] = int(n_righe.sum()) if len(n_righe) else 0
    return ris, S
