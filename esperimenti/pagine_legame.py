# -*- coding: utf-8 -*-
"""Statistica di ia50: le stesse distanze, la stessa regressione e le stesse permutazioni cicliche di ia29 (`immagini_legame`, importato senza
cambiarlo), applicate a insiemi diversi di coppie di pagine e, per una variante, con covariate di impaginazione in piu'.

Le sette varianti (preregistrazioni/ia50.md):
  V0  tutte le coppie, covariate di ia29                         (controllo del metro: r deve tornare 0,045)
  V1  solo coppie di fascicoli diversi
  V2  senza le coppie dello stesso foglio (recto/verso)
  V3  senza le coppie dello stesso bifoglio (stesso foglio e fogli fratelli)
  V4  tutte le coppie, in piu' covariate di impaginazione (righe, paragrafi, parole, etichette, quota coperta dai riquadri)
  V5  tutte le coppie, immagine = sola SAGOMA del testo (vettori nuovi)
  V6  tutte le coppie, immagine = solo il CENTRO della pagina (testo coperto, margini tagliati; vettori nuovi)
piu' V5_V1 e V6_V1 (V5 e V6 sulle sole coppie di fascicoli diversi: servono al confronto "V6 supera V5" della lettura "disegno").

Le coppie tolte lo sono sia dalla regressione sia dalla prova di permutazione: le permutazioni cicliche restano dentro (fascicolo, sezione, lingua,
mano) come in ia29, e si guardano soltanto le coppie rimaste. Le covariate "stesso fascicolo" e "stesso bifoglio" restano nella matrice anche
quando sono tutte zero: la decomposizione ai valori singolari le butta via da sola.
"""
import math, os, sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import immagini_legame as L  # noqa: E402

# nome -> (insieme di coppie, covariate di impaginazione, immagine)
DEF = OrderedDict([
    ('V0', ('tutte', False, 'intero')),
    ('V1', ('fasc_diversi', False, 'intero')),
    ('V2', ('senza_foglio', False, 'intero')),
    ('V3', ('senza_bifoglio', False, 'intero')),
    ('V4', ('tutte', True, 'intero')),
    ('V5', ('tutte', False, 'sagoma')),
    ('V6', ('tutte', False, 'centro')),
    ('V5_V1', ('fasc_diversi', False, 'sagoma')),
    ('V6_V1', ('fasc_diversi', False, 'centro')),
])
PRINCIPALI = ('V0', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6')


def coppie(meta, tipo):
    """Indici (i, j), i < j, delle coppie di pagine tenute. meta: dict con fascicolo, foglio, bifoglio."""
    N = len(meta)
    iu = np.triu_indices(N, 1)
    if tipo == 'tutte':
        return iu
    campo = {'fasc_diversi': 'fascicolo', 'senza_foglio': 'foglio', 'senza_bifoglio': 'bifoglio'}[tipo]
    v = np.array([m[campo] for m in meta])
    tieni = v[iu[0]] != v[iu[1]]
    return (iu[0][tieni], iu[1][tieni])


def _somma_diff(v, iu):
    return [v[iu[0]] + v[iu[1]], np.abs(v[iu[0]] - v[iu[1]])]


def covariate_impaginazione(meta, iu):
    """Covariate di coppia dell'impaginazione: per righe, paragrafi, parole (logaritmo di 1 + numero) e quota coperta dai riquadri, la somma e la
    differenza assoluta dei due valori (come la lunghezza in ia29); per la presenza di etichette, due colonne (una sola pagina delle due, tutte e due)."""
    cols = []
    for c in ('righe', 'paragrafi', 'parole'):
        cols += _somma_diff(np.log1p(np.array([m[c] for m in meta], dtype=np.float64)), iu)
    cols += _somma_diff(np.array([m['quota'] for m in meta], dtype=np.float64), iu)
    e = np.array([m['etichette'] for m in meta], dtype=np.float64)
    s = e[iu[0]] + e[iu[1]]
    cols += [(s == 1).astype(np.float64), (s == 2).astype(np.float64)]
    return np.stack(cols, axis=1)


_CTX = {}


def contesto(meta, nome, chiave=None):
    """Coppie, residuo delle covariate e gruppi di permutazione per la variante `nome`. Con `chiave` (stessa pagine, stessa meta) si tiene in memoria:
    serve ai processi che fanno molte repliche sulle stesse pagine."""
    tipo, imp, _ = DEF[nome]
    k = (chiave, tipo, imp)
    if chiave is not None and k in _CTX:
        return _CTX[k]
    iu = coppie(meta, tipo)
    Z = L.covariate(meta, iu)
    if imp:
        Z = np.hstack([Z, covariate_impaginazione(meta, iu)])
    Res = L.Residuo(Z)
    ctx = {'iu': iu, 'Res': Res, 'gr': L.gruppi(meta), 'coppie': int(len(iu[0])), 'rango': Res.rango}
    if chiave is not None:
        _CTX[k] = ctx
    return ctx


def prova_ctx(Dy, Dx, meta, rng, ctx, B, nulla='ciclica'):
    """L.prova di ia29 sulle coppie e con le covariate di `ctx`."""
    return L.prova(Dy, Dx, meta, rng, B=B, nulla=nulla, gr=ctx['gr'], iu=ctx['iu'], Res=ctx['Res'])


def immagine_di(nome):
    return DEF[nome][2]


def wilson(k, n, z=1.96):
    """Intervallo di Wilson al 95% per una quota k/n."""
    if n <= 0:
        return (None, None)
    p = k / float(n)
    d = 1 + z * z / n
    c = (p + z * z / (2.0 * n)) / d
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4.0 * n * n)) / d
    return (round(c - m, 3), round(c + m, 3))
