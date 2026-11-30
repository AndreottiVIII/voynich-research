# -*- coding: utf-8 -*-
"""IA55 (ia55): dati. Parole come tuple di segni, nello stesso formato per tutti.

- Testi di lingue (Plinio, Vulgata, Diodati, swahili): `sandhi_dati.leggi_parole` (parole = tuple di lettere), niente righe finte.
- Menota (manoscritti medievali nordici, CC-BY-SA 4.0, `dati/cache/menota/`, non si committa): il livello `me:facs` ha i segni di
  abbreviazione marcati come entita' (&us;, &rum;, ...); ogni entita' e' UN segno, ogni lettera e' un segno. Le parole sono quelle di
  `<w>`; niente testo va mai in `risultati/`.
- Il Voynich (ZL e Takahashi) si legge SOLO con `voynich_parole()`: con SENZA_VOYNICH55=1 non si legge niente del manoscritto.
"""
import glob
import os
import pickle
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))

SENZA_VOYNICH = os.environ.get('SENZA_VOYNICH55') == '1'
if SENZA_VOYNICH:
    os.environ['SENZA_VOYNICH49'] = '1'        # sandhi_dati legge questa
import sandhi_dati as SD                        # noqa: E402

MENOTA_DIR = os.path.join(RADICE, 'dati', 'cache', 'menota')
CACHE = os.environ.get('CACHE55', os.path.join(RADICE, 'dati', 'cache', 'ia55'))
# entita' Menota che sono punteggiatura (non segni di abbreviazione): non entrano nelle parole
PUNTEGGIATURA = frozenset(['&middot;', '&period;', '&lbrk;', '&rbrk;', '&comma;', '&colon;', '&dot;', '&bsol;', '&sol;'])
_TOK = re.compile(r'&#?[A-Za-z0-9]+;|\S')
_FACS = re.compile(r'<me:facs>(.*?)</me:facs>', re.S)
_TAG = re.compile(r'<[^>]+>')


def menota_nomi():
    return [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(MENOTA_DIR, '*.xml')))]


def menota(nome):
    """Parole (tuple di segni) del livello facsimile di un manoscritto Menota. In cache (pickle) dopo la prima lettura."""
    os.makedirs(CACHE, exist_ok=True)
    pk = os.path.join(CACHE, 'menota_%s.pkl' % nome)
    if os.path.exists(pk):
        with open(pk, 'rb') as f:
            return pickle.load(f)
    with open(os.path.join(MENOTA_DIR, nome + '.xml'), encoding='utf-8', errors='ignore') as f:
        t = f.read()
    out = []
    for m in _FACS.finditer(t):
        s = _TAG.sub('', m.group(1))
        w = []
        for x in _TOK.findall(s):
            if x[0] == '&' and len(x) > 1:
                if x not in PUNTEGGIATURA:
                    w.append(x)
            elif x.isalpha():
                w.append(x.lower())
        if w:
            out.append(tuple(w))
    with open(pk, 'wb') as f:
        pickle.dump(out, f)
    return out


def lingua(chiave):
    """Tutte le parole di un testo di lingua (tuple di lettere)."""
    return SD.leggi_parole(chiave)


def fetta(parole, n, rnd):
    """Fetta contigua di n parole, a partenza casuale (tutto il testo se e' piu' corto)."""
    if len(parole) <= n:
        return list(parole)
    i = int(rnd.integers(0, len(parole) - n))
    return list(parole[i:i + n])


def voynich_parole():
    """{'Voynich ZL': [parole], 'Voynich IT': [parole]} (tuple di segni EVA, come IA49). Solo nella corsa vera."""
    if SENZA_VOYNICH:
        raise RuntimeError('SENZA_VOYNICH55=1: il Voynich non si legge')
    out = {}
    for q, t in SD.voynich_testi().items():
        out[q] = [w for r in SD.righe_testo(t) for w in r]
    return out
