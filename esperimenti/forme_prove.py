# -*- coding: utf-8 -*-
"""Prove di codice di ia47 (modulo, non e' un esperimento). Solo testi non Voynich: libri v21 in cache, libri giocattolo scritti qui, riscritture
della catena. Nessuna lettura del testo del Voynich (le intestazioni di pagina della ZL, solo i metadati, servono per le prove della dispersione).

    PYTHONHASHSEED=0 dati/cache/.venv_lm/Scripts/python esperimenti/forme_prove.py
"""
import os
import random
import sys
import time
from collections import Counter, OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import forme_dati as FD         # noqa: E402
import forme_misure as FM       # noqa: E402
import forme_controlli as FC    # noqa: E402

V21 = os.path.join(FD.CACHE, 'ia01_libri', 'a13.pkl')


def vicino(a, b):
    """Come e296.dist1: esattamente una modifica (sostituzione, aggiunta o tolta)."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def prova_errori():
    """errori_di (indice sulle sole parole frequenti) == definizione per forza bruta di e296/e350."""
    libro = FD.libro_pkl(V21)
    freq = Counter(w for _, _, ws in libro for w in ws)
    H = [w for w, n in freq.items() if n == 1]
    veloce = FM.errori_di(H, freq)
    F = [w for w, n in freq.items() if n >= FM.SOGLIA_FREQ]
    lento = {w for w in H if any(vicino(w, v) for v in F)}
    assert veloce == lento, (len(veloce), len(lento))
    # e350.simili_globali (sulle stringhe) da' lo stesso insieme
    import e350_sessioni as e350
    s = {''.join(w): w for w in freq}
    sim = e350.simili_globali(set(s))
    via350 = {w for w in H if any(freq[s[v]] >= FM.SOGLIA_FREQ for v in sim[''.join(w)] if v != ''.join(w))}
    assert via350 == veloce, (len(via350), len(veloce))
    print('errori: %d uniche, %d errori; indice veloce = forza bruta = e350.simili_globali' % (len(H), len(veloce)))


def stringhe(libro):
    return [(p, i, [''.join(w) for w in ws]) for p, i, ws in libro]


def prova_equivalenze():
    """a_nuove, a_comuni e il numero di forme nuove contro e363.analizza (stesso libro, parole come stringhe); d1 contro e361; e contro e365/e366."""
    import e363_giunture as e363
    libro = FD.libro_pkl(V21)
    rari = FM.segni_rari(libro)
    m, c = FM.analizza_parole(libro, rari)
    righe = [ws for _, _, ws in stringhe(libro)]
    o = e363.analizza(righe, FD.D, random.Random(363))
    assert o['forme_nuove'] == c['n_nuove363'], (o['forme_nuove'], c['n_nuove363'])
    assert abs(o['giunture_forme_nuove'] - m['a_nuove']) < 1e-9, (o['giunture_forme_nuove'], m['a_nuove'])
    assert abs(o['giunture_comuni'] - m['a_comuni']) < 0.01, (o['giunture_comuni'], m['a_comuni'])
    print('e363: forme nuove %d, giuntura %.4f (=), comuni %.4f (atteso esatto) contro %.4f (1000 estrazioni)' % (c['n_nuove363'], m['a_nuove'], m['a_comuni'], o['giunture_comuni']))
    # e361 (copia della sua logica, su stringhe)
    freq = Counter(w for r in righe for w in r)
    sim_err = {w for w, n in freq.items() if n == 1 and any(n2 >= 20 and vicino(tuple(FD.D(w)), tuple(FD.D(v))) for v, n2 in freq.items() if n2 >= 20)}
    U = {w: tuple(FD.D(w)) for w in freq}

    def tagli(w):
        u = U[w]
        return [(a, b) for k in range(2, len(u) - 1) for a, b in [(''.join(u[:k]), ''.join(u[k:]))] if freq.get(a, 0) >= 3 and freq.get(b, 0) >= 3]
    nuove = [w for w, n in freq.items() if n == 1 and len(U[w]) >= 5 and w not in sim_err]
    q = sum(bool(tagli(w)) for w in nuove) / len(nuove)
    assert len(nuove) == c['n_nuove361'] and abs(q - m['d1_nuove']) < 1e-9, (len(nuove), c['n_nuove361'], q, m['d1_nuove'])
    comuni = {}
    for w, n in freq.items():
        if n >= 5 and len(U[w]) >= 5:
            comuni.setdefault(len(U[w]), []).append(w)
    att = sum((lambda pool: sum(bool(tagli(x)) for x in pool) / len(pool))(comuni.get(len(U[w])) or comuni.get(len(U[w]) - 1) or comuni.get(len(U[w]) + 1) or [x for v in comuni.values() for x in v]) for w in nuove) / len(nuove)
    assert abs(att - m['d1_comuni']) < 1e-9, (att, m['d1_comuni'])
    print('e361: forme nuove %d, attaccate %.4f, comuni %.4f (uguali alla logica originale)' % (len(nuove), q, att))
    # d5 (e361: coppia delle parti vista altrove) e d4 (parti con >= 20 occorrenze)
    coppie = Counter((a, b) for r in righe for a, b in zip(r, r[1:]))
    att_w = [w for w in nuove if tagli(w)]
    viste = sum(any(coppie[t] > 0 for t in tagli(w)) for w in att_w) / len(att_w)
    pa = [tagli(w)[0][0] for w in att_w]
    pb = [tagli(w)[0][1] for w in att_w]
    rnd = random.Random(1)
    fondo = []
    for _ in range(400):
        bb = rnd.sample(pb, len(pb))
        fondo.append(sum(coppie[(a, b)] > 0 for a, b in zip(pa, bb)) / len(pa))
    assert abs(viste - m['d5_viste']) < 1e-9, (viste, m['d5_viste'])
    assert abs(sum(fondo) / len(fondo) - m['d5_fondo']) < 0.01, (sum(fondo) / len(fondo), m['d5_fondo'])
    F20 = {w for w, n in freq.items() if n >= 20}
    t20 = lambda w: any(''.join(U[w][:k]) in F20 and ''.join(U[w][k:]) in F20 for k in range(2, len(U[w]) - 1))
    assert abs(sum(t20(w) for w in nuove) / len(nuove) - m['d4_nuove']) < 1e-9
    print('d5: viste %.4f, fondo %.4f (campionato %.4f); d4 %.4f: uguali alla logica originale' % (viste, m['d5_fondo'], sum(fondo) / len(fondo), m['d4_nuove']))
    # e365 e e366
    nuova = {w for w in nuove} | {w for w, n in freq.items() if n == 1 and len(U[w]) < 5 and w not in sim_err}
    pos = Counter()
    for r in righe:
        for j, w in enumerate(r):
            if w in nuova:
                pos['prima' if j == 0 else ('ultima' if j == len(r) - 1 else 'x')] += 1
    tot = sum(pos.values())
    assert abs(pos['prima'] / tot - m['e_prima']) < 1e-9 and abs(pos['ultima'] / tot - m['e_ultima']) < 1e-9
    n366 = {w for w, n in freq.items() if n == 1 and len(U[w]) >= 3 and w not in sim_err}
    g = {'prima': [], 'ultima': [], 'mezzo': []}
    for (_, ini, _), r in zip(libro, righe):
        n = len(r)
        for j, w in enumerate(r):
            if w not in n366:
                continue
            if j == 0 and not ini and n >= 2:
                g['prima'].append(w)
            elif j == n - 1 and n >= 2:
                g['ultima'].append(w)
            elif 0 < j < n - 1:
                g['mezzo'].append(w)
    nota = lambda s: freq.get(s, 0) >= 2
    qi = sum(nota(''.join(U[w][1:])) for w in g['prima']) / len(g['prima'])
    qf = sum(nota(''.join(U[w][:-1])) for w in g['ultima']) / len(g['ultima'])
    assert abs(qi - m['e_togli_primo']) < 1e-9 and abs(qf - m['e_togli_ultimo']) < 1e-9, (qi, m['e_togli_primo'], qf, m['e_togli_ultimo'])
    print('e365: prima %.3f ultima %.3f; e366: togli primo %.3f, togli ultimo %.3f (uguali alla logica originale)' % (m['e_prima'], m['e_ultima'], qi, qf))
    # d2 e d3 a mano
    H = [w for w, n in freq.items() if n == 1 and len(U[w]) >= 2]
    d2 = sum(any(''.join(U[w][:k]) in freq and ''.join(U[w][k:]) in freq for k in range(1, len(U[w]))) for w in H) / len(H)
    assert abs(d2 - m['d2_uniche']) < 1e-9
    cop = [(a, b) for r in righe for a, b in zip(r, r[1:])]
    d3 = sum((a + b) in freq for a, b in cop) / len(cop)
    assert abs(d3 - m['d3_coppie']) < 1e-9
    print('d2 %.3f e d3 %.3f ricalcolati a mano: uguali' % (d2, d3))


def libro_giocattolo():
    """Libro finto con conteggi noti: 'aa' x30, 'ab' x25, 'ba' x6; uniche: 'aab' (due parole attaccate), 'xab' (segno raro x), 'ab' mai unica."""
    righe = []
    for i in range(30):
        righe.append(('f1r', i % 5 == 0, [('a', 'a'), ('a', 'b')]))
    for i in range(6):
        righe.append(('f1v', False, [('b', 'a'), ('a', 'a')]))
    righe.append(('f1v', False, [('a', 'a', 'b'), ('b', 'a')]))
    righe.append(('f1v', False, [('x', 'a', 'b'), ('a', 'b')]))
    return righe


def prova_giocattolo():
    libro = libro_giocattolo()
    freq = Counter(w for _, _, ws in libro for w in ws)
    rari = frozenset({'x'})
    m, c = FM.analizza_parole(libro, rari)
    assert c['n_uniche'] == 2 and c['n_parole'] == sum(freq.values())
    # 'aab' e 'xab' sono uniche; 'aab' e' a una modifica da 'ab' (freq 31>=20)? aab -> ab per tolta: errore. 'xab' -> 'ab' per tolta: errore.
    assert c['n_errori'] == 2 and m['c_errori'] == 1.0, (c, m['c_errori'])
    assert m['b_quota_segni'] == 1.0 and m['b_uniche_con_raro'] == 0.5
    assert m['f_uniche_100'] == 100.0 * 2 / c['n_parole']
    # d2: 'aab' = 'a'+'ab' o 'aa'+'b': 'a' non e' parola attestata ('a' solo come segno), 'aa' e 'b'? 'b' non e' parola; 'a'+'ab': 'a' no -> falso.
    print('giocattolo: uniche, errori, segni rari e quantita\' a posto')


def prova_riscrivi():
    libro = FD.libro_pkl(V21)
    tab = FC.catena(libro)
    r1 = FC.riscrivi(libro, tab, 1)
    r1b = FC.riscrivi(libro, tab, 1)
    r2 = FC.riscrivi(libro, tab, 2)
    assert r1 == r1b and r1 != r2
    assert [(p, i) for p, i, _ in r1] == [(p, i) for p, i, _ in libro]
    assert all(ws for _, _, ws in r1)
    units = {u for _, _, ws in libro for w in ws for u in w}
    assert all(u in units for _, _, ws in r1 for w in ws for u in w)
    nv, nr = sum(len(ws) for _, _, ws in libro), sum(len(ws) for _, _, ws in r1)
    print('riscrittura: stessa struttura (%d righe), parole %d contro %d del libro di partenza; deterministica' % (len(r1), nr, nv))


def prova_pianta():
    libro = FD.libro_pkl(V21)
    rari = FM.segni_rari(libro)
    p1, n1 = FC.pianta_attaccate(libro, 300, 5)
    assert n1 == 300 and sum(len(ws) for _, _, ws in p1) == sum(len(ws) for _, _, ws in libro) - 300
    assert [''.join(''.join(w) for w in ws) for _, _, ws in p1] == [''.join(''.join(w) for w in ws) for _, _, ws in libro]
    p2, n2 = FC.pianta_rari(libro, rari, 0.05, 6)
    freq = Counter(w for _, _, ws in libro for w in ws)
    H = sum(n == 1 for n in freq.values())
    assert n2 == int(round(0.05 * H)) and sum(len(ws) for _, _, ws in p2) == sum(len(ws) for _, _, ws in libro)
    cambiate = sum(a != b for (_, _, x), (_, _, y) in zip(libro, p2) for a, b in zip(x, y))
    assert cambiate == n2, (cambiate, n2)
    print('piantati: %d unioni (parole -%d), %d uniche con un segno raro (%d uniche in tutto, %d segni rari: %s)' % (n1, n1, n2, H, len(rari), ','.join(sorted(rari))))


def prova_verdetto_bordi():
    # z = 3 -> incerta; z = 5 e scarto 10% del vero -> incerta (scarto troppo piccolo); z = 5 e scarto 25% -> non rifatta; z = 1,9 -> rifatta
    assert FC.verdetto(1.30, 1.0, 0.0, 0.1)[2] == 'incerta'
    assert FC.verdetto(10.5, 10.0, 0.0, 0.1)[2] == 'incerta'
    assert FC.verdetto(1.5, 1.0, 0.0, 0.1)[2] == 'non rifatta'
    assert FC.verdetto(1.19, 1.0, 0.0, 0.1)[2] == 'rifatta'
    assert FC.verdetto(1.0, 1.0, 0.0, 0.0)[2] == 'non valutabile'
    z, sc, et = FC.verdetto(3.0, 1.0, 1.0, 1.0)
    assert abs(z - 2 / 2 ** 0.5) < 1e-12 and et == 'rifatta'
    print('verdetto: soglie e bordi provati')


def prova_jackknife():
    assert abs(FC.errore_jackknife([1, 2, 3, 4]) - (3 / 4 * 5) ** 0.5) < 1e-12
    libro = FD.libro_pkl(V21)
    meta = FD.meta_pagine()
    pieghe = FC.assegna_pieghe(libro, meta, 20, 4747)
    assert set(pieghe) == {p for p, _, _ in libro} and set(pieghe.values()) == set(range(20))
    # un bifoglio sta tutto nella stessa piega
    g = FC.gruppi_bifoglio(libro, meta)
    for k, pp in g.items():
        assert len({pieghe[p] for p in pp}) == 1
    tolti = sum(len(FC.sotto_libro(libro, pieghe, f)) for f in range(20))
    assert tolti == 19 * len(libro)
    print('jackknife: %d gruppi di bifogli in 20 pieghe, ogni riga tolta una volta su 20' % len(g))


def prova_dispersione():
    """Un libro con uniche tutte nello stesso bifoglio di uno strato deve dare un rapporto >> 1; con uniche sparse uniformemente ~1."""
    rnd = random.Random(1)
    lessico = [tuple(rnd.choice('adoeylk') for _ in range(rnd.randint(2, 5))) for _ in range(60)]
    meta, libro = {}, []
    for b in range(10):
        for lato in 'rv':
            p = 'f%d%s' % (b + 1, lato)
            meta[p] = {'Q': 'Q1', 'B': str(b), 'strato': 'H-A'}
    contatore = [0]

    def nuova():
        contatore[0] += 1
        return ('z', 'a', 'y') + tuple('qwertyuiop'[(contatore[0] // 10 ** i) % 10] for i in range(4))
    for dispersa in (False, True):
        libro = []
        for b in range(10):
            quota = 0.30 if (dispersa and b < 2) else (0.03 if dispersa else 0.07)
            for lato in 'rv':
                p = 'f%d%s' % (b + 1, lato)
                for r in range(10):
                    ws = [nuova() if rnd.random() < quota else rnd.choice(lessico) for _ in range(8)]
                    libro.append((p, r == 0, ws))
        g, nb = FM.dispersione(libro, meta, 300)
        print('dispersione (%s): %d bifogli, rapporti uniche %.2f, errori %.2f, nuove %.2f' % ('sessioni' if dispersa else 'uniforme', nb, g['g_rapporto_uniche'], g['g_rapporto_errori'], g['g_rapporto_nuove']))
        if dispersa:
            assert g['g_rapporto_uniche'] > 3
        else:
            assert 0.5 < g['g_rapporto_uniche'] < 1.6


def prova_trascrizione():
    """La lettura di una trascrizione nel formato ZL, su un file finto (testo latino travestito) scritto in dati/cache/ia47_prove: righe di paragrafo,
    inizi di paragrafo, parole con '?' scartate, glifi fusi."""
    cartella = os.path.join(FD.CACHE, 'ia47_prove')
    os.makedirs(cartella, exist_ok=True)
    percorso = os.path.join(cartella, 'finta_zl.txt')
    righe = ['# trascrizione finta per la prova del codice',
             '<f1r>      <! $Q=A $P=A $L=A $I=H>',
             '<f1r.1,@P0;H>      <%>pachys.qokeedy.dar.oiin',
             '<f1r.2,+P0;H>      qokchy.o?al.chedy.shey',
             '<f1r.3,&L0;H>       etichetta.sola',
             '<f1v>      <! $Q=A $P=A $L=A $I=H>',
             '<f1v.1,@P0;H>      <%>okchy.ar.al.ctheey']
    with open(percorso, 'w', encoding='latin-1', newline='\n') as f:
        f.write('\n'.join(righe) + '\n')
    rr = FD.libro_trascrizione(os.path.join('..', 'cache', 'ia47_prove', 'finta_zl.txt'))
    assert [(p, i) for p, i, _ in rr] == [('f1r', True), ('f1r', False), ('f1v', True)], rr
    assert rr[0][2][0] == ('p', 'a', 'ch', 'y', 's') and ('o', '?', 'a', 'l') not in rr[1][2] and len(rr[1][2]) == 3
    assert rr[2][2][3] == ('cth', 'e', 'e', 'y')
    os.remove(percorso)
    print('trascrizione finta: righe di paragrafo, inizi, parole con ? scartate e glifi fusi come previsto')


def prova_tempo():
    libro = FD.libro_pkl(V21)
    meta = FD.meta_pagine()
    rari = FM.segni_rari(libro)
    t0 = time.time()
    v = FM.misure_libro(libro, meta, rari, 200)
    t1 = time.time() - t0
    print('misure_libro su un libro v21: %.1f s (%d parole)' % (t1, v['n_parole']))
    print({k: round(x, 3) for k, x in v.items()})


if __name__ == '__main__':
    prova_errori()
    prova_equivalenze()
    prova_giocattolo()
    prova_riscrivi()
    prova_pianta()
    prova_verdetto_bordi()
    prova_jackknife()
    prova_dispersione()
    prova_trascrizione()
    prova_tempo()
    print('tutte le prove di unita\' riuscite')
