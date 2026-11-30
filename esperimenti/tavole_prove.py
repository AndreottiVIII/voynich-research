# -*- coding: utf-8 -*-
"""IA58 (ia58): prove di codice. Solo tavole costruite col calcolo, testi inventati e tavole vere (non Voynich); non legge il manoscritto.

    PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python esperimenti/tavole_prove.py
"""
import os
import random
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import sacco_dati as SD          # noqa: E402
import sacco_misura as SM        # noqa: E402
import tavole_costruzione as TC  # noqa: E402
import tavole_fonti as TF        # noqa: E402
import tavole_misura as TM       # noqa: E402

ok_tot = []


def prova(nome, ok, dettaglio=''):
    ok_tot.append(bool(ok))
    print(('OK   ' if ok else 'FALLITA ') + nome + ((' - ' + dettaglio) if dettaglio else ''), flush=True)


def prova_calcolo():
    prova('calcoli di controllo (Pasqua 1066 e 1492, concorrenti, lettere, romani, date)', TC.controlla())
    t = TC.tavola_pasquale()
    lung = [len(r) for r in t]
    prova('tavola pasquale: 532 righe, 10-12 caselle, anni da DXXXII a MLXIII', len(t) == 532 and min(lung) >= 10 and max(lung) <= 12
          and ''.join(t[0][0]) == 'DXXXII' and ''.join(t[-1][0]) == 'MLXIII', 'caselle per riga %d-%d, totale %d' % (min(lung), max(lung), sum(lung)))
    # il ciclo di 532 anni ricomincia uguale (solo sulle date di Pasqua nel calendario giuliano)
    a = [TC.pasqua_giuliana(Y)[0] for Y in range(532, 1064 - 532)]
    prova('Pasqua giuliana: periodo di 532 anni', all(TC.pasqua_giuliana(Y)[0] == TC.pasqua_giuliana(Y + 532)[0] for Y in range(1, 600)))
    # Pasqua sempre di domenica
    dom = all(TC.giorno_settimana(Y, *TC.pasqua_giuliana(Y)[0]) == 0 for Y in range(532, 1064))
    prova('la Pasqua calcolata cade sempre di domenica', dom)
    # la luna XIV non e' prima del 21 marzo e Pasqua e' dopo la luna XIV
    ok = True
    for Y in range(532, 1064):
        (mp, gp), (ml, gl), luna = TC.pasqua_giuliana(Y)
        ok = ok and 15 <= luna <= 21 and (ml, gl) >= (3, 21)
    prova('luna di Pasqua fra 15 e 21, luna XIV dal 21 marzo', ok)
    c = TC.calendario_perpetuo()
    lun, doppi = TC.luna_nuova_per_giorno()
    n_gn = sum(len(v) for v in lun.values())
    prova('calendario perpetuo: 31 righe e 365 giorni', len(c) == 31 and sum(1 for r in c for w in r if w[0] in 'ABCDEFG' and len(w) == 1) == 365,
          'caselle %d, numeri aurei in calendario %d (attesi circa 235), giorni con due numeri %d' % (sum(len(r) for r in c), n_gn, doppi))
    sott = _con_sottrattivo()
    prova('romani sottrattivi: altra scrittura, stesse caselle', sott)


def _con_sottrattivo():
    TC.imposta_sottrattivo(True)
    try:
        a = TC.tavola_pasquale()
    finally:
        TC.imposta_sottrattivo(False)
    b = TC.tavola_pasquale()
    return len(a) == len(b) and a != b and any(''.join(w) == 'XIX' for r in a for w in r)


def prova_fonti():
    t = TF.tavole_vere()
    k, kt, f, l = t['K calendario (numeri)'], t['K calendario (con le parole dei santi)'], t['F feste mobili 50 anni'], t['L tavola delle letture']
    prova('calendario vero: 365 giorni, una lettera per giorno', len(k) == 365 and all(''.join(r[-1]) in list('ABCDEFG') for r in k), '%d parole' % sum(len(r) for r in k))
    prova('calendario vero: 19 numeri aurei (uno per numero, fra il 21 marzo e il 18 aprile)', sum(1 for r in k if len(r) == 3) == 19, '%d righe con numero aureo' % sum(1 for r in k if len(r) == 3))
    prova('feste mobili: 50 anni, 1912-1961, 20 pezzi circa per riga', len(f) == 50 and ''.join(f[0][0]) == '1912' and ''.join(f[-1][0]) == '1961' and all(18 <= len(r) <= 22 for r in f),
          'pezzi per riga %d-%d' % (min(len(r) for r in f), max(len(r) for r in f)))
    prova('tavola delle letture: righe con piu pezzi (400-450 righe)', 380 <= len(l) <= 460, '%d righe, %d pezzi' % (len(l), sum(len(r) for r in l)))
    prova('parole con testo >= parole senza testo', sum(len(r) for r in kt) > sum(len(r) for r in k))


def prova_misura(boot=500):
    """Su testi a caso (livello del caso per costruzione) la lettura A deve dare 1; con l'accanto evitato, molto meno; sulle tavole la misura gira."""
    lung = SD.lunghezze_sintetiche()
    t = TC.tavola_pasquale()
    pos, neg = [], []
    for s in range(1, 41):
        f = TM.testo_a_caso(t, s)
        pos.append(TM._misura_righe(*_rr(f, lung), boot, 100 + s, len(f), una_modifica=False))
        g = TM.testo_a_caso(t, s, senza_ripetere=True)
        neg.append(TM._misura_righe(*_rr(g, lung), boot, 200 + s, len(g), una_modifica=False))
    vp, vn = TM.valuta_pos(pos), TM.valuta_neg(neg)
    print('  testo a caso (40 semi): medie %s, d1 contiene 1 in %d, C contiene 0 in %d; evitamento: O/E(1) medio %.2f, semi bene %d' % (
        {k: round(v, 2) for k, v in vp['medie_OE'].items()}, vp['semi_d1_contiene_1'], vp['semi_C_contiene_0'], vn['OE1_medio'], vn['semi_bene']), flush=True)
    prova('testo a caso: il controllo positivo passa (media a meno di max(0,05; 2 errori standard) da 1; copertura 80%)', vp['passa'])
    prova('testo con accanto evitato: O/E(1) <= 0,6', vn['OE1_medio'] <= 0.6)
    # la misura gira sulla tavola pasquale (lettura A e B) e sul calendario (A e B): solo formato, non c'e' atteso
    for nome, tab in (('pasquale', t), ('calendario', TC.calendario_perpetuo())):
        a = TM.misura_A(tab, lung, boot, 5)
        b = TM.misura_B(tab, boot, 6)
        print('  %s: A righe %d attese d1 %.0f O/E(1) %.2f  B: %s' % (nome, a['righe'], a['identica']['d1']['E'], a['identica']['d1']['v'],
                                                              'non misurabile' if b is None else 'righe %d attese d1 %.0f O/E(1) %.2f' % (b['righe'], b['identica']['d1']['E'], b['identica']['d1']['v'])), flush=True)
        prova('misura %s: lettura A con intervalli e giudizio' % nome, a is not None and 'giudizio' in a and a['identica']['d1']['lo'] is not None)
    # la variante "un segno in piu'": l'identita' non cambia, solo le caselle di un segno entrano
    u = TM.con_un_segno_in_piu(t)
    prova('un segno in piu: stesso numero di caselle e di tipi distinti', sum(len(r) for r in u) == sum(len(r) for r in t) and len({w for r in u for w in r}) == len({w for r in t for w in r}))


def _rr(flusso, lung):
    rr = SD.righe_finte(flusso[:SD.TETTO_PAROLE], lung)
    return rr, TM.unita_righe(len(rr))


def prova_giudizio():
    """`giudizio` sui numeri a mano: dentro la fascia e piatto, sotto la fascia, pochi dati."""
    def x(d1, d23, d46, c23, E=100):
        g = lambda v: {'v': v, 'lo': v - 0.1, 'hi': v + 0.1, 'E': E, 'O': None}
        return {'identica': {'d1': g(d1), 'd2-3': g(d23), 'd4-6': g(d46), 'C': g(d1)}, 'C23': {'v': c23, 'lo': c23 - 0.1, 'hi': c23 + 0.1}}
    a = TM.giudizio(x(0.9, 1.0, 1.05, 0.0))
    b = TM.giudizio(x(0.5, 1.0, 1.05, 0.0))
    c = TM.giudizio(x(0.9, 1.0, 1.05, 0.0, E=10))
    d = TM.giudizio(x(0.9, 1.0, 1.4, -0.4))
    prova('giudizio: come il Voynich / evita / pochi dati / profilo non piatto', a['come_voynich'] and not b['fascia'] and not c['misurabile'] and a['piatto'] and not d['piatto'])


if __name__ == '__main__':
    prova_calcolo()
    prova_fonti()
    prova_giudizio()
    prova_misura()
    print('%d prove, %d riuscite' % (len(ok_tot), sum(ok_tot)))
    sys.exit(0 if all(ok_tot) else 1)
