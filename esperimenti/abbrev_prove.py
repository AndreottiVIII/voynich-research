# -*- coding: utf-8 -*-
"""IA55 (ia55): prove del codice. Solo testi non Voynich (SENZA_VOYNICH55=1 e' obbligatorio: il manoscritto non si legge).

    SENZA_VOYNICH55=1 dati/cache/.venv_lm/Scripts/python esperimenti/abbrev_prove.py

Stampa le prove superate e i numeri (delle prove, non della corsa).
"""
import os
import sys

os.environ['SENZA_VOYNICH55'] = '1'
os.environ.setdefault('CACHE55', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dati', 'cache', 'ia55_prove'))
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import abbrev_dati as AD            # noqa: E402
import abbrev_misure as AM          # noqa: E402
import abbrev_controlli as AC       # noqa: E402

PASSATE, TOT = [], []


def prova(nome, cond, dettaglio=''):
    TOT.append(nome)
    if cond:
        PASSATE.append(nome)
    print('%s  %s %s' % ('OK ' if cond else 'NO ', nome, dettaglio), flush=True)


def main():
    # 1. il Voynich non si legge
    try:
        AD.voynich_parole()
        prova('1 il Voynich non si legge con SENZA_VOYNICH55=1', False)
    except RuntimeError:
        prova('1 il Voynich non si legge con SENZA_VOYNICH55=1', True)

    # 2. conti di posizione su un esempio fatto a mano: parole 'ab', 'abc', 'cab' (le parole di 1 segno non contano)
    pr = AM.Profilo([('a', 'b'), ('a', 'b', 'c'), ('c', 'a', 'b'), ('a',)])
    ok = (pr.parole == 3 and list(pr.N['a']) == [2, 1, 0] and list(pr.N['b']) == [0, 1, 2] and list(pr.N['c']) == [1, 0, 1])
    atteso_a_ini = 0.5 + 1 / 3 + 1 / 3      # 'a' in 'ab', 'abc', 'cab': attesa di inizio = 1/L per ogni occorrenza
    ok = ok and abs(pr.E['a'][0] - atteso_a_ini) < 1e-12 and abs(pr.d('a', 'ini') - (2 / 3 - atteso_a_ini / 3)) < 1e-12
    prova('2 conti di posizione a mano', ok)

    # 3. un testo senza regole: i segni stanno a caso in parole lunghe 2..7: d vicino a zero per tutti i segni frequenti
    rnd = np.random.default_rng(1)
    parole = [tuple(rnd.choice(list('abcdefghijklmnopqrst'), int(L))) for L in rnd.integers(2, 8, 20000)]
    pr = AM.Profilo(parole)
    dmax = max(abs(pr.d(s, c)) for s in pr.segni for c in AM.CLASSI)
    prova('3 testo a caso: |d| piccolo', dmax < 0.03, 'max |d| %.4f' % dmax)

    # 4. p uniforme sul testo a caso (voci scelte a caso): quota di p < 0,05 vicina al 5%
    ps = []
    for k in range(200):
        r2 = np.random.default_rng([2, k])
        sc = list(r2.choice(list('abcdefghijklmnopqrst'), 3, replace=False))
        pr = AM.Profilo([tuple(r2.choice(list('abcdefghijklmnopqrst'), int(L))) for L in r2.integers(2, 8, 3000)])
        r = AM.prova(pr, [('a', sc[0], 'fin'), ('b', sc[1], 'ini'), ('c', sc[2], 'fin')], r2, 1000, 100, con_B=False)
        ps.append(r['p'])
    q05 = float(np.mean(np.array(ps) < 0.05))
    prova('4 testo a caso: falsi positivi a 0,05 tra 1% e 10%', 0.01 <= q05 <= 0.10, 'quota %.3f' % q05)

    # 5. segno con posizione piantata: p piccolo
    rnd = np.random.default_rng(3)
    par = []
    for L in rnd.integers(3, 8, 20000):
        w = list(rnd.choice(list('abcdefghijklmnopqrst'), int(L)))
        if rnd.random() < 0.15:
            w[-1] = 'Z'
        if rnd.random() < 0.15:
            w[0] = 'Y'
        par.append(tuple(w))
    pr = AM.Profilo(par)
    r = AM.prova(pr, [('z', 'Z', 'fin'), ('y', 'Y', 'ini')], rnd, 5000, 100)
    prova('5 due segni piantati (uno in fine, uno in principio): p < 0,01 e voci valutabili', r['p'] < 0.01 and r['voci']['z']['valutabile'], 'p %.4f d %.3f' % (r['p'], r['voci']['z']['d']))
    r2_ = AM.prova(pr, [('z', 'Z', 'ini'), ('y', 'Y', 'fin')], rnd, 5000, 100)
    prova('6 gli stessi segni con le classi scambiate: p alto', r2_['p'] > 0.5, 'p %.3f' % r2_['p'])

    # 7. voce con pochi segni non valutabile
    r = AM.prova(pr, [('x', 'Z', 'fin')], rnd, 100, 10 ** 9)
    prova('7 sotto la soglia di occorrenze: non valutabile, p vuoto', r['p'] is None and not r['voci']['x']['valutabile'])

    # 8. Holm
    h = AM.holm({'a': 0.001, 'b': 0.02, 'c': 0.5})
    prova('8 Holm', h == {'a': True, 'b': True, 'c': False}, str(h))

    # 9. piantare nel latino
    rnd = np.random.default_rng(4)
    ws = [tuple('conditus'), tuple('annorum'), tuple('virtutibus'), tuple('hominis'), tuple('perfecto'), tuple('est'), tuple('con')]
    pl = AC.pianta_latino(ws, 1.0, rnd)
    atteso = [('#A', 'd', 'i', 't', '#A'), ('a', 'n', 'n', 'o', '#B'), ('v', 'i', 'r', 't', 'u', 't', 'i', '#C'), ('h', 'o', 'm', 'i', 'n', '#D'),
              ('#E', 'f', 'e', 'c', 't', 'o'), ('e', 's', 't'), ('c', 'o', 'n')]
    # 'conditus': prefisso con- e finale -us insieme -> 'cond' si restringe: pre 3, k 2 -> w[3:6] = d,i,t
    prova('9 la piantatura mette i segni dove dice il latino', [tuple(x) for x in pl] == atteso, str(pl[:3]))
    pl0 = AC.pianta_latino(ws, 0.0, rnd)
    prova('10 con rho = 0 il testo non cambia', pl0 == ws)

    # 11. Menota: lettura, entita' come segni, taratura
    nomi = AD.menota_nomi()
    w = AD.menota(nomi[0])
    segni = {s for x in w for s in x}
    prova('11 Menota: parole e segni marcati letti', len(nomi) == 6 and len(w) > 10000 and '&us;' in segni and any(len(s) > 1 for s in segni), '%s: %d parole' % (nomi[0], len(w)))
    tara = AC.taratura()
    print('   taratura:', {g: (t['segni'], None if t['quota'] is None else round(t['quota'], 3), t['tarata']) for g, t in tara.items()}, flush=True)
    prova('12 taratura: -us, -rum e con- tarati; per-/pro- no (pochi segni)', tara['us']['tarata'] and tara['rum']['tarata'] and tara['con']['tarata'] and not tara['pflour']['tarata'])
    voci = AC.voci_famiglia(tara, True)
    prova('13 la famiglia tarata ha le coppie attese', [v[0] for v in voci] == ['P1', 'P2', 'P3', 'P4', 'P5'], str([v[0] for v in voci]))

    # 14. mondo finto a posizioni forti: funziona e il segnale piantato si vede
    rnd = np.random.default_rng(5)
    m0 = AC.mondo_posizioni(rnd, 20000, q=0.0)
    m1 = AC.mondo_posizioni(rnd, 20000, q=0.05)
    pr1 = AM.Profilo(m1)
    r = AM.prova(pr1, AC.voci_piantate(), rnd, 4000, 200, con_B=False)
    prova('14 mondo a posizioni forti con segnale: rilevato', r['p'] < 0.01 and r['gruppi'] == 4, 'p %.4f gruppi %d' % (r['p'], r['gruppi']))
    pr0 = AM.Profilo(m0)
    forti = sum(1 for s in pr0.segni if pr0.n[s] >= 200 and max(pr0.quota(s, c) - pr0.attesa(s, c) for c in AM.CLASSI) > 0.15)
    prova('15 nel mondo finto molti segni hanno posizioni forti per conto loro', forti >= 5, '%d segni con d > 0,15' % forti)

    # 16. le fasi M e S del programma girano su due testi LATINI al posto del Voynich (stesse funzioni; il Voynich vero non si legge)
    os.environ['USCITA55'] = os.environ['CACHE55']
    import ia55_abbreviazioni_posizione as IA
    rnd = np.random.default_rng(8)
    finto = {'Latino A': AD.fetta(AD.lingua('Plinio'), 40000, rnd), 'Latino B': AD.fetta(AD.lingua('Vulgata'), 40000, rnd)}
    AD.voynich_parole = lambda: finto
    res_c = IA.fase_C()
    g = IA.fase_G(res_c)
    res_m = IA.fase_M(res_c)
    IA.fase_S(res_c, g, res_m)
    es, _ = IA.esito_insieme(res_m)
    print('   esiti sui due latini (prova del codice, non il Voynich):', {q: (x['esito_principale'], x['esito_senza_9'], x['esito_decisivo']) for q, x in res_m.items()}, flush=True)
    prova('16 fasi M e S su due testi latini: scritti .md e .json, esiti presenti',
          os.path.exists(os.path.join(IA.USCITA, IA.NOME + '.md')) and all('esito_decisivo' in x for x in res_m.values()), es[:60])
    # 17. il decisivo: il 9 da solo non decide
    pr_si = {'p': 0.001, 'gruppi': 4}
    prova('17 regola del 9: principale si ma senza il 9 no -> "solo il 9"; con il 9 tolto ancora si -> si',
          IA.esito_decisivo(pr_si, {'p': 0.4, 'gruppi': 3}) == 'solo il 9' and IA.esito_decisivo(pr_si, {'p': 0.02, 'gruppi': 3}) == 'si'
          and IA.esito_decisivo(pr_si, {'p': None, 'gruppi': 1}) == 'solo il 9' and IA.esito_decisivo({'p': 0.3, 'gruppi': 4}, {'p': 0.01, 'gruppi': 3}) == 'no')

    print('%d prove su %d' % (len(PASSATE), len(TOT)), flush=True)
    sys.exit(0 if len(PASSATE) == len(TOT) else 1)


if __name__ == '__main__':
    main()
