# -*- coding: utf-8 -*-
"""IA49 (ia49): le misure, le stesse per tutti i testi.

A1/A2  `misura_k`: K corretto (e3c48, e3c55) a 1 parola e a 2-3 parole, e per parole molto diverse (distanza 4+) e simili (2, 3);
A3     `a3`: risparmio in bit nel prevedere la scelta sapendo la parola (e3b49), contro il massimo di 5 riscritture con la catena;
A4     `a4`: quota di incertezza tolta da parola + scelta della parola prima + posizione + segno vicino (e3b15, e3a37), pari contro dispari;
B      `raccordo`: informazione fra una scelta di bordo e il segno della parola vicina, oltre il nullo che tiene ferme le parole
       (e3b58, e3c60), effetto diviso incertezza.
"""
import math
import os
import random
import sys
from collections import Counter, OrderedDict, defaultdict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import e3a71_catene_ordini as e3a71    # noqa: E402
import e3b58_raccordo_scriba as e3b58  # noqa: E402
import e3c33_riga_o_memoria as e3c33   # noqa: E402
import e3c48_finestra_corretta as e3c48  # noqa: E402
import e3c55_finestra_somiglianza as e3c55  # noqa: E402
import sandhi_dati as SD               # noqa: E402

S, I = ' ', '^'
BETA = 2.0            # come e3b49
ORDINE = 2
N_CATENE = 5
CLASSI_D = ('2', '3', '4+')


# ====================================================================================================== A1 e A2
def _ic(a):
    return [float(np.nanpercentile(a, 2.5)), float(np.nanpercentile(a, 97.5))]


def _coppie(tok):
    """Conteggio delle coppie (parole diverse, distanza di Levenshtein >= 2, nella stessa riga): a 1 parola, a 2-3 parole, e per classe."""
    per_riga = defaultdict(dict)
    for j, t in enumerate(tok):
        per_riga[(t[2], t[5])][t[3]] = j
    d1 = d23 = 0
    cl = Counter()
    for pos in per_riga.values():
        for i, a in pos.items():
            for d in (1, 2, 3):
                b = pos.get(i + d)
                if b is None:
                    continue
                c = e3c55.classe_d(tok[a][7], tok[b][7])
                if c is None:
                    continue
                if d == 1:
                    d1 += 1
                else:
                    d23 += 1
                cl[CLASSI_D[c]] += 1
    return d1, d23, dict(cl)


def misura_k(pagine, classi, rng, perm=30, boot=1000):
    """pagine: [(strato, [riga])]; classi: nome -> scelta. K corretto = K osservato - K con le scelte rimescolate fra le occorrenze
    della stessa parola coperta nello strato (media di `perm` rimescolamenti); intervalli ricampionando le pagine."""
    e3c33.MIN_PAROLE, e3c33.DMAX = 6, 3
    tok = e3c33.raccogli(pagine, classi)
    n_p = len(pagine)
    d1, d23, per_cl = _coppie(tok)
    ris = OrderedDict([('eventi', len(tok)), ('coppie_d1', d1), ('coppie_d23', d23), ('coppie_per_distanza', per_cl)])
    if len(tok) < 100 or d1 < 50:
        ris['valutabile'] = False
        return ris
    st = e3c55.somme(tok, n_p)                      # (pagine, 3 classi di distanza, 3 distanze, [accordi - atteso, 1 - atteso])

    def kk(s):
        # s (3 classi, 3 distanze, 2) -> K per distanza (3) e K per classe di distanza (3)
        with np.errstate(divide='ignore', invalid='ignore'):
            return s[..., 0].sum(0) / s[..., 1].sum(0), s[..., 0].sum(1) / s[..., 1].sum(1)
    k_d, k_c = kk(st.sum(0))
    nd, nc = [], []
    for _ in range(perm):
        a, b = kk(e3c55.somme(e3c48.rimescola(tok, rng), n_p).sum(0))
        nd.append(a)
        nc.append(b)
    nul_d, nul_c = np.mean(nd, 0), np.mean(nc, 0)
    kc_d, kc_c = k_d - nul_d, k_c - nul_c
    bd, bc = [], []
    for _ in range(boot):
        a, b = kk(st[rng.integers(0, n_p, n_p)].sum(0))
        bd.append(a - nul_d)
        bc.append(b - nul_c)
    bd, bc = np.array(bd), np.array(bc)
    k1, k23 = float(kc_d[0]), float((kc_d[1] + kc_d[2]) / 2)
    b1, b23 = bd[:, 0], (bd[:, 1] + bd[:, 2]) / 2
    sd = lambda a: float(np.nanstd(a))
    ris.update([('valutabile', True), ('K_osservato', [float(z) for z in k_d]), ('K_nullo', [float(z) for z in nul_d]), ('K_per_d', [float(z) for z in kc_d]),
                ('K1', k1), ('K1_IC95', _ic(b1)), ('K1_z', k1 / sd(b1) if sd(b1) > 0 else None),
                ('K23', k23), ('K23_IC95', _ic(b23)), ('K23_z', k23 / sd(b23) if sd(b23) > 0 else None)])
    for c, nome in enumerate(CLASSI_D):
        ris['distanza ' + nome] = OrderedDict([('K', float(kc_c[c])), ('IC95', _ic(bc[:, c])), ('z', float(kc_c[c]) / sd(bc[:, c]) if sd(bc[:, c]) > 0 else None)])
    return ris


# ====================================================================================================== A3
def posizione(cop):
    """Posizione del segno scelto nella parola coperta: 0 se la parola comincia con la scelta ('*' o 'Q' di qo/o)."""
    if cop[0] in ('*', 'Q'):
        return 0
    return cop.index('*')


def contesto(w, cop):
    """I due segni della parola prima della scelta e i due dopo (con lo spazio dove la parola finisce); se la scelta e' al bordo
    manca il lato fuori della parola. Niente segni delle parole vicine: quelli sono il raccordo (parte B)."""
    c = posizione(cop)
    L = len(w) - len(cop) + 1
    prima, dopo = w[:c], w[c + L:]
    return (tuple(((S, S) + prima)[-2:]) if prima else (), tuple((dopo + (S, S))[:2]) if dopo else ())


def eventi_riga(r, classi):
    """[(classe, contesto, parola coperta, valore)] per una riga."""
    out = []
    for w in r:
        for nome, f in classi.items():
            x = f(w)
            if x is not None:
                out.append((nome, contesto(w, x[1]), x[1], x[0]))
    return out


def risparmio(treno, prova):
    """Bit per occorrenza di (senza parola) - (con parola) sulla prova, stimando sul treno (e3b49)."""
    n0, nc, ncr = Counter(), defaultdict(Counter), defaultdict(Counter)
    for ctx, par, v in treno:
        n0[v] += 1
        nc[ctx][v] += 1
        ncr[(ctx, par)][v] += 1
    N = sum(n0.values())
    valori = set(n0) | {v for _, _, v in prova}
    K = len(valori)
    ba = bb = 0.0
    for ctx, par, v in prova:
        p0 = (n0[v] + 0.5) / (N + 0.5 * K)
        c = nc.get(ctx, Counter())
        pa = (c[v] + p0) / (sum(c.values()) + 1)
        cr = ncr.get((ctx, par), Counter())
        pb = (cr[v] + BETA * pa) / (sum(cr.values()) + BETA)
        ba -= math.log2(pa)
        bb -= math.log2(pb)
    return (ba - bb), len(prova)


def risparmio_testo(pagine, classi):
    """{classe: (risparmio in bit per occorrenza, occorrenze)}, pagine pari contro dispari. pagine: [[paragrafo: [riga]]]."""
    per = {c: ([], []) for c in classi}
    for k, pars in enumerate(pagine):
        for par in pars:
            for r in par:
                for c, ctx, cop, v in eventi_riga(r, classi):
                    per[c][k % 2].append((ctx, cop, v))
    out = OrderedDict()
    for c in classi:
        a, b = per[c]
        if len(a) < 20 or len(b) < 20:
            out[c] = (None, len(a) + len(b))
            continue
        s1, n1 = risparmio(a, b)
        s2, n2 = risparmio(b, a)
        out[c] = ((s1 + s2) / (n1 + n2), n1 + n2)
    return out


def riscrivi(pagine, tab, rnd):
    """Stessa struttura di pagine, paragrafi e righe, ogni riga riscritta dalla catena (come e3a78.riscrivi)."""
    out = []
    for pars in pagine:
        pp = []
        for par in pars:
            nuovo = []
            for _ in par:
                r = []
                while not r:
                    r = e3a71.scrivi(tab, 1, ORDINE, rnd)
                    r = r[0] if r else []
                nuovo.append(r)
            pp.append(nuovo)
        out.append(pp)
    return out


def a3(testo, classi, seme, n_catene=N_CATENE):
    """Per ogni classe: risparmio vero, 5 riscritture, e A3 = vero - massimo delle riscritture."""
    rnd = random.Random(seme)
    vero = risparmio_testo(testo.pagine, classi)
    tab = e3a71.catena(SD.righe_testo(testo), ORDINE)
    catene = [risparmio_testo(riscrivi(testo.pagine, tab, rnd), classi) for _ in range(n_catene)]
    out = OrderedDict()
    for c in classi:
        v, n = vero[c]
        cs = [x[c][0] for x in catene if x[c][0] is not None]
        if v is None or not cs:
            out[c] = OrderedDict([('occorrenze', n), ('valutabile', False)])
            continue
        out[c] = OrderedDict([('occorrenze', n), ('valutabile', True), ('risparmio', v), ('catena_media', sum(cs) / len(cs)), ('catena_max', max(cs)),
                              ('A3', v - max(cs))])
    return out


# ====================================================================================================== A4
def eventi_a4(pagine, f):
    """[(pagina, parola coperta, (scelta precedente nelle 3 parole prima, posto nella riga, ultimo segno della parola prima), valore)]."""
    out = []
    for pi, pars in enumerate(pagine):
        for par in pars:
            for r in par:
                storia = []
                for a, w in enumerate(r):
                    x = f(w)
                    if x is None:
                        continue
                    v, cop = x
                    mem = next((vv for b, vv in reversed(storia) if a - b <= 3), None)
                    posto = 'i' if a == 0 else ('f' if a == len(r) - 1 else 'm')
                    prec = r[a - 1][-1] if a > 0 else I
                    out.append((pi, cop, ('n' if mem is None else str(mem), posto, prec), v))
                    storia.append((a, v))
    return out


def a4_eventi(ev):
    """Quota di incertezza tolta da parola, contesto (scelta prima + posto + segno prima) e dai due insieme (probabilita' combinate come in
    e3a37), pagine pari contro dispari. ev: [(pagina, parola, contesto, valore)]."""
    if len(ev) < 100 or len({e[3] for e in ev}) < 2:
        return OrderedDict([('valutabile', False), ('eventi', len(ev))])
    pagine = sorted({e[0] for e in ev})
    meta = {p: i % 2 for i, p in enumerate(pagine)}
    ris = {m: 0.0 for m in ('parola', 'contesto', 'insieme')}
    hb = 0.0
    for prova in (0, 1):
        tp, tc, base = defaultdict(lambda: [1, 1]), defaultdict(lambda: [1, 1]), [1, 1]
        for p, w, ctx, y in ev:
            if meta[p] != prova:
                tp[w][y] += 1
                tc[ctx][y] += 1
                base[y] += 1
        pb = base[1] / sum(base)
        ob = pb / (1 - pb)
        for p, w, ctx, y in ev:
            if meta[p] != prova:
                continue
            pw = tp[w][1] / sum(tp[w]) if w in tp else pb
            c = tc[ctx]
            pc = c[1] / sum(c)
            o = (pw / (1 - pw)) * (pc / (1 - pc)) / ob
            pi = o / (1 + o)
            for m, pm in (('parola', pw), ('contesto', pc), ('insieme', pi)):
                ris[m] -= math.log2(pm if y else 1 - pm)
            hb -= math.log2(pb if y else 1 - pb)
    out = OrderedDict([('valutabile', True), ('eventi', len(ev))])
    for m, h in ris.items():
        out[m] = 1 - h / hb
    return out


def a4(testo, classi):
    return OrderedDict((c, a4_eventi(eventi_a4(testo.pagine, f))) for c, f in classi.items())


# ====================================================================================================== B
def eventi_raccordo(unita, f, dove):
    """(valore, contesto, gruppo, n. contesti): contesto = ultimo segno della parola prima (inizio) o primo della parola dopo (fine),
    nella stessa riga; gruppo = (unita', parola coperta)."""
    val, ctx, grp, gruppi, ctxid = [], [], [], {}, {}
    for u, righe in enumerate(unita):
        for r in righe:
            for i in range(len(r)):
                j = i - 1 if dove == 'inizio' else i + 1
                if j < 0 or j >= len(r) or not r[j]:
                    continue
                x = f(r[i])
                if x is None:
                    continue
                c = r[j][-1] if dove == 'inizio' else r[j][0]
                val.append(x[0])
                ctx.append(ctxid.setdefault(c, len(ctxid)))
                grp.append(gruppi.setdefault((u, x[1]), len(gruppi)))
    return np.array(val, dtype=int), np.array(ctx, dtype=int), np.array(grp, dtype=int), len(ctxid)


def raccordo(unita, f, dove, rng, perm=1000):
    val, ctx, grp, nc = eventi_raccordo(unita, f, dove)
    if len(val) < 100 or val.min() == val.max():
        return OrderedDict([('valutabile', False), ('eventi', int(len(val)))])
    e3b58.PERM = perm
    x = e3b58.prova(val, ctx, grp, nc, rng)
    x['valutabile'] = True
    x['eventi'] = x.pop('occorrenze')
    return x


def unita_righe(testo):
    """Le righe di ogni pagina (tutti i paragrafi), come unita' per il raccordo."""
    return [[r for par in pg for r in par] for pg in testo.pagine]


# ====================================================================================================== controllo negativo
def rimescola_testo(testo, classi, rng, dentro='strato'):
    """Testo con i valori di ogni scelta rimescolati fra le occorrenze della stessa parola coperta (le parole sono rifatte con
    `costruisci`; le classi si applicano una dopo l'altra). dentro='strato': dentro la mano (o il testo intero, per una lingua), cioe'
    gli stessi gruppi del nullo della misura K (e3c48); dentro='pagina': dentro la pagina, gli stessi gruppi del nullo del raccordo
    (e3b58). E' un testo estratto dal nullo: la misura corrispondente deve dare zero entro il rumore."""
    pagine = [[[list(r) for r in par] for par in pg] for pg in testo.pagine]
    for nome, f in classi.items():
        gruppi = defaultdict(list)
        for pi, pg in enumerate(pagine):
            chiave = testo.strati[pi] if dentro == 'strato' else pi
            for par in pg:
                for r in par:
                    for wi, w in enumerate(r):
                        x = f(tuple(w))
                        if x is not None:
                            gruppi[(chiave, x[1])].append((r, wi, x[0], x[1]))
        for lista in gruppi.values():
            vals = [v for _, _, v, _ in lista]
            rng.shuffle(vals)
            for (r, wi, _, cop), v in zip(lista, vals):
                r[wi] = f.costruisci(cop, v)
    return SD.Testo(testo.nome + ' (rimescolato)', pagine, list(testo.strati))
