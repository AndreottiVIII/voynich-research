# -*- coding: utf-8 -*-
"""Prove del codice di IA60. Mai la trascrizione del Voynich: solo libri di prova (bifoglio_controlli) e matrici scritte a mano.

    dati/cache/.venv_lm/Scripts/python esperimenti/bifoglio_prove.py [rapide]

Con "rapide" salta le prove lunghe (controlli completi). Le uscite delle prove vanno in dati/cache/ia60_prove/ (non in risultati/).
"""
import json
import os
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, '..'))
sys.path.insert(0, QUI)
import numpy as np                    # noqa: E402
import bifoglio_misure as BM          # noqa: E402
import bifoglio_controlli as BC       # noqa: E402

CARTELLA = os.path.join(RADICE, 'dati', 'cache', 'ia60_prove')
os.makedirs(CARTELLA, exist_ok=True)
RISULTATI = []


def prova(nome):
    def deco(f):
        def corri(*a, **k):
            t = time.time()
            try:
                f(*a, **k)
                RISULTATI.append((nome, True, ''))
                print('OK   %s (%.1f s)' % (nome, time.time() - t), flush=True)
            except Exception as e:                      # noqa: BLE001
                RISULTATI.append((nome, False, repr(e)))
                print('FALLITA %s: %r' % (nome, e), flush=True)
        corri.nome = nome
        return corri
    return deco


FORMA = BC.forma_standard()
MAPPA = lambda f, a: [f(x) for x in a]


def medie_sei(ordine, delta, seme, n0=100):
    libro = BC.libro_prova(FORMA, ordine, delta, seme)
    prep = BM.prepara(libro, n0, BC._id, seme + 1, 20)
    return BM.statistiche(prep)['principali']['sei']


@prova('forma standard: 46 bifogli, 25 principali con 100 parole, d = 6 4 2 0 nei fascicoli da 8')
def p_forma():
    assert len(FORMA) == 46
    d8 = sorted(b['d'] for b in FORMA if b['q'] == 'Q0')
    assert d8 == [0, 2, 4, 6], d8
    c = BM.conteggio(BC.libro_prova(FORMA, 'fila', 0.1, 1), 60)
    assert c['principali'] > 25 and c['centrali'] > 0, c


@prova('contrasti: matrice scritta a mano')
def p_contrasti():
    # un bifoglio: s12=.9 s13=.5 s14=.2 s23=.8 s24=.4 s34=.7
    S = np.zeros((4, 4))
    for (i, j), v in {(0, 1): .9, (0, 2): .5, (0, 3): .2, (1, 2): .8, (1, 3): .4, (2, 3): .7}.items():
        S[i, j] = S[j, i] = v
    A, B, C, F = BM.contrasti(S, np.array([[0, 1, 2, 3]]))
    croce = (.5 + .4) / 2
    assert abs(A[0] - (.8 - croce)) < 1e-12 and abs(B[0] - (.2 - croce)) < 1e-12
    assert abs(C[0] - ((.9 + .7) / 2 - .8)) < 1e-12 and abs(F[0] - ((.9 + .8 + .7) / 3 - (.5 + .2 + .4) / 3)) < 1e-12


@prova('verdetto: tabella delle regole scritte prima')
def p_verdetto():
    a = BM.ALFA_TEST / 2
    n = 0.5
    V = lambda **k: BM.verdetto(dict(A_piu=k.get('A', n), B_piu=k.get('B', n), C_piu=k.get('C', n), F_piu=k.get('F', n)))
    assert V() == 'nessun ordine distinguibile'
    assert V(A=a, B=a) == 'un lato alla volta'
    assert V(B=a) == 'un lato alla volta'
    assert V(A=a, F=a) == 'in fila'
    assert V(F=a) == 'in fila'
    assert V(C=a) == 'annidato'
    assert V(C=a, F=a) == 'annidato'
    assert V(A=a) == 'misto'
    assert V(B=a, C=a) == 'misto'
    assert V(A=a, C=a) == 'misto'
    assert V(F=a, B=a) == 'un lato alla volta'


@prova('scala di n0: la prima soglia con almeno 20 principali; None se nessuna')
def p_scala():
    lib = BC.libro_prova(FORMA, 'fila', 0.1, 3)
    n0 = BM.scegli_n0(lib)
    assert n0 in BM.SCALA_N0
    poche = [dict(b, pagine=[p[:50] for p in b['pagine']]) for b in lib]
    assert BM.scegli_n0(poche) is None


@prova('rimescolamento nel fascicolo: stesse pagine, stessi fascicoli, bifogli diversi')
def p_rimescola():
    lib = BC.libro_prova(FORMA, 'lato', 0.2, 4)
    r = BC.rimescola_nel_fascicolo(lib, 9)
    for q in {b['q'] for b in lib}:
        a = sorted(tuple(p.tolist()) for b in lib if b['q'] == q for p in b['pagine'])
        b2 = sorted(tuple(p.tolist()) for b in r if b['q'] == q for p in b['pagine'])
        assert a == b2
    assert any(not np.array_equal(x['pagine'][0], y['pagine'][0]) for x, y in zip(lib, r))
    assert [b['d'] for b in lib] == [b['d'] for b in r]


@prova('i tre ordini piantati danno i tre disegni attesi (forza media)')
def p_disegni():
    f = np.mean([[v for v in medie_sei('fila', 0.4, 30 + i).values()] for i in range(6)], axis=0)
    l = np.mean([[v for v in medie_sei('lato', 0.4, 40 + i).values()] for i in range(6)], axis=0)
    a = np.mean([[v for v in medie_sei('annidato', 0.4, 50 + i).values()] for i in range(6)], axis=0)
    # ordine delle colonne: s12 s13 s14 s23 s24 s34
    assert f[0] > f[1] > f[2] and f[3] > f[4] and f[5] > f[2], f           # in fila: cala con la distanza
    assert l[3] > l[1] and l[2] > l[1] and l[2] > l[0] and l[3] > l[4], l   # un lato alla volta: 2-3 e 1-4 alti
    assert a[0] > a[3] and a[5] > a[3] and a[0] > a[1], a                    # annidato: 1-2 e 3-4 alti


@prova('nullo: media zero e stessi numeri con lo stesso seme')
def p_nullo():
    lib = BC.libro_prova(FORMA, 'fila', 0.0, 8)
    prep = BM.prepara(lib, 100, BC._id, 9, 10)
    n1 = BM.nullo(prep, 600, 5)
    n2 = BM.nullo(prep, 600, 5, blocco=100)
    assert all(abs(float(x.mean())) < 4 * float(x.std()) / 600 ** .5 + 1e-9 for x in n1), [float(x.mean()) for x in n1]
    assert np.allclose(n1[0].shape, (600,)) and len(n1) == 4
    # il blocco cambia i numeri casuali estratti: la forma della distribuzione no
    assert abs(float(n1[0].std()) - float(n2[0].std())) < 0.3 * float(n1[0].std())


@prova('G cresce con la deriva e la taratura ritrova il passo di un libro noto')
def p_taratura():
    g = lambda d, i=0: BM.statistica_G(BM.prepara(BC.libro_prova(FORMA, 'fila', d, 60 + i), 100, BC._id, 61 + i, 10))[0]
    assert np.mean([g(0.05, i) for i in range(3)]) < np.mean([g(0.15, i) for i in range(3)]) < np.mean([g(0.3, i) for i in range(3)])
    g_obs = float(np.mean([g(0.15, 100 + i) for i in range(4)]))
    d, nota = BC.calibra(FORMA, 'fila', g_obs, 100, 10, 77, MAPPA, None)
    assert nota == 'ok' and 0.10 < d < 0.23, (d, nota)
    d2, nota2 = BC.calibra(FORMA, 'fila', 5.0, 100, 10, 77, MAPPA, None, passi=2)
    assert nota2 == 'sopra' and d2 == BC.DELTA_MAX


@prova('base di partenza dai pesi veri: libro con lw0 dato')
def p_lw0():
    lw0 = -np.log(np.arange(1, 400, dtype=float) ** 1.2)
    lib = BC.libro_prova(FORMA, 'fila', 0.2, 12, lw0=lw0)
    assert max(int(p.max()) for b in lib for p in b['pagine']) < 399
    prep = BM.prepara(lib, 100, BC._id, 13, 5)
    assert prep['N'] > 100


@prova('pochi bifogli principali: esito "troppo pochi", nessun test')
def p_pochi():
    forma = [b for b in FORMA if b['q'] in ('Q0', 'Q1')]
    lib = BC.libro_prova(forma, 'fila', 0.3, 14)
    prep = BM.prepara(lib, 60, BC._id, 15, 5)
    r = BM.test(prep, 200, 3)
    assert r['esito'] == 'troppo pochi' and 'p' not in r


@prova('una prova con un solo livello: tre ordini ritrovati con deriva forte, nessuno senza deriva (20 libri)')
def p_piccola():
    n = 20
    for o in BC.ORDINI:
        r = MAPPA(BC.una_prova, [(FORMA, o, 0.5, 100, 900 + i, 20, 500, False, None) for i in range(n)])
        q = sum(1 for e, _ in r if e == BC.NOMI_ORDINE[o]) / n
        assert q >= 0.6, (o, q)
    r0 = MAPPA(BC.una_prova, [(FORMA, 'fila', 0.0, 100, 950 + i, 20, 500, False, None) for i in range(n)])
    assert sum(1 for e, _ in r0 if e != 'nessun ordine distinguibile') <= 3


@prova('uscita senza parole: solo numeri e verdetti (corsa su libro di prova)')
def p_uscita():
    usc = os.path.join(CARTELLA, 'uscita_prova')
    os.makedirs(usc, exist_ok=True)
    env = dict(os.environ, SENZA_VOYNICH60='1', USCITA60=usc, N_PERM60='300', N_CTRL60='6', N_PERM_CTRL60='100', R60='6', N_LIV60='0', PYTHONIOENCODING='utf-8')
    r = subprocess.run([sys.executable, '-I', os.path.join(QUI, 'ia60_ordine_pagine_bifoglio.py')], env=env, capture_output=True, text=True, cwd=RADICE)
    assert r.returncode == 0, r.stderr[-800:]
    j = json.load(open(os.path.join(usc, 'ia60_bifoglio.json'), encoding='utf-8'))
    assert j['senza_voynich'] is True and 'taratura' in j and 'controlli' in j

    def stringhe(x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from stringhe(v)
        elif isinstance(x, list):
            for v in x:
                yield from stringhe(v)
        elif isinstance(x, str):
            yield x
    consentite = set(BC.NOMI_ORDINE.values()) | {'nessun ordine distinguibile', 'misto', 'troppo pochi', 'ok', 'sotto', 'sopra', 'tutto', 'conteggio', 'ia60_bifoglio'}
    estranee = [s for s in stringhe(j) if s not in consentite and not s.startswith('cancello') and not s.startswith('troppo pochi') and not s.startswith('solo ')]
    assert not estranee, estranee[:5]
    assert 'cancello_passato' in j


@prova('struttura dalle intestazioni finte: d, qpos, nfogli, bifogli incompleti scartati')
def p_struttura():
    import bifoglio_dati as BD
    testa, k = {}, 0
    for i in range(1, 9):                       # fascicolo A: 8 fogli, bifogli (1,8) (2,7) (3,6) (4,5)
        for l in 'rv':
            testa['f%d%s' % (i, l)] = dict(Q='A', F='f%d' % i, B=str(min(i, 9 - i)), lato=l, ordine=k)
            k += 1
    for i in (9, 10):                           # fascicolo B: bifoglio (9,10) completo e bifoglio con un solo foglio
        for l in 'rv':
            testa['f%d%s' % (i, l)] = dict(Q='B', F='f%d' % i, B='1', lato=l, ordine=k)
            k += 1
    testa['f11r'] = dict(Q='B', F='f11', B='2', lato='r', ordine=k)
    testa['f11v'] = dict(Q='B', F='f11', B='2', lato='v', ordine=k + 1)
    out = BD.struttura(testa)
    per = {b['nome']: b for b in out}
    assert sorted(per) == ['A1', 'A2', 'A3', 'A4', 'B1'], sorted(per)
    assert [per['A%d' % j]['d'] for j in (1, 2, 3, 4)] == [6, 4, 2, 0]
    assert [per['A%d' % j]['qpos'] for j in (1, 2, 3, 4)] == [0, 1, 2, 3]
    assert per['A1']['nfogli'] == 8 and per['B1']['nfogli'] == 3 and per['B1']['d'] == 0
    assert per['A2']['pagine_nomi'] == ['f2r', 'f2v', 'f7r', 'f7v']


@prova('parallelismo: stessi risultati con 1 e con 2 processi')
def p_parallelo():
    import multiprocessing as mp
    args = [(FORMA, 'lato', 0.3, 100, 400 + i, 10, 200, False, None) for i in range(4)]
    a = MAPPA(BC.una_prova, args)
    with mp.get_context('spawn').Pool(2) as pool:
        b = pool.map(BC.una_prova, args, chunksize=2)
    assert [x[0] for x in a] == [x[0] for x in b]
    assert all(abs(x[1]['A'] - y[1]['A']) < 1e-12 for x, y in zip(a, b))


@prova('controlli completi (cancello) su libri di prova: tabella di potenza per livello di deriva')
def p_controlli(lungo):
    n = 100 if lungo else 30
    out = {}
    for d in (0.1, 0.25, 0.4, 0.6):
        t = time.time()
        deltas = {o: d for o in BC.ORDINI}
        ctrl, ok = BC.controlli(FORMA, 100, deltas, n, 1000, 20, MAPPA, 60, None, None, 0)
        out['%.2f' % d] = dict(ok=ok, **{o: dict(riconosciuto=ctrl[o]['quota_riconosciuti'], falsi_rimescolati=ctrl[o]['quota_falsi_con_pagine_rimescolate']) for o in BC.ORDINI},
                               senza_deriva=ctrl['senza_deriva']['quota_falsi'], falsi_in_tutto=ctrl['falsi_allarmi_in_tutto']['quota'], secondi=round(time.time() - t))
        print('   passo %.2f:' % d, out['%.2f' % d], flush=True)
    json.dump(out, open(os.path.join(CARTELLA, 'ia60_controlli_prova.json'), 'w'), indent=1)
    # i negativi devono reggere a tutti i livelli (il cancello puo' non passare per la potenza, mai per i falsi allarmi)
    for d, v in out.items():
        assert v['falsi_in_tutto'] <= BC.G_NEGATIVO, (d, v)


if __name__ == '__main__':
    rapide = len(sys.argv) > 1 and sys.argv[1] == 'rapide'
    for f in (p_forma, p_contrasti, p_verdetto, p_scala, p_rimescola, p_disegni, p_nullo, p_taratura, p_lw0, p_pochi, p_piccola, p_uscita, p_struttura, p_parallelo):
        f()
    if not rapide:
        p_controlli(True)
    buone = sum(1 for _, ok, _ in RISULTATI if ok)
    print('\nProve: %d su %d' % (buone, len(RISULTATI)))
    sys.exit(0 if buone == len(RISULTATI) else 1)
