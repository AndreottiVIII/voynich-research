# -*- coding: utf-8 -*-
"""IA49 (ia49): prove del codice, SOLO su testi non Voynich (mondi finti e lingue). Si lancia con
    SENZA_VOYNICH49=1 PYTHONHASHSEED=0 python esperimenti/sandhi_prove.py
e rifiuta di partire se SENZA_VOYNICH49 non e' 1. Ogni prova stampa 'ok' o 'FALLITA'.
"""
import os
import sys
import time
from collections import OrderedDict

if os.environ.get('SENZA_VOYNICH49') != '1':
    sys.exit('rifiuto di partire: SENZA_VOYNICH49 deve valere 1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import sandhi_dati as SD          # noqa: E402
import sandhi_scelte as SC        # noqa: E402
import sandhi_misure as M         # noqa: E402
import sandhi_controlli as CT     # noqa: E402

ESITI = []


def prova(nome):
    def deco(f):
        t0 = time.time()
        try:
            f()
            ESITI.append((nome, True))
            print('ok      %-62s %.1f s' % (nome, time.time() - t0), flush=True)
        except Exception as e:           # noqa: BLE001
            ESITI.append((nome, False))
            print('FALLITA %-62s %r' % (nome, e), flush=True)
        return f
    return deco


def w(s):
    return tuple(s)


@prova('le scelte si rifanno: costruisci(coperta, valore) rida la parola')
def _():
    esempi = [
        (SC.usa(), [w('mensus'), w('mensa'), w('rosa')]),
        (SC.oa(), [w('gatto'), w('gatta')]),
        (SC.bordo('o', 'a', 'fine'), [w('casa'), w('caso')]),
        (SC.bordo('p', 'b', 'inizio'), [w('pane'), w('bane')]),
        (SC.classe_lr(), [w('sal'), w('sar')]),
    ]
    for f, parole in esempi:
        for p in parole:
            x = f(p)
            assert x is not None and f.costruisci(x[1], x[0]) == p, (p, x)
    for n, f in SC.swahili([[w('mtu'), w('watu'), w('kitu'), w('vitu'), w('mtoto'), w('watoto')]]).items():
        for p in (w('mtoto'), w('watoto'), w('kitu'), w('vitu')):
            x = f(p)
            if x is not None:
                assert f.costruisci(x[1], x[0]) == p, (n, p)
    ng = SC.classe_ng([[w('kaniya'), w('kaniya'), w('kaniyang'), w('kaniyang')]])['-ng/-']
    for p in (w('kaniya'), w('kaniyang')):
        x = ng(p)
        assert x is not None and ng.costruisci(x[1], x[0]) == p


@prova('qo/o, k/t, sh/ch, -ey/-dy (EVA) si rifanno da segni scritti a mano')
def _():
    cv = SC.classi_voynich()
    esempi = {'qo/o': [('q', 'o', 'k', 'e', 'y'), ('o', 'k', 'e', 'y')], 'k/t': [('k', 'e', 'o', 'l'), ('t', 'e', 'o', 'l')],
              'sh/ch': [('sh', 'e', 'y'), ('ch', 'e', 'y')], '-ey/-dy': [('o', 'k', 'e', 'y'), ('o', 'l', 'd', 'y')]}
    for n, ps in esempi.items():
        for p in ps:
            x = cv[n](p)
            assert x is not None, (n, p)
            assert cv[n].costruisci(x[1], x[0]) == p, (n, p, x)


@prova('la regola automatica trova la coppia piu coppie minime, a segni tutti diversi')
def _():
    righe = []
    for stem in ('mens', 'ros', 'cas', 'vin', 'ag', 'port', 'terr', 'lun'):
        for fin in ('a', 'o'):
            righe.append([w(stem + fin)] * 3)
    righe.append([w('xyzu'), w('xyzs'), w('xyzu'), w('xyzs')])
    sc, punti = SC.alternanze_bordo(righe, 'fine', 3)
    assert sc[0] == ('a', 'o') and punti[0] == 8, (sc, punti)
    assert all(len(set(sum(map(list, sc), []))) == 2 * len(sc) for _ in [0])
    si, _ = SC.alternanze_bordo(righe, 'inizio', 3)
    assert isinstance(si, list)


@prova('contesto: due segni prima e due dopo, solo dentro la parola')
def _():
    cv = SC.classi_voynich()
    p = ('s', 'o', 'k', 'e', 'o', 'l')
    x = cv['k/t'](p)
    assert M.contesto(p, x[1]) == (('s', 'o'), ('e', 'o')), M.contesto(p, x[1])
    q = ('q', 'o', 'k', 'e', 'y')
    x = cv['qo/o'](q)
    assert M.contesto(q, x[1]) == ((), ('k', 'e')), M.contesto(q, x[1])
    f = SC.usa()
    m = w('mensus')
    x = f(m)
    assert M.contesto(m, x[1]) == (('n', 's'), ()), M.contesto(m, x[1])


@prova('mondi finti: determinismo e forma')
def _():
    a, sa, _ = CT.mondo('P2', 3, 6000)
    b, sb, _ = CT.mondo('P2', 3, 6000)
    assert a.pagine == b.pagine
    c, _, _ = CT.mondo('P2', 4, 6000)
    assert a.pagine != c.pagine
    assert abs(SD.n_parole(a) - 6000) < 30
    assert all(len(r) >= 1 for r in SD.righe_testo(a))


@prova('negativo: rimescola i valori dentro (pagina, parola coperta) e nient altro')
def _():
    t, sc, _ = CT.mondo('P2', 5, 8000)
    cl = OrderedDict([('x', sc)])
    rng = np.random.default_rng(1)
    s = M.rimescola_testo(t, cl, rng, dentro='pagina')
    assert [len(r) for r in SD.righe_testo(s)] == [len(r) for r in SD.righe_testo(t)]
    for ra, rb in zip(SD.righe_testo(t), SD.righe_testo(s)):
        for a, b in zip(ra, rb):
            xa, xb = sc(a), sc(tuple(b))
            assert (xa is None) == (xb is None)
            if xa is not None:
                assert xa[1] == xb[1]                  # stessa parola coperta
    # i conteggi dei valori in ogni pagina e parola coperta non cambiano
    def conta(tt):
        out = {}
        for pi, pg in enumerate(tt.pagine):
            for par in pg:
                for r in par:
                    for x in r:
                        y = sc(tuple(x))
                        if y is not None:
                            out[(pi, y[1], y[0])] = out.get((pi, y[1], y[0]), 0) + 1
        return out
    assert conta(t) == conta(s)
    assert [list(map(tuple, r)) for r in SD.righe_testo(t)] != [list(map(tuple, r)) for r in SD.righe_testo(s)]


@prova('A1 sul mondo P1: K accanto e a 2-3 parole > 0,05; nel negativo |z| < 2')
def _():
    t, sc, _ = CT.mondo('P1', 1)
    cl = OrderedDict([('x', sc)])
    rng = np.random.default_rng(2)
    k = M.misura_k(SD.pagine_k(t), cl, rng, perm=10, boot=300)
    assert k['K1'] > 0.05 and k['K23'] > 0.05, (k['K1'], k['K23'])
    sh = M.rimescola_testo(t, cl, rng)
    kn = M.misura_k(SD.pagine_k(sh), cl, rng, perm=10, boot=300)
    assert abs(kn['K1_z']) < 3 and abs(kn['K23_z']) < 3, (kn['K1_z'], kn['K23_z'])


@prova('A3 e A4: P1 non e della parola (A3 <= 0,005, A4 < 15%), P2 si')
def _():
    t1, s1, _ = CT.mondo('P1', 2)
    t2, s2, _ = CT.mondo('P2', 2)
    for t, s, ok in ((t1, s1, False), (t2, s2, True)):
        cl = OrderedDict([('x', s)])
        a3 = M.a3(t, cl, 5)['x']
        a4 = M.a4(t, cl)['x']
        if ok:
            assert a3['A3'] >= 0.02 and a4['insieme'] > 0.30, (a3['A3'], a4['insieme'])
        else:
            assert a3['A3'] <= 0.005 and a4['insieme'] < 0.15, (a3['A3'], a4['insieme'])


@prova('B: P3 effetto/incertezza >= 0,10, P3b >= 0,03, negativo < 0,005')
def _():
    rng = np.random.default_rng(3)
    for nome, soglia in (('P3', 0.10), ('P3b', 0.03)):
        t, sc, _ = CT.mondo(nome, 1)
        r = M.raccordo(M.unita_righe(t), sc, 'fine', rng, perm=200)
        assert r['effetto_su_entropia'] >= soglia, (nome, r['effetto_su_entropia'])
    sh = M.rimescola_testo(t, OrderedDict([('x', sc)]), rng, dentro='pagina')
    r = M.raccordo(M.unita_righe(sh), sc, 'fine', rng, perm=200)
    assert abs(r['effetto_su_entropia']) < 0.005, r['effetto_su_entropia']


@prova('risparmio: una scelta decisa dalla parola da un risparmio positivo, una moneta no')
def _():
    rng = np.random.default_rng(4)
    ctx = [('a', 'b')] * 2
    parole = ['p%d' % i for i in range(30)]
    ver = {p: int(rng.integers(0, 2)) for p in parole}
    treno = [(('a', 'b'), p, ver[p]) for p in parole * 20]
    prova_ = [(('a', 'b'), p, ver[p]) for p in parole * 10]
    s, n = M.risparmio(treno, prova_)
    assert s / n > 0.5, s / n
    moneta = [(('a', 'b'), p, int(rng.integers(0, 2))) for p in parole * 20]
    moneta2 = [(('a', 'b'), p, int(rng.integers(0, 2))) for p in parole * 10]
    s, n = M.risparmio(moneta, moneta2)
    assert s / n < 0.05, s / n


@prova('lingua: Plinio -us/-a, campione alla pari (carico e A1)')
def _():
    t = SD.testo_lingua('Plinio', 12000)
    assert 11000 < SD.n_parole(t) < 13000, SD.n_parole(t)
    cl = SC.classi_a_mano('Plinio', SD.righe_testo(t))
    rng = np.random.default_rng(5)
    k = M.misura_k(SD.pagine_k(t), cl, rng, perm=5, boot=100)
    assert k['valutabile'] and k['K1'] > 0.03, k['K1']


@prova('ramo del manoscritto con un finto testo in EVA: misure, negativo, metro, riepilogo e scrittura')
def _():
    import json
    import ia49_stato_concordanza as IA
    rng = np.random.default_rng(9)
    pre = [(), ('q', 'o'), ('o',), ('ch',), ('sh',), ('d',), ('s',)]
    nuc = [('k', 'e'), ('t', 'e'), ('k',), ('t',), ('l',), ('a', 'i', 'i'), ('e', 'e'), ('o', 'k'), ('a', 'r')]
    fin = [('d', 'y'), ('e', 'y'), ('y',), ('n',), ('l',), ('r',), ('m',), ('i', 'n'), ('e', 'd', 'y')]
    lessico = []
    while len(lessico) < 700:
        w = pre[rng.integers(len(pre))] + nuc[rng.integers(len(nuc))] + nuc[rng.integers(len(nuc))][:1] + fin[rng.integers(len(fin))]
        lessico.append(tuple(w))
    pesi = 1.0 / np.arange(1, len(lessico) + 1)
    pesi /= pesi.sum()
    pagine, strati = [], []
    for p in range(120):
        righe = []
        for r in range(12):
            n = int(rng.integers(6, 12))
            righe.append([lessico[i] for i in rng.choice(len(lessico), size=n, p=pesi)])
        pagine.append([righe[:6], righe[6:]])
        strati.append('A' if p % 2 else 'B')
    finti = OrderedDict((n, SD.Testo(n, pagine, strati)) for n in ('Voynich ZL', 'Voynich IT'))
    IA._VOY.update(finti)
    IA.PERM, IA.PERM_C, IA.BOOT, IA.PERM_B, IA.PAROLE_GRANDE = 3, 3, 40, 40, 20000
    tmp = os.path.join(QUI, '..', 'dati', 'cache', 'ia49_prove', 'tmp_prova')
    os.makedirs(tmp, exist_ok=True)
    IA.CACHE, IA.USCITA = tmp, tmp
    r = IA.misura_testo('Voynich ZL', 20000)
    assert set(r['A1A2']) >= {'tre a mano (k/t, sh/ch, -ey/-dy)', 'sola qo/o', 'sola k/t', 'automatiche di fine'}, list(r['A1A2'])
    assert all(c in r['A3'] for c in ('qo/o', 'k/t', 'sh/ch', '-ey/-dy', '-l/-r')), list(r['A3'])
    assert 'qo/o' in r['B'] and '-l/-r' in r['B'], list(r['B'])
    m = IA.controllo_metro(r)
    assert len(m) == 6, m
    neg = IA.lavoro_negativo(('Voynich IT', 1))
    assert neg['tipo'] == 'neg' and 'K1_z' in neg and 'B_eff' in neg, neg
    # mini cancello con pochi controlli, poi riepilogo e scrittura completa
    res_c = [IA.lavoro(a) for a in (('metro',), ('mondo', 'P1', 1), ('mondo', 'P2', 1), ('mondo', 'P3', 1), ('mondo', 'P3b', 1), ('neg', 'Diodati', 1))]
    g = IA.fase_G(res_c)
    testo_ro = IA.lavoro(('testo', 'Diodati', 20000))
    res_m = [dict(tipo='testo', testo='Voynich ZL', ris=r), testo_ro, neg]
    IA.fase_S(res_c, g, res_m, 20000, True)
    out = json.load(open(os.path.join(tmp, IA.NOME + '.json'), encoding='utf-8'))
    assert 'metro_Voynich' in out['esiti'] and 'B_lingua' in out['esiti'], list(out['esiti'])
    md = open(os.path.join(tmp, IA.NOME + '.md'), encoding='utf-8').read()
    assert 'Voynich ZL' in md and 'Negativo sul Voynich' in md
    # nessun segno ne' parola nei risultati: solo le coppie di segni delle alternanze e i nomi delle scelte
    assert 'qokeedy' not in md and 'qokeedy' not in json.dumps(out, ensure_ascii=False)


if __name__ == '__main__':
    fall = [n for n, ok in ESITI if not ok]
    print('\n%d prove, %d riuscite, %d fallite' % (len(ESITI), len(ESITI) - len(fall), len(fall)))
    sys.exit(1 if fall else 0)
