# -*- coding: utf-8 -*-
"""IA48: dalle trascrizioni ai paragrafi, e le classi d'inizio riga.

Un corpus e' una lista di paragrafi (Par): pagina, sezione, lingua di Currier, mano e le righe, ciascuna lista di parole; una parola
e' la tupla delle sue unita' EVA (ch, sh, cth, ckh, cph, cfh contano come una); una parola sporca ('?', '*') diventa SPORCA e non
conta mai come inizio. Le righe vuote si saltano. Un paragrafo comincia a ogni `inizio_par` o al cambio di pagina (come e3a27).

Per la trascrizione IT (Takahashi) sezione, lingua e mano si prendono dalla ZL, pagina per pagina (come fanno e3b45 e e3c74).
Niente di quello che si legge qui va scritto in risultati/: solo numeri.
"""
import os, sys
from collections import namedtuple

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import misure, trascrizione

D = misure.divisore(misure.GLIFI_EVA)
SPORCA = ('?',)
Par = namedtuple('Par', ['pagina', 'sezione', 'lingua', 'mano', 'righe'])

# Le famiglie dell'e96 (e105): qo, o, y, {d r s}, {ch sh e gallows con panca}, {k t p f}, a, l, altro.
# "Gallows con panca" = ckh, cth (come nell'e96) piu' cph, cfh (rarissimi): deviazione dichiarata nella preregistrazione.
FAMIGLIE = {'q': 'qo', 'o': 'o', 'y': 'y', 'd': 'D', 'r': 'D', 's': 'D',
            'ch': 'B', 'sh': 'B', 'ckh': 'B', 'cth': 'B', 'cph': 'B', 'cfh': 'B',
            'k': 'G', 't': 'G', 'p': 'G', 'f': 'G', 'a': 'a', 'l': 'l'}
CLASSI = ('qo', 'o', 'y', 'D', 'B', 'G', 'a', 'l', 'altro')
INDICE = {c: i for i, c in enumerate(CLASSI)}
SEGNI_E84 = None   # il secondo schema ("primo segno", come l'e84) si costruisce dal corpus: vedi margine_arco.unita


def parola(w):
    """Stringa -> tupla di unita' (o SPORCA)."""
    return tuple(D(w)) if trascrizione.pulita(w) else SPORCA


def classe_famiglia(w):
    """Indice della famiglia del primo segno, -1 se la parola e' sporca."""
    if w is None or w == SPORCA:
        return -1
    return INDICE[FAMIGLIE.get(w[0], 'altro')]


def corpus(righe, meta=None):
    """righe: lista di trascrizione.Riga (come la restituisce trascrizione.leggi). meta: {pagina: (sezione, lingua, mano)} per
    imporre i metadati (IT). Ritorna la lista dei paragrafi."""
    pars, cur, pag = [], None, None
    for r in trascrizione.testo_corrente(righe):
        if not r.parole:
            continue
        ws = [parola(w) for w in r.parole]
        if r.inizio_par or cur is None or r.pagina != pag:
            m = meta.get(r.pagina, (None, None, None)) if meta is not None else (r.sezione, r.lingua, r.mano)
            cur = Par(r.pagina, m[0] or '?', m[1] or '?', m[2] or '?', [])
            pars.append(cur)
        cur.righe.append(ws)
        pag = r.pagina
    return pars


def meta_zl(righe_zl):
    """{pagina: (sezione, lingua, mano)} dalla prima riga di testo di ogni pagina della ZL."""
    m = {}
    for r in righe_zl:
        m.setdefault(r.pagina, (r.sezione, r.lingua, r.mano))
    return m


def leggi(quale):
    """Corpus del manoscritto: 'ZL' (metadati propri) o 'IT' (metadati dalla ZL). SOLO nella corsa ufficiale."""
    zl = trascrizione.leggi('ZL')
    if quale == 'ZL':
        return corpus(zl)
    return corpus(trascrizione.leggi(quale), meta_zl(zl))
