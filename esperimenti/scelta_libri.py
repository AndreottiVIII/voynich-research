# -*- coding: utf-8 -*-
"""IA64 (ia64), modulo di supporto: dove stanno i libri da misurare e le righe da copiare dai json delle corse. Non e' un esperimento.

REGOLA (come ia51 e ia57): questo modulo NON legge il Voynich e non importa i suoi caricatori. I libri sono gia' scritti, in cache:
  v21a, v21b     i libri v21 di ia01 (a = con messaggio, b = senza), chiavi 13-22 (quelle di IA40-IA42), piu' le chiavi 23-24 a parte
  CV, NB28, VT   i libri della posteriore di ia28 (famiglie: copia e varia alla Timm e Schinner, Naibbe con eco, verboso a bigrammi), 8 per famiglia
  e192           il generatore e192 di ia01 (un libro)
  reti           i libri scritti dagli imitatori di IA40 (rete addestrata nel mondo "vero"), 8 per tipo di imitatore
Il formato di un libro e' quello di ia01: dizionario pagina -> [(inizio_paragrafo, [parola come tupla di segni])].

Le righe da copiare (Voynich, catena, Naibbe semplice, Naibbe da scriba) si leggono da `risultati/ia57_scriba_corretto.json` SENZA ricalcolo:
sono i numeri della corsa di ia57 (misure_mirate / per_libro), e le lingue da `risultati/ia49_stato_concordanza.json` e
`risultati/ia52_numero_concordanza.json` (A3).
"""
import glob
import json
import os
import pickle
import sys
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(QUI, '..'))
CACHE = os.path.join(REPO, 'dati', 'cache')
sys.path.insert(0, os.path.join(REPO, 'analisi'))
sys.path.insert(0, QUI)

CLASSI = ('qo/o', 'k/t', 'sh/ch', '-ey/-dy')
CHIAVI_V21 = tuple(range(13, 23))          # quelle di IA40-IA42 (e di ia01, mai usate per scegliere le varianti)
CHIAVI_V21_CODA = (23, 24)                 # le altre due di ia01, non usate per la messa a punto: righe a parte
TIPI_RETI = ('tar_m20', 'tar_m50', 'tar_neu', 'tar_s100k100', 'tar_s100k100r', 'tar_s100k30', 'tar_s100k300', 'tar_s50k100', 'tar_s50k30',
             'tar_s50k300', 'tar_t000', 'tar_t025', 'tar_t050', 'tar_t075', 'tar_t100', 'tar_t100r')
RIF_IA57 = os.path.join(REPO, 'risultati', 'ia57_scriba_corretto.json')
RIF_IA49 = os.path.join(REPO, 'risultati', 'ia49_stato_concordanza.json')
RIF_IA52 = os.path.join(REPO, 'risultati', 'ia52_numero_concordanza.json')


def _pickle(percorso):
    with open(percorso, 'rb') as f:
        return pickle.load(f)


def _divisore():
    import misure
    return misure.divisore(misure.GLIFI_EVA)


def _libro_da_testo(percorso, dividi):
    """Un libro scritto da un imitatore (file di testo, una riga per riga del libro, '@' = inizio di paragrafo) -> formato di ia01."""
    out = OrderedDict()
    for riga in open(percorso, encoding='utf-8'):
        riga = riga.rstrip('\n')
        if not riga or riga.startswith('#'):
            continue
        ini = riga.startswith('@')
        locus, _, corpo = riga.lstrip('@').partition('> ')
        pagina = locus.strip('<').rsplit('.', 1)[0]
        ps = [tuple(dividi(w)) for w in (corpo.split('.') if corpo else []) if w]
        ps = [w for w in ps if w]
        if ps:
            out.setdefault(pagina, []).append((bool(ini), ps))
    return out


def elenco_libri(gruppi=None):
    """Elenco ordinato di (gruppo, nome, percorso, tipo) dei libri da misurare. `gruppi`: sottoinsieme dei nomi di gruppo (None = tutti).
    Gruppi: v21a, v21b, v21a_coda, v21b_coda, CV, NB28, VT, e192, reti:<tipo>. Un percorso inesistente non viene elencato."""
    out = []
    for lettera in ('a', 'b'):
        for k in CHIAVI_V21:
            out.append(('v21' + lettera, '%s%d' % (lettera, k), os.path.join(CACHE, 'ia01_libri', '%s%d.pkl' % (lettera, k)), 'pkl'))
        for k in CHIAVI_V21_CODA:
            out.append(('v21%s_coda' % lettera, '%s%d' % (lettera, k), os.path.join(CACHE, 'ia01_libri', '%s%d.pkl' % (lettera, k)), 'pkl'))
    for fam in ('CV', 'NB', 'VT'):
        for i in range(8):
            out.append(('NB28' if fam == 'NB' else fam, '%s_%d' % (fam, i), os.path.join(CACHE, 'ia28', 'libri', '%s_%d.pkl' % (fam, i)), 'pkl'))
    out.append(('e192', 'e192', os.path.join(CACHE, 'ia01_libri', 'e192.pkl'), 'pkl'))
    for tipo in TIPI_RETI:
        for i in range(1, 9):
            out.append(('reti:' + tipo, '%s_%d' % (tipo, i), os.path.join(CACHE, 'ia40', 'banco', 'vero', 'libri', '%s_%d.txt' % (tipo, i)), 'txt'))
    out = [x for x in out if os.path.exists(x[2])]
    if gruppi is not None:
        gruppi = set(gruppi)
        out = [x for x in out if x[0] in gruppi or x[0].split(':')[0] in gruppi]
    return out


def carica_libro(percorso, tipo):
    if tipo == 'pkl':
        libro = _pickle(percorso)
        # forma attesa: pagina -> [(bool, [tuple])]; si normalizza (senza cambiare niente) e si tolgono le righe vuote
        out = OrderedDict()
        for p, rows in libro.items():
            rr = [(bool(i), [tuple(w) for w in ws]) for i, ws in rows if ws]
            if rr:
                out[p] = rr
        return out
    return _libro_da_testo(percorso, _divisore())


def forma_libro(libro):
    """Controllo di forma (numeri soltanto): pagine, righe, parole, tipi di parola."""
    parole = [w for rows in libro.values() for _, ws in rows for w in ws]
    return OrderedDict([('pagine', len(libro)), ('righe', sum(len(r) for r in libro.values())), ('parole', len(parole)), ('tipi', len(set(parole)))])


# ---------------------------------------------------------------- righe da copiare (nessun ricalcolo)

def righe_ia57():
    """Voynich, catena, Naibbe semplice (NB0), Naibbe da scriba (NS): per libro, le quattro scelte (libro, catena_massimo, differenza_dal_massimo,
    occorrenze). Letto da risultati/ia57_scriba_corretto.json (misure_mirate/per_libro). -> {riga: [ {scelta: {...}} per libro ]}"""
    j = json.load(open(RIF_IA57, encoding='utf-8'))
    pl = j['misure_mirate']['per_libro']
    nomi = OrderedDict([('Voynich', 'vero'), ('catena del libro (riscritture)', 'catena'), ('Naibbe semplice', 'NB0'), ('Naibbe da scriba', 'NS')])
    out = OrderedDict()
    for etichetta, chiave in nomi.items():
        out[etichetta] = [OrderedDict((c, OrderedDict((k, b['legame_parola'][c][k]) for k in ('libro', 'catena_massimo', 'differenza_dal_massimo', 'occorrenze')))
                                      for c in CLASSI) for b in pl[chiave]]
    return out


def righe_lingue():
    """A3 delle alternanze di IA49 (stato) e IA52 (numero), come sono nei loro json: lista di (origine, testo, alternanza, occorrenze, valutabile, A3).
    La misura e' la stessa idea (risparmio sapendo la parola meno il massimo delle riscritture con la catena) ma sulle alternanze di accordo
    delle lingue: per questo va in una tabella a parte."""
    out = []
    for origine, percorso in (('ia49', RIF_IA49), ('ia52', RIF_IA52)):
        j = json.load(open(percorso, encoding='utf-8'))
        for testo, d in j['testi'].items():
            a3 = d.get('A3')
            if not isinstance(a3, dict):
                continue
            for alt, v in a3.items():
                if isinstance(v, dict) and 'A3' in v:
                    out.append((origine, testo, alt, v.get('occorrenze'), v.get('valutabile'), v.get('A3')))
    return out
