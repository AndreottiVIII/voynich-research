# -*- coding: utf-8 -*-
"""IA59 (ia59): viste "di soli numeri" delle tavole vere di Project Gutenberg n. 29622 (Book of Common Prayer, 1912), gia' in
dati/cache/ia58/gutenberg_29622/ (nessun nuovo download). Usa `tavole_fonti.py` (IA58) senza modificarlo.

Che cosa c'e' nel file (controllato per IA59): tavole di numeri ce ne sono due, e piccole: il calendario (365 righe, di due o tre caselle:
numero aureo, giorno, lettera) e "A table of the moveable feasts for fifty years" (50 righe). Una tavola per trovare la Pasqua con numero
aureo e lettera domenicale (la "Table to find Easter for ever") NON c'e' in questa edizione: del computo restano solo la nota del calendario
(i numeri aurei fra il 21 marzo e il 18 aprile) e la tavola delle feste mobili per cinquant'anni.

Viste usate (il testo delle fonti non va in risultati/: solo numeri):
  F-N  le feste mobili 1912-1961 con le sole caselle di numeri: anno, numero aureo (romano), epatta, il giorno del mese di Settuagesima,
       primo giorno di Quaresima, Pasqua, Rogazioni, Ascensione, Pentecoste, il numero delle domeniche dopo la Trinita' e il giorno del
       mese dell'Avvento (11 caselle per riga). Via: lettera domenicale, nomi dei mesi, "domeniche dopo l'Epifania" scritte in lettere.
  L-N  la tavola delle letture con i soli pezzi di cifre (capitoli e versetti dei riferimenti biblici; via nomi dei libri e abbreviazioni).
       Non e' una tavola "di soli numeri" per natura: e' una vista descrittiva (non conta nella regola di lettura).
"""
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import tavole_fonti as TF  # noqa: E402


def _numeri_di(pezzi):
    """Dei pezzi di una casella ('Feb.  4' -> FEB, 4) tiene solo i pezzi fatti di sole cifre."""
    return [p for p in pezzi if p.isdigit()]


def feste_mobili_numeri(righe=None):
    """Una riga per anno (1912-1961): 11 caselle di soli numeri (vedi sopra). Ritorna liste di parole (tuple di segni)."""
    righe = righe or TF.testo()
    a = TF._trova(righe, 'A TABLE OF THE MOVEABLE')
    b = TF._trova(righe, 'THE ORDER FOR', a)
    per_anno = {}
    for l in righe[a:b]:
        m = re.match(r'^\s*(1[89]\d\d)\s*\|(.*)$', l)
        if not m:
            continue
        anno = m.group(1)
        celle = m.group(2).split('|')
        r = per_anno.setdefault(anno, {'anno': anno, 'prima': None, 'seconda': None})
        if len(celle) >= 6 and re.fullmatch(r'[IVXL]+', ''.join(TF._pezzi(celle[0]))):
            r['prima'] = celle           # numero aureo | epatta | lettera | domeniche dopo l'Epifania | Settuagesima | Quaresima
        else:
            r['seconda'] = celle         # Pasqua | Rogazioni | Ascensione | Pentecoste | domeniche dopo la Trinita' | Avvento
    out = []
    for anno in sorted(per_anno):
        r = per_anno[anno]
        p, s = r['prima'], r['seconda']
        if p is None or s is None:
            continue
        caselle = [anno]
        caselle += TF._pezzi(p[0])[:1]                       # numero aureo (romano)
        caselle += _numeri_di(TF._pezzi(p[1]))               # epatta
        caselle += _numeri_di(TF._pezzi(p[4]))               # Settuagesima: giorno del mese
        caselle += _numeri_di(TF._pezzi(p[5]))               # primo giorno di Quaresima
        for c in s[:4]:                                      # Pasqua, Rogazioni, Ascensione, Pentecoste
            caselle += _numeri_di(TF._pezzi(c))
        caselle += _numeri_di(TF._pezzi(s[4]))               # domeniche dopo la Trinita'
        caselle += _numeri_di(TF._pezzi(s[5]))               # Avvento
        out.append([TF._parola(x) for x in caselle])
    return out


def letture_numeri(righe=None):
    """La tavola delle letture ridotta ai soli pezzi di cifre; righe senza cifre scartate."""
    out = []
    for r in TF.letture(righe):
        n = [w for w in r if all(ch.isdigit() for ch in w)]
        if n:
            out.append(n)
    return out


def tavole_numeri():
    r = TF.testo()
    return {'F-N feste mobili (soli numeri)': feste_mobili_numeri(r), 'L-N letture (soli numeri)': letture_numeri(r)}


if __name__ == '__main__':
    for n, t in tavole_numeri().items():
        lung = [len(x) for x in t]
        print(n, 'righe', len(t), 'caselle', sum(lung), 'righe >= 10:', sum(1 for x in lung if x >= 10), 'distinte', len({w for x in t for w in x}))
