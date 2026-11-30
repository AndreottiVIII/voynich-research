# -*- coding: utf-8 -*-
"""IA51 (ia51), modulo di supporto: la famiglia NS, il "Naibbe da scriba" (non e' un esperimento).

Il cifrario Naibbe (`analisi/generatori.naibbe`, tavole di Greshko `naibbe_tables.csv`) taglia un testo latino senza spazi in pezzi di una o
due lettere e scrive ogni pezzo con una parola presa da una delle sei tavole (una lettera = una parola "unigram"; due lettere = un "prefix"
della prima piu' un "suffix" della seconda, ciascuno da una tavola pescata a parte). In NB (ia28) la tavola si tira a sorte, con una deriva
di pagina (conc). Qui uno SCRIBA sceglie fra le parole equivalenti. Il messaggio non perde niente: ogni scelta e' fra forme che dicono la
stessa cosa.

Parametri (a priori in `PRIORI_NS`, fissati nella preregistrazione):
  beta   forza del raccordo (0-8). A ogni parola da scrivere si elencano le candidate: taglio a una o a due lettere (2) per la tavola della
         prima parte (6) = 12 candidate (la tavola del "suffix" di una coppia non cambia il primo segno e si tira come in NB). Peso di ogni
         candidata = (probabilita' del taglio, 17/36 e 19/36 come in NB) * (probabilita' della tavola nella pagina) * exp(beta * intesa(ultimo
         segno della parola prima, primo segno della candidata)). L'intesa e' la PMI (in bit, tagliata a +-3 e divisa per 3: va da -1 a +1) delle coppie di segni
         DENTRO le parole delle tavole del Naibbe (`intesa_tavole`), non del Voynich. Con beta = 0 e' NB.
         Il raccordo vale solo dentro la riga (riparte a ogni a capo) e solo fra parole del messaggio: le parole d'eco (nulle) non lo
         spezzano e non lo ricevono.
  pi     abitudine (0-0,9): probabilita' di riusare, per tutta la parola, la tavola della parola prima (anche da una riga all'altra).
  nu     riempitivi (0-0,15): dopo una parola della riga, probabilita' di riscrivere la stessa parola come riempitivo. Chi decifra scarta le
         ripetizioni immediate; per questo, se nu > 0, chi cifra non scrive mai due parole del messaggio uguali di seguito (per una vera doppia
         cambia tavola).
  conc, p_eco, q_tema come in NB.

Decifrabilita': come il generatore di Greshko scarta la parola di coppia uguale a una parola di lettera sola, qui si scarta anche la parola di
coppia che si leggerebbe in due modi (99 stringhe su 18.947). Nessuna parola di lettera sola e' ambigua. `decifra` rilegge il messaggio
dalle parole del messaggio (le parole d'eco sono nulle e si conoscono, come in NB e VT).

REGOLA (come `abc_famiglie`): questo modulo NON legge il Voynich. L'intesa della variante oracolo NS-V (tetto, non ipotesi) e' una tabella
passata dal chiamante (`intesa_da_righe`): il modulo non sa da dove viene.
"""
import math
import os
import sys
from collections import Counter, OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import abc_famiglie as F  # noqa: E402
import generatori as GEN  # noqa: E402

PRIORI_NS = OrderedDict([('beta', ('u', 0.0, 8.0)), ('pi', ('u', 0.0, 0.9)), ('nu', ('u', 0.0, 0.15)),
                         ('conc', ('lu', 0.3, 30.0)), ('p_eco', ('u', 0.0, 0.50)), ('q_tema', ('u', 0.0, 1.0))])
NOME_NS = 'Naibbe da scriba (la tavola si sceglie per raccordarsi alla parola prima)'
TAGLIO_UNA = 17.0 / 36.0           # come in `generatori.naibbe`
TENTATIVI = 50                     # come in `generatori.naibbe`: dopo 50 rifiuti si torna al mazzo
PMI_TAGLIO = 3.0                   # l'intesa e' in bit, tagliata a +-3
ALFA_LISCIA = 0.5                  # lisciatura additiva delle coppie di segni
_C = {}


# ---------------------------------------------------------------- dati delle tavole

def _glifi(parola):
    d = F._naibbe_dati()
    t = _C.setdefault('gt', {})
    if parola not in t:
        t[parola] = tuple(d['dividi'](parola))
    return t[parola]


def dati_ns():
    """Le tavole di Naibbe in forma comoda per lo scriba (calcolate una volta)."""
    if 'ns' in _C:
        return _C['ns']
    d = F._naibbe_dati()
    g = d['glifi']
    uni, pre, suf = {}, {}, {}
    for codice, parola in g.items():
        tipo, tav, lett = codice.split('_')
        {'unigram': uni, 'prefix': pre, 'suffix': suf}[tipo][(tav, lett)] = parola
    lettere = sorted({l for _, l in uni})
    unigr = set(uni.values())
    lett_di = {}
    for (t, l), w in uni.items():
        lett_di.setdefault(w, set()).add(l)
    pezzi_di = {}
    for (t, l), w in uni.items():
        pezzi_di.setdefault(w, set()).add(l)
    for (t1, l1), a in pre.items():
        for (t2, l2), b in suf.items():
            w = a + b
            if w not in unigr:
                pezzi_di.setdefault(w, set()).add(l1 + l2)
    ambigue = {w for w, s in pezzi_di.items() if len(s) > 1}
    dec = {w: next(iter(s)) for w, s in pezzi_di.items() if len(s) == 1}
    fg_uni = {k: _glifi(w)[0] for k, w in uni.items()}
    fg_pre = {k: _glifi(w)[0] for k, w in pre.items()}
    _C['ns'] = dict(uni=uni, pre=pre, suf=suf, lettere=lettere, unigr=unigr, ambigue=ambigue, dec=dec, fg_uni=fg_uni, fg_pre=fg_pre,
                    n_parole_coppia=len(pezzi_di), pezzi_di=pezzi_di)
    return _C['ns']


def intesa_da_coppie(conteggi, alfabeto=None):
    """PMI in bit, con lisciatura additiva, tagliata a +-3 e divisa per 3 (scala da -1 a +1), di una tabella di coppie (a, b) -> conteggio. Dizionario (a, b) -> intesa
    per tutte le coppie dell'alfabeto (le coppie mai viste prendono il loro valore liscio, che e' basso)."""
    alfa = sorted(alfabeto if alfabeto is not None else {x for k in conteggi for x in k})
    n = float(sum(conteggi.values()))
    K = len(alfa)
    sa, sb = Counter(), Counter()
    for (a, b), c in conteggi.items():
        sa[a] += c
        sb[b] += c
    tot = n + ALFA_LISCIA * K * K
    out = {}
    for a in alfa:
        pa = (sa[a] + ALFA_LISCIA * K) / tot
        for b in alfa:
            pb = (sb[b] + ALFA_LISCIA * K) / tot
            pab = (conteggi.get((a, b), 0) + ALFA_LISCIA) / tot
            out[(a, b)] = max(-PMI_TAGLIO, min(PMI_TAGLIO, math.log2(pab / (pa * pb)))) / PMI_TAGLIO
    return out


def intesa_da_righe(righe):
    """Intesa fra l'ultimo segno di una parola e il primo della seguente (dentro la riga), da righe = liste di parole (tuple di segni).
    Serve per la variante oracolo NS-V: la tabella la fornisce il chiamante; il modulo non legge il Voynich."""
    c = Counter()
    alfa = set()
    for r in righe:
        for w in r:
            alfa.update(w)
        c.update((a[-1], b[0]) for a, b in zip(r, r[1:]))
    return intesa_da_coppie(c, alfa)


def intesa_tavole():
    """L'intesa del Naibbe: coppie di segni dentro le parole delle tavole (le 137 parole di lettera sola e tutte le parole di coppia
    ottenibili, ognuna una volta)."""
    if 'intesa_tav' not in _C:
        d = dati_ns()
        c = Counter()
        alfa = set()
        for w in list(d['pezzi_di']):
            g = _glifi(w)
            alfa.update(g)
            c.update(zip(g, g[1:]))
        _C['intesa_tav'] = intesa_da_coppie(c, alfa)
    return _C['intesa_tav']


# ---------------------------------------------------------------- lo scriba

def _tavole_pagina(rnd, conc):
    base = [GEN.NAIBBE_PESI[t] for t in GEN.NAIBBE_TABELLE]
    tot = sum(base)
    g = [rnd.gammavariate(conc * b / tot, 1) for b in base]
    s = sum(g)
    return [x / s for x in g]


def _pesca_tavola(rnd, P):
    return rnd.choices(GEN.NAIBBE_TABELLE, weights=P)[0]


def _pesca_mazzo(rnd):
    return rnd.choices(GEN.NAIBBE_TABELLE, weights=[GEN.NAIBBE_PESI[t] for t in GEN.NAIBBE_TABELLE])[0]


def _passo(rnd, d, th, P, prima, ultimo_msg, lettere, i, tav_prec, intesa):
    """Sceglie la prossima parola del messaggio. Restituisce (stringa, lettere consumate, tavola della prima parte)."""
    beta, pi_, nu = th['beta'], th['pi'], th['nu']
    resto = len(lettere) - i
    L1 = lettere[i]
    L2 = lettere[i + 1] if resto >= 2 else None
    abit = tav_prec is not None and pi_ > 0 and rnd.random() < pi_
    for _ in range(2):
        tavs = [tav_prec] if abit else GEN.NAIBBE_TABELLE
        ptav = [1.0] if abit else P
        a = prima[-1] if (prima is not None and beta > 0) else None
        cand, pesi = [], []
        for c in ((1, 2) if resto >= 2 else (1,)):
            pc = TAGLIO_UNA if c == 1 else 1.0 - TAGLIO_UNA
            for t, pt in zip(tavs, ptav):
                w = pc * pt
                if a is not None:
                    g = d['fg_uni'][(t, L1)] if c == 1 else d['fg_pre'][(t, L1)]
                    w *= math.exp(beta * intesa.get((a, g), -1.0))
                if c == 1 and nu > 0 and d['uni'][(t, L1)] == ultimo_msg:
                    w = 0.0
                cand.append((c, t))
                pesi.append(w)
        if sum(pesi) > 0:
            break
        abit = False                                   # l'abitudine non lascia candidate: la si lascia cadere
    else:
        raise RuntimeError('nessuna candidata')
    c, t1 = rnd.choices(cand, weights=pesi)[0]
    if c == 1:
        return d['uni'][(t1, L1)], 1, t1
    tentativi = 0
    while True:
        dal_mazzo = tentativi >= TENTATIVI
        if tentativi > 0:
            if dal_mazzo:
                t1 = _pesca_mazzo(rnd)
            else:
                pp = []
                for t, pt in zip(tavs, ptav):
                    w = pt
                    if a is not None:
                        w *= math.exp(beta * intesa.get((a, d['fg_pre'][(t, L1)]), -1.0))
                    pp.append(w)
                t1 = rnd.choices(tavs, weights=pp)[0]
        if dal_mazzo:
            t2 = _pesca_mazzo(rnd)
        elif abit:
            t2 = t1
        else:
            t2 = _pesca_tavola(rnd, P)
        w = d['pre'][(t1, L1)] + d['suf'][(t2, L2)]
        if w not in d['unigr'] and w not in d['ambigue'] and not (nu > 0 and w == ultimo_msg):
            return w, 2, t1
        tentativi += 1


def genera_ns_completo(th, layout, rnd, rnd_eco, intesa=None, a_capo=False):
    """Un testo NS nell'impaginazione `layout`. Restituisce (pagine, tipi, info): pagine nel formato di ia01, tipi = 'b' (messaggio), 't'/'l'
    (eco), info = dizionario con il messaggio in chiaro usato, le parole del messaggio e i riempitivi.
    `intesa`: tabella (a, b) -> intesa (default: quella delle tavole). `a_capo`: il raccordo continua anche dopo un a capo (variante di controllo)."""
    d = dati_ns()
    dt = F._naibbe_dati()
    intesa = intesa if intesa is not None else intesa_tavole()
    N = F.parole_totali(layout)
    flags = F.flag_eco(rnd_eco, N, th['p_eco'])
    n_base = N - sum(flags)
    testo = dt['testo']
    necessarie = 2 * n_base + 60
    inizio = rnd.randrange(0, max(1, len(testo) - necessarie))
    lettere = testo[inizio:inizio + necessarie]
    pagine_n = max(1, len(layout))
    parole_pagina = max(5, int(round(n_base / pagine_n)))
    base, P, i, n_msg, n_rip = [], None, 0, 0, 0
    tav_prec, ultimo_msg = None, None
    pos = 0
    nu = th['nu']
    for _, rows in layout:
        prima_pag = None
        for _, n in rows:
            prima = prima_pag if a_capo else None
            dopo_msg = False
            for _ in range(n):
                if flags[pos]:
                    pos += 1
                    continue
                pos += 1
                if dopo_msg and nu > 0 and rnd.random() < nu:
                    base.append(prima)
                    n_rip += 1
                    dopo_msg = False
                    continue
                if n_msg % parole_pagina == 0 or P is None:
                    P = _tavole_pagina(rnd, th['conc'])
                if i >= len(lettere):
                    raise ValueError('testo in chiaro troppo corto per NS')
                w, k, tav_prec = _passo(rnd, d, th, P, prima, ultimo_msg, lettere, i, tav_prec, intesa)
                i += k
                n_msg += 1
                parola = _glifi(w)
                ultimo_msg = w
                base.append(parola)
                prima = parola
                dopo_msg = True
            prima_pag = prima
    pagine, tipi = F.tessi_eco(rnd_eco, base, layout, flags, th['q_tema'])
    info = dict(messaggio=lettere[:i], n_msg=n_msg, n_riempitivi=n_rip, lettere=i, base=base)
    return pagine, tipi, info


def decifra(base, nu_attivo):
    """Il messaggio in chiaro dalle parole del messaggio (tuple di segni), nell'ordine. Con nu_attivo si scartano le parole uguali alla
    precedente. Se una parola e' ambigua o assente dalle tavole solleva un errore."""
    d = dati_ns()
    out, prima = [], None
    for w in base:
        s = ''.join(w)
        if nu_attivo and prima is not None and s == prima:
            continue
        if s in d['ambigue'] or s not in d['dec']:
            raise ValueError('parola non decifrabile in modo unico: %s' % s)
        out.append(d['dec'][s])
        prima = s
    return ''.join(out)


def genera_ns(th, layout, seme, intesa=None, a_capo=False):
    """Come `abc_famiglie.genera`: (pagine, meta) deterministico dal seme. meta e' fatto solo di numeri."""
    rnd = F.RndLimitato(F.seme28('gen', 'NS', seme))
    rnd_eco = F.RndLimitato(F.seme28('eco', 'NS', seme))
    pagine, tipi, info = genera_ns_completo(th, layout, rnd, rnd_eco, intesa, a_capo)
    tutte = [w for rows in pagine.values() for _, ws in rows for w in ws]
    meta = dict(famiglia='NS', seme=seme, quota_eco=1.0 - tipi.count('b') / max(len(tipi), 1), parole=len(tutte),
                lunghezza_media=sum(len(w) for w in tutte) / max(len(tutte), 1), tipi_distinti=len(set(tutte)),
                riempitivi=info['n_riempitivi'], messaggio=info['n_msg'])
    return pagine, meta


def registra():
    """Aggiunge NS a `abc_famiglie` (FAMIGLIE, PRIORI, NOMI, genera) senza modificare il file. Si puo' chiamare piu' volte."""
    if 'NS' in F.PRIORI:
        return
    F.PRIORI['NS'] = PRIORI_NS
    F.NOMI_FAMIGLIE['NS'] = NOME_NS
    F.FAMIGLIE = tuple(F.FAMIGLIE) + ('NS',)
    vecchia = F.genera

    def genera(fam, th, layout, seme):
        if fam == 'NS':
            return genera_ns(th, layout, seme)
        return vecchia(fam, th, layout, seme)
    F.genera = genera


def parametri_come_nb(th_ns):
    """I parametri di NB (conc, p_eco, q_tema) di un vettore NS."""
    return OrderedDict((k, th_ns[k]) for k in ('conc', 'p_eco', 'q_tema'))


def senza_scriba(th_ns):
    """Lo stesso vettore con beta = pi = nu = 0 (il Naibbe vero con la stessa eco)."""
    t = OrderedDict(th_ns)
    t['beta'], t['pi'], t['nu'] = 0.0, 0.0, 0.0
    return t
