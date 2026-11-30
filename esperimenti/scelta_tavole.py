# -*- coding: utf-8 -*-
"""IA64 (ia64), modulo di supporto, SOLO DESCRITTIVO e senza Voynich: nelle tavole del Naibbe, quante parole hanno una "gemella" con l'altro
segno della scelta (k al posto di t, sh al posto di ch, qo al posto di o, -ey al posto di -dy)?

Perche': nel Naibbe il segno di una scelta (per esempio k o t) lo decide la parola che la tavola assegna alla lettera da cifrare. Se la gemella
(stessa parola con l'altro segno) non e' nelle tavole, o c'e' ma vale un'altra lettera, allora sapere la parola dice quasi sempre quale dei due
segni c'e': e' da qui che viene il legame fra scelta e parola (0,045 nel Naibbe semplice) che il Voynich non ha (-0,008). Se invece la gemella c'e' ed
e' scambiabile (stessa lettera), la scelta e' libera: il legame dovrebbe sparire.

Le parole sono quelle di `scriba_famiglia.dati_ns()['pezzi_di']`: le parole di lettera sola e tutte le parole di coppia ottenibili dalle tavole
(prefisso + suffisso). Gli eventi di scelta sono quelli di e3b49 (`eventi_riga` applicato a una parola sola): stessa definizione della misura.
Il modulo non legge il Voynich: l'unico dato e' il codice delle tavole (dell'autore del cifrario) e il latino in chiaro delle tavole.
"""
import os
import sys
from collections import OrderedDict, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

CLASSI = ('qo/o', 'k/t', 'sh/ch', '-ey/-dy')


def conta_gemelle():
    """-> {classe: {...}} con: parole con la scelta (un evento della classe), con gemella nelle tavole, con gemella che vale una lettera in comune
    (scambiabile), con gemella che vale solo altre lettere (non scambiabile), senza gemella; tutto sulle parole di lettera sola e su tutte."""
    import e3b49_scelte_parola as E49b
    import scriba_famiglia as SF
    d = SF.dati_ns()
    pezzi = d['pezzi_di']                       # parola (stringa EVA) -> insieme di lettere (o coppie di lettere) in chiaro
    unigr = d['unigr']
    per = OrderedDict((c, defaultdict(dict)) for c in CLASSI)     # classe -> stelo -> {valore: [parole]}
    glifi = {}
    for w in pezzi:
        g = SF._glifi(w)
        glifi[w] = g
        for classe, stelo, v in ((c, par, v) for c, _, par, v in E49b.eventi_riga([g])):
            per[classe][stelo].setdefault(v, []).append(w)
    out = OrderedDict()
    for classe in CLASSI:
        riga = OrderedDict([('parole_con_scelta', 0), ('con_gemella', 0), ('gemella_scambiabile', 0), ('gemella_non_scambiabile', 0), ('senza_gemella', 0),
                            ('lettera_sola_con_scelta', 0), ('lettera_sola_con_gemella', 0), ('lettera_sola_gemella_scambiabile', 0)])
        for stelo, per_valore in per[classe].items():
            valori = list(per_valore)
            for v in valori:
                altri = [w2 for v2 in valori if v2 != v for w2 in per_valore[v2]]
                for w in per_valore[v]:
                    riga['parole_con_scelta'] += 1
                    sola = w in unigr
                    if sola:
                        riga['lettera_sola_con_scelta'] += 1
                    if not altri:
                        riga['senza_gemella'] += 1
                        continue
                    riga['con_gemella'] += 1
                    scamb = any(pezzi[w] & pezzi[w2] for w2 in altri)
                    riga['gemella_scambiabile' if scamb else 'gemella_non_scambiabile'] += 1
                    if sola:
                        riga['lettera_sola_con_gemella'] += 1
                        if scamb:
                            riga['lettera_sola_gemella_scambiabile'] += 1
        n = riga['parole_con_scelta']
        riga['quota_con_gemella'] = (riga['con_gemella'] / n) if n else None
        riga['quota_gemella_scambiabile'] = (riga['gemella_scambiabile'] / n) if n else None
        out[classe] = riga
    out['parole_totali_nelle_tavole'] = len(pezzi)
    out['parole_lettera_sola'] = sum(1 for w in pezzi if w in unigr)
    return out
