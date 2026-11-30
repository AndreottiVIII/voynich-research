# -*- coding: utf-8 -*-
"""IA48, parte B: la scelta qo-/o- (davanti a una gallows) sul margine sinistro alterna fra righe consecutive?

Misura: il K corretto dell'e3c57 (accordo oltre l'atteso della stessa parola con la scelta coperta, della pagina e della
posizione nella riga; nullo che rimescola le scelte fra occorrenze della stessa parola, nella stessa mano e fascia di posizione).
Riusa e3c33.preparazione, e3c68.attese, e3c48 (idea del nullo), e3c57 (fasce) e e3a86.una_modifica; qui cambia solo quali coppie si
sommano:
  0  prime parole di righe consecutive (righe del paragrafo dalla seconda, paragrafi di almeno 4 righe);
  1  seconde parole di righe consecutive;
  2  parole interne (dalla 3a alla penultima) di righe consecutive alla stessa posizione relativa (|i/(n-1) - i'/(n'-1)| <= 0,10);
  3  descrittivo: parole interne (dalla 2a alla penultima) di righe consecutive, tutte le posizioni (l'e3c74 diede +0,05);
  4  descrittivo: stessa riga, a 2 o 3 parole di distanza (lo "stato breve").
Gli atteso e il nullo usano TUTTE le parole qo-/o- del testo (anche fuori dall'unita'), come l'e3c74.
"""
import os, sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import e380_sandhi as e380
import e3a86_ripetizioni_riga as e3a86
import e3c33_riga_o_memoria as e3c33
import e3c68_segno_che_azzera as e3c68
import margine_dati as MD
import margine_arco as MA

GRUPPI = ('prime parole', 'seconde parole', 'parole interne, stessa posizione relativa', 'interne, tutte le posizioni (descrittivo)',
          'stessa riga, 2-3 parole (descrittivo)')
MIN_COPPIE_MARGINE = 100
MIN_COPPIE_SECONDE = 30
TOL_REL = 0.10


def fascia(segni):
    """Come e3c57: fasce sui segni prima della parola."""
    return min(max(segni - 1, 0) // 10, 4)


class Gettoni:
    pass


def gettoni(pars):
    """Tutte le parole qo-/o- + gallows del corpus, con la posizione. Solo pagine con la mano nota (come e3c74)."""
    tok, par, jj, nl, nw, ii, rid = [], [], [], [], [], [], []
    pagine = {}
    r_id = 0
    for k, p in enumerate(pars):
        if p.mano == '?':
            continue
        pg = pagine.setdefault(p.pagina, len(pagine))
        n = len(p.righe)
        for j, riga in enumerate(p.righe, 1):
            r_id += 1
            prima = 0
            for i, w in enumerate(riga):
                x = e380.ini_qo(w) if w != MD.SPORCA else None
                if x:
                    tok.append((pg, p.mano, r_id, i, prima, 'qo/o', 1 if x[1] == 'qo' else 0, ('Q',) + tuple(x[0])))
                    par.append(k)
                    jj.append(j)
                    nl.append(n)
                    nw.append(len(riga))
                    ii.append(i)
                    rid.append(r_id)
                prima += len(w)
    g = Gettoni()
    g.tok = tok
    g.n_p = len(pagine)
    g.par, g.j, g.nl, g.nw, g.i, g.rid = (np.array(a, dtype=np.int64) for a in (par, jj, nl, nw, ii, rid))
    g.v = np.array([t[6] for t in tok], dtype=np.int64)
    g.pagina = np.array([t[0] for t in tok], dtype=np.int64)
    # gruppo del nullo: (mano, classe, parola coperta, fascia di posizione) come la variante P dell'e3c57
    chiavi = {}
    g.gruppo = np.array([chiavi.setdefault((t[1], t[5], t[7], fascia(t[4])), len(chiavi)) for t in tok], dtype=np.int64)
    g.prep = MA.prepara_perm(np.zeros(len(tok), dtype=np.int64), g.gruppo) if tok else None
    g.coppie = costruisci_coppie(g)
    return g


def costruisci_coppie(g):
    """Coppie (a, b, gruppo, pagina) e conteggi grezzi / efficaci (stessa parola coperta o a una modifica: escluse)."""
    n = len(g.tok)
    per_riga = {}
    for t in range(n):
        per_riga.setdefault(int(g.rid[t]), []).append(t)
    per_pj = {}
    for t in range(n):
        per_pj.setdefault((int(g.par[t]), int(g.j[t])), []).append(t)
    raw = [[] for _ in GRUPPI]
    for (k, j), tt in per_pj.items():
        if j < 2 or int(g.nl[tt[0]]) < MA.MIN_RIGHE:
            continue
        # stessa riga
        for a in tt:
            for b in tt:
                if 2 <= g.i[b] - g.i[a] <= 3:
                    raw[4].append((a, b))
        seguente = per_pj.get((k, j + 1))
        if not seguente:
            continue
        for a in tt:
            for b in seguente:
                ia, ib = int(g.i[a]), int(g.i[b])
                if ia == 0 and ib == 0:
                    raw[0].append((a, b))
                if ia == 1 and ib == 1:
                    raw[1].append((a, b))
                na, nb = int(g.nw[a]), int(g.nw[b])
                if 1 <= ia <= na - 2 and 1 <= ib <= nb - 2:
                    raw[3].append((a, b))
                if 2 <= ia <= na - 2 and 2 <= ib <= nb - 2 and na > 1 and nb > 1 and abs(ia / (na - 1) - ib / (nb - 1)) <= TOL_REL:
                    raw[2].append((a, b))
    eff = []
    cont = OrderedDict()
    for gi, lista in enumerate(raw):
        buone = [(a, b) for a, b in lista if g.tok[a][7] != g.tok[b][7] and not e3a86.una_modifica(g.tok[a][7], g.tok[b][7])]
        cont[GRUPPI[gi]] = OrderedDict([('coppie_grezze', len(lista)), ('coppie_efficaci', len(buone))])
        eff += [(a, b, gi, int(g.pagina[a])) for a, b in buone]
    a = np.array([x[0] for x in eff], dtype=np.int64)
    b = np.array([x[1] for x in eff], dtype=np.int64)
    gr = np.array([x[2] for x in eff], dtype=np.int64)
    pg = np.array([x[3] for x in eff], dtype=np.int64)
    return OrderedDict([('a', a), ('b', b), ('gruppo', gr), ('pagina', pg), ('conti', cont)])


def con_valori(g, v):
    """Lo stesso testo con altre scelte qo/o (per i mondi di controllo e per il nullo)."""
    h = Gettoni()
    h.__dict__.update(g.__dict__)
    h.v = np.asarray(v, dtype=np.int64)
    h.tok = [t[:6] + (int(x),) + t[7:] for t, x in zip(g.tok, h.v)]
    return h


def somme(g):
    """(pagine, gruppi, 2): somme di (accordo - atteso) e di (1 - atteso) per pagina e gruppo."""
    v, p = e3c68.attese(g.tok)
    c = g.coppie
    a, b = c['a'], c['b']
    att = p[a] * p[b] + (1 - p[a]) * (1 - p[b])
    num = (v[a] == v[b]) - att
    den = 1 - att
    idx = c['pagina'] * len(GRUPPI) + c['gruppo']
    ng = g.n_p * len(GRUPPI)
    out = np.zeros((g.n_p, len(GRUPPI), 2))
    out[..., 0] = np.bincount(idx, weights=num, minlength=ng).reshape(g.n_p, len(GRUPPI))
    out[..., 1] = np.bincount(idx, weights=den, minlength=ng).reshape(g.n_p, len(GRUPPI))
    return out


def kappa(s):
    with np.errstate(divide='ignore', invalid='ignore'):
        return s[..., 0] / s[..., 1]


def misura(g, rng, perms, boot):
    """K corretto per gruppo (osservato meno la media del nullo), intervallo 95% ricampionando le pagine."""
    oss = somme(g)
    acc = np.zeros_like(oss)
    for _ in range(perms):
        nuovo = MA.permuta(g.v, g.prep, rng)
        acc += somme(con_valori(g, nuovo))
    nul = acc / perms
    n_p = g.n_p
    kc = kappa(oss.sum(0)) - kappa(nul.sum(0))
    bs = np.empty((boot, len(GRUPPI)))
    for t in range(boot):
        i = rng.integers(0, n_p, n_p)
        bs[t] = kappa(oss[i].sum(0)) - kappa(nul[i].sum(0))
    out = OrderedDict()
    for gi, nome in enumerate(GRUPPI):
        cc = g.coppie['conti'][nome]
        out[nome] = OrderedDict([('coppie_grezze', cc['coppie_grezze']), ('coppie_efficaci', cc['coppie_efficaci']),
                                 ('K_osservato', float(kappa(oss.sum(0))[gi])), ('K_nullo', float(kappa(nul.sum(0))[gi])),
                                 ('K_corretto', float(kc[gi])),
                                 ('IC95', [float(np.nanpercentile(bs[:, gi], 2.5)), float(np.nanpercentile(bs[:, gi], 97.5))])])
    out['esito'] = esito(out)
    return out


def alterna_margine(p):
    """Prime parole: K corretto <= -0,10 con tutto l'intervallo sotto zero (la meta' 'margine' della regola)."""
    k = p['K_corretto']
    return bool(k == k and k <= -0.10 and p['IC95'][1] < 0)


def esito(r):
    """Regola scritta prima (preregistrazioni/ia48.md, parte B). Deviazione dichiarata: la condizione "K fra seconde parole >=
    -0,02" si legge sull'intervallo (il limite alto non e' sotto -0,02), perche' le coppie fra seconde parole sono poche; se sono
    meno di 30 l'esito lo dice."""
    p, s, i = r[GRUPPI[0]], r[GRUPPI[1]], r[GRUPPI[2]]
    if p['coppie_efficaci'] < MIN_COPPIE_MARGINE:
        return 'poche coppie sul margine (%d): solo il valore con intervallo' % p['coppie_efficaci']
    if i['K_corretto'] != i['K_corretto'] or s['K_corretto'] != s['K_corretto']:
        return 'incerto'
    nota = '' if s['coppie_efficaci'] >= MIN_COPPIE_SECONDE else ' (contrasto con le seconde parole poco potente: %d coppie)' % s['coppie_efficaci']
    if alterna_margine(p) and s['IC95'][1] >= -0.02:
        return 'alterna sul margine' + nota
    if p['IC95'][0] <= i['K_corretto'] <= p['IC95'][1]:
        return 'come il resto' + nota
    return 'incerto' + nota


# ------------------------------------------------------------------------------------------------------ mondi di controllo
def attesa(g):
    """Probabilita' attesa di 'qo' per ogni gettone (stessa parola, pagina, posizione), senza il gettone stesso."""
    return e3c68.attese(g.tok)[1]


def mondo(g, rng, p0, delta=0.0, tipo='alterna'):
    """Scelte finte: ogni gettone ~ Bernoulli(p0), cioe' nessun accordo oltre l'atteso. Poi, fra le prime parole di righe
    consecutive (le coppie 'prime parole' del testo), con probabilita' delta la scelta della riga sotto diventa l'opposto di
    quella sopra ('alterna') oppure uguale ('ripete'), in ordine di riga."""
    v = (rng.random(len(p0)) < p0).astype(np.int64)
    if delta > 0:
        c = g.coppie
        m = c['gruppo'] == 0
        for a, b in sorted(zip(c['a'][m].tolist(), c['b'][m].tolist())):
            if rng.random() < delta:
                v[b] = 1 - v[a] if tipo == 'alterna' else v[a]
    return con_valori(g, v)
