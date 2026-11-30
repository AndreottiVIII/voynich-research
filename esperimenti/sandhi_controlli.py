# -*- coding: utf-8 -*-
"""IA49 (ia49): i mondi finti dei controlli. Parole inventate (mai il Voynich, mai una lingua), righe e pagine finte della stessa
forma dei testi veri (pagine di 25 righe).

P1  stato libero: parole indipendenti; la scelta finale a/o segue uno STATO nascosto che ogni parola mantiene con probabilita' PERS
    (media 2-3 parole) e che la scelta rispecchia con forza EMI; non dipende dalla parola;
P2  concordanza: stesso testo; il 60% dei tipi con la scelta ha una classe FISSA (come il genere di un nome), gli altri prendono la
    classe del gruppo di 2-3 parole in cui stanno (come l'aggettivo);
P3  raccordo: l'ultima lettera n/m cambia per regola secondo l'iniziale della parola dopo nel 50% dei casi (P3b: nel 35%).
"""
import os
import sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import sandhi_dati as SD       # noqa: E402
import sandhi_scelte as SC     # noqa: E402

ALFABETO = list('bcdefghijklpqrstuvwxyz')       # niente a, o, n, m: sono le lettere scelte
N_TIPI = 1500
QUOTA_SCELTA = 0.40            # quota di tipi che portano la scelta
PERS = 0.6                     # P1: probabilita' che lo stato duri da una parola alla successiva (durata media 2,5 parole)
EMI = 0.60                     # P1: probabilita' che la scelta rispecchi lo stato (altrimenti moneta: K(1) circa EMI^2 * PERS)
QUOTA_FISSI = 0.60             # P2: tipi con classe fissa
QUOTA_REGOLA = 0.50            # P3: casi in cui la lettera segue la regola
MASSA_B = 0.50                 # P3: massa delle iniziali che chiamano 'm'
QUOTA_REGOLA_B = 0.35          # P3b: lo stesso mondo con la regola piu' debole (prova di sensibilita': l'effetto deve restare sopra 0,03)
MONDI = ('P1', 'P2', 'P3', 'P3b')


def lessico(rng):
    """(tronchi, pesi, porta_scelta): tronchi = tuple di lettere; pesi alla Zipf; porta_scelta = tipi con la scelta finale."""
    visti, tronchi = set(), []
    while len(tronchi) < N_TIPI:
        n = int(rng.integers(2, 6))
        t = tuple(str(x) for x in rng.choice(ALFABETO, size=n))
        if t not in visti:
            visti.add(t)
            tronchi.append(t)
    pesi = 1.0 / np.arange(1, N_TIPI + 1)
    pesi /= pesi.sum()
    porta = rng.random(N_TIPI) < QUOTA_SCELTA
    return tronchi, pesi, porta


def righe_da(parole, lunghezze):
    return SD.righe_finte(parole, lunghezze)


def mondo(nome, seme, n_parole=40000):
    """(Testo, scelta, descrizione). scelta = la Scelta da misurare (a/o finale per P1 e P2, n/m finale per P3)."""
    rng = np.random.default_rng(490000 + 100 * MONDI.index(nome) + seme)
    tronchi, pesi, porta = lessico(rng)
    tipo = rng.choice(N_TIPI, size=n_parole, p=pesi)
    lung = SD.LUNGHEZZE_PROVA
    # le righe: liste di indici di tipo
    righe, i, k = [], 0, 0
    while i < n_parole:
        n = lung[k % len(lung)]
        righe.append(list(tipo[i:i + n]))
        i += n
        k += 1
    quota_regola = QUOTA_REGOLA_B if nome == 'P3b' else QUOTA_REGOLA
    lettere = ('a', 'o') if nome in ('P1', 'P2') else ('m', 'n')     # valore 1 = 'a' oppure 'm'
    if nome == 'P1':
        valori = []
        for r in righe:
            stato, vv = int(rng.integers(0, 2)), []
            for t in r:
                if rng.random() > PERS:
                    stato = int(rng.integers(0, 2))
                vv.append(stato if rng.random() < EMI else int(rng.integers(0, 2)))
            valori.append(vv)
    elif nome == 'P2':
        fisso = rng.random(N_TIPI) < QUOTA_FISSI
        val_fisso = rng.integers(0, 2, size=N_TIPI)
        valori = []
        for r in righe:
            vv, a = [], 0
            while a < len(r):
                m = int(rng.integers(2, 4))
                gruppo = r[a:a + m]
                g = None
                for t in gruppo:
                    if porta[t] and fisso[t]:
                        g = int(val_fisso[t])
                        break
                if g is None:
                    g = int(rng.integers(0, 2))
                for t in gruppo:
                    vv.append(int(val_fisso[t]) if (porta[t] and fisso[t]) else g)
                a += m
            valori.append(vv)
    else:
        # P3: iniziali che chiamano 'm' (valore 1): iniziali piu' frequenti nel testo fino a MASSA_B
        massa = {}
        for t in tipo:
            massa[tronchi[t][0]] = massa.get(tronchi[t][0], 0.0) + 1.0 / n_parole
        B, tot = set(), 0.0
        for lettera, p in sorted(massa.items(), key=lambda kv: (-kv[1], kv[0])):
            if tot + p <= MASSA_B + 0.03:
                B.add(lettera)
                tot += p
        valori = []
        for r in righe:
            vv = []
            for a, t in enumerate(r):
                if a + 1 < len(r) and rng.random() < quota_regola:
                    vv.append(1 if tronchi[r[a + 1]][0] in B else 0)
                else:
                    vv.append(int(rng.integers(0, 2)))
            valori.append(vv)
    parole = []
    for r, vv in zip(righe, valori):
        rr = []
        for t, v in zip(r, vv):
            w = tronchi[t]
            if porta[t]:
                w = w + ((lettere[0] if v else lettere[1]),)
            rr.append(w)
        parole.append(rr)
    testo = SD.testo_da_righe('%s seme %d' % (nome, seme), parole, 0)
    scelta = SC.bordo(lettere[1], lettere[0], 'fine')       # valore 1 = lettere[0] (a oppure m)
    return testo, scelta, '%s: %d parole, %d tipi, %.0f%% con la scelta' % (nome, n_parole, N_TIPI, 100 * porta.mean())
