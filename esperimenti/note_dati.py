# -*- coding: utf-8 -*-
"""IA54: dati. Le parole voynichesi scritte accanto o dentro le note in alfabeto latino, e il resto del testo (il "corpo").

Le note in alfabeto latino NON sono nella trascrizione come parole: la ZL le mette solo in commenti liberi. Le parole voynichesi che le
accompagnano sono i loci di tipo `Lx` ("etichetta di tipo non noto", unico tipo che nella ZL marca le scritte estranee): f17r.13,
f66r.82, f116v.1. Regola scritta prima: nota = ogni locus `Lx` della trascrizione (ZL: 3 loci; Takahashi: 1; Claston: 1).

Il corpo = tutte le parole pulite dei loci che NON sono `Lx` (paragrafi P, etichette L, cerchi C, raggi R).
Con SENZA_NOTE54=1 le parole delle note non si caricano mai: restano solo i loro conteggi (per le prove del codice).
Niente testo della trascrizione va mai in `risultati/`: solo numeri.
"""
import os
import sys
from collections import namedtuple

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import trascrizione   # noqa: E402
import misure         # noqa: E402

SENZA_NOTE = os.environ.get('SENZA_NOTE54') == '1'
DIVIDI = misure.divisore(misure.GLIFI_EVA)

# parola del corpo o della nota: folio, indice del folio, lingua di Currier (A/B/None), tipo (P/L/C/R), sezione, parola, unita'
Parola = namedtuple('Parola', 'folio ifolio lingua tipo sezione parola unita locus')


def carica(quale='ZL', virgola_spazio=True):
    """(corpo, note, conteggi). `note` e' vuota con SENZA_NOTE54=1. `conteggi` = {locus: numero di parole pulite} (sempre)."""
    righe = trascrizione.leggi(quale, virgola_spazio=virgola_spazio)
    folii = []
    for r in righe:
        if r.pagina not in folii:
            folii.append(r.pagina)
    ind = {f: i for i, f in enumerate(folii)}
    corpo, note, conteggi = [], [], {}
    for r in righe:
        if quale == 'GC':
            raise ValueError('GC usa un altro alfabeto (v101): non entra in IA54')
        pulite = [p for p in r.parole if trascrizione.pulita(p)]
        if r.tipo == 'Lx':
            conteggi['%s.%d' % (r.pagina, r.numero)] = len(pulite)
            if SENZA_NOTE:
                continue
            for p in pulite:
                note.append(Parola(r.pagina, ind[r.pagina], r.lingua, 'L', r.sezione, p, tuple(DIVIDI(p)),
                                   '%s.%d' % (r.pagina, r.numero)))
            continue
        for p in pulite:
            corpo.append(Parola(r.pagina, ind[r.pagina], r.lingua, r.tipo[0], r.sezione, p, tuple(DIVIDI(p)), None))
    return corpo, note, conteggi


def conta_note(quale='ZL'):
    """Solo i conteggi dei loci Lx (parole pulite, con la virgola come spazio e senza)."""
    a = carica(quale, True)[2]
    b = carica(quale, False)[2]
    return a, b
