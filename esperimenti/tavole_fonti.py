# -*- coding: utf-8 -*-
"""IA58 (ia58): le tavole VERE trascritte da un archivio pubblico, lette da dati/cache/ia58/ (cartella protetta, non si committa).

Fonte: Project Gutenberg, ebook n. 29622, "The Book of Common Prayer and The Scottish Liturgy" (Church of England / Episcopal Church in
Scotland; edizione del 1912, trascrizione di Elaine Laizure da scansioni dell'Internet Archive, 2009). Pubblico dominio negli Stati Uniti;
licenza di Project Gutenberg (uso libero, anche con riuso, a condizione di non togliere la licenza dal file: il file scaricato la
conserva). Il file e' scaricato UNA volta dallo specchio ufficiale gutenberg.pglaf.org (il server www.gutenberg.org non si lascia leggere
con la verifica dei certificati di questo PC); download intero e ripresa del download se si interrompe (`scarica`). Niente testo di questa
fonte va in risultati/: solo numeri.

Le tre tavole usate (nella fonte stanno in colonne ASCII separate da barre verticali):
  K  il calendario (Kalendar), 12 mesi, un giorno per riga: numero aureo (solo fra il 21 marzo e il 18 aprile), giorno del mese, lettera
     domenicale, e il nome del santo o della festa (testo);
  F  "A table of the moveable feasts for fifty years" (1912-1961): anno, numero aureo (romano), epatta, lettera domenicale, domeniche dopo
     l'Epifania, Settuagesima, primo giorno di Quaresima; e nella seconda meta' Pasqua, Rogazioni, Ascensione, Pentecoste, domeniche dopo
     la Trinita', Avvento; le due meta' si uniscono per anno (una riga per anno);
  L  la tavola delle letture (Table of Lessons): quattro colonne di riferimenti biblici (libro, capitolo, versetti) per ogni giorno.

Trattamento (scritto prima, preregistrazioni/ia58.md):
  - righe di intestazione, titoli, note del trascrittore, linee di separazione e righe vuote si TOLGONO;
  - la casella e' il testo fra due barre; la PAROLA e' il pezzo di casella separato da spazio, senza punti finali e in maiuscolo (una data
    "Apr. 7" da' due parole, APR e 7; un riferimento "Levit. 25, v. 18" ne da' quattro); cosi' i numeri si confrontano fra colonne;
  - si tolgono i pezzi senza alcuna lettera o cifra ("--", ".....", "&");
  - K ha due letture: 'numeri' (numero aureo, giorno, lettera) e 'testo' (in piu' le parole del santo o della festa: descrittiva).
"""
import os
import re
import sys
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
CACHE = os.path.join(RADICE, 'dati', 'cache', 'ia58')
GUT = os.path.join(CACHE, 'gutenberg_29622', 'pg29622.txt')
URL_GUT = 'https://gutenberg.pglaf.org/2/9/6/2/29622/29622.txt'
ATTESO_BYTE = 1193152


def scarica(percorso=GUT, url=URL_GUT, minimo=ATTESO_BYTE):
    """Scarica il file se manca o e' incompleto (ripresa con Range). Solo se serve; niente altro."""
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    for _ in range(8):
        dim = os.path.getsize(percorso) if os.path.exists(percorso) else 0
        if dim >= minimo:
            return percorso
        req = urllib.request.Request(url, headers={'User-Agent': 'text-research-script/1.0 (public-domain text survey)',
                                                   'Range': 'bytes=%d-' % dim})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(percorso, 'ab' if dim else 'wb') as f:
                while True:
                    b = r.read(65536)
                    if not b:
                        break
                    f.write(b)
        except Exception as e:
            print('download interrotto (%s), si riprende' % type(e).__name__, file=sys.stderr)
    if not os.path.exists(percorso) or os.path.getsize(percorso) < minimo:
        raise IOError('file di Project Gutenberg 29622 mancante o incompleto')
    return percorso


def testo():
    with open(scarica(), encoding='utf-8', errors='replace') as f:
        return f.read().splitlines()


def _pezzi(s):
    """Pezzi di una casella: separati da spazio, senza punti, virgole e punti e virgola agli estremi, maiuscoli; senza pezzi privi di lettere e cifre."""
    out = []
    for p in s.split():
        p = p.strip('.,;:()[]*_').upper()
        if p and re.search(r'[A-Z0-9]', p):
            out.append(p)
    return out


def _parola(p):
    return tuple(p)


def _trova(righe, marcatore, da=0):
    for i in range(da, len(righe)):
        if righe[i].startswith(marcatore):
            return i
    raise KeyError(marcatore)


# --------------------------------------------------------------------------- K: il calendario
RIGA_K1 = re.compile(r'^\s*(\d+)\|\s*(\d+)\|\s*([A-Ga-g])\s*\|(.*)$')        # numero aureo | giorno | lettera | testo
RIGA_K2 = re.compile(r'^\s*\|\s*(\d+)\|\s*([A-Ga-g])\s*\|(.*)$')           # (numero aureo vuoto) | giorno | lettera | testo
RIGA_K3 = re.compile(r'^\s*(\d+)\|\s*([A-Ga-g])\s*\|(.*)$')                 # giorno | lettera | testo (gennaio e febbraio: niente colonna dei numeri aurei)


def _riga_calendario(l):
    """(numero aureo o None, giorno, lettera, testo) se la riga e' un giorno del calendario, altrimenti None."""
    m = RIGA_K1.match(l)
    if m:
        return m.group(1), m.group(2), m.group(3), m.group(4)
    m = RIGA_K2.match(l)
    if m:
        return None, m.group(1), m.group(2), m.group(3)
    m = RIGA_K3.match(l)
    if m:
        return None, m.group(1), m.group(2), m.group(3)
    return None


def calendario(righe=None, con_testo=False):
    """Una riga per giorno: [numero aureo], giorno, lettera [, parole del santo o della festa]."""
    righe = righe or testo()
    a = _trova(righe, 'THE KALENDAR WITH THE TABLE OF LESSONS')
    b = _trova(righe, 'TABLES AND RULES FOR THE', a)
    out = []
    for l in righe[a:b]:
        k = _riga_calendario(l)
        if k is None:
            continue
        gn, giorno, lettera, resto = k
        r = ([gn] if gn else []) + [giorno, lettera.upper()]
        if con_testo:
            r += _pezzi(resto)
        out.append([_parola(p) for p in r])
    return out


# --------------------------------------------------------------------------- F: le feste mobili per cinquant'anni
def feste_mobili(righe=None):
    """Una riga per anno (1912-1961): le caselle di tutte e due le meta', ognuna divisa in pezzi (una data 'Feb. 4' = due parole)."""
    righe = righe or testo()
    a = _trova(righe, 'A TABLE OF THE MOVEABLE')
    b = _trova(righe, 'THE ORDER FOR', a)
    per_anno = {}
    for l in righe[a:b]:
        m = re.match(r'^\s*(1[89]\d\d)\s*\|(.*)$', l)
        if not m:
            continue
        anno = m.group(1)
        celle = [c for c in m.group(2).split('|')]
        pezzi = []
        for c in celle:
            pezzi += _pezzi(c)
        per_anno.setdefault(anno, [anno]).extend(pezzi)
    out = []
    for anno in sorted(per_anno):
        out.append([_parola(p) for p in per_anno[anno]])
    return out


# --------------------------------------------------------------------------- L: la tavola delle letture
def letture(righe=None):
    """Una riga per riga della tabella: tutti i pezzi di tutte le caselle (le righe di continuazione, con rientro, sono righe a parte)."""
    righe = righe or testo()
    a = _trova(righe, 'THE KALENDAR WITH THE TABLE OF LESSONS')
    b = _trova(righe, 'TABLES AND RULES FOR THE', a)
    out = []
    for l in righe[a:b]:
        if '|' not in l or l.startswith('---') or 'LESSON' in l or 'PRAYER' in l:
            continue
        if _riga_calendario(l) is not None:
            continue
        if '||' not in l:
            continue
        pezzi = []
        for c in re.split(r'\|\|?', l):
            pezzi += _pezzi(c)
        if pezzi:
            out.append([_parola(p) for p in pezzi])
    return out


def tavole_vere():
    """{nome: (righe, descrizione, ha_righe_larghe)} - righe = liste di parole (tuple). 'ha_righe_larghe': righe di almeno 10 parole."""
    r = testo()
    return {
        'K calendario (numeri)': calendario(r, False),
        'K calendario (con le parole dei santi)': calendario(r, True),
        'F feste mobili 50 anni': feste_mobili(r),
        'L tavola delle letture': letture(r),
    }


if __name__ == '__main__':
    for n, t in tavole_vere().items():
        lung = [len(x) for x in t]
        print(n, 'righe', len(t), 'parole', sum(lung), 'righe >= 10:', sum(1 for x in lung if x >= 10))
