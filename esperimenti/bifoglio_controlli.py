# -*- coding: utf-8 -*-
"""IA60: libri di prova (nessun testo del Voynich) con la deriva del vocabolario piantata lungo uno dei tre ordini di scrittura.

Forma del libro = fascicoli e bifogli come nel Voynich (si prende dalle intestazioni e dalle lunghezze delle pagine: solo numeri).
Libro di prova: il vocabolario (V parole, pesi alla Zipf) deriva lungo il tempo con una passeggiata a caso sui logaritmi dei pesi, passo `delta`
per "posto di pagina". Le pagine hanno la lunghezza della forma e parole estratte dai pesi del loro istante. Gli istanti dipendono dall'ordine:
  fila       ogni bifoglio e' un blocco di 4 istanti consecutivi, nell'ordine pagina 1-2-3-4; i bifogli stanno sul percorso in ordine casuale
             (come nel Voynich l'ordine di rilegatura non e' l'ordine del testo, e150);
  lato       ogni bifoglio e' scritto a due riprese, una faccia del foglio aperto (le due pagine interne 2 e 3, oppure le due esterne 1 e 4) e
             dopo `gap` istanti l'altra; quale lato per primo e l'ordine delle due pagine di un lato sono a caso;
  annidato   il fascicolo e' scritto di seguito gia' piegato e annidato: foglio dopo foglio (recto e verso di seguito), i due fogli di un
             bifoglio stanno a d + 1 fogli di distanza; i fascicoli stanno sul percorso in ordine casuale.
"""
import os
import sys
import time
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import bifoglio_misure as BM                  # noqa: E402
import numpy as np                            # noqa: E402

ORDINI = ('fila', 'lato', 'annidato')
NOMI_ORDINE = {'fila': 'in fila', 'lato': 'un lato alla volta', 'annidato': 'annidato'}
V_PROVA = 1000
GAP_LATO = 4
G_POSITIVO = 0.90         # quota di libri in cui il verdetto e' l'ordine piantato
G_NEGATIVO = 0.05         # quota massima di verdetti diversi da "nessun ordine distinguibile" nei libri senza ordine
DELTA_MIN, DELTA_MAX = 0.01, 0.50     # oltre 0,5 il metodo non guadagna potenza (la somiglianza satura)


def forma_standard(seme=60):
    """Forma sintetica di riserva per le prove: 13 fascicoli, 8 con 4 bifogli (dentro-fuori d = 6, 4, 2, 0), uno da 10, uno da 12 e piccoli.
    Solo per le prove del codice e per i confronti di potenza; la corsa vera usa la forma del Voynich."""
    rng = np.random.default_rng(seme)
    forma = []
    for iq, nf in enumerate([8, 8, 8, 8, 8, 8, 8, 10, 12, 4, 4, 4, 2]):
        for k in range(nf // 2):
            forma.append(dict(nome='q%d_%d' % (iq, k), q='Q%d' % iq, qpos=k, d=nf - 2 * k - 2, nfogli=nf,
                              lens=[int(x) for x in rng.integers(90, 260, 4)]))
    return forma


def libro_prova(forma, ordine, delta, seme, V=V_PROVA, gap=GAP_LATO, lw0=None):
    """Libro nel formato di bifoglio_misure con le pagine di numeri. lw0: logaritmi dei pesi di partenza (nella corsa vera, le frequenze
    dei tipi di parola del Voynich, cosi' la somiglianza di base dei libri di prova e' quella del libro); se None, Zipf con V parole."""
    rng = np.random.default_rng(seme)
    nb = len(forma)
    tempi = np.zeros((nb, 4), dtype=np.int64)
    if ordine in ('fila', 'lato'):
        L = 4 if ordine == 'fila' else 4 + gap
        for rank, bi in enumerate(rng.permutation(nb)):
            t = rank * L
            if ordine == 'fila':
                tempi[bi] = [t, t + 1, t + 2, t + 3]
            else:
                interno, esterno = list(rng.permutation([1, 2])), list(rng.permutation([0, 3]))
                a, b = (interno, esterno) if rng.random() < 0.5 else (esterno, interno)
                tempi[bi, a[0]], tempi[bi, a[1]] = t, t + 1
                tempi[bi, b[0]], tempi[bi, b[1]] = t + 2 + gap, t + 3 + gap
        T = nb * L
    elif ordine == 'annidato':
        nf = OrderedDict()
        for b in forma:
            nf[b['q']] = b['nfogli']
        chiavi = list(nf)
        inizio, t = {}, 0
        for q in [chiavi[i] for i in rng.permutation(len(chiavi))]:
            inizio[q] = t
            t += 2 * nf[q]
        for bi, b in enumerate(forma):
            base = inizio[b['q']]
            a = base + 2 * b['qpos']
            c = base + 2 * (b['qpos'] + b['d'] + 1)
            tempi[bi] = [a, a + 1, c, c + 1]
        T = t
    else:
        raise ValueError(ordine)
    if lw0 is None:
        lw0 = -np.log(np.arange(1, V + 1, dtype=float))
    V = len(lw0)
    lw = lw0[None, :] + np.cumsum(delta * rng.standard_normal((T, V)), axis=0)
    lw -= lw.max(axis=1, keepdims=True)
    P = np.exp(lw)
    P /= P.sum(axis=1, keepdims=True)
    libro = []
    for bi, b in enumerate(forma):
        pagine = [rng.choice(V, size=b['lens'][j], p=P[tempi[bi, j]]) for j in range(4)]
        libro.append(dict(nome=b['nome'], q=b['q'], qpos=b['qpos'], d=b['d'], nfogli=b['nfogli'], pagine=pagine))
    return libro


def rimescola_nel_fascicolo(libro, seme):
    """Negativo: le pagine di ogni fascicolo si rimescolano fra i suoi bifogli (stessi fascicoli, stesse pagine, nessun bifoglio)."""
    rng = np.random.default_rng(seme)
    per = OrderedDict()
    for i, b in enumerate(libro):
        per.setdefault(b['q'], []).append(i)
    nuovo = [dict(b) for b in libro]
    for q, idx in per.items():
        pool = [libro[i]['pagine'][j] for i in idx for j in range(4)]
        pm = rng.permutation(len(pool))
        for r, i in enumerate(idx):
            nuovo[i]['pagine'] = [pool[pm[4 * r + j]] for j in range(4)]
    return nuovo


def _id(w):
    return w


# ---------------------------------------------------------------------------------------------------------------------
# una prova (funzione di primo livello: serve alle code di processi)
def una_prova(arg):
    forma, ordine, delta, n0, seme, R, n_perm, rim, lw0 = arg
    libro = libro_prova(forma, ordine, delta, seme, lw0=lw0)
    if rim:
        libro = rimescola_nel_fascicolo(libro, seme + 5)
    prep = BM.prepara(libro, n0, _id, seme + 1, R)
    r = BM.test(prep, n_perm, seme + 2)
    return r['esito'], (r.get('statistiche') or {}).get('principali')


def valore_G(arg):
    forma, ordine, delta, n0, seme, R, lw0 = arg
    prep = BM.prepara(libro_prova(forma, ordine, delta, seme, lw0=lw0), n0, _id, seme + 1, R)
    return BM.statistica_G(prep)[0]


def calibra(forma, ordine, g_obs, n0, R, seme, mappa, lw0=None, n_libri=4, passi=8):
    """Bisezione sul passo della deriva: il libro di prova (nell'ordine dato) deve dare la stessa G del libro vero.
    Restituisce (delta, nota): nota = 'ok', 'sotto' (G vera sotto quella di DELTA_MIN) o 'sopra' (oltre DELTA_MAX)."""
    def g(delta):
        args = [(forma, ordine, delta, n0, seme + 17 * i, R, lw0) for i in range(n_libri)]
        return float(np.mean(mappa(valore_G, args)))
    lo, hi = DELTA_MIN, DELTA_MAX
    if g_obs <= g(lo):
        return lo, 'sotto'
    if g_obs >= g(hi):
        return hi, 'sopra'
    for _ in range(passi):
        mid = (lo * hi) ** 0.5                   # bisezione sulla scala logaritmica
        if g(mid) < g_obs:
            lo = mid
        else:
            hi = mid
    return (lo * hi) ** 0.5, 'ok'


def conta_verdetti(esiti):
    c = OrderedDict()
    for e in esiti:
        c[e] = c.get(e, 0) + 1
    n = len(esiti)
    return OrderedDict((k, v / n) for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def e_falso_allarme(esito):
    """Un verdetto che dice un ordine (o "misto") dove non c'e' ne'; "troppo pochi" (dopo il rimescolamento possono mancare bifogli ammessi) non lo e'."""
    return esito not in ('nessun ordine distinguibile', 'troppo pochi')


def controlli(forma, n0, deltas, n_libri, n_perm, R, mappa, seme=60, lw0=None, livelli=None, n_livello=0, avanzamento=None):
    """deltas: {ordine: delta stimato}. Per ogni ordine: n_libri libri piantati (verdetto atteso = l'ordine), gli stessi libri con le pagine
    rimescolate nel fascicolo (nessun ordine atteso); poi n_libri libri senza deriva (nessun ordine atteso).
    Cancello: ogni ordine riconosciuto in almeno G_POSITIVO dei suoi libri; falsi allarmi (e_falso_allarme) al piu' G_NEGATIVO sul totale dei
    4 * n_libri libri senza ordine (3 serie rimescolate + senza deriva: in ogni cella da sola il conteggio e' troppo piccolo per una soglia del 5%).
    livelli: lista di delta fissi (informativi, n_livello libri per cella, non entrano nel cancello), con la G media dei libri di quel livello."""
    NESSUNO = 'nessun ordine distinguibile'
    out = OrderedDict()
    pos_ok = True
    n_neg = falsi = 0
    for o in ORDINI:
        d = deltas[o]
        base = seme * 1000 + 100 * ORDINI.index(o)
        pos = mappa(una_prova, [(forma, o, d, n0, base + i, R, n_perm, False, lw0) for i in range(n_libri)])
        neg = mappa(una_prova, [(forma, o, d, n0, base + i, R, n_perm, True, lw0) for i in range(n_libri)])
        qp = sum(1 for e, _ in pos if e == NOMI_ORDINE[o]) / n_libri
        fn = sum(1 for e, _ in neg if e_falso_allarme(e))
        n_neg += n_libri
        falsi += fn
        out[o] = OrderedDict([('delta', d), ('quota_riconosciuti', qp), ('verdetti_positivi', conta_verdetti([e for e, _ in pos])),
                              ('quota_falsi_con_pagine_rimescolate', fn / n_libri), ('verdetti_rimescolati', conta_verdetti([e for e, _ in neg]))])
        pos_ok = pos_ok and qp >= G_POSITIVO
        if avanzamento:
            avanzamento(o)
    base = seme * 1000 + 900
    zero = mappa(una_prova, [(forma, 'fila', 0.0, n0, base + i, R, n_perm, False, lw0) for i in range(n_libri)])
    fz = sum(1 for e, _ in zero if e_falso_allarme(e))
    n_neg += n_libri
    falsi += fz
    out['senza_deriva'] = OrderedDict([('quota_falsi', fz / n_libri), ('verdetti', conta_verdetti([e for e, _ in zero]))])
    out['falsi_allarmi_in_tutto'] = OrderedDict([('libri_senza_ordine', n_neg), ('falsi', falsi), ('quota', falsi / n_neg)])
    ok = bool(pos_ok and falsi / n_neg <= G_NEGATIVO)
    if livelli and n_livello:
        tab = OrderedDict()
        for o in ORDINI:
            for d in livelli:
                base = seme * 1000 + 300 + 100 * ORDINI.index(o)
                r = mappa(una_prova, [(forma, o, d, n0, base + i, R, n_perm, False, lw0) for i in range(n_livello)])
                gs = mappa(valore_G, [(forma, o, d, n0, base + i, R, lw0) for i in range(min(3, n_livello))])
                tab['%s %.3f' % (o, d)] = OrderedDict([('quota_riconosciuti', sum(1 for e, _ in r if e == NOMI_ORDINE[o]) / n_livello),
                                                      ('G_media', float(np.mean(gs))),
                                                      ('verdetti', conta_verdetti([e for e, _ in r]))])
        out['livelli_fissi'] = tab
    return out, ok
