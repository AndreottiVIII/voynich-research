# -*- coding: utf-8 -*-
"""IA49 (ia49): le scelte. Una "scelta" e' un oggetto `Scelta`: f(parola) -> (valore 0/1, parola coperta) oppure None (come e3b54,
e3b62), piu' `costruisci(coperta, valore)` che rifa' la parola (serve al controllo negativo, che rimescola i valori). Nella parola
coperta il segno scelto e' '*' (per qo/o e' 'Q' in testa); i prefissi sono coperti con '*' in testa.

- classi a mano delle lingue (e3b91, e3b93): -us/-a (latino), -o/-a (italiano), prefissi dello swahili; a parte, per il tagalog, la
  particella di legame -ng (scelta aggiunta, dichiarata, fuori dall'esito);
- la regola automatica di e3c01 applicata al BORDO della parola: le tre alternanze (x, y) di segni con piu' coppie minime all'ultimo
  segno (o al primo), segni tutti diversi fra loro; uguale per tutti i testi, Voynich compreso;
- le classi a mano del Voynich (e3b62.CV): qo/o, k/t, sh/ch, -ey/-dy.
"""
import os
import sys
from collections import Counter, OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

MIN_FREQ = 2          # tipi di parola visti almeno 2 volte (come e3c01)
LUNG_MIN = 3          # parole di almeno 3 segni
VOCALI_SW = set('aeiou')


class Scelta(object):
    def __init__(self, f, costruisci):
        self.f = f
        self.costruisci = costruisci

    def __call__(self, w):
        return self.f(w)


def _sost(cop, segno):
    i = cop.index('*')
    return cop[:i] + (segno,) + cop[i + 1:]


# ---------------------------------------------------------------------------------------------- bordo (regola automatica)
def bordo(x, y, dove):
    """Scelta fra due segni al bordo della parola (dove = 'inizio' o 'fine'); parola coperta = il resto."""
    if dove == 'inizio':
        def f(w):
            if len(w) >= LUNG_MIN and w[0] in (x, y):
                return (1 if w[0] == y else 0, ('*',) + w[1:])
            return None
        return Scelta(f, lambda cop, v: _sost(cop, y if v else x))

    def g(w):
        if len(w) >= LUNG_MIN and w[-1] in (x, y):
            return (1 if w[-1] == y else 0, w[:-1] + ('*',))
        return None
    return Scelta(g, lambda cop, v: _sost(cop, y if v else x))


def alternanze_bordo(righe, dove, quante=3):
    """Regola di e3c01 al bordo: coppie di segni (x, y) con piu' coppie minime (tipi di parola, visti almeno 2 volte, con lo stesso
    resto e che differiscono solo per il segno al bordo), segni tutti diversi fra le coppie scelte. A pari conteggio, ordine dei
    segni. Ritorna ([(x, y)], [coppie minime])."""
    freq = Counter(w for r in righe for w in r if len(w) >= LUNG_MIN)
    chiavi = {}
    for w, n in freq.items():
        if n < MIN_FREQ:
            continue
        if dove == 'inizio':
            chiavi.setdefault(('*',) + w[1:], set()).add(w[0])
        else:
            chiavi.setdefault(w[:-1] + ('*',), set()).add(w[-1])
    punti = Counter()
    for lettere in chiavi.values():
        ll = sorted(lettere)
        for a in range(len(ll)):
            for b in range(a + 1, len(ll)):
                punti[(ll[a], ll[b])] += 1
    ordine = sorted(punti.items(), key=lambda kv: (-kv[1], kv[0]))
    scelte, usate = [], set()
    for (x, y), n in ordine:
        if x in usate or y in usate:
            continue
        scelte.append((x, y))
        usate |= {x, y}
        if len(scelte) == quante:
            break
    return scelte, [punti[c] for c in scelte]


def classi_automatiche(righe, dove, quante=3):
    """(OrderedDict nome -> Scelta, [(x, y)], [coppie minime]) per le alternanze del bordo."""
    scelte, punti = alternanze_bordo(righe, dove, quante)
    sigla = 'ini' if dove == 'inizio' else 'fin'
    cl = OrderedDict(('%s %s/%s' % (sigla, x, y), bordo(x, y, dove)) for x, y in scelte)
    return cl, scelte, punti


# ---------------------------------------------------------------------------------------------- classi a mano delle lingue
def usa():
    """Latino: -us (valore 0) contro -a (valore 1), come e3b91."""
    def f(w):
        if len(w) >= 4 and w[-2:] == ('u', 's'):
            return (0, w[:-2] + ('*',))
        if len(w) >= 3 and w[-1] == 'a':
            return (1, w[:-1] + ('*',))
        return None
    return Scelta(f, lambda cop, v: _sost(cop, 'a') if v else _sost(cop, 'u') + ('s',))


def oa():
    """Italiano: -o (0) contro -a (1), come e3b91."""
    def f(w):
        if len(w) >= 3 and w[-1] in ('o', 'a'):
            return (1 if w[-1] == 'a' else 0, w[:-1] + ('*',))
        return None
    return Scelta(f, lambda cop, v: _sost(cop, 'a' if v else 'o'))


def swahili(righe):
    """Prefissi dello swahili come e3b93 (m-/wa-, ki-/vi-); la parola coperta ha '*' in testa."""
    c = Counter(w for r in righe for w in r)
    mw, kv = set(), set()
    for w in c:
        if len(w) >= 3 and w[0] == 'm' and w[1] not in VOCALI_SW and (('w', 'a') + w[1:]) in c:
            mw.add(w[1:])
        if len(w) >= 4 and w[:2] == ('k', 'i') and (('v', 'i') + w[2:]) in c:
            kv.add(w[2:])

    def f_mw(w):
        if len(w) >= 3 and w[0] == 'm' and w[1:] in mw:
            return (0, ('*',) + w[1:])
        if len(w) >= 4 and w[:2] == ('w', 'a') and w[2:] in mw:
            return (1, ('*',) + w[2:])
        return None

    def f_kv(w):
        if len(w) >= 4 and w[:2] == ('k', 'i') and w[2:] in kv:
            return (0, ('*',) + w[2:])
        if len(w) >= 4 and w[:2] == ('v', 'i') and w[2:] in kv:
            return (1, ('*',) + w[2:])
        return None
    return OrderedDict([('m-/wa-', Scelta(f_mw, lambda cop, v: (('w', 'a') if v else ('m',)) + cop[1:])),
                        ('ki-/vi-', Scelta(f_kv, lambda cop, v: (('v', 'i') if v else ('k', 'i')) + cop[1:]))])


def classe_ng(righe):
    """Tagalog, particella di legame: la parola con -ng (valore 1) o senza (valore 0), per i tronchi visti nelle due forme almeno 2
    volte; parola coperta = il tronco piu' '*'. Scelta AGGIUNTA (non e' una regola automatica), fuori dall'esito."""
    c = Counter(w for r in righe for w in r)
    ammessi = set()
    for w, n in c.items():
        if len(w) >= 5 and w[-2:] == ('n', 'g') and n >= MIN_FREQ and c.get(w[:-2], 0) >= MIN_FREQ:
            ammessi.add(w[:-2])

    def f(w):
        if len(w) >= 5 and w[-2:] == ('n', 'g') and w[:-2] in ammessi:
            return (1, w[:-2] + ('*',))
        if w in ammessi:
            return (0, w + ('*',))
        return None
    return OrderedDict([('-ng/-', Scelta(f, lambda cop, v: cop[:-1] + (('n', 'g') if v else ())))])


def classi_a_mano(chiave, righe):
    """Le classi a mano di una lingua (e3b91, e3b93); per le altre, nessuna."""
    if chiave in ('Plinio', 'Vulgata'):
        return OrderedDict([('-us/-a', usa())])
    if chiave == 'Diodati':
        return OrderedDict([('-o/-a', oa())])
    if chiave == 'swahili NT':
        return swahili(righe)
    return OrderedDict()


def classi_extra(chiave, righe):
    """Scelte aggiunte e dichiarate, fuori dall'esito."""
    if chiave.startswith('tagalog'):
        return classe_ng(righe)
    return OrderedDict()


# ---------------------------------------------------------------------------------------------- classi a mano del Voynich
def classi_voynich():
    """qo/o, k/t, sh/ch, -ey/-dy (e3b62.CV), con la ricostruzione della parola."""
    import e3b62_memoria_nullo_largo as e3b62
    costr = {
        'qo/o': lambda cop, v: (('q', 'o') if v else ('o',)) + cop[1:],
        'k/t': lambda cop, v: _sost(cop, 'k' if v else 't'),
        'sh/ch': lambda cop, v: _sost(cop, 'sh' if v else 'ch'),
        '-ey/-dy': lambda cop, v: _sost(cop, 'e' if v else 'd'),
    }
    return OrderedDict((k, Scelta(f, costr[k])) for k, f in e3b62.CV.items())


def classe_lr():
    """Voynich, -l/-r a fine parola (e3c60): scelta di riferimento del raccordo, non entra nell'esito."""
    def f(w):
        if len(w) >= 2 and w[-1] in ('l', 'r'):
            return (1 if w[-1] == 'l' else 0, w[:-1] + ('*',))
        return None
    return Scelta(f, lambda cop, v: _sost(cop, 'l' if v else 'r'))


# dove sta la scelta nella parola, per le classi a mano che stanno al bordo (le altre non hanno il raccordo)
DOVE = {'qo/o': 'inizio', '-us/-a': 'fine', '-o/-a': 'fine', 'm-/wa-': 'inizio', 'ki-/vi-': 'inizio', '-ng/-': 'fine', '-l/-r': 'fine'}
TRE_VOYNICH = ('k/t', 'sh/ch', '-ey/-dy')
