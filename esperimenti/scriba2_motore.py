# -*- coding: utf-8 -*-
"""IA57 (ia57), modulo di supporto (scriba2): il motore di ia28 con i testi simulati prodotti e misurati COME QUELLI DEL VERO (non e' un esperimento).

Il difetto che corregge (diagnosi in `scriba2_diagnosi.py`): il vero e' un libro intero, diviso in quarti (pagine a giro) e misurato con i gruppi
(sezione, lingua) per l'eco; i testi della tabella di ia28 (e delle sue verifiche predittive) erano invece scritti lunghi UN quarto, con
l'impaginazione del quarto, e misurati SENZA gruppi (`S.statistiche(pag, None, k)`). Qui `lavoro_tabella` e `lavoro_ppc` hanno gli stessi
parametri e gli stessi semi di ia28, ma ogni testo e' UN QUARTO DI UN LIBRO scritto intero nell'impaginazione completa, ed e' misurato con i gruppi
delle sue pagine: la stessa strada del vero e dei libri piantati (`ia28.vettore_quarti`). Costo: la scrittura del libro intero (poche decine di
millisecondi in piu' per testo: le statistiche, che pesano di piu', restano su un quarto).
`installa` mette le due funzioni e il pool al posto di quelle di ia28 senza modificare `ia28_*` ne' `abc_*`; con `libro=False` lascia quelle
di ia28 (serve solo alla prova che mostra il difetto: rifare IA51).

REGOLA: questo modulo non legge il Voynich. I gruppi (nome di pagina -> (sezione, lingua)) li passa il chiamante.
"""
import os
import random
import sys
import time
from multiprocessing import get_context

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

_G = dict(tipo=None, fams_ppc=None, completo=None)   # fams_ppc: se non e' None, le verifiche predittive si fanno solo per queste famiglie


def gruppi_di(pag):
    """pagina -> gruppo, per le pagine di un testo simulato (come `ia28.gruppi_di` fa per il vero)."""
    t = _G['tipo']
    return None if t is None else {p: t.get(p) for p in pag}


def impaginazione_completa(lay_q):
    """L'impaginazione del libro intero dalle quattro dei quarti (la pagina i sta nel quarto i % 4, al posto i // 4)."""
    n = sum(len(x) for x in lay_q)
    return [lay_q[i % len(lay_q)][i // len(lay_q)] for i in range(n)]


def quarto_di_libro(fam, th, seme, q):
    """Un libro intero della famiglia `fam` e il suo quarto q (pagine a giro), come `ia28.vettore_quarti` divide il vero."""
    import abc_famiglie as F
    pag, _ = F.genera(fam, th, _G['completo'], seme)
    nomi = list(pag)
    nq = len(_G['n_quarti'])
    from collections import OrderedDict
    return OrderedDict((p, pag[p]) for i, p in enumerate(nomi) if i % nq == q)


def lavoro_tabella(args):
    """Come `ia28.lavoro_tabella` (stessi parametri, stessi semi); il testo e' il quarto q di un libro intero, misurato con i gruppi."""
    import abc_famiglie as F
    import abc_statistiche as S
    import ia28_abc_procedimenti as I
    ns, fam, pezzo, n_max = args
    out = []
    for k in range(pezzo * I.PEZZO, min((pezzo + 1) * I.PEZZO, n_max)):
        q = k % I.N_QUARTI
        rec = None
        for tent in range(3):
            try:
                rnd = random.Random(F.seme28('th', ns, fam, k, tent))
                th = F.campiona(fam, rnd)
                pq = quarto_di_libro(fam, th, F.seme28('x', ns, fam, k, tent), q)
                s = S.statistiche(pq, gruppi_di(pq), k)
                rec = dict(k=k, q=q, u=[round(x, 6) for x in F.a_unita(fam, th)], s=[round(float(s[n]), 6) for n in S.NOMI])
                break
            except Exception as e:                                       # noqa: BLE001
                rec = dict(k=k, q=q, errore='%s: %s' % (type(e).__name__, str(e)[:120]))
        out.append(rec)
    return args, out


def lavoro_ppc(args):
    """Come `ia28.lavoro_ppc`; ogni testo simulato e' il quarto q di un libro intero, misurato con i gruppi."""
    import abc_famiglie as F
    import abc_statistiche as S
    chiave, fam, q, righe, seme0 = args
    M = []
    for i, u in enumerate(righe):
        for tent in range(3):
            try:
                th = F.da_unita(fam, u)
                pq = quarto_di_libro(fam, th, F.seme28('ppc', fam, seme0, i, tent), q)
                s = S.statistiche(pq, gruppi_di(pq), seme0 + i)
                M.append([float(s[n]) for n in S.NOMI])
                break
            except Exception:                                            # noqa: BLE001
                continue
    return chiave, fam, np.array(M)


def avvia(lay_q, tipo):
    """Inizializzatore dei processi figli: registra NS, passa le impaginazioni a ia28 e i gruppi a questo modulo."""
    import scriba_famiglia as SF
    SF.registra()
    import ia28_abc_procedimenti as I
    I.avvia_lavoro(lay_q)
    _G['tipo'] = tipo
    _G['completo'] = impaginazione_completa(lay_q)
    _G['n_quarti'] = list(range(len(lay_q)))


def _pool_lavori(funzione, lavori, lay_q, processi=None, etichetta='', al_risultato=None):
    import ia28_abc_procedimenti as I
    processi = processi or I.PROCESSI
    if funzione is I.lavoro_ppc and _G['fams_ppc']:
        lavori = [l for l in lavori if l[1] in _G['fams_ppc']]
    out = []
    inizio = time.time()
    if not lavori:
        return out
    if processi <= 1:
        avvia(lay_q, _G['tipo'])
        for k, l in enumerate(lavori, 1):
            r = funzione(l)
            out.append(r)
            if al_risultato:
                al_risultato(r)
            if k % 10 == 0 or k == len(lavori):
                print('[%s %d/%d, %.1f min]' % (etichetta, k, len(lavori), (time.time() - inizio) / 60), flush=True)
        return out
    with get_context('spawn').Pool(min(processi, max(1, len(lavori))), initializer=avvia, initargs=(lay_q, _G['tipo'])) as pool:
        for k, r in enumerate(pool.imap_unordered(funzione, lavori), 1):
            out.append(r)
            if al_risultato:
                al_risultato(r)
            if k % 10 == 0 or k == len(lavori):
                print('[%s %d/%d, %.1f min]' % (etichetta, k, len(lavori), (time.time() - inizio) / 60), flush=True)
    return out


def installa(tipo, libro=True):
    """Collega ia28 a NS (come `scriba_motore.installa`) e mette le misure con i gruppi. Tutte le simulazioni (tabella, controlli,
    verifiche predittive) stanno nella cache di ia57 (CACHE28 = CACHE57): nessun pezzo di ia28 si riusa, perche' erano misurati senza gruppi.
    Le variabili d'ambiente di ia28 devono essere fissate PRIMA di questa chiamata."""
    import scriba_motore as SMo
    I = SMo.installa(None, fams_ppc=None)
    _G['tipo'] = dict(tipo) if tipo is not None else None
    if libro:
        I.lavoro_tabella = lavoro_tabella
        I.lavoro_ppc = lavoro_ppc
    I.pool_lavori = _pool_lavori
    return I


def variante_nu(th, nu):
    """Gli stessi parametri con nu fissato (le altre cinque grandezze restano quelle del libro)."""
    from collections import OrderedDict
    t = OrderedDict(th)
    t['nu'] = float(nu)
    return t
