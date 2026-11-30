# -*- coding: utf-8 -*-
"""IA48: testi finti nel formato delle trascrizioni (liste di trascrizione.Riga), per provare il codice senza toccare il Voynich.

Il mondo finto ha pagine, sezioni, lingue, mani e paragrafi di lunghezza varia; l'inizio di riga segue un "arco" (il profilo
delle classi cambia con la distanza dall'inizio e dalla fine del paragrafo e con la sezione), con un evitamento della classe
della riga sopra e, se `catena` > 0, una catena a senso unico (con probabilita' `catena` la classe e' il "successore" di quella
della riga sopra). Le altre parole sono pescate da un vocabolario di tipi con legge di Zipf; una parte sono parole qo-/o- con
gallows la cui scelta dipende dal tipo e dalla pagina. Le parole sono inventate (lettere EVA a caso): nessun testo vero.
"""
import os, sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import trascrizione
import margine_dati as MD

SEZIONI = ('H', 'S', 'B', 'T')
PESI_SEZ = (0.40, 0.25, 0.20, 0.15)
LINGUE = ('A', 'B')
MANI = ('1', '2', '3', '4')
GALLOWS = ('k', 't', 'p', 'f')
CODE = ('e', 'ee', 'ed', 'eed', 'edy', 'eedy', 'ey', 'eey', 'y', 'ol', 'or', 'ar', 'al', 'aiin', 'ain', 'chedy', 'shedy', 'dy', 'ody', 'am')
PREFISSI = {'o': ('o',), 'y': ('y',), 'D': ('d', 'r', 's'), 'B': ('ch', 'sh', 'ckh', 'cth'), 'G': GALLOWS, 'a': ('a',), 'l': ('l',),
            'altro': ('e', 'i', 'n', 'm')}
# profilo d'arco: pesi delle nove classi (qo o y D B G a l altro) per (distanza dall'inizio, distanza dalla fine)
PROFILI = {
    (2, 2): (12, 22, 10, 20, 10, 8, 6, 6, 6),     # seconda riga: o-, d-
    (3, 2): (30, 14, 8, 12, 10, 8, 6, 6, 6),
    (4, 2): (38, 12, 8, 10, 8, 8, 6, 5, 5),       # mezzo: qo-
    (3, 1): (22, 10, 8, 10, 20, 10, 6, 7, 7),
    (4, 1): (24, 10, 8, 10, 20, 10, 6, 6, 6),     # penultima: meno qo-
    (4, 0): (10, 8, 8, 10, 38, 12, 5, 5, 4),      # ultima: ch-
}
SUCCESSORE = {'qo': 'B', 'B': 'o', 'o': 'D', 'D': 'G', 'G': 'y', 'y': 'qo', 'a': 'l', 'l': 'altro', 'altro': 'a'}


def _lunghezza_par(rng):
    return int(rng.choice(np.arange(2, 15), p=np.array([8, 9, 12, 12, 11, 10, 8, 7, 5, 4, 3, 2, 1], dtype=float) / 92.0))


def righe_finte(seme, n_pagine=260, catena=0.0, evita=0.6, forza=1.0):
    rng = np.random.default_rng([48, seme])
    stemmi_scelta = [GALLOWS[int(rng.integers(0, 4))] + CODE[int(rng.integers(0, len(CODE)))] + (CODE[int(rng.integers(0, len(CODE)))] if rng.random() < 0.4 else '')
                     for _ in range(70)]
    p_tipo = rng.beta(0.6, 0.6, len(stemmi_scelta))
    zipf = 1.0 / np.arange(1, 301)
    zipf /= zipf.sum()
    vocab = [''.join(rng.choice(list('aeoyidlrnkhs'), int(rng.integers(2, 6)))) for _ in range(300)]
    fattore = {(s, c): float(np.exp(rng.normal(0, 0.25))) for s in SEZIONI for c in range(len(MD.CLASSI))}
    righe = []
    for pi in range(n_pagine):
        pag = 'f%dr' % (pi + 1)
        sez = SEZIONI[int(rng.choice(len(SEZIONI), p=PESI_SEZ))]
        lin = LINGUE[int(rng.integers(0, 2))]
        mano = MANI[int(rng.integers(0, len(MANI)))]
        off = float(rng.normal(0, 0.12))
        num = 0
        for _ in range(int(rng.choice((1, 2, 3), p=(0.35, 0.45, 0.20)))):
            n = _lunghezza_par(rng)
            prec = None
            for j in range(1, n + 1):
                num += 1
                e = n - j
                if j == 1:
                    c = None
                else:
                    pr = np.array(PROFILI.get((min(j, 4), min(e, 2)), PROFILI[(4, min(e, 2))]), dtype=float) * np.array([fattore[(sez, k)] for k in range(len(MD.CLASSI))])
                    pr = (pr / pr.sum()) ** forza
                    pr /= pr.sum()
                    c = int(rng.choice(len(pr), p=pr))
                    if prec is not None and c == prec and rng.random() < evita:
                        c = int(rng.choice(len(pr), p=pr))
                    if prec is not None and catena > 0 and rng.random() < catena:
                        c = MD.INDICE[SUCCESSORE[MD.CLASSI[prec]]]
                prec = c
                nparole = int(rng.integers(5, 12))
                ws = []
                for i in range(nparole):
                    scelta = rng.random() < 0.10
                    if i == 0:
                        if j == 1:
                            ws.append(GALLOWS[int(rng.integers(2, 4))] + CODE[int(rng.integers(0, len(CODE)))])   # p, f
                            continue
                        cl = MD.CLASSI[c]
                        if cl in ('qo', 'o') and rng.random() < 0.8:
                            t = int(rng.integers(0, len(stemmi_scelta)))
                            ws.append(('qo' if cl == 'qo' else 'o') + stemmi_scelta[t])
                        elif cl == 'qo':
                            ws.append('qo' + CODE[int(rng.integers(0, len(CODE)))])
                        elif cl == 'o':
                            ws.append('o' + CODE[int(rng.integers(0, len(CODE)))])
                        else:
                            ws.append(PREFISSI[cl][int(rng.integers(0, len(PREFISSI[cl])))] + CODE[int(rng.integers(0, len(CODE)))])
                    elif scelta:
                        t = int(rng.integers(0, len(stemmi_scelta)))
                        pq = float(np.clip(p_tipo[t] + off, 0.02, 0.98))
                        ws.append(('qo' if rng.random() < pq else 'o') + stemmi_scelta[t])
                    else:
                        ws.append(vocab[int(rng.choice(300, p=zipf))] + CODE[int(rng.integers(0, len(CODE)))])
                righe.append(trascrizione.Riga(pag, num, 'P0', sez, lin, mano, '1', j == 1, j == n, ws, ' '.join(ws)))
    return righe


def corpus_finto(seme, **kw):
    return MD.corpus(righe_finte(seme, **kw))
