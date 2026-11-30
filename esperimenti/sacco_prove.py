# -*- coding: utf-8 -*-
"""IA46 (ia46): prove di codice. Solo testi inventati o non-Voynich; non legge il manoscritto.

    PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python esperimenti/sacco_prove.py
"""
import itertools
import os
import random
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import sacco_misura as SM        # noqa: E402
import sacco_controlli as SC     # noqa: E402

ok_tot = []


def prova(nome, ok, dettaglio=''):
    ok_tot.append(bool(ok))
    print(('OK   ' if ok else 'FALLITA ') + nome + ((' - ' + dettaglio) if dettaglio else ''), flush=True)


def prova_vicini():
    """Il vicinato a una modifica coincide con e3a86.una_modifica su coppie a caso (stesse parole, stesso filtro >= 3 segni)."""
    import e3a86_ripetizioni_riga as e3a86
    rnd = random.Random(1)
    tipi = set()
    while len(tipi) < 600:
        L = rnd.choice((2, 3, 4, 4, 5))
        tipi.add(tuple(rnd.choice('abcd') for _ in range(L)))
    nb = SM.vicini(tipi)
    lista = sorted(tipi)
    sbagli = n = pos = 0
    for a in lista:
        for b in lista:
            if len(a) >= 3 and len(b) >= 3:
                v = e3a86.una_modifica(a, b)
                w = b in nb.get(a, ())
                n += 1
                pos += v
                sbagli += v != w
    prova('vicini = e3a86.una_modifica', sbagli == 0 and pos > 100, '%d coppie, %d a una modifica, %d diverse' % (n, pos, sbagli))


def prova_atteso_esatto():
    """L'atteso esatto e' la media di O(d) su TUTTI gli ordini della riga (righe corte, con ripetizioni e parole a una modifica)."""
    rnd = random.Random(2)
    voc = [tuple(x) for x in ('aa', 'ab', 'abc', 'abd', 'bbc', 'abcd', 'a', 'cc')]
    peggiore = 0.0
    for prova_n in range(12):
        ws = [rnd.choice(voc) for _ in range(rnd.randint(5, 7))]
        nb = SM.vicini(set(ws) | set(voc))
        E = SM.contributi(ws, nb)[[1, 3]]
        somma = np.zeros((2, SM.DMAX))
        perm = set(itertools.permutations(range(len(ws))))
        tutte = list(itertools.permutations(ws))
        for p in tutte:
            somma += SM.contributi(list(p), nb)[[0, 2]]
        media = somma / len(tutte)
        peggiore = max(peggiore, float(np.abs(media - E).max()))
    prova('atteso esatto = media su tutti gli ordini', peggiore < 1e-9, 'scarto massimo %.2e' % peggiore)


def prova_senza_bordi():
    righe = [list('abcdefghij')]
    righe = [[tuple(x * 2) for x in r] for r in righe]
    nb = SM.vicini(set(righe[0]))
    S, n = SM.per_unita(righe, ['u'], nb, tolti=1)
    S2, n2 = SM.per_unita(righe, ["u"], nb, tolti=2, tolti_scelta=2)
    S0, n0 = SM.per_unita([righe[0][:9]], ['u'], nb, tolti=1)       # 9 parole: 7 interne, scartata
    prova('righe tenute: 10 parole con 1 tolta per lato si', n.sum() == 1 and n2.sum() == 0 and n0.sum() == 0,
          'tolti=1: %d, tolti=2: %d, riga di 9: %d' % (n.sum(), n2.sum(), n0.sum()))


def prova_controlli(boot=300):
    """Mondo inventato: negativo 1 sul sacco con bordi, positivo 1, e il segno dell'artefatto della misura vecchia."""
    unita = SC.unita_sintetica
    ris = {}
    base = SC.falso_manoscritto(11, n_righe=6000)
    sac = SC.rimescola_interne(base, 5)
    r = SC.misura_linee(sac, unita, 1, boot, 7)
    n = r['identica']
    print('  sacco con bordi, righe %d unita %d: O/E d1..d6 %s C %.3f [%.3f, %.3f]; E(1-6)=%.0f' % (
        r['righe'], r['unita'], ' '.join('%.2f' % n['d%d' % d]['v'] for d in range(1, 7)), n['C']['v'], n['C']['lo'], n['C']['hi'], n['d1-6']['E']))
    prova('sacco: le d stanno vicino a 1', all(0.8 <= n['d%d' % d]['v'] <= 1.2 for d in range(1, 7)))
    pos = SC.misura_linee(SC.memoria_corta(12, n_righe=6000), unita, 1, boot, 8)
    c = pos['identica']['C']
    print('  memoria corta: O/E d1-3 %.2f d4-6 %.2f C %.3f [%.3f, %.3f]' % (pos['identica']['d1-3']['v'], pos['identica']['d4-6']['v'], c['v'], c['lo'], c['hi']))
    prova('memoria corta: C >= 0,25 con intervallo sopra 0', SC.pos1_passa(pos))
    return base, sac


def prova_vecchia(base, sac):
    """La misura vecchia sul sacco con bordi (mondo inventato): deve mostrare che cosa fa; non e' un controllo da superare."""
    import sacco_dati as SD
    for nome, linee in (('mondo con bordi (non rimescolato)', base), ('mondo con bordi, interne rimescolate', sac)):
        pag = SD.pagine_strutturate(linee)
        import sacco_vecchia as SV
        v = SV.profilo(pag, 99)
        print('  vecchia su %s: eccesso 1-4 %s, 7-10 %s, rapporto %s' % (
            nome, v['eccesso_1_4'] and '%.5f' % v['eccesso_1_4'], v['eccesso_7_10'] and '%.5f' % v['eccesso_7_10'],
            v['rapporto'] and '%.2f' % v['rapporto']), flush=True)


if __name__ == '__main__':
    prova_vicini()
    prova_atteso_esatto()
    prova_senza_bordi()
    base, sac = prova_controlli()
    if '--vecchia' in sys.argv:
        prova_vecchia(base, sac)
    print('%d prove, %d riuscite' % (len(ok_tot), sum(ok_tot)))
    sys.exit(0 if all(ok_tot) else 1)
