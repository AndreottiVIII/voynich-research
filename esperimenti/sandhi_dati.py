# -*- coding: utf-8 -*-
"""IA49 (ia49): dati. Testi del Voynich (ZL e Takahashi) e delle lingue (righe finte lunghe come quelle del Voynich, unita' di 25
righe), nello stesso formato per tutti.

Un testo (`Testo`) ha: `pagine` = [pagina], pagina = [paragrafo], paragrafo = [riga], riga = [parola], parola = tupla di segni;
`strati` = lo strato di ogni pagina (la mano per il Voynich, 'x' per una lingua).

Il Voynich si legge SOLO con `voynich_testi()` (e, per le sole lunghezze delle righe, `lunghezze_righe()`); con SENZA_VOYNICH49=1
non si legge niente del manoscritto.
Niente testo della trascrizione ne' dei testi delle lingue va mai in `risultati/`.
"""
import os
import sys
import unicodedata
import zipfile
from collections import OrderedDict, namedtuple

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
sys.path.insert(0, QUI)
import e381_parole_intere as e381   # noqa: E402

ZIP_GB = os.path.join(RADICE, 'dati', 'cache', 'gaskell_bowern', 'data', 'meaningful.zip')
SENZA_VOYNICH = os.environ.get('SENZA_VOYNICH49') == '1'
UNITA = 25                       # righe finte per pagina finta (come e3c28, e3c49)
# lunghezze delle righe (in parole) usate SOLO quando il Voynich non si puo' leggere (prove del codice): giro fisso, media 8,5
LUNGHEZZE_PROVA = (8, 9, 10, 7, 11, 6, 9, 8, 10, 12, 7, 9, 8, 6, 10, 9, 11, 8, 7, 9, 13, 8, 9, 6, 10, 7)

_LUNG = []
Testo = namedtuple('Testo', 'nome pagine strati')

# i testi delle lingue: chiave -> (file nel zip, gruppo, scritto)
TESTI = OrderedDict([
    ('Plinio', ("Historical - Latin - Technical - Pliny's Natural History.txt", 'latino', 'latina')),
    ('Vulgata', ('Historical - Latin - Literary - NT (Vulgate).txt', 'latino', 'latina')),
    ('Diodati', ('Historical - Italian - Literary - NT - Diodati.txt', 'italiano', 'latina')),
    ('swahili NT', ('Modern - Swahili - Literary - NT.txt', 'swahili', 'latina')),
    ('sanscrito, Mahabharata', ('Historical - Sanskrit - Literary - Mahabharata.txt', 'sanscrito', 'devanagari')),
    ('sanscrito, Charaka', ('Historical - Sanskrit - Technical - Charaka Samhita.txt', 'sanscrito', 'devanagari')),
    ('sanscrito, Mahabharata (caratteri)', ('Historical - Sanskrit - Literary - Mahabharata.txt', 'sanscrito', 'devanagari-caratteri')),
    ('sanscrito, Charaka (caratteri)', ('Historical - Sanskrit - Technical - Charaka Samhita.txt', 'sanscrito', 'devanagari-caratteri')),
    ('tagalog NT', ('Modern - Tagalog - Literary - NT - Ang Dating Biblia.txt', 'tagalog', 'latina')),
    ('tagalog, tubercolosi', ('Modern - Tagalog - Technical - Tuberculosis Wiki.txt', 'tagalog', 'latina')),
])
VISARGA = 'ः'


def leggi_parole(chiave):
    """Tutte le parole del testo, nell'ordine, come tuple di segni (stessa regola di e381.parola). Nel Mahabharata il visarga
    e' scritto coi due punti ASCII (cadrebbe dal conto): per il sanscrito i due punti dopo una lettera valgono visarga. Per le
    voci 'sanscrito (caratteri)' ogni carattere Unicode e' un segno (la segmentazione di e381 attacca i segni vocalici alla consonante)."""
    nome, _, scritto = TESTI[chiave]
    with zipfile.ZipFile(ZIP_GB) as z:
        grezzo = z.read('texts/' + nome).decode('utf-8', errors='ignore')
    out = []
    for riga in grezzo.splitlines():
        if scritto.startswith('devanagari'):
            riga = riga.replace(':', VISARGA)
        for p in riga.split():
            if scritto == 'devanagari-caratteri':
                # variante dichiarata: ogni carattere (consonante, vocale, segno vocalico, visarga...) e' un segno
                w = tuple(c for c in p if unicodedata.category(c)[0] in ('L', 'M'))
            else:
                w = e381.parola(p)
            if w:
                out.append(w)
    return out


def lunghezze_righe():
    """Lunghezze (in parole) delle righe del Voynich ZL, nell'ordine (come e3c28.lunghezze_voynich). Con SENZA_VOYNICH49=1 non si
    legge il manoscritto: si usa il giro fisso LUNGHEZZE_PROVA."""
    if SENZA_VOYNICH:
        return list(LUNGHEZZE_PROVA)
    if not _LUNG:
        import e341_fonti as e341
        _LUNG.extend(len(r) for pars in e341.pagine().values() for par in pars for r in par)
    return list(_LUNG)


def righe_finte(parole, lunghezze):
    out, i, k = [], 0, 0
    while i < len(parole):
        n = lunghezze[k % len(lunghezze)]
        out.append(parole[i:i + n])
        i += n
        k += 1
    return [r for r in out if r]


def testo_da_righe(nome, righe, n_parole=0):
    """Righe finte -> Testo: pagine finte di UNITA righe; se n_parole > 0 e il testo e' piu' lungo, un campione di pagine finte
    intere, a passo regolare lungo tutto il testo (stessa taglia del Voynich, niente solo-l'inizio-del-libro)."""
    unita = [righe[i:i + UNITA] for i in range(0, len(righe), UNITA)]
    if n_parole and sum(len(r) for u in unita for r in u) > n_parole:
        medie = sum(len(r) for u in unita for r in u) / len(unita)
        m = max(1, int(round(n_parole / medie)))
        idx = sorted(set(int(x) for x in np.linspace(0, len(unita) - 1, m).round()))
        unita = [unita[i] for i in idx]
    return Testo(nome, [[[list(r) for r in u]] for u in unita], ['x'] * len(unita))


def testo_lingua(chiave, n_parole=40000, lunghezze=None):
    lunghezze = lunghezze or lunghezze_righe()
    return testo_da_righe(chiave, righe_finte(leggi_parole(chiave), lunghezze), n_parole)


def voynich_testi():
    """{'Voynich ZL': Testo, 'Voynich IT': Testo} con le pagine, i paragrafi e le righe vere; strato = mano di ZL."""
    if SENZA_VOYNICH:
        raise RuntimeError('SENZA_VOYNICH49=1: il Voynich non si legge')
    import trascrizione
    import e341_fonti as e341
    import e3b45_raccordo_a_capo as e3b45
    import e3b62_memoria_nullo_largo as e3b62
    mano = {}
    for r in trascrizione.leggi('ZL'):
        mano.setdefault(r.pagina, r.mano)
    out = OrderedDict()
    for q, pd in (('Voynich ZL', e341.pagine()), ('Voynich IT', e3b45.pagine_it())):
        pagine, strati = [], []
        for pg, pars in pd.items():
            if not mano.get(pg):
                continue
            pp = [[[tuple(e3b62.D(w)) for w in r if w] for r in par] for par in pars]
            pp = [[r for r in par if r] for par in pp]
            pp = [par for par in pp if par]
            if pp:
                pagine.append(pp)
                strati.append(mano[pg])
        out[q] = Testo(q, pagine, strati)
    return out


def righe_testo(t):
    """Tutte le righe del testo, in ordine."""
    return [r for pg in t.pagine for par in pg for r in par]


def pagine_k(t):
    """Formato di e3c48/e3c55: [(strato, [riga])]."""
    return [(s, [r for par in pg for r in par]) for s, pg in zip(t.strati, t.pagine)]


def n_parole(t):
    return sum(len(r) for r in righe_testo(t))
