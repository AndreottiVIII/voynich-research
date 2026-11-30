# -*- coding: utf-8 -*-
"""IA51 (ia51), modulo di supporto: collega la famiglia NS al motore di ia28 SENZA modificare `abc_*` e `ia28_*` (non e' un esperimento).

`installa` registra NS in `abc_famiglie` (`scriba_famiglia.registra`) e sostituisce, nel modulo `ia28_abc_procedimenti` gia' importato,
due funzioni:
  - `file_pezzo`: le simulazioni di CV, NB e VT (tabella e controlli) si LEGGONO dalla cache di ia28 (`dati/cache/ia28`, mai scritta da qui)
    se esistono; quelle di NS e le mancanti stanno nella cache di ia51. Le statistiche e i semi delle tre famiglie vecchie non cambiano: gli
    stessi testi, lo stesso risultato.
  - `pool_lavori`: stesso codice, ma i processi figli (spawn) registrano NS all'avvio, e le verifiche predittive si fanno solo per le
    famiglie in `fams_ppc` (di solito NS: per le tre vecchie si riportano i numeri gia' scritti da ia28).
Il resto (motore, controlli, verdetto, parametri, misure tenute fuori) e' il codice di ia28.
"""
import json
import os
import random
import sys
import time
from collections import OrderedDict
from multiprocessing import get_context

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

VECCHIE = ('CV', 'NB', 'VT')
_S = dict(cache_vecchia=None, fams_ppc=None)


def installa(cache_vecchia, fams_ppc=('NS',)):
    """Collega ia28 a NS. Le variabili d'ambiente di ia28 (CACHE28, N_TABELLA28...) devono essere fissate PRIMA di questa chiamata."""
    import scriba_famiglia as SF
    SF.registra()
    import ia28_abc_procedimenti as I
    _S['cache_vecchia'] = cache_vecchia
    _S['fams_ppc'] = tuple(fams_ppc) if fams_ppc else None
    I.file_pezzo = _file_pezzo
    I.pool_lavori = _pool_lavori
    return I


def _file_pezzo(ns, n, fam, pezzo):
    import ia28_abc_procedimenti as I
    nome = os.path.join('sim_%s_%d' % (ns, n), '%s_%05d.json' % (fam, pezzo))
    if fam in VECCHIE and _S['cache_vecchia']:
        v = os.path.join(_S['cache_vecchia'], nome)
        if os.path.exists(v):
            return v
    percorso = os.path.join(I.CACHE28, nome)
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    return percorso


def avvia(lay_q, fams_ppc=None):
    """Inizializzatore dei processi figli: registra NS e passa le impaginazioni a ia28."""
    import scriba_famiglia as SF
    SF.registra()
    import ia28_abc_procedimenti as I
    I.avvia_lavoro(lay_q)


def _pool_lavori(funzione, lavori, lay_q, processi=None, etichetta='', al_risultato=None):
    import ia28_abc_procedimenti as I
    processi = processi or I.PROCESSI
    if funzione is I.lavoro_ppc and _S['fams_ppc']:
        lavori = [l for l in lavori if l[1] in _S['fams_ppc']]
    out = []
    inizio = time.time()
    if not lavori:
        return out
    if processi <= 1:
        I.avvia_lavoro(lay_q)
        for k, l in enumerate(lavori, 1):
            r = funzione(l)
            out.append(r)
            if al_risultato:
                al_risultato(r)
            if k % 10 == 0 or k == len(lavori):
                print('[%s %d/%d, %.1f min]' % (etichetta, k, len(lavori), (time.time() - inizio) / 60), flush=True)
        return out
    with get_context('spawn').Pool(min(processi, max(1, len(lavori))), initializer=avvia, initargs=(lay_q,)) as pool:
        for k, r in enumerate(pool.imap_unordered(funzione, lavori), 1):
            out.append(r)
            if al_risultato:
                al_risultato(r)
            if k % 10 == 0 or k == len(lavori):
                print('[%s %d/%d, %.1f min]' % (etichetta, k, len(lavori), (time.time() - inizio) / 60), flush=True)
    return out


# ---------------------------------------------------------------- le tre famiglie vecchie: numeri gia' scritti da ia28

def vecchi_risultati(percorso):
    """Il file dei risultati di ia28 (solo numeri) o None."""
    if not percorso or not os.path.exists(percorso):
        return None
    with open(percorso, encoding='utf-8') as f:
        return json.load(f)


def inietta_ppc_vecchie(quarti, js):
    """Mette nei quarti del vero la verifica predittiva delle tre famiglie vecchie, presa dal file di ia28 (stessi quarti, stessa tabella,
    stessi semi). Per quarto si ha il valore p; lo scarto medio rms z e' quello medio dei quattro quarti (l'unico scritto nel file)."""
    per = js['vero']['verdetto']['per_famiglia']
    for fam in VECCHIE:
        for q, qd in enumerate(quarti):
            qd['post'][fam]['ppc'] = OrderedDict(p=per[fam]['p_ppc'][q], rms_z=per[fam]['rms_z_medio'], mancate=[], chi2=None, z=None)


def mancate_vecchie(v, js):
    """Dopo `verdetto`: per le tre famiglie vecchie le 'statistiche mancate' sono quelle scritte da ia28 (qui non ricalcolate)."""
    per = js['vero']['verdetto']['per_famiglia']
    for fam in VECCHIE:
        v['per_famiglia'][fam]['mancate'] = per[fam]['mancate']
    return v


# ---------------------------------------------------------------- libri

def posteriore_libri(mix_ns, n, seme_chiave='libri'):
    """n vettori (scala [0,1]) estratti dalla posteriore di NS (miscuglio dei quattro quarti), come ia28 estrae quelli dei libri."""
    import abc_famiglie as F
    rng = random.Random(F.seme28(seme_chiave, 'NS'))
    return [np.asarray(mix_ns[rng.randrange(len(mix_ns))], dtype=float) for _ in range(n)]


def mediana_th(mix_ns):
    import abc_famiglie as F
    return F.da_unita('NS', [float(x) for x in np.median(mix_ns, axis=0)])


# ---------------------------------------------------------------- lavori delle misure mirate (nei processi)

_W = {}


def avvia_misure(lay_full, vere, intesa_v):
    """Inizializzatore dei processi delle misure mirate. `vere`: le pagine del testo vero (solo per le condizioni 'vero' e 'catena');
    `intesa_v`: tabella d'intesa della variante oracolo NS-V (dalle giunture del vero) o None."""
    import scriba_famiglia as SF
    SF.registra()
    _W['lay'] = lay_full
    _W['vere'] = vere
    _W['intesa_v'] = intesa_v


def libro_condizione(cond, th, seme, lay, vere, intesa_v, indice=0):
    """Il libro di una condizione. cond: 'NS' (parametri dati), 'NSmax' (beta = 8), 'NSVmax' (beta = 8 e intesa dell'oracolo), 'NSc' (il
    raccordo continua a capo), 'NB0' (beta = pi = nu = 0), 'vero', 'catena' (il vero riscritto riga per riga dalla catena di ordine 2)."""
    import scriba_famiglia as SF
    import scriba_misure as SM
    if cond == 'vero':
        return vere
    if cond == 'catena':
        import e3a71_catene_ordini as E71
        import e3a78_cosa_spiega_la_catena as E78
        pp = SM.pagine_par(vere)
        rnd = random.Random(seme)
        tab = E71.catena([r for pars in pp for par in pars for r in par], E78.ORDINE)
        nuovo = E78.riscrivi(pp, tab, rnd)
        nomi = [p for p in vere if any(ws for _, ws in vere[p])]
        out = OrderedDict()
        for nome, pars in zip(nomi, nuovo):
            rows = []
            for par in pars:
                for j, r in enumerate(par):
                    rows.append((j == 0, [tuple(w) for w in r]))
            out[nome] = rows
        return out
    th = OrderedDict(th)
    intesa, capo = None, False
    if cond == 'NB0':
        th = SF.senza_scriba(th)
    elif cond == 'NSmax':
        th['beta'] = 8.0
    elif cond == 'NSVmax':
        th['beta'] = 8.0
        intesa = intesa_v
    elif cond == 'NSc':
        capo = True
    elif cond != 'NS':
        raise ValueError(cond)
    pag, _ = SF.genera_ns(th, lay, seme, intesa=intesa, a_capo=capo)
    return pag


def lavoro_libro(args):
    """Una misura mirata su un libro. args = (etichetta, cond, indice, th o None, seme, rapida, salva_nome). Restituisce un dizionario di
    soli numeri."""
    import scriba_misure as SM
    etichetta, cond, i, th, seme, rapida, salva = args
    inizio = time.time()
    out = OrderedDict(etichetta=etichetta, cond=cond, i=i, th=th, seme=seme)
    try:
        pag = libro_condizione(cond, th, seme, _W['lay'], _W['vere'], _W['intesa_v'], i)
        if salva:
            import abc_tenute_fuori as TF
            TF.salva_libro(salva, pag)
        out['misure'] = SM.misure_mirate(pag, seme, rapida=rapida)
        out['raggiunte'] = SM.raggiunte(out['misure']) if not rapida else None
    except Exception as e:                                           # noqa: BLE001
        import traceback
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        out['traccia'] = traceback.format_exc()[-1500:]
    out['secondi'] = round(time.time() - inizio, 1)
    return out
