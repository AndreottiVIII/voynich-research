# -*- coding: utf-8 -*-
"""IA48, parte A: gli inizi di righe consecutive hanno "passaggi preferiti e asimmetrici" (e84) anche con un nullo che conserva
l'arco del paragrafo (distanza dall'inizio e dalla fine)?

Unita': righe di paragrafo dalla seconda in poi, paragrafi di almeno 4 righe. Classe = famiglia del primo segno (e96) oppure,
come controllo del metro, il primo segno come nell'e84. Le due statistiche sono quelle dell'e84 (struttura = informazione mutua
fuori dalla diagonale; asimmetria = statistica di Bowker). Tre nulli, tutti permutazioni delle classi d'inizio fra righe:
  vecchio  dentro lo stesso paragrafo (e3a33: l'ordine delle righe rimescolato);
  arco     dentro la stessa cella (sezione x lingua x distanza dall'inizio 2/3/4+ x distanza dalla fine ultima/penultima/prima
           ancora), fra paragrafi diversi: conserva l'arco, rompe il legame fra una riga e la successiva;
  largo    come arco ma senza sezione e lingua (solo descrittivo).
Modello a due pezzi "arco + evitamento": la classe si pesca dalla distribuzione della cella e, se e' uguale a quella sopra, si
ripesca (una volta) con probabilita' a. Con `gamma` > 0 si aggiunge una catena a senso unico (controllo positivo).
"""
import math
from collections import OrderedDict

import numpy as np

import margine_dati as MD

MIN_RIGHE = 4
LAMBDA = 5.0     # peso (in righe) della distribuzione piu' larga nella distribuzione di una cella piccola


class Unita:
    """Le righe dell'unita' (in ordine di paragrafo e di riga) e le coppie di righe consecutive."""
    pass


def unita(pars, schema='famiglie'):
    u = Unita()
    cls, primo, par_id, jj, dd, ee, pag, sez, ling = [], [], [], [], [], [], [], [], []
    pagine = {}
    for k, p in enumerate(pars):
        n = len(p.righe)
        if n < MIN_RIGHE:
            continue
        pi = pagine.setdefault(p.pagina, len(pagine))
        for j in range(2, n + 1):
            w = p.righe[j - 1][0]
            primo.append('' if w == MD.SPORCA else w[0])
            cls.append(MD.classe_famiglia(w))
            par_id.append(k)
            jj.append(j)
            dd.append(min(j, 4))
            ee.append(min(n - j, 2))
            pag.append(pi)
            sez.append(p.sezione)
            ling.append(p.lingua)
    u.primo = np.array(primo, dtype=object)
    if schema == 'segno':
        nomi = sorted({x for x in primo if x})
        idx = {x: i for i, x in enumerate(nomi)}
        u.cls = np.array([idx[x] if x else -1 for x in primo], dtype=np.int64)
        u.nomi = nomi
    else:
        u.cls = np.array(cls, dtype=np.int64)
        u.nomi = list(MD.CLASSI)
    u.K = len(u.nomi)
    u.par = np.array(par_id, dtype=np.int64)
    u.j = np.array(jj, dtype=np.int64)
    u.d = np.array(dd, dtype=np.int64)
    u.e = np.array(ee, dtype=np.int64)
    u.pag = np.array(pag, dtype=np.int64)
    u.n_pagine = len(pagine)
    u.n = len(u.cls)
    chiavi = {}
    u.cella = np.array([chiavi.setdefault((s, l, d, e), len(chiavi)) for s, l, d, e in zip(sez, ling, dd, ee)], dtype=np.int64)
    u.larga = np.array([d * 3 + e for d, e in zip(dd, ee)], dtype=np.int64)
    # coppie di righe consecutive (j, j+1) nello stesso paragrafo, tutte e due con la classe valida
    ia, ib = [], []
    for i in range(u.n - 1):
        if u.par[i] == u.par[i + 1] and u.cls[i] >= 0 and u.cls[i + 1] >= 0:
            ia.append(i)
            ib.append(i + 1)
    u.ia, u.ib = np.array(ia, dtype=np.int64), np.array(ib, dtype=np.int64)
    u.gruppi = {'vecchio': u.par, 'arco': u.cella, 'largo': u.larga}
    return u


def conteggi_celle(u):
    """Righe valide per cella dell'arco: (celle, righe, quota di righe in celle con meno di 10 righe, mediana)."""
    v = u.cls >= 0
    c = np.bincount(u.cella[v], minlength=u.cella.max() + 1)
    c = c[c > 0]
    return OrderedDict([('righe_valide', int(v.sum())), ('righe_unita', int(u.n)), ('celle', int(len(c))), ('coppie', int(len(u.ia))),
                        ('quota_righe_in_celle_sotto_10', float(c[c < 10].sum() / c.sum())), ('mediana_righe_per_cella', float(np.median(c))),
                        ('paragrafi', int(len(set(u.par.tolist()))))])


# ------------------------------------------------------------------------------------------------------ le due statistiche
def stat(cls, ia, ib, K):
    """(struttura, asimmetria, stessa): come e84_sequenza_inizi.statistiche, con i conteggi in numpy."""
    C = np.bincount(cls[ia] * K + cls[ib], minlength=K * K).reshape(K, K).astype(float)
    stessa = float(np.trace(C) / C.sum())
    F = C.copy()
    np.fill_diagonal(F, 0.0)
    N = F.sum()
    px, py = F.sum(1), F.sum(0)
    nz = F > 0
    mi = float((F[nz] / N * np.log2(F[nz] * N / np.outer(px, py)[nz])).sum()) if N > 0 else 0.0
    S = C + C.T
    iu = np.triu_indices(K, 1)
    s, dif = S[iu], (C - C.T)[iu]
    m = s > 0
    bow = float((dif[m] ** 2 / s[m]).sum())
    return mi, bow, stessa


def prepara_perm(cls, gruppo):
    """Le righe con classe non valida stanno ognuna da sola (non si muovono)."""
    g = np.where(cls >= 0, gruppo, gruppo.max() + 1 + np.arange(len(cls)))
    o0 = np.argsort(g, kind='stable')
    return o0, g[o0]


def permuta(cls, prep, rng):
    o0, gs = prep
    o1 = np.lexsort((rng.random(len(cls)), gs))
    nuova = np.empty_like(cls)
    nuova[o0] = cls[o0][o1]
    return nuova


def nullo(cls, ia, ib, K, prep, perms, rng):
    out = np.empty((perms, 3))
    for t in range(perms):
        out[t] = stat(permuta(cls, prep, rng), ia, ib, K)
    return out


def z_di(valore, nul):
    s = nul.std()
    return float((valore - nul.mean()) / s) if s > 0 else 0.0


def misura(u, perms, rng, casi=('vecchio', 'arco', 'largo')):
    """Struttura e asimmetria reali, e per ogni caso nullo: media, z; piu' S = stessa riga / attesa."""
    oss = stat(u.cls, u.ia, u.ib, u.K)
    out = OrderedDict([('coppie', int(len(u.ia))), ('osservato', OrderedDict(struttura=oss[0], asimmetria=oss[1], quota_stessa=oss[2]))])
    for caso in casi:
        nul = nullo(u.cls, u.ia, u.ib, u.K, prepara_perm(u.cls, u.gruppi[caso]), perms, rng)
        out[caso] = OrderedDict([('struttura', OrderedDict(nullo=float(nul[:, 0].mean()), z=z_di(oss[0], nul[:, 0]))),
                                 ('asimmetria', OrderedDict(nullo=float(nul[:, 1].mean()), z=z_di(oss[1], nul[:, 1]))),
                                 ('S', float(oss[2] / nul[:, 2].mean())), ('z_stessa', z_di(oss[2], nul[:, 2]))])
    return out


# ------------------------------------------------------------------------------------------------------ descrittivo
def quote_per_cella(u, rng, boot=1000):
    """Quota di qo- e di ch- (primo segno) all'inizio riga per cella (distanza dall'inizio x dalla fine), con intervallo 95%
    ricampionando le pagine. Piu' le differenze 'ultima' e 'penultima' contro 'prima ancora' (solo righe dalla terza)."""
    v = u.cls >= 0
    etichette_d = {2: 'riga 2', 3: 'riga 3', 4: 'riga 4 o piu'}
    etichette_e = {0: 'ultima', 1: 'penultima', 2: 'prima ancora'}
    metriche = OrderedDict([('qo', lambda: u.primo == 'q'), ('ch', lambda: u.primo == 'ch'), ('o', lambda: u.primo == 'o'),
                            ('d r s', lambda: np.isin(u.primo, ['d', 'r', 's']))])
    celle = [(d, e) for d in (2, 3, 4) for e in (0, 1, 2) if ((u.d == d) & (u.e == e) & v).any()]
    ind = np.full((u.n_pagine, len(celle), 1 + len(metriche)), 0.0)
    for c, (d, e) in enumerate(celle):
        m = (u.d == d) & (u.e == e) & v
        ind[:, c, 0] = np.bincount(u.pag[m], minlength=u.n_pagine)
        for k, f in enumerate(metriche.values()):
            ind[:, c, 1 + k] = np.bincount(u.pag[m & f()], minlength=u.n_pagine)
    # contrasti: ultima / penultima contro prima ancora, righe dalla terza in poi
    def ind_gruppo(m):
        r = np.zeros((u.n_pagine, 1 + len(metriche)))
        r[:, 0] = np.bincount(u.pag[m & v], minlength=u.n_pagine)
        for k, f in enumerate(metriche.values()):
            r[:, 1 + k] = np.bincount(u.pag[m & v & f()], minlength=u.n_pagine)
        return r
    gr = OrderedDict([('ultima (dalla 3a)', ind_gruppo((u.e == 0) & (u.d >= 3))), ('penultima (dalla 3a)', ind_gruppo((u.e == 1) & (u.d >= 3))),
                      ('prima ancora (dalla 3a)', ind_gruppo((u.e == 2) & (u.d >= 3))), ('seconda riga', ind_gruppo(u.d == 2)),
                      ('riga 3 e oltre, tutte', ind_gruppo(u.d >= 3))])
    idx = [rng.integers(0, u.n_pagine, u.n_pagine) for _ in range(boot)]

    def quote(a, k):
        s = a.sum(0)
        return s[1 + k] / s[0] if s[0] else float('nan')

    def con_ic(f):
        v0 = f(None)
        b = np.array([f(i) for i in idx])
        return OrderedDict([('valore', float(v0)), ('IC95', [float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))])])
    out = OrderedDict()
    cel = OrderedDict()
    for c, (d, e) in enumerate(celle):
        riga = OrderedDict([('righe', int(ind[:, c, 0].sum()))])
        for k, nome in enumerate(metriche):
            riga[nome] = con_ic(lambda i, c=c, k=k: quote(ind[:, c] if i is None else ind[i, c], k))
        cel['%s, %s' % (etichette_d[d], etichette_e[e])] = riga
    out['celle'] = cel
    grp = OrderedDict()
    for nome, a in gr.items():
        riga = OrderedDict([('righe', int(a[:, 0].sum()))])
        for k, m in enumerate(metriche):
            riga[m] = con_ic(lambda i, a=a, k=k: quote(a if i is None else a[i], k))
        grp[nome] = riga
    out['gruppi'] = grp
    dif = OrderedDict()
    for fine in ('ultima (dalla 3a)', 'penultima (dalla 3a)'):
        for k, m in enumerate(metriche):
            dif['%s - prima ancora, quota %s' % (fine, m)] = con_ic(
                lambda i, fine=fine, k=k: quote(gr[fine] if i is None else gr[fine][i], k) - quote(gr['prima ancora (dalla 3a)'] if i is None else gr['prima ancora (dalla 3a)'][i], k))
    out['differenze'] = dif
    return out


# ------------------------------------------------------------------------------------------------------ il modello a due pezzi
class Modello:
    pass


def adatta(u, lam=LAMBDA):
    """Distribuzione delle classi per cella dell'arco (con le distribuzioni piu' larghe come rete di sicurezza) e probabilita'
    a di ripescare quando la classe e' uguale a quella sopra, stimata in modo che le coppie uguali attese siano quelle viste."""
    K = u.K
    v = u.cls >= 0
    glob = np.bincount(u.cls[v], minlength=K) + 0.5
    glob = glob / glob.sum()
    P_larga = {}
    for g in np.unique(u.larga):
        c = np.bincount(u.cls[v & (u.larga == g)], minlength=K) + 2.0 * glob
        P_larga[g] = c / c.sum()
    ncell = u.cella.max() + 1
    P = np.empty((ncell, K))
    cella_larga = np.zeros(ncell, dtype=np.int64)
    for c in range(ncell):
        m = u.cella == c
        cella_larga[c] = u.larga[m][0]
        cnt = np.bincount(u.cls[m & v], minlength=K)
        P[c] = (cnt + lam * P_larga[cella_larga[c]]) / (cnt.sum() + lam)
    pb = P[u.cella[u.ib], u.cls[u.ia]]
    n_uguali = float((u.cls[u.ia] == u.cls[u.ib]).sum())
    den = float((pb * (1 - pb)).sum())
    a = float(np.clip((pb.sum() - n_uguali) / den, 0.0, 1.0)) if den > 0 else 0.0
    m = Modello()
    m.P, m.a, m.K = P, a, K
    m.cum = np.cumsum(P, axis=1)
    # successore per la catena a senso unico: ciclo sulle sei famiglie principali e ciclo sulle altre tre
    ordine = ['qo', 'B', 'o', 'D', 'G', 'y', 'a', 'l', 'altro']
    succ = np.zeros(K, dtype=np.int64)
    if K == len(MD.CLASSI):
        cicli = [ordine[:6], ordine[6:]]
        for ciclo in cicli:
            for i, x in enumerate(ciclo):
                succ[MD.INDICE[x]] = MD.INDICE[ciclo[(i + 1) % len(ciclo)]]
    else:
        succ = (np.arange(K) + 1) % K
    m.succ = succ
    m.S_attesa = float((pb * (1 - a * (1 - pb))).sum() / len(u.ia))
    m.S_vista = float(n_uguali / len(u.ia))
    return m


def genera(u, m, M, rng, gamma=0.0, a=None):
    """M colonne finte (matrice M x n) con le stesse righe, paragrafi e celle del testo. gamma: probabilita' di prendere il
    'successore' della classe sopra (catena a senso unico)."""
    a = m.a if a is None else a
    out = np.empty((M, u.n), dtype=np.int64)
    for i in range(u.n):
        nuovo_par = i == 0 or u.par[i] != u.par[i - 1]
        x = (rng.random(M)[:, None] > m.cum[u.cella[i]][None, :]).sum(1)
        x = np.minimum(x, m.K - 1)
        if not nuovo_par:
            prev = out[:, i - 1]
            uguali = (x == prev) & (rng.random(M) < a)
            if uguali.any():
                y = (rng.random(M)[:, None] > m.cum[u.cella[i]][None, :]).sum(1)
                x = np.where(uguali, np.minimum(y, m.K - 1), x)
            if gamma > 0:
                cat = rng.random(M) < gamma
                x = np.where(cat, m.succ[prev], x)
        out[:, i] = x
    return out


def misura_colonna(u, cls, perms, rng, casi=('arco', 'vecchio')):
    """Su una colonna finta: z per struttura e asimmetria con i casi indicati (le righe non valide del testo restano fuori dalle
    coppie, che sono quelle del testo)."""
    oss = stat(cls, u.ia, u.ib, u.K)
    out = OrderedDict([('osservato', oss)])
    for caso in casi:
        nul = nullo(cls, u.ia, u.ib, u.K, prepara_perm(np.where(u.cls >= 0, cls, -1), u.gruppi[caso]), perms, rng)
        out[caso] = OrderedDict(z_struttura=z_di(oss[0], nul[:, 0]), z_asimmetria=z_di(oss[1], nul[:, 1]), nullo=[float(nul[:, 0].mean()), float(nul[:, 1].mean())])
    return out
