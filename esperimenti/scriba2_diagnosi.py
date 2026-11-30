# -*- coding: utf-8 -*-
"""IA57 (ia57), modulo di supporto (scriba2): la diagnosi del positivo 1 di IA51 (non e' un esperimento da solo).

Il positivo 1 di IA51 passava un libro NS "piantato" per la strada del vero (libro intero, diviso in quarti a pagine a giro, 29 statistiche
con i gruppi per l'eco) mentre la tabella del motore e' fatta di testi lunghi un quarto, scritti con l'impaginazione del quarto e misurati
SENZA gruppi. Qui si misura, su libri scritti con parametri noti (mai sul Voynich: impaginazione inventata o quella data dal chiamante),
quali statistiche cambiano fra i modi di produrre lo stesso testo:

  T   "tabella":   un testo lungo un quarto (impaginazione del quarto q), statistiche senza gruppi            (come `lavoro_tabella` di ia28)
  Q   "libro":     un libro intero, diviso in quarti a giro, statistiche CON i gruppi                          (come `vettore_quarti` del vero)
  Qn  "libro senza gruppi": lo stesso libro, statistiche senza gruppi
  TG  "tabella con gruppi": lo stesso testo di T, misurato con i gruppi delle sue pagine
  Q2  un secondo gruppo di libri con altri semi (confronto nullo: Q contro Q2 dice quanto e' grande il caso)

Le differenze sono scarti di media in unita di errore standard (Welch) per ognuna delle 29 statistiche. I confronti: Q contro T (la
differenza che il motore vede), Qn contro T (l'effetto della sola lunghezza del libro), Q contro Qn (l'effetto dei gruppi), TG contro T
(i gruppi su un testo della tabella), Q contro TG (che cosa resta dopo i gruppi: la lunghezza del testo), Q contro Q2 (il caso). Si fa per NS (con parametri noti) e per CV, NB e VT (parametri alla mediana dell'a priori): serve a
dire se lo stesso difetto tocca le "verifiche fallite" di ia28.

REGOLA: questo modulo non legge il Voynich. L'impaginazione e i gruppi li passa il chiamante (inventati nelle prove).
"""
import math
import os
import random
import sys
import time
from collections import OrderedDict
from multiprocessing import get_context

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

N_QUARTI = 4


def layout_inventato(n_pagine=196, seme=57):
    """Impaginazione inventata (solo lunghezze), con pagine di 8-24 righe di 6-13 parole e un paragrafo ogni 8 righe circa; e i gruppi
    (sezione, lingua) dati da sei blocchi contigui di pagine, come nel manoscritto (le sezioni sono blocchi di fogli vicini)."""
    r = random.Random(seme)
    lay, tipo = [], OrderedDict()
    tagli = sorted(r.sample(range(10, n_pagine - 10), 5))
    for p in range(n_pagine):
        rows = []
        for j in range(r.randint(8, 24)):
            rows.append((j % 8 == 0, r.choice([6, 7, 8, 8, 9, 9, 10, 10, 11, 12, 13])))
        nome = 'P%03d' % p
        lay.append((nome, rows))
        tipo[nome] = ('S%d' % sum(1 for t in tagli if p >= t), 'A' if p % 7 else 'B')
    return lay, tipo


def layout_realistico(n_pagine=202, seme=571):
    """Impaginazione INVENTATA con pagine di lunghezze molto diverse e legate alla sezione: le pagine di una stessa sezione si assomigliano
    (log-normali attorno a una media di sezione: da circa 40 a 620 parole, come in un manoscritto con sezioni di pagine piene e sezioni di
    pagine rade), nomi in ordine alfabetico come i fogli (f1r, f1v, f10r, ...) e gruppi (sezione, lingua) a blocchi di numero di foglio con la
    lingua che alterna. Nessun dato del Voynich: serve alle prove dove conta che le pagine non siano tutte uguali (con pagine di lunghezze
    scorrelate dal gruppo la scelta del riferimento dentro il gruppo non cambia le statistiche d'eco; con lunghezze legate al gruppo si')."""
    import re
    r = random.Random(seme)
    media = {'H': 110, 'A': 200, 'B': 150, 'R': 450, 'P': 90, 'S': 260}
    nomi = []
    n = 1
    while len(nomi) < n_pagine:
        nomi += ['f%dr' % n, 'f%dv' % n]
        n += 1
    nomi = sorted(nomi[:n_pagine])
    lay, tipo = [], OrderedDict()
    for nome in nomi:
        m = int(re.match(r'f(\d+)', nome).group(1))
        sez = 'H' if m <= 66 else 'A' if m <= 74 else 'B' if m <= 84 else 'R' if m <= 86 else 'P' if m <= 102 else 'S'
        w = int(min(620, max(40, round(math.exp(r.gauss(math.log(media[sez]), 0.35))))))
        rows, resto, j = [], w, 0
        while resto > 0:
            k = min(resto, r.choice([5, 6, 7, 8, 8, 9, 9, 10, 10, 11, 12]))
            rows.append((j % 8 == 0, k))
            resto -= k
            j += 1
        lay.append((nome, rows))
        tipo[nome] = (sez, 'A' if (m // 7) % 3 else 'B')
    return lay, tipo


def _registra():
    import scriba_famiglia as SF
    SF.registra()


_W = {}


def _avvia(lay, tipo):
    _registra()
    _W['lay'] = lay
    _W['lay_q'] = [[p for i, p in enumerate(lay) if i % N_QUARTI == q] for q in range(N_QUARTI)]
    _W['tipo'] = tipo


def _vett(pag, gruppi, seme):
    import abc_statistiche as S
    return [float(x) for x in S.vettore(S.statistiche(pag, gruppi, seme))]


def _quarti_pagine(pag):
    nomi = list(pag)
    return [OrderedDict((p, pag[p]) for i, p in enumerate(nomi) if i % N_QUARTI == q) for q in range(N_QUARTI)]


def lavoro(args):
    """('T'|'Q', famiglia, parametri, k): un testo. T: una statistica senza gruppi + con gruppi (TG) sul quarto k%4. Q: un libro, quattro
    quarti, ognuno con e senza gruppi."""
    import abc_famiglie as F
    tipo_l, fam, th, k = args
    out = dict(tipo=tipo_l, fam=fam, k=k)
    try:
        if tipo_l == 'T':
            q = k % N_QUARTI
            pag, _ = F.genera(fam, th, _W['lay_q'][q], F.seme28('d57T', fam, k))
            out['T'] = _vett(pag, None, k)
            out['TG'] = _vett(pag, {p: _W['tipo'].get(p) for p in pag}, k)
            out['q'] = q
        else:
            pag, _ = F.genera(fam, th, _W['lay'], F.seme28('d57' + tipo_l, fam, k))
            out['Q'], out['Qn'], out['qq'] = [], [], []
            for q, pq in enumerate(_quarti_pagine(pag)):
                out['Q'].append(_vett(pq, {p: _W['tipo'].get(p) for p in pq}, 1 + q))
                out['Qn'].append(_vett(pq, None, 1 + q))
    except Exception as e:                                                   # noqa: BLE001
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:200])
    return out


def _welch(a, b):
    a, b = np.asarray(a), np.asarray(b)
    se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b))
    return (a.mean(0) - b.mean(0)) / np.maximum(se, 1e-12), a.mean(0), b.mean(0), np.sqrt((a.var(0, ddof=1) + b.var(0, ddof=1)) / 2)


def diagnosi_caso(fam, th, lay, tipo, n_libri, processi):
    """Un caso (una famiglia con parametri dati): scarti fra i modi di produrre. Soli numeri."""
    import abc_statistiche as S
    lavori = ([('Q', fam, th, k) for k in range(n_libri)] + [('Q2', fam, th, k) for k in range(n_libri)] +
              [('T', fam, th, k) for k in range(N_QUARTI * n_libri)])
    with get_context('spawn').Pool(max(1, processi), initializer=_avvia, initargs=(lay, tipo)) as pool:
        res = pool.map(lavoro, lavori, chunksize=1)
    err = [r for r in res if 'errore' in r]
    res = [r for r in res if 'errore' not in r]
    T = np.array([r['T'] for r in res if r['tipo'] == 'T'])
    TG = np.array([r['TG'] for r in res if r['tipo'] == 'T'])
    Q = np.array([x for r in res if r['tipo'] == 'Q' for x in r['Q']])
    Qn = np.array([x for r in res if r['tipo'] == 'Q' for x in r['Qn']])
    Q2 = np.array([x for r in res if r['tipo'] == 'Q2' for x in r['Q']])
    out = OrderedDict(famiglia=fam, parametri=OrderedDict(th), n_libri=n_libri, n_testi_T=len(T), n_quarti_Q=len(Q), errori=[r['errore'] for r in err])
    conf = OrderedDict()
    for nome, (a, b) in OrderedDict([('Q_contro_T', (Q, T)), ('Qn_contro_T', (Qn, T)), ('Q_contro_Qn', (Q, Qn)), ('TG_contro_T', (TG, T)), ('Q_contro_TG', (Q, TG)), ('Q_contro_Q2', (Q, Q2))]).items():
        z, ma, mb, sd = _welch(a, b)
        conf[nome] = OrderedDict(
            z=OrderedDict((n, float(x)) for n, x in zip(S.NOMI, z)),
            scarto_in_sd=OrderedDict((n, float((x - y) / s) if s > 1e-12 else 0.0) for n, x, y, s in zip(S.NOMI, ma, mb, sd)),
            oltre_3_5=[n for n, x in zip(S.NOMI, z) if abs(x) > 3.5],
            massimo_abs_z=float(np.abs(z).max()), n_oltre_3_5=int((np.abs(z) > 3.5).sum()))
    out['confronti'] = conf
    out['medie'] = OrderedDict(T=OrderedDict((n, float(x)) for n, x in zip(S.NOMI, T.mean(0))), Q=OrderedDict((n, float(x)) for n, x in zip(S.NOMI, Q.mean(0))))
    return out
