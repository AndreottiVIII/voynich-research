# -*- coding: utf-8 -*-
"""IA61 (ia61): la misura della colonna dell'e3a29, con il nullo calcolato esatto.

Misura dell'e3a29 (`e3a29_colonne_interne.py`, non modificato): coppie di righe consecutive dello stesso paragrafo, entrambe con almeno 5 parole
(si parte da i = 2, come nell'e3a29); colonne 2, 3, 4 e penultima; due chiavi ("stessi primi 2 segni", "parola uguale"); caso = parole interne
rimescolate dentro la riga, prima e ultima ferme.

Qui il nullo non si stima con 1.000 rimescolamenti ma si calcola: per una coppia di righe a, b la probabilita' che la stessa colonna dia la stessa
chiave dopo i rimescolamenti e' m = somma su k di p_a(k) p_b(k), dove p e' la frequenza delle chiavi fra le parole interne della riga (le quattro colonne cadono
sempre fra le parole interne, per righe di almeno 5 parole, quindi m e' uguale per tutte). Media = somma delle m. Due varianze:
  - "per coppia" (come i rimescolamenti dell'e3a29, indipendenti coppia per coppia): somma di m (1 - m);
  - "di riga" (ogni riga si rimescola una volta sola, e sta in due coppie vicine): alla precedente si aggiunge 2 volte la covarianza delle coppie
    vicine, somma p_{i-1}(k) p_i(k) p_{i+1}(k) - m_i m_{i+1}. E' quella che decide (piu' prudente).
Niente testo dei manoscritti: solo parole (tuple di segni) in memoria e numeri in uscita.
"""
import math
from collections import Counter, OrderedDict

from scipy.stats import poisson

COLONNE = (1, 2, 3, -2)                                   # come l'e3a29
NOMI_COLONNE = ('colonna 2', 'colonna 3', 'colonna 4', 'colonna penultima')
CHIAVI = OrderedDict([('stessi primi 2 segni', lambda w: tuple(w[:2])), ('parola uguale', lambda w: tuple(w))])
MIN_PAROLE = 5                                            # parole per riga (e3a29)

# regola di lettura (preregistrazioni/ia61.md)
RIPETE, NON_RIPETE = 1.2, 0.8                             # soglie sul rapporto (quelle dell'e3a29)
FORTE_SU, FORTE_GIU = 2.0, 0.5                            # "colonna forte"
ATTESE_MIN = 8                                            # attese minime perche' una casella dica "indifferente" o "non ripete"
VISTE_MIN = 5                                             # viste minime perche' una casella dica "ripete"
CONFRONTI = 16                                            # 8 caselle x 2 versi
ALFA = 0.01 / CONFRONTI                                   # soglia di Bonferroni sulla coda di ogni casella
Z_C = 3.23                                                # z corrispondente (coda 0,000625)
COPPIE_MIN = 20                                           # sotto: "non misurabile"
CASELLE_MIN = 4                                           # caselle misurabili (>= ATTESE_MIN attese) per dire "nessuna colonna"


def paia(lunghezze):
    """Numero di coppie di una lista di lunghezze di riga (stessa regola dell'e3a29: i da 2, tutte e due le righe >= 5)."""
    return sum(1 for i in range(2, len(lunghezze)) if lunghezze[i] >= MIN_PAROLE and lunghezze[i - 1] >= MIN_PAROLE)


def coppie_e3a29(paragrafi):
    """Le coppie (riga i, riga i-1) nell'ordine e con la regola dell'e3a29."""
    out = []
    for par in paragrafi:
        for i in range(2, len(par)):
            if len(par[i]) >= MIN_PAROLE and len(par[i - 1]) >= MIN_PAROLE:
                out.append((par[i], par[i - 1]))
    return out


def _dist(riga, chiave):
    inner = riga[1:-1]
    n = len(inner)
    c = Counter(chiave(w) for w in inner)
    return {k: v / n for k, v in c.items()}


def _dot(d1, d2):
    if len(d2) < len(d1):
        d1, d2 = d2, d1
    return sum(v * d2[k] for k, v in d1.items() if k in d2)


def _tripla(d0, d1, d2):
    ds = sorted((d0, d1, d2), key=len)
    a, b, c = ds
    return sum(v * b[k] * c[k] for k, v in a.items() if k in b and k in c)


def statistiche(paragrafi, chiavi=CHIAVI):
    """Per ogni chiave: coppie, media attesa dei conteggi (uguale per le quattro colonne), varianze, conteggi osservati per colonna."""
    out = OrderedDict()
    for nome, ch in chiavi.items():
        N, media, var_p, cov = 0, 0.0, 0.0, 0.0
        oss = [0] * len(COLONNE)
        for par in paragrafi:
            cache = {}

            def d(i, par=par, cache=cache, ch=ch):
                if i not in cache:
                    cache[i] = _dist(par[i], ch)
                return cache[i]
            prev_i, prev_m = None, 0.0
            for i in range(2, len(par)):
                if len(par[i]) >= MIN_PAROLE and len(par[i - 1]) >= MIN_PAROLE:
                    a, b = par[i], par[i - 1]
                    da, db = d(i), d(i - 1)
                    m = _dot(da, db)
                    N += 1
                    media += m
                    var_p += m * (1 - m)
                    for k, c in enumerate(COLONNE):
                        if ch(a[c]) == ch(b[c]):
                            oss[k] += 1
                    if prev_i == i - 1:
                        cov += _tripla(d(i - 2), db, da) - prev_m * m
                    prev_i, prev_m = i, m
        var_r = max(var_p + 2 * cov, 0.0)
        out[nome] = OrderedDict([('coppie', N), ('attese', media), ('var_coppia', var_p), ('var_riga', var_r), ('osservate', oss)])
    return out


def classifica(o, attese, z):
    """-> (esito, forte). Regola preregistrata: rapporto, z di riga e coda esatta di Poisson, con la soglia di Bonferroni."""
    ratio = o / attese if attese > 0 else None
    if ratio is not None:
        if ratio > RIPETE and o >= VISTE_MIN and z >= Z_C and poisson.sf(o - 1, attese) <= ALFA:
            return 'ripete', bool(ratio >= FORTE_SU)
        if attese >= ATTESE_MIN and ratio < NON_RIPETE and z <= -Z_C and poisson.cdf(o, attese) <= ALFA:
            return 'non ripete', bool(ratio <= FORTE_GIU)
    return ('indifferente' if attese >= ATTESE_MIN else 'pochi dati'), False


def esito_e3a29(ratio, z):
    """La regola dell'e3a29 (per leggere il Voynich come allora)."""
    if ratio is not None and ratio > 1.2 and z > 3:
        return 'ripete nella stessa colonna'
    if ratio is not None and ratio < 0.8 and z < -3:
        return 'evita'
    return 'indifferente'


def celle(stat):
    """{chiave: {colonna: dati}}: i valori colonna per colonna (osservate, attese, tassi, rapporto, z, esito)."""
    out = OrderedDict()
    for nome, s in stat.items():
        N, m = s['coppie'], s['attese']
        sd_p, sd_r = math.sqrt(s['var_coppia']), math.sqrt(s['var_riga'])
        x = OrderedDict()
        for k, col in enumerate(NOMI_COLONNE):
            o = s['osservate'][k]
            ratio = o / m if m > 0 else None
            z_p = (o - m) / sd_p if sd_p > 0 else 0.0
            z_r = (o - m) / sd_r if sd_r > 0 else 0.0
            esito, forte = classifica(o, m, z_r)
            x[col] = OrderedDict([('osservate', o), ('attese', m), ('osservata', o / N if N else None), ('nullo', m / N if N else None),
                                  ('rapporto', ratio), ('z_coppia', z_p), ('z_riga', z_r), ('esito', esito), ('forte', forte)])
        out[nome] = x
    return out


def etichetta(cl, coppie):
    """Etichetta di un testo (regola preregistrata)."""
    if coppie < COPPIE_MIN:
        return 'non misurabile'
    caselle = [c for x in cl.values() for c in x.values()]
    if any(c['forte'] for c in caselle):
        return 'colonne forti'
    if any(c['esito'] in ('ripete', 'non ripete') for c in caselle):
        return 'colonne deboli'
    if sum(1 for c in caselle if c['attese'] >= ATTESE_MIN) >= CASELLE_MIN:
        return 'nessuna colonna'
    return 'pochi dati'


def segnalate(cl):
    """Elenco delle caselle segnalate: 'chiave|colonna|verso' (forti con un asterisco)."""
    return ['%s|%s|%s%s' % (n, col, c['esito'], '*' if c['forte'] else '') for n, x in cl.items() for col, c in x.items() if c['esito'] in ('ripete', 'non ripete')]


def misura(paragrafi):
    st = statistiche(paragrafi)
    cl = celle(st)
    N = next(iter(st.values()))['coppie']
    return OrderedDict([('coppie', N), ('celle', cl), ('etichetta', etichetta(cl, N)), ('segnalate', segnalate(cl))])


def rimescola_interne(paragrafi, rng):
    """Controllo negativo: ogni riga con le parole interne rimescolate (una volta), prima e ultima ferme. `rng` e' un numpy Generator."""
    out = []
    for par in paragrafi:
        nuovo = []
        for r in par:
            if len(r) > 2:
                inner = r[1:-1]
                p = rng.permutation(len(inner))
                nuovo.append([r[0]] + [inner[j] for j in p] + [r[-1]])
            else:
                nuovo.append(list(r))
        out.append(nuovo)
    return out
