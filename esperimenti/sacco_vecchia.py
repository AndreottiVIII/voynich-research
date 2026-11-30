# -*- coding: utf-8 -*-
"""IA46 (ia46): la misura VECCHIA di e3a87/e3a88, rifatta tale e quale, per mostrare l'artefatto delle coppie lontane.

Vecchia = tutte le parole (bordi compresi), tutte le righe di ogni paragrafo, parole di almeno 3 segni, distanza fino a 30,
atteso = quota di parole identiche a distanza d nel testo riscritto riga per riga da una catena di segni di ordine 2 addestrata
sul testo stesso (5 riscritture). Eccesso(d) = vero(d) - riscritto(d). Il "calo" (e3a89, e3c84) = eccesso medio a 7-10 parole
diviso eccesso medio a 1-4 (medie pesate per le coppie, come e3a88.media).

La si usa sul manoscritto (voce vecchia, accanto) e sul manoscritto con le parole interne rimescolate (negativo 2).
"""
import os
import random
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))

TIPO = 'stessa riga'
VICINE, LONTANE = range(1, 5), range(7, 11)


def media(prof, dd):
    xs = [(prof[d]['eccesso'], prof[d]['coppie']) for d in dd if d in prof and prof[d]['eccesso'] is not None]
    w = sum(n for _, n in xs)
    return sum(e * n for e, n in xs) / w if w else None


def profilo(pagine, seme):
    """pagine: pagine -> paragrafi -> righe -> parole (tuple). Ritorna {d: {'coppie', 'vero', 'base', 'eccesso'}} per d = 1..30
    nelle coppie della stessa riga, e il rapporto lontane/vicine."""
    import e3a71_catene_ordini as e3a71
    import e3a78_cosa_spiega_la_catena as e3a78
    import e3a87_ripresa_distanza as e3a87
    rnd = random.Random(seme)
    per_par = [e3a87.conta_par(par) for pars in pagine for par in pars]
    vero = e3a87.somma(per_par)
    tab = e3a71.catena([r for pars in pagine for par in pars for r in par], e3a78.ORDINE)
    base = e3a87.somma([e3a87.conta_par(par) for _ in range(e3a78.RISCRITTURE) for pars in e3a78.riscrivi(pagine, tab, rnd) for par in pars])
    qv, qb = e3a87.quote(vero), e3a87.quote(base)
    prof = {}
    for d in range(1, e3a87.DMAX + 1):
        if vero[d, TIPO][1]:
            ecc = (qv[d, TIPO] - qb[d, TIPO]) if (d, TIPO) in qv and (d, TIPO) in qb else None
            prof[d] = {'coppie': int(vero[d, TIPO][1]), 'vero': qv.get((d, TIPO)), 'base': qb.get((d, TIPO)), 'eccesso': ecc}
    vic, lon = media(prof, VICINE), media(prof, LONTANE)
    return {'profilo': prof, 'eccesso_1_4': vic, 'eccesso_7_10': lon,
            'rapporto': (lon / vic) if (vic is not None and lon is not None and vic > 0) else None}
