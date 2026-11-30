# -*- coding: utf-8 -*-
"""Controlli di ia50, tutti su dati che non sono del Voynich:

- Fuchs (erbario a stampa del 1542, gia' scaricato per ia29 in dati/cache/ia29/controllo_fuchs): le stesse varianti V0-V6 con fascicoli finti di 8
  fogli consecutivi (un foglio = 2 facce consecutive dell'immagine, un bifoglio = il foglio l e il foglio 7 - l del fascicolo), vettori nuovi per
  la sagoma (i riquadri delle parole della pagina di testo che precede il disegno, pieni di nero) e per il centro (il disegno senza didascalie, tagliato
  del 10% da ogni lato). Riporta la POTENZA per variante a 178 pagine: non decide niente.
- Dati sintetici con "causa comune lenta" (generatore NUOVO: quello di ia29 non e' nel repo): sessione di bifoglio, deriva lenta dentro il fascicolo
  (e, se si chiede, deriva di tutto il libro) che muovono insieme aspetto e parole, senza alcun legame con il contenuto del disegno. Misura quante
  volte ogni variante dice "legame" quando non c'e'.
- Legami piantati (`immagini_legame.pianta`) nella disposizione del Voynich: quante volte ogni variante vede un legame col disegno che c'e'.

I lavori per i processi stanno qui, al livello del modulo (servono a `multiprocessing` con `spawn`).
"""
import os, sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import immagini_legame as L  # noqa: E402
import pagine_dati as PD  # noqa: E402
import pagine_legame as PL  # noqa: E402


# ---------------------------------------------------------------- Fuchs
def righe_stimate(parole):
    """Numero di righe di una pagina stampata, dai riquadri OCR (t, x0, y0, x1, y1): un nuovo livello quando il centro verticale salta di piu' di 0,6 volte
    l'altezza mediana delle parole."""
    if not parole:
        return 0
    c = sorted(((y0 + y1) / 2.0, y1 - y0) for _, _x0, y0, _x1, y1 in parole)
    h = float(np.median([a for _, a in c])) or 1.0
    return 1 + sum(1 for a, b in zip(c, c[1:]) if b[0] - a[0] > 0.6 * h)


def meta_fuchs(unita, o):
    """Metadati delle unita' di Fuchs. Due versioni: `finti` (fascicoli finti di 8 fogli consecutivi: 16 facce; foglio = 2 facce; bifoglio = foglio l e 7 - l)
    e `uno` (un solo gruppo, come ia29). Le covariate di impaginazione vengono dalla pagina di testo che precede il disegno (parole OCR, righe stimate,
    quota coperta dai riquadri) e dal disegno (etichette = c'e' almeno una parola OCR sul disegno); i paragrafi non si vedono nell'OCR: costanti."""
    finti, uno = [], []
    for u in unita:
        k = u['k']
        f = k // 16
        l = (k % 16) // 2
        j = u['testo_k'][-1]
        bb = [(x0, y0, x1, y1) for _, x0, y0, x1, y1 in o[j]['parole']]
        lay = dict(righe=righe_stimate(o[j]['parole']), paragrafi=0, parole=len(o[j]['parole']), etichette=1 if len(o[k]['parole']) > 0 else 0,
                   quota=PD.quota_riquadri(bb, o[j]['w'], o[j]['h']))
        base = dict(sezione='-', lingua='-', mano='-', pos=k, n=u['n'])
        base.update(lay)
        finti.append(dict(base, fascicolo='F%d' % f, foglio='L%d' % (k // 2), bifoglio='F%d.%d' % (f, min(l, 7 - l))))
        uno.append(dict(base, fascicolo='-', foglio='L%d' % (k // 2), bifoglio='-'))
    return finti, uno


def carica_fuchs(base29, base50, processi, direzione='prima'):
    """Unita', testi, metadati e vettori (intero = quelli di ia29; sagoma e centro = nuovi, in cache in base50/vettori) del controllo Fuchs."""
    import immagini_controllo as C
    import immagini_vettori as V
    o = C.ocr(base29)
    unita = C.costruisci(base29, direzione, scarica=False)
    pagine = [u['parole'] for u in unita]
    chiavi = ['n%d' % u['k'] for u in unita]

    def crea_intero(_c):
        return V.vettori([C.immagine_mascherata(base29, o, u['k']) for u in unita], 'dino', 'grigio', fili=processi)

    def crea_sagoma(_c):
        ims = []
        for u in unita:
            j = u['testo_k'][-1]
            ims.append(PD.sagoma([(x0, y0, x1, y1) for _, x0, y0, x1, y1 in o[j]['parole']], o[j]['w'], o[j]['h']))
        return V.vettori(ims, 'dino', 'grigio', fili=processi)

    def crea_centro(_c):
        return V.vettori([PD.centro(C.immagine_mascherata(base29, o, u['k'])) for u in unita], 'dino', 'grigio', fili=processi)
    E = OrderedDict()
    E['intero'] = V.con_cache(os.path.join(base29, 'vettori'), 'fuchs_%s_dino_grigio' % direzione, chiavi, crea_intero, 'Fuchs, vettori di ia29')['cls']
    d50 = os.path.join(base50, 'vettori')
    E['sagoma'] = V.con_cache(d50, 'fuchs_%s_dino_grigio_sagoma' % direzione, chiavi, crea_sagoma,
                              'Fuchs, sagoma dei riquadri della pagina di testo che precede il disegno')['cls']
    E['centro'] = V.con_cache(d50, 'fuchs_%s_dino_grigio_centro' % direzione, chiavi, crea_centro,
                              'Fuchs, centro del disegno (didascalie coperte, 10% tagliato da ogni lato)')['cls']
    finti, uno = meta_fuchs(unita, o)
    return {'unita': unita, 'pagine': pagine, 'E': E, 'meta_finti': finti, 'meta_uno': uno}


def lavoro_fuchs(arg):
    """Un sottocampione di n unita' di Fuchs: tutte le varianti sulle stesse unita'. arg = (seme, n_sub, pagine, E, meta_finti, meta_uno, B).
    'V0a' = la prova di ia29 (un solo gruppo, nessun fascicolo): serve a ritrovare il 53% a 178 unita'; le altre usano i fascicoli finti."""
    seme, n_sub, pagine, E, meta_finti, meta_uno, B = arg
    rng = np.random.default_rng(seme)
    N = len(pagine)
    ix = np.sort(rng.choice(N, size=min(n_sub, N), replace=False))
    pg = [pagine[i] for i in ix]
    mf = [meta_finti[i] for i in ix]
    mu = [meta_uno[i] for i in ix]
    Dy = L.distanza_vocabolario(L.matrice_conteggi(pg)[0])
    Dx = {t: L.distanza_visiva(np.asarray(E[t])[ix]) for t in E}
    out = OrderedDict()
    for nome in ('V0a',) + PL.PRINCIPALI:
        meta, var = (mu, 'V0') if nome == 'V0a' else (mf, nome)
        ctx = PL.contesto(meta, var)
        a = PL.prova_ctx(Dy, Dx[PL.immagine_di(var)], meta, rng, ctx, B, 'ciclica')
        o = {'r': a['r'], 'p_ciclica': a['p'], 'coppie': a['coppie']}
        if nome == 'V0a':
            o['p_libera'] = PL.prova_ctx(Dy, Dx['intero'], meta, rng, ctx, B, 'libera')['p']
        out[nome] = o
    return {'seme': seme, 'n': int(len(ix)), 'varianti': out}


# ---------------------------------------------------------------- dati sintetici con causa comune lenta
def _ou(rng, n, K, scala, rho):
    """Processo di Ornstein-Uhlenbeck a tempo discreto (AR(1) stazionario): n passi in K dimensioni, deviazione `scala`, autocorrelazione rho a un passo.
    Stazionario di proposito: una passeggiata che riparte da zero a ogni fascicolo ha varianza crescente e due pagine "all'inizio di un fascicolo" si
    somigliano in tutto, in qualunque fascicolo (una falsa causa comune che non e' quella che si vuole misurare)."""
    z = np.empty((n, K))
    z[0] = rng.standard_normal(K) * scala
    for t in range(1, n):
        z[t] = rho * z[t - 1] + np.sqrt(1 - rho * rho) * scala * rng.standard_normal(K)
    return z


def _seduta(meta, rng, ordine, K, sessione, deriva, mondo):
    """Stato "di seduta" di ogni pagina (N x K): sessione del bifoglio (scala `sessione`, la stessa per i due fogli) + deriva lenta dentro il fascicolo
    (processo stazionario che riparte a ogni fascicolo, scala `deriva`, autocorrelazione 0,85 a una pagina) + (se mondo > 0) deriva di tutto il libro
    (scala `mondo`, autocorrelazione 0,98)."""
    N = len(meta)
    u = np.zeros((N, K))
    eff = {v: rng.standard_normal(K) * sessione for v in sorted({m['bifoglio'] for m in meta})}
    u += np.stack([eff[m['bifoglio']] for m in meta])
    per_fasc = OrderedDict()
    for i in ordine:
        per_fasc.setdefault(meta[i]['fascicolo'], []).append(i)
    if deriva > 0:
        for ix in per_fasc.values():
            u[ix] += _ou(rng, len(ix), K, deriva, 0.85)
    if mondo > 0:
        u[ordine] += _ou(rng, N, K, mondo, 0.98)
    return u


def sintetico(meta, seme, sessione, deriva, mondo=0.0, beta=0.6, K=6, d=32, voc=2000, modo='tempo'):
    """Immagini (E: N x d) e testi (lista di liste di parole) di pagine con la struttura di `meta` (fascicolo, bifoglio, sezione, lingua, mano, pos, n),
    senza NESSUN legame col contenuto del disegno. Aspetto: E = x V + rumore. Parole: p_i(w) ~ m(w) exp(beta (W y_i) / sqrt(K)), m di Zipf su `voc` parole.
    Sia x sia y contengono gli effetti di sezione, lingua, mano e fascicolo (scala 1, comuni, e tolti dalle covariate) e uno stato di seduta (`_seduta`):
    - modo 'latente' (il controllo che decide, come in ia29): x = y, una sola variabile nascosta per pagina che muove insieme aspetto e parole, lenta
      (sessione di bifoglio e deriva dentro il fascicolo). Qui togliere coppie non basta per costruzione: due pagine di fascicoli diversi con lo stesso
      stato si somigliano in tutto;
    - modo 'tempo' (informativo): x e y hanno due stati di seduta INDIPENDENTI con la stessa struttura nel tempo (stessa sessione di bifoglio, stessa
      deriva dentro il fascicolo, valori diversi): nessuna variabile della pagina e' comune ai due. Serve a vedere se la sola vicinanza nel tempo basta
      a gonfiare il metodo (nelle prove no)."""
    rng = np.random.default_rng(seme)
    N = len(meta)
    ordine = sorted(range(N), key=lambda i: meta[i]['pos'])
    cat = np.zeros((N, K))
    for campo in ('sezione', 'lingua', 'mano', 'fascicolo'):
        eff = {v: rng.standard_normal(K) for v in sorted({m[campo] for m in meta})}
        cat += np.stack([eff[m[campo]] for m in meta])
    sx = _seduta(meta, rng, ordine, K, sessione, deriva, mondo)
    sy = sx if modo == 'latente' else _seduta(meta, rng, ordine, K, sessione, deriva, mondo)
    V = rng.standard_normal((K, d)) / np.sqrt(K)
    E = (cat + sx) @ V + rng.standard_normal((N, d))
    m = 1.0 / np.arange(1, voc + 1)
    m /= m.sum()
    W = rng.standard_normal((voc, K))
    pagine = []
    for i in range(N):
        lg = np.log(m) + beta * (W @ (cat[i] + sy[i])) / np.sqrt(K)
        p = np.exp(lg - lg.max())
        c = np.cumsum(p / p.sum())
        idx = np.minimum(np.searchsorted(c, rng.random(int(meta[i]['n']))), voc - 1)
        pagine.append(['w%d' % a for a in idx])
    return E, pagine


def lavoro_negativo(arg):
    """Una replica del negativo con causa comune lenta e senza legame. arg = (meta, seme, sessione, deriva, mondo, beta, B, varianti, chiave, modo)."""
    meta, seme, sessione, deriva, mondo, beta, B, varianti, chiave, modo = arg
    E, pg = sintetico(meta, seme, sessione, deriva, mondo, beta, modo=modo)
    rng = np.random.default_rng(seme + 1)
    Dy = L.distanza_vocabolario(L.matrice_conteggi(pg)[0])
    Dx = L.distanza_visiva(E)
    out = OrderedDict()
    for nome in varianti:
        a = PL.prova_ctx(Dy, Dx, meta, rng, PL.contesto(meta, nome, chiave), B, 'ciclica')
        out[nome] = {'r': a['r'], 'p_ciclica': a['p']}
    return {'seme': seme, 'sessione': sessione, 'deriva': deriva, 'mondo': mondo, 'beta': beta, 'modo': modo, 'varianti': out}


# ---------------------------------------------------------------- legami piantati nella disposizione del Voynich
def lavoro_potenza(arg):
    """Una replica del legame piantato di forza q sul disegno `intero`. arg = (pagine, E_per_tipo, meta, q, seme, B, varianti, chiave).
    E_per_tipo: dict tipo -> vettori (intero, sagoma, centro); il legame passa dai vettori `intero` (come in ia29), le altre immagini sono quelle
    che le varianti V5 e V6 vedrebbero."""
    pagine, Et, meta, q, seme, B, varianti, chiave = arg
    rng = np.random.default_rng(seme)
    pg = L.pianta(pagine, Et['intero'], q, rng)
    Dy = L.distanza_vocabolario(L.matrice_conteggi(pg)[0])
    Dx = {t: L.distanza_visiva(Et[t]) for t in Et}
    out = OrderedDict()
    for nome in varianti:
        a = PL.prova_ctx(Dy, Dx[PL.immagine_di(nome)], meta, rng, PL.contesto(meta, nome, chiave), B, 'ciclica')
        out[nome] = {'r': a['r'], 'p_ciclica': a['p']}
    return {'q': q, 'seme': seme, 'varianti': out}


# ---------------------------------------------------------------- una variante sul Voynich (fase V)
def lavoro_variante(arg):
    """arg = (nome, Dy, Dx, meta, B, seme). Una variante: coppie, r, p ciclica, media e deviazione della nulla."""
    nome, Dy, Dx, meta, B, seme = arg
    rng = np.random.default_rng(seme)
    a = PL.prova_ctx(Dy, Dx, meta, rng, PL.contesto(meta, nome), B, 'ciclica')
    return {'nome': nome, 'pagine': len(meta), 'coppie': a['coppie'], 'rango_covariate': a['rango_covariate'], 'r': a['r'], 'p_ciclica': a['p'],
            'nulla_media': a['media_nulla'], 'nulla_sd': a['sd_nulla']}
