# -*- coding: utf-8 -*-
"""IA66 (ia66), modulo di supporto: la "copia a lista" di un libro e i libri di partenza. Non e' un esperimento.

REGOLA: questo modulo NON legge il Voynich e non importa i suoi caricatori. I libri di partenza sono quelli gia' in cache di IA40 (reti) e IA57 (NS), piu' tre libri
Naibbe semplice generati qui con un'impaginazione inventata (`scriba_prove.layout_inventato`) e parametri fissati in questo file.

La copia a lista imita `voynichizzatore/sacco.py` (sola lettura), `Sacco.genera` con theta e senza kappa:
  - parole "note": quelle viste almeno due volte nel libro; le altre (uniche) restano dove sono;
  - la lista di una pagina p: tutte le occorrenze di parole note nelle ALTRE pagine (come `lessico[p]` del sacco, senza la distinzione di sezione e di lingua, che i
    libri di prova non hanno: nel sacco e' l'ultimo ripiego);
  - a ogni posto occupato da una parola nota, con probabilita' `dose` la parola e' sostituita: con probabilita' n/(n+theta) (n = parole note gia' messe nella pagina) se ne
    ripete una gia' messa nella pagina, altrimenti se ne pesca una INTERA dalla lista (uniforme sulle occorrenze: frequenza del libro).
  - non c'e' il "carattere della pagina" (kappa) del v21: e' un peso sulle parole per il profilo dei segni di un'altra pagina, non crea un legame scelta-parola. Dichiarato.
Formato di un libro: OrderedDict pagina -> [(inizio_paragrafo, [parola come tupla di segni])] (quello di ia01).
"""
import os
import random
import sys
import zlib
from collections import Counter, OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(QUI, '..'))
sys.path.insert(0, os.path.join(REPO, 'analisi'))
sys.path.insert(0, QUI)

THETA_V21 = 2279.8533259024025        # `voynichizzatore/pezzi_parametri_v21.json`, campo theta (un numero di taratura)
MIN_NOTA = 2                          # una parola e' "nota" se compare almeno due volte nel libro
# libri Naibbe semplice di controllo: beta = pi = nu = 0, impaginazione inventata, parametri nostri (nessun dato del Voynich)
NB0_PAGINE = 207
NB0_RIGHE = (10, 26)
NB0_PARAMETRI = (('beta', 0.0), ('pi', 0.0), ('nu', 0.0), ('conc', 3.0), ('p_eco', 0.15), ('q_tema', 0.5))


def conta_parole(libro):
    return Counter(w for rows in libro.values() for _, ws in rows for w in ws)


def copia_a_lista(libro, dose, seme, theta=THETA_V21):
    """Una copia del libro in cui, a ogni posto di parola nota, con probabilita' `dose` la parola e' ripescata intera dalla lista delle altre pagine.
    dose 0: il libro com'e' (stesso contenuto). Restituisce (copia, diagnosi); la diagnosi e' fatta di soli numeri."""
    conta = conta_parole(libro)
    pagine = list(libro)
    if dose <= 0.0:
        copia = OrderedDict((p, [(bool(i), [tuple(w) for w in ws]) for i, ws in libro[p]]) for p in pagine)
        return copia, diagnosi_copia(libro, copia, conta)
    rnd = random.Random(seme)
    lista, pag_di = [], []
    for ip, p in enumerate(pagine):
        for _, ws in libro[p]:
            for w in ws:
                if conta[w] >= MIN_NOTA:
                    lista.append(w)
                    pag_di.append(ip)
    n_lista = len(lista)
    copia = OrderedDict()
    for ip, p in enumerate(pagine):
        gia = []
        righe = []
        for ini, ws in libro[p]:
            riga = []
            for w in ws:
                if conta[w] >= MIN_NOTA:
                    if dose >= 1.0 or rnd.random() < dose:
                        if gia and rnd.random() < len(gia) / (len(gia) + theta):
                            w = gia[rnd.randrange(len(gia))]
                        else:
                            j = rnd.randrange(n_lista)
                            while pag_di[j] == ip:
                                j = rnd.randrange(n_lista)
                            w = lista[j]
                    gia.append(w)
                riga.append(tuple(w))
            righe.append((bool(ini), riga))
        copia[p] = righe
    return copia, diagnosi_copia(libro, copia, conta)


def diagnosi_copia(libro, copia, conta=None):
    """Numeri di controllo della copia: stessa impaginazione, parole uniche invariate, quota dei posti noti cambiati."""
    conta = conta or conta_parole(libro)
    stessa = list(libro) == list(copia)
    righe_ok = stessa and all(len(libro[p]) == len(copia[p]) and all(a[0] == b[0] and len(a[1]) == len(b[1]) for a, b in zip(libro[p], copia[p])) for p in libro)
    noti = cambiati = uniche = uniche_uguali = 0
    for p in libro:
        for (_, a), (_, b) in zip(libro[p], copia[p]):
            for x, y in zip(a, b):
                if conta[x] >= MIN_NOTA:
                    noti += 1
                    cambiati += (tuple(x) != tuple(y))
                else:
                    uniche += 1
                    uniche_uguali += (tuple(x) == tuple(y))
    parole = sum(len(ws) for rows in copia.values() for _, ws in rows)
    tipi_c = len({w for rows in copia.values() for _, ws in rows for w in ws})
    return OrderedDict([('impaginazione_uguale', bool(righe_ok)), ('parole', parole), ('posti_noti', noti), ('posti_noti_cambiati', cambiati),
                        ('quota_cambiati', (cambiati / noti) if noti else None), ('posti_unici', uniche), ('uniche_invariate', bool(uniche == uniche_uguali)),
                        ('tipi_originale', len(conta)), ('tipi_copia', tipi_c)])


def seme_copia(nome, dose_pct, replica):
    return 660000 + zlib.crc32(('ia66|%s|%d|%d' % (nome, dose_pct, replica)).encode()) % 100000


def libro_naibbe_semplice(i):
    """Il libro Naibbe semplice numero i (i = 1, 2, ...): nessun dato del Voynich, impaginazione inventata. Restituisce il libro nel formato di ia01."""
    import scriba_famiglia as SF
    import scriba_prove as SP
    th = SF.senza_scriba(OrderedDict(NB0_PARAMETRI))
    lay = SP.layout_inventato(NB0_PAGINE, seme=660100 + i, righe=NB0_RIGHE)
    pag, _ = SF.genera_ns(th, lay, 660200 + i)
    out = OrderedDict()
    for p, rows in pag.items():
        rr = [(bool(ini), [tuple(w) for w in ws]) for ini, ws in rows if ws]
        if rr:
            out[p] = rr
    return out
