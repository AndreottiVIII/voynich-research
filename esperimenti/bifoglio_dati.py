# -*- coding: utf-8 -*-
"""IA60: il libro vero. Costruisce la lista dei bifogli (formato di bifoglio_misure) dalle intestazioni di pagina della ZL e dalle parole.

Unico punto del codice che tocca la trascrizione del Voynich. Le funzioni dei moduli bifoglio_misure e bifoglio_controlli lavorano solo su
liste di parole o numeri passate da qui. Gli import pesanti sono dentro le funzioni: le prove sui libri di prova non li fanno mai.

Un bifoglio e' (fascicolo Q, posto di piega B) con due fogli, ciascuno con recto e verso. Il primo foglio nel libro e' X, il secondo Y;
le pagine fisiche sono [Xr, Xv, Yr, Yv]. d = fogli del fascicolo (da intestazione, anche senza testo) fra X e Y; qpos = quanti fogli del
fascicolo stanno prima di X; nfogli = fogli noti del fascicolo. Se mancano fogli perduti d puo' essere sottostimato (limite dichiarato).
"""
import os
import sys
from collections import OrderedDict, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))


def intestazioni_e_pagine():
    import e308_libro_fisico as e308
    import e341_fonti as e341
    testa = e308.intestazioni()
    pag = e341.pagine()
    righe = {p: [w for r in [r for par in pars for r in par] for w in r] for p, pars in pag.items()}
    return testa, righe


def struttura(testa):
    """Solo dalle intestazioni (nessuna parola): lista di bifogli completi (due fogli, ciascuno con r e v) con d, qpos, nfogli e le 4 pagine."""
    per_q = defaultdict(dict)
    for p, h in testa.items():
        if h['Q'] and h['B'] and h['F']:
            per_q[h['Q']].setdefault(h['F'], []).append(p)
    rango, nfogli = {}, {}
    for q, fogli in per_q.items():
        ordinati = sorted(fogli, key=lambda f: min(testa[p]['ordine'] for p in fogli[f]))
        nfogli[q] = len(ordinati)
        for i, f in enumerate(ordinati):
            rango[(q, f)] = i
    bif = defaultdict(dict)
    for p, h in testa.items():
        if h['Q'] and h['B'] and h['F'] and h['lato'] in ('r', 'v'):
            bif[(h['Q'], h['B'])].setdefault(h['F'], {})[h['lato']] = p
    out = []
    for (q, b), fogli in bif.items():
        if len(fogli) != 2:
            continue
        f1, f2 = sorted(fogli, key=lambda f: rango[(q, f)])
        if not all(l in fogli[f1] for l in 'rv') or not all(l in fogli[f2] for l in 'rv'):
            continue
        out.append(dict(nome='%s%s' % (q, b), q=q, qpos=rango[(q, f1)], d=rango[(q, f2)] - rango[(q, f1)] - 1, nfogli=nfogli[q],
                        pagine_nomi=[fogli[f1]['r'], fogli[f1]['v'], fogli[f2]['r'], fogli[f2]['v']],
                        _ordine=min(testa[fogli[f1][l]]['ordine'] for l in 'rv')))
    out.sort(key=lambda b: b['_ordine'])
    return out


def libro_vero():
    """Restituisce (libro, forma). libro: bifogli con le pagine = liste di parole; forma: gli stessi bifogli con le sole lunghezze (per i libri di prova)."""
    testa, righe = intestazioni_e_pagine()
    libro, forma = [], []
    for b in struttura(testa):
        pagine = [righe.get(p, []) for p in b['pagine_nomi']]
        libro.append(dict(nome=b['nome'], q=b['q'], qpos=b['qpos'], d=b['d'], nfogli=b['nfogli'], pagine=pagine))
        forma.append(dict(nome=b['nome'], q=b['q'], qpos=b['qpos'], d=b['d'], nfogli=b['nfogli'], lens=[len(p) for p in pagine]))
    return libro, forma


def solo_forma():
    """Solo intestazioni: numeri di fascicoli e bifogli (fase 'conteggio' senza parole)."""
    import e308_libro_fisico as e308
    return struttura(e308.intestazioni())
