# -*- coding: utf-8 -*-
"""IA56: controlli su libri sintetici (nessun testo del Voynich, nessuna trascrizione).

Libro sintetico: N unita' (bifogli) con un ordine vero; il vocabolario deriva lungo l'ordine vero (passeggiata a caso sui logaritmi dei pesi
delle parole, passo `deriva`); la rilegatura e' un ordine casuale indipendente dall'ordine vero (come nel Voynich, dove la rilegatura
non e' l'ordine di scrittura) e i fascicoli sono blocchi consecutivi della rilegatura.

Controllo positivo: coppie fisiche = coppie di unita' vicine nell'ordine vero e in fascicoli diversi; il test a permutazione deve dare
p < 0,01 in almeno il 90% dei libri, a un livello di deriva in cui la ricostruzione ritrova abbastanza dei veri vicini.
Controllo negativo A: coppie lontane nell'ordine vero (distanza almeno meta' dei posti). Negativo B: nessuna deriva (il testo non porta
l'ordine) e coppie "vicine" nell'etichetta: i falsi positivi devono essere al piu' il 5%.
"""
import math
import os
import random
import sys
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import fisico_misure as FM                    # noqa: E402

LIVELLI = OrderedDict([('debole', 0.15), ('medio', 0.25), ('forte', 0.40)])   # passo della deriva dei logaritmi dei pesi
G_POSITIVO = 0.90
G_NEGATIVO = 0.05
G_RITROVATI = 0.50      # livello di riferimento: il piu' debole in cui la ricostruzione ritrova almeno meta' dei veri vicini


def libro(n_unita, deriva, n_righe, parole_riga, vocabolario, quire, seme):
    """Restituisce (U, ordine_vero, fascicolo_di_unita'). Parole: 'w<numero>' (non sono EVA: la normalizzazione e' l'identita')."""
    rnd = random.Random(seme)
    log_pesi = [-math.log(r + 1.0) for r in range(vocabolario)]       # Zipf
    pos_pesi = []
    for _ in range(n_unita):
        pos_pesi.append(list(log_pesi))
        log_pesi = [x + deriva * rnd.gauss(0, 1) for x in log_pesi]
    legatura = list(range(n_unita))
    rnd.shuffle(legatura)                                              # unita' (posto vero) -> rango di rilegatura
    U, fasc = OrderedDict(), {}
    vocab = ['w%d' % i for i in range(vocabolario)]
    for pos in range(n_unita):
        w = [math.exp(x) for x in pos_pesi[pos]]
        cum, t = [], 0.0
        for x in w:
            t += x
            cum.append(t)
        righe = [rnd.choices(vocab, cum_weights=cum, k=parole_riga) for _ in range(n_righe)]
        nome = 'u%02d' % pos
        U[nome] = dict(righe=righe, primo=legatura[pos], sezione='X', mano='1', lingua='A')
        fasc[nome] = legatura[pos] // quire
    return U, ['u%02d' % p for p in range(n_unita)], fasc


def coppie_fisiche(ordine_vero, fasc, k, vicine, rnd):
    """k coppie di unita' (nomi) o vicine nell'ordine vero o lontane (almeno meta' dei posti); sempre in fascicoli diversi."""
    n = len(ordine_vero)
    cand = []
    for i in range(n):
        for j in range(i + 1, n):
            ok = (j - i == 1) if vicine else (j - i >= n // 2)
            if ok and fasc[ordine_vero[i]] != fasc[ordine_vero[j]]:
                cand.append((ordine_vero[i], ordine_vero[j]))
    rnd.shuffle(cand)
    return cand[:k]


def ritrovati(ordine, ordine_vero):
    """Quota delle coppie consecutive vere che nell'ordine ricostruito sono ancora consecutive (il verso non conta)."""
    r = {n: i for i, n in enumerate(ordine)}
    ok = sum(1 for a, b in zip(ordine_vero, ordine_vero[1:]) if abs(r[a] - r[b]) == 1)
    return ok / (len(ordine_vero) - 1)


def una_prova(e150, livello_deriva, vicine, n_coppie, n_perm, seme, n_unita=24, n_righe=30, parole_riga=8, vocabolario=300, quire=4):
    """Una prova completa: libro, ordine ricostruito, coppie, test. Restituisce dict."""
    U, ordine_vero, fasc = libro(n_unita, livello_deriva, n_righe, parole_riga, vocabolario, quire, seme)
    gruppi = FM.gruppi_di(U)
    nomi = gruppi[('1', 'A')]
    ordine, _ = FM.ordina_gruppo(U, nomi, lambda w: w, e150)
    rnd = random.Random(seme + 7)
    cp = coppie_fisiche(ordine_vero, fasc, n_coppie, vicine, rnd)
    coppie_u = [(a, b, 'k%d' % i) for i, (a, b) in enumerate(cp)]
    res = FM.test_vicinanza(coppie_u, {('1', 'A'): ordine}, fasc, n_perm, seme + 11)
    res['ritrovati'] = ritrovati(ordine, ordine_vero)
    res['n_coppie'] = len(cp)
    return res


def controlli(e150, n_libri, n_perm, n_coppie=10, seme=56, avanzamento=None):
    """Tutti i controlli. Restituisce (dict risultati, cancello_passato: bool, livello_riferimento)."""
    out = OrderedDict()
    for nome, d in LIVELLI.items():
        pos = neg = 0
        rit = []
        for i in range(n_libri):
            s = seme * 1000 + i
            rp = una_prova(e150, d, True, n_coppie, n_perm, s)
            rn = una_prova(e150, d, False, n_coppie, n_perm, s)
            pos += (rp['p'] is not None and rp['p'] < FM.SOGLIA_P)
            neg += (rn['p'] is not None and rn['p'] < FM.SOGLIA_P)
            rit.append(rp['ritrovati'])
            if avanzamento:
                avanzamento(nome, i)
        out[nome] = OrderedDict([('deriva', d), ('rilevato_vicine', pos / n_libri), ('falsi_positivi_lontane', neg / n_libri),
                                 ('veri_vicini_ritrovati_media', sum(rit) / len(rit))])
    # negativo B: nessuna deriva (il testo non porta l'ordine), coppie "vicine" nell'etichetta
    fp = 0
    rit = []
    for i in range(n_libri):
        r = una_prova(e150, 0.0, True, n_coppie, n_perm, seme * 1000 + 500 + i)
        fp += (r['p'] is not None and r['p'] < FM.SOGLIA_P)
        rit.append(r['ritrovati'])
        if avanzamento:
            avanzamento('senza deriva', i)
    out['senza deriva'] = OrderedDict([('deriva', 0.0), ('falsi_positivi_vicine', fp / n_libri), ('veri_vicini_ritrovati_media', sum(rit) / len(rit))])
    # cancello: livello di riferimento = il piu' debole con ritrovati >= G_RITROVATI
    rif = next((n for n in LIVELLI if out[n]['veri_vicini_ritrovati_media'] >= G_RITROVATI), None)
    neg_ok = all(out[n]['falsi_positivi_lontane'] <= G_NEGATIVO for n in LIVELLI) and out['senza deriva']['falsi_positivi_vicine'] <= G_NEGATIVO
    pos_ok = rif is not None and out[rif]['rilevato_vicine'] >= G_POSITIVO
    return out, bool(pos_ok and neg_ok), rif
