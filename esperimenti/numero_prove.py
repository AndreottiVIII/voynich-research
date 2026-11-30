# -*- coding: utf-8 -*-
"""IA52 (ia52): prove del codice, SOLO su testi non Voynich (mondi finti e lingue; il manoscritto e' sostituito da un finto testo in EVA).
    SENZA_VOYNICH52=1 PYTHONHASHSEED=0 python esperimenti/numero_prove.py
Rifiuta di partire se SENZA_VOYNICH52 non e' 1. Ogni prova stampa 'ok' o 'FALLITA'.
"""
import os
import sys
import time
from collections import OrderedDict

if os.environ.get('SENZA_VOYNICH52') != '1':
    sys.exit('rifiuto di partire: SENZA_VOYNICH52 deve valere 1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import ia52_numero_concordanza as X     # noqa: E402

SD, SC, M, I49 = X.SD, X.SC, X.M, X.I49
ESITI = []


def prova(nome):
    def deco(f):
        t0 = time.time()
        try:
            f()
            ESITI.append((nome, True))
            print('ok      %-70s %.1f s' % (nome, time.time() - t0), flush=True)
        except Exception as e:           # noqa: BLE001
            ESITI.append((nome, False))
            print('FALLITA %-70s %r' % (nome, e), flush=True)
        return f
    return deco


def w(s):
    return tuple(s)


@prova('la scelta di numero legge le finali e si rifa: singolare 0, plurale 1, tutte e tre le lingue')
def _():
    casi = [(X._LA, [('dominus', 0), ('domini', 1), ('rosa', 0), ('rosae', 1)]),
            (X._IT, [('gatto', 0), ('gatti', 1), ('casa', 0), ('case', 1)]),
            (X._ES, [('gato', 0), ('gatos', 1), ('casa', 0), ('casas', 1)])]
    for coppie, parole in casi:
        f = X.numero(coppie)
        for p, v in parole:
            x = f(w(p))
            assert x is not None and x[0] == v and x[1][-1] == '*', (p, x)
            assert x[1][:-1] == w(p[:len(p) - (2 if p.endswith(('us', 'ae', 'os', 'as')) else 1)]), (p, x)
            # si rifa con le finali della PRIMA alternanza
            assert f.costruisci(x[1], v)[:-len(coppie[0][2] if v else coppie[0][1])] == x[1][:-1], p
    f = X.numero(X._LA)
    assert f(w('rosam')) is None and f(w('de')) is None and f(w('is')) is None      # nessuna finale, o tronco troppo corto


@prova('il tronco deve avere almeno 2 segni; il paradigma chiede entrambe le forme almeno 2 volte')
def _():
    f = X.numero(X._IT)
    assert f(w('io')) is None and f(w('ai')) is None and f(w('ido')) is not None
    righe = [[w('gatto')] * 2 + [w('gatti')] * 2 + [w('cane')] * 3 + [w('cani')] + [w('muro')] * 5 + [w('sasso'), w('sassi')] * 2]
    a = X.paradigmi(righe, ('o',), ('i',))
    assert a == {w('gatt'), w('sass')}, a                 # cane/cani: e/i non e' o/i; muro senza plurale; cani una volta sola
    g = X.numero(X._IT, a)
    assert g(w('gatti')) == (1, w('gatt') + ('*',)) and g(w('muro')) is None


@prova('contesto di una finale a due segni: due segni prima, niente dopo')
def _():
    f = X.numero(X._LA)
    p = w('mensus')
    x = f(p)
    assert M.contesto(p, x[1]) == (('n', 's'), ()), M.contesto(p, x[1])
    p = w('rosae')
    x = f(p)
    assert M.contesto(p, x[1]) == (('s', 'a'), ()) or M.contesto(p, x[1]) == (('o', 's'), ()), M.contesto(p, x[1])


@prova('classi_numero: scelta unita, larga e singole; swahili usa le scelte di IA49')
def _():
    righe = [[w('gatto'), w('gatti'), w('gatta'), w('gatte')] * 3 + [w('sono'), w('sei')] * 2]
    pri, lar, sing = X.classi_numero('Diodati', righe)
    assert list(pri) == ['numero'] and list(lar) == ['numero larga'] and list(sing) == ['-o/-i', '-a/-e']
    assert pri['numero'](w('gatta')) is None or pri['numero'](w('gatta'))[0] == 0     # tronco gatt ammesso dall'alternanza o/i
    assert lar['numero larga'](w('sono')) is not None and pri['numero'](w('sono')) is None
    pri, lar, sing = X.classi_numero(X.SWAHILI, [[w('mtoto'), w('watoto')] * 3])
    assert list(pri) == ['m-/wa-', 'ki-/vi-'] and not lar and not sing


@prova('mondi N1 e N2: determinismo, forma, e entrambe le forme presenti')
def _():
    a, c = X.mondo_numero('N1', 3, 6000)
    b, _c = X.mondo_numero('N1', 3, 6000)
    assert a.pagine == b.pagine and c == [('x', ('o',), ('o', 's'))]
    n2, _c = X.mondo_numero('N2', 3, 6000)
    assert n2.pagine != a.pagine
    righe = SD.righe_testo(n2)
    assert len(X.paradigmi(righe, ('o',), ('o', 's'))) > 20


@prova('N1: numero libero. K accanto e a 2-3 parole > 0,05, A3 <= 0,005, A4 < 15% (2 semi)')
def _():
    for s in (1, 2):
        d = X.lavoro_mondo_numero(('N1', s))
        assert d['K1'] > 0.05 and d['K23'] > 0.05 and d['A3'] <= 0.005 and d['A4'] < 0.15, d


@prova('N2: forma preferita dal tronco, entrambe le forme. A3 >= 0,02 e A4 > 30% (2 semi)')
def _():
    for s in (1, 2):
        d = X.lavoro_mondo_numero(('N2', s))
        assert d['A3'] >= 0.02 and d['A4'] > 0.30, d


@prova('negativo: le scelte di numero rimescolate (stesso tronco, stesso testo) tengono i conteggi e danno K |z| < 3')
def _():
    t, _c = X.mondo_numero('N1', 4, 12000)
    sg, pl = ('o',), ('o', 's')
    cl = OrderedDict([('x', X.numero([('x', sg, pl)], X.paradigmi(SD.righe_testo(t), sg, pl)))])
    rng = np.random.default_rng(1)
    s = M.rimescola_testo(t, cl, rng)
    sc = cl['x']
    assert [len(r) for r in SD.righe_testo(s)] == [len(r) for r in SD.righe_testo(t)]

    def conta(tt):
        out = {}
        for r in SD.righe_testo(tt):
            for x in r:
                y = sc(tuple(x))
                if y is not None:
                    out[(y[1], y[0])] = out.get((y[1], y[0]), 0) + 1
        return out
    assert conta(t) == conta(s)
    kn = M.misura_k(SD.pagine_k(s), cl, rng, perm=10, boot=200)
    assert abs(kn['K1_z']) < 3 and abs(kn['K23_z']) < 3, (kn['K1_z'], kn['K23_z'])


@prova('valuta_numero: A3 alto -> altro genere; A3 e A4 bassi con z alto -> non si distinguono; z basso -> incerto; pochi eventi -> non valutabile')
def _():
    def r(a3, a4, z, ev=3000, coppie=400):
        return dict(A1A2={'n': dict(valutabile=True, coppie_d1=coppie, **{'distanza 4+': dict(z=z)})},
                    A3={'s': dict(valutabile=True, occorrenze=ev, A3=a3)}, A4={'s': dict(valutabile=True, insieme=a4)})
    assert X.valuta_numero(r(0.02, 0.1, 5), ['s'], 'n')['esito'] == 'di un altro genere'
    assert X.valuta_numero(r(0.0, 0.40, 5), ['s'], 'n')['esito'] == 'di un altro genere'
    assert X.valuta_numero(r(0.0, 0.1, 5), ['s'], 'n')['esito'] == 'non si distinguono'
    assert X.valuta_numero(r(0.0, 0.1, 2), ['s'], 'n')['esito'] == 'incerto'
    assert X.valuta_numero(r(0.007, 0.1, 5), ['s'], 'n')['esito'] == 'incerto'
    assert X.valuta_numero(r(0.5, 0.9, 5, ev=1500), ['s'], 'n')['esito'] == 'non valutabile'


@prova('lettura per il paper: tre casi')
def _():
    assert 'lo stato non è un accordo' in X.lettura_paper('di un altro genere', 'incerto')
    l2 = X.lettura_paper('di un altro genere', 'non si distinguono')
    assert 'non scrivere' in l2 and 'swahili' in l2
    assert 'non separano' in X.lettura_paper('non si distinguono', 'non si distinguono')
    assert 'solo «non è un accordo di genere»' in X.lettura_paper('incerto', 'incerto')


@prova('lingua: Diodati con campione piccolo (carico, A1, A3, A4, scelte principali e larghe)')
def _():
    X.PAROLE_GRANDE = 20000
    r = X.misura_numero('Diodati', 15000)
    assert set(r['A1A2']) == {'numero', 'numero larga'}, list(r['A1A2'])
    assert {'numero', 'numero larga', '-o/-i', '-a/-e'} <= set(r['A3']), list(r['A3'])
    assert r['A1A2']['numero']['valutabile'] and r['A3']['numero']['valutabile']


@prova('ramo del manoscritto con un finto testo in EVA: stesse misure di IA49, confronto, cancello, esiti, scrittura, niente testo nei risultati')
def _():
    import json
    rng = np.random.default_rng(9)
    pre = [(), ('q', 'o'), ('o',), ('ch',), ('sh',), ('d',), ('s',)]
    nuc = [('k', 'e'), ('t', 'e'), ('k',), ('t',), ('l',), ('a', 'i', 'i'), ('e', 'e'), ('o', 'k'), ('a', 'r')]
    fin = [('d', 'y'), ('e', 'y'), ('y',), ('n',), ('l',), ('r',), ('m',), ('i', 'n'), ('e', 'd', 'y')]
    lessico = []
    while len(lessico) < 700:
        lessico.append(tuple(pre[rng.integers(len(pre))] + nuc[rng.integers(len(nuc))] + nuc[rng.integers(len(nuc))][:1] + fin[rng.integers(len(fin))]))
    pesi = 1.0 / np.arange(1, len(lessico) + 1)
    pesi /= pesi.sum()
    pagine, strati = [], []
    for p in range(120):
        righe = []
        for _r in range(12):
            n = int(rng.integers(6, 12))
            righe.append([lessico[i] for i in rng.choice(len(lessico), size=n, p=pesi)])
        pagine.append([righe[:6], righe[6:]])
        strati.append('A' if p % 2 else 'B')
    I49._VOY.update(OrderedDict((n, SD.Testo(n, pagine, strati)) for n in ('Voynich ZL', 'Voynich IT')))
    I49.PERM, I49.BOOT, I49.PERM_C, I49.PERM_B, I49.PAROLE_GRANDE = 3, 40, 3, 20, 20000
    X.PERM, X.BOOT, X.PAROLE_GRANDE = 3, 40, 20000
    tmp = os.path.join(QUI, '..', 'dati', 'cache', 'ia52_prove', 'tmp_prova')
    os.makedirs(tmp, exist_ok=True)
    X.CACHE = X.USCITA = tmp
    v = X.misura_voynich('Voynich ZL')
    assert set(v['A1A2']) >= {'tre a mano (k/t, sh/ch, -ey/-dy)', 'sola qo/o', 'sola k/t'} and {'qo/o', 'k/t', 'sh/ch', '-ey/-dy'} <= set(v['A3'])
    v_ia49 = I49.misura_testo('Voynich ZL', 20000)         # lo stesso testo con il codice di IA49: i numeri devono essere uguali
    for nome, k in v['A1A2'].items():
        assert k.get('valutabile') == v_ia49['A1A2'][nome].get('valutabile'), nome
        if k.get('valutabile'):
            assert abs(k['K1'] - v_ia49['A1A2'][nome]['K1']) < 1e-12, nome
    for c in v['A3']:
        assert abs(v['A3'][c]['A3'] - v_ia49['A3'][c]['A3']) < 1e-12 and abs(v['A4'][c]['insieme'] - v_ia49['A4'][c]['insieme']) < 1e-12, c
    res_c = [X.lavoro(a) for a in (('mondo', 'P1', 1), ('mondo', 'P2', 1), ('mondoN', 'N1', 1), ('mondoN', 'N2', 1), ('neg', 'Diodati', 1))]
    g = X.fase_G(res_c)
    assert 'N1' in g and 'parte_ammessa' in g
    testi = [dict(tipo='testo', testo='Voynich ZL', ris=v), X.lavoro(('testo', 'Diodati', 15000)), X.lavoro(('testo', X.SWAHILI, 15000))]
    X.fase_S(res_c, g, testi, 15000, True)
    out = json.load(open(os.path.join(tmp, X.NOME + '.json'), encoding='utf-8'))
    assert 'Voynich' in out['esiti'] and 'lettura_per_il_paper' in out['esiti'] and out['riproduzione_ia49']['Voynich ZL']['confronto']
    md = open(os.path.join(tmp, X.NOME + '.md'), encoding='utf-8').read()
    assert 'Voynich ZL' in md and 'Lettura per il paper' in md
    brano = ''.join(str(x) for x in lessico[:5][0])
    assert brano not in md and brano not in json.dumps(out, ensure_ascii=False)


if __name__ == '__main__':
    fall = [n for n, ok in ESITI if not ok]
    print('\n%d prove, %d riuscite, %d fallite' % (len(ESITI), len(ESITI) - len(fall), len(fall)))
    sys.exit(1 if fall else 0)
