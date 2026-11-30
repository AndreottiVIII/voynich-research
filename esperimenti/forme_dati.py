# -*- coding: utf-8 -*-
"""Supporto di ia47 (modulo, non e' un esperimento): i libri, come lista di righe (pagina, inizio paragrafo, parole), ogni parola una
tupla di segni (glifi EVA fusi come in tutto il repo: cth ckh cph cfh ch sh un segno solo).

Che cosa si legge qui
- Il Voynich (ZL, e Takahashi IT come replica): stesso procedimento di e400.voynich: righe di paragrafo, solo parole "pulite".
- I metadati di pagina (quaderno, bifoglio, sezione, lingua): SOLO dalle righe di intestazione `<f..> <!$Q=...>` della ZL, mai dal testo.
- I libri finti gia' in cache (nessuna rete): i 24 libri v21 (ia01_libri), i libri a sorgenti di ia27, i libri M1 di ia20 (T = 1,0) e di ia25 (T = 0,9).
Nessun testo esce da qui: solo strutture in memoria. Niente di quanto e' letto finisce in risultati/.
"""
import os
import pickle
import re
import sys
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
sys.path.insert(0, QUI)
import misure  # noqa: E402

D = misure.divisore(misure.GLIFI_EVA)
CACHE = os.path.join(RADICE, 'dati', 'cache')


def parola(s):
    return tuple(D(s))


def da_stringhe(rr):
    """[(pagina, inizio, [stringhe])] -> [(pagina, inizio, [tuple])], righe vuote tolte."""
    out = []
    for p, ini, ps in rr:
        ws = [parola(w) for w in ps if w]
        if ws:
            out.append((p, bool(ini), ws))
    return out


def libro_trascrizione(quale='ZL'):
    """Righe di paragrafo con parole pulite (come e400.voynich). Legge il testo del Voynich: solo per la corsa ufficiale."""
    import trascrizione
    rr = []
    for r in trascrizione.testo_corrente(trascrizione.leggi(quale)):
        ps = [w for w in r.parole if trascrizione.pulita(w)] if r.parole else []
        if ps:
            rr.append((r.pagina, bool(r.inizio_par), [parola(w) for w in ps]))
    return rr


_HEADER = re.compile(r'^<(f\w+)>\s+<!(.*)>')
_VAR = re.compile(r'\$(\w)=(\S+)')


def meta_pagine():
    """{pagina: dict(Q, B, strato)} dalle sole righe di intestazione della ZL (quaderno, bifoglio, sezione-lingua). Nessuna riga di testo."""
    import trascrizione
    percorso = os.path.join(trascrizione.CARTELLA, trascrizione.FILE['ZL'])
    out = OrderedDict()
    with open(percorso, encoding='latin-1') as f:
        for linea in f:
            m = _HEADER.match(linea)
            if m:
                var = dict(_VAR.findall(m.group(2)))
                out[m.group(1)] = OrderedDict([('Q', var.get('Q')), ('B', var.get('B')),
                                               ('strato', '%s-%s' % (var.get('I') or '?', var.get('L') or '?'))])
    return out


# ---------------------------------------------------------------- libri finti in cache

def libro_pkl(percorso):
    """Libro v21 (ia01_libri): {pagina: [(inizio, [tuple])]}."""
    with open(percorso, 'rb') as f:
        d = pickle.load(f)
    return [(p, bool(ini), [tuple(w) for w in ws]) for p, righe in d.items() for ini, ws in righe if ws]


def libro_txt(percorso):
    """Libro in file di testo (formato di ia07, `<f1r.3> parola.parola`; `@` davanti = inizio paragrafo)."""
    out = []
    with open(percorso, encoding='utf-8') as f:
        for l in f:
            l = l.rstrip('\n')
            if not l or l.startswith('#'):
                continue
            ini = l.startswith('@')
            locus, _, corpo = l.lstrip('@').partition('> ')
            ws = [parola(w) for w in corpo.split('.') if w]
            if ws:
                out.append((locus.strip('<').rsplit('.', 1)[0], ini, ws))
    return out


def elenco_libri(gruppo, massimo=None):
    """[(nome, percorso, lettore)] di un gruppo di libri finti. Gruppi: v21, sorgenti, m1_t100, m1_t090."""
    out = []
    if gruppo == 'v21':
        for k in range(13, 25):
            for lett in 'ab':
                out.append(('v21_%s%d' % (lett, k), os.path.join(CACHE, 'ia01_libri', '%s%d.pkl' % (lett, k)), libro_pkl))
    elif gruppo == 'sorgenti':
        for i in range(1, 11):
            out.append(('sorgenti_pieno_%d' % i, os.path.join(CACHE, 'ia27', 'libri', 'ia27_libro_pieno_%d.txt' % i), libro_txt))
    elif gruppo == 'm1_t100':
        for i in range(1, 11):
            out.append(('m1_t100_%d' % i, os.path.join(CACHE, 'ia20', 'libri', 'ia20_libro_M1_%d.txt' % i), libro_txt))
    elif gruppo == 'm1_t090':
        for i in range(1, 11):
            out.append(('m1_t090_%d' % i, os.path.join(CACHE, 'ia25', 'libri', 'ia25_libro_M1_T090_%d.txt' % i), libro_txt))
    else:
        raise ValueError(gruppo)
    return out[:massimo] if massimo else out


GRUPPI_LIBRI = ('v21', 'sorgenti', 'm1_t100', 'm1_t090')
