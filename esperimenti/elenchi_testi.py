# -*- coding: utf-8 -*-
"""IA63 (ia63): i cinque elenchi veri (pulizia, righe, flusso di parole) e i quattro elenchi di IA46 (solo flusso).

Regole di pulizia scritte in `preregistrazioni/ia63.md` prima di ogni misura. Nessun testo delle fonti va nei risultati: queste funzioni restituiscono
liste di tuple di lettere che restano in memoria. Come per i testi di confronto di IA46, una parola e' una tupla di lettere.
"""
import os
import re
import sys
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import elenchi_fonti as EF   # noqa: E402
import lingue                # noqa: E402

INGLESI = {'the', 'of', 'and', 'which', 'also', 'are', 'with', 'this', 'that', 'is', 'from', 'by'}       # come in e30
TEDESCHE = {'und', 'der', 'die', 'das', 'ist', 'nicht', 'von', 'mit', 'zu', 'den', 'dem', 'des', 'auf', 'ein'}
BLOCCO_RIGHE = 25            # righe stampate consecutive per paragrafo (prova della colonna, forma ii)
RIGA_LARGA = 10              # parole per una riga "larga" (lettura B)
MIN_LARGHE = 20              # righe larghe perche' la lettura B esista (come in IA58)

# sigla breve -> dizionario (fonte, righe da-a (1-based, a incluso) o None, filtri, genere, conta per la regola)
TESTI = OrderedDict([
    ('N1 nomi di persone (Liber Vitae di Durham, liste a colonna unica)',
     dict(fonte='durham', righe=(933, 11900), filtri=('en',), genere='elenco di nomi di persone', conta=True)),
    ('C1 inventario di libri (cataloghi di biblioteche medievali, Becker)',
     dict(fonte='becker', righe=(1, 14000), filtri=('en', 'de'), genere='inventario di libri', conta=True)),
    ('A1 ingredienti (antidotario di Cordus, 1553)',
     dict(fonte='cordus', righe=None, filtri=(), genere='elenco di ingredienti', conta=True)),
    ('U1 uffici e reparti (Notitia Dignitatum)',
     dict(fonte='notitia', righe=None, filtri=('latinlibrary',), genere='inventario di uffici e reparti', conta=True)),
    ('G1 glossario latino-tedesco (Agricola, 1556)',
     dict(fonte='agricola', righe=None, filtri=(), genere='glossario', conta=True)),
])
VARIANTI = OrderedDict([
    ('N1v tutto il libro delle liste di Durham (colonne affiancate dall\'OCR)',
     dict(fonte='durham', righe=(933, 25100), filtri=('en',), genere='elenco di nomi di persone', conta=False)),
])
# elenchi gia' in IA46 (descrittivi): nome in IA46 -> chiave di `sacco_dati.carica_B`
ELENCHI_IA46 = OrderedDict([
    ('Alphita (glossario, XIII sec.)', ('e30', 'Alphita (glossario, XIII sec.)')),
    ('Sinonoma Bartholomei (glossario, XIV sec.)', ('e30', 'Sinonoma Bartholomei (glossario, XIV sec.)')),
    ('Igino III (catalogo di stelle)', ('igino3',)),
    ('Hydatius, Fasti (liste di anni e consoli)', ('hydatius',)),
])
_MEM = {}


def _righe_grezze(fonte):
    """Le righe stampate della fonte, nell'ordine."""
    if fonte == 'notitia':
        out = []
        for f in ('notitia1.txt', 'notitia2.txt'):
            out += open(os.path.join(lingue.LATIN_LIBRARY, f), encoding='utf-8', errors='replace').read().split('\n')
        return out
    if fonte == 'agricola':
        out = []
        for n in ('agricola_metalli', 'agricola_animali'):
            out += open(EF.percorso(n), encoding='utf-8').read().split('\n')
        return out
    return open(EF.percorso(fonte), encoding='utf-8', errors='replace').read().split('\n')


def _scartata(s, filtri):
    parole = [w.lower() for w in re.findall(r'[A-Za-z]+', s)]
    if 'en' in filtri and sum(1 for w in parole if w in INGLESI) >= 2:
        return True
    if 'de' in filtri and sum(1 for w in parole if w in TEDESCHE) >= 2:
        return True
    if 'latinlibrary' in filtri and ('Latin Library' in s or 'Classics Page' in s):
        return True
    return False


def pulisci_righe(r, filtri):
    """Le righe stampate dopo la pulizia: lista di liste di tuple di lettere (parole di almeno 2 lettere). Le parole spezzate a fine riga si ricongiungono."""
    tenute = []
    for s in r:
        s = s.strip()
        if not s or _scartata(s, filtri):
            continue
        if tenute and tenute[-1].endswith('-'):
            tenute[-1] = tenute[-1][:-1] + s
        else:
            tenute.append(s)
    out = []
    for s in tenute:
        ws = [tuple(w) for w in lingue.normalizza(s).split() if len(w) > 1]
        if ws:
            out.append(ws)
    return out


def righe_testo(spec):
    r = _righe_grezze(spec['fonte'])
    if spec['righe']:
        r = r[spec['righe'][0] - 1:spec['righe'][1]]
    return pulisci_righe(r, spec['filtri'])


def righe(nome):
    if nome not in _MEM:
        spec = TESTI.get(nome) or VARIANTI[nome]
        _MEM[nome] = righe_testo(spec)
    return _MEM[nome]


def flusso(nome):
    return [w for r in righe(nome) for w in r]


def paragrafi_stampati(nome):
    """Per la prova della colonna (forma ii): le righe stampate in paragrafi di 25 righe consecutive."""
    rr = righe(nome)
    return [[list(r) for r in rr[i:i + BLOCCO_RIGHE]] for i in range(0, len(rr), BLOCCO_RIGHE)]


def forma(nome):
    rr = righe(nome)
    lung = [len(r) for r in rr]
    fl = flusso(nome)
    return OrderedDict([('righe_stampate', len(rr)), ('parole', len(fl)), ('parole_distinte', len(set(fl))),
                        ('righe_con_almeno_10_parole', int(sum(1 for n in lung if n >= RIGA_LARGA))),
                        ('righe_con_almeno_5_parole', int(sum(1 for n in lung if n >= 5))),
                        ('parole_per_riga_mediana', float(sorted(lung)[len(lung) // 2]) if lung else None)])


def ha_lettura_B(nome):
    return sum(1 for r in righe(nome) if len(r) >= RIGA_LARGA) >= MIN_LARGHE


def flusso_ia46(nome):
    import sacco_dati as SD
    _, fl = SD.carica_B(ELENCHI_IA46[nome])
    return [tuple(w) for w in fl]


def verifica_fonti():
    """Scarica (una volta) e controlla le impronte delle fonti scaricate."""
    return EF.scarica()
