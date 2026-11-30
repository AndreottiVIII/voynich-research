# -*- coding: utf-8 -*-
"""IA60: somiglianza fra le quattro pagine di un bifoglio, contrasti e test a permutazione.

Un "libro" e' una lista di bifogli; ogni bifoglio e' un dizionario
    {'nome': str, 'q': fascicolo, 'qpos': posto del primo foglio nel fascicolo (0, 1, ...), 'd': fogli fra i due fogli del bifoglio,
     'nfogli': fogli del fascicolo, 'pagine': [p1, p2, p3, p4]}
con le pagine nell'ordine fisico [Xr, Xv, Yr, Yv] (X = primo foglio del bifoglio nel libro, Y = secondo) e ogni pagina = lista di parole
(stringhe per il Voynich, numeri per i libri di prova). Pagina 2 e 3 sono le due facce INTERNE del bifoglio piegato, 1 e 4 le ESTERNE.

Misura: coseno fra i conteggi di n0 parole estratte (senza rimpiazzo) da ciascuna pagina, mediato su R estrazioni: tutte le coppie hanno lo stesso
numero di parole, cosi' la lunghezza delle pagine non entra nel confronto.

Contrasti (per bifoglio, poi media sull'insieme principale = bifogli con almeno D_MIN fogli in mezzo):
    A = s23 - (s13 + s24)/2          pagina 2 con 3 contro le coppie "in croce"
    B = s14 - (s13 + s24)/2          pagina 1 con 4 contro le coppie "in croce"
    C = (s12 + s34)/2 - s23          le due facce dello stesso foglio contro le due facce interne
    F = (s12 + s23 + s34)/3 - (s13 + s14 + s24)/3   pagine consecutive contro le altre tre (la somiglianza cala con la distanza di scrittura)
Previsioni: in fila A>0 e F>0 (B<0); un lato alla volta A>0 e B>0 (F<0); annidato C>0 con A e B vicini a 0.

Nullo del test: i quattro posti di ogni bifoglio si rimescolano (24 disposizioni, una a caso per bifoglio e per prova). Controllo negativo (libri di
prova, in bifoglio_controlli): le pagine rimescolate dentro il fascicolo.
Niente trascrizione qui: solo funzioni; i dati arrivano da fuori.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
import numpy as np                         # noqa: E402
from scipy import sparse                  # noqa: E402

D_MIN = 2                 # insieme principale: almeno 2 fogli in mezzo ai due fogli del bifoglio
ALFA_FAMIGLIA = 0.02      # errore complessivo dei 4 test (Bonferroni)
N_TEST = 4
ALFA_TEST = ALFA_FAMIGLIA / N_TEST
MIN_PRINCIPALI = 20       # sotto questa soglia: "troppo pochi"
SCALA_N0 = (120, 100, 80, 60)  # parole per pagina: la prima della scala con almeno MIN_PRINCIPALI bifogli principali


def ammessi(libro, n0):
    return [b for b in libro if all(len(p) >= n0 for p in b['pagine'])]


def conteggio(libro, n0):
    """Numeri della forma del libro (nessuna parola)."""
    am = ammessi(libro, n0)
    return dict(n0=n0, bifogli=len(libro), ammessi=len(am), principali=sum(1 for b in am if b['d'] >= D_MIN),
                centrali=sum(1 for b in am if b['d'] == 0), intermedi=sum(1 for b in am if 0 < b['d'] < D_MIN))


def scegli_n0(libro):
    """La prima soglia della scala con abbastanza bifogli principali; None se nessuna."""
    for n0 in SCALA_N0:
        if conteggio(libro, n0)['principali'] >= MIN_PRINCIPALI:
            return n0
    return None


def prepara(libro, n0, normalizza, seme, R):
    """Matrice di somiglianza fra tutte le pagine dei bifogli ammessi + strutture di indici. normalizza: parola -> parola (identita' per i libri di prova)."""
    am = ammessi(libro, n0)
    vocab, pagine, slot, qid, dd = {}, [], [], [], []
    qnomi = {}
    for b in am:
        riga = []
        for p in b['pagine']:
            ids = np.fromiter((vocab.setdefault(normalizza(w), len(vocab)) for w in p), dtype=np.int64, count=len(p))
            pagine.append(ids)
            riga.append(len(pagine) - 1)
        slot.append(riga)
        qid.append(qnomi.setdefault(b['q'], len(qnomi)))
        dd.append(b['d'])
    N, V = len(pagine), max(len(vocab), 1)
    rng = np.random.default_rng(seme)
    S = np.zeros((N, N))
    R = R if N else 0
    righe = np.repeat(np.arange(N), n0)
    for _ in range(R):
        col = np.concatenate([ids[rng.choice(len(ids), n0, replace=False)] for ids in pagine])
        M = sparse.csr_matrix((np.ones(len(col)), (righe, col)), shape=(N, V))          # le ripetizioni si sommano: conteggi
        nrm = np.sqrt(np.asarray(M.multiply(M).sum(axis=1)).ravel())
        M = sparse.diags(1.0 / np.maximum(nrm, 1e-12)) @ M
        S += (M @ M.T).toarray()
    S /= max(R, 1)
    slot = np.array(slot, dtype=np.int64).reshape(-1, 4)
    qid = np.array(qid, dtype=np.int64)
    return dict(S=S, slot=slot, qid=qid, d=np.array(dd, dtype=np.int64), n0=n0, N=N,
                nome=[b['nome'] for b in am], qpag=np.repeat(qid, 4))


def sei(S, P):
    """Le sei somiglianze di ogni bifoglio: colonne s12 s13 s14 s23 s24 s34. P: (..., 4) indici di pagina."""
    g = lambda i, j: S[P[..., i], P[..., j]]
    return g(0, 1), g(0, 2), g(0, 3), g(1, 2), g(1, 3), g(2, 3)


def contrasti(S, P):
    s12, s13, s14, s23, s24, s34 = sei(S, P)
    croce = (s13 + s24) / 2
    return s23 - croce, s14 - croce, (s12 + s34) / 2 - s23, (s12 + s23 + s34) / 3 - (s13 + s14 + s24) / 3


def statistiche(prep):
    """Medie dei contrasti sui bifogli principali e sui centrali, e le sei somiglianze medie."""
    S, slot, d = prep['S'], prep['slot'], prep['d']
    out = {}
    for nome, mask in (('principali', d >= D_MIN), ('centrali', d == 0), ('intermedi', (d > 0) & (d < D_MIN))):
        if mask.sum() == 0:
            out[nome] = None
            continue
        P = slot[mask]
        A, B, C, F = contrasti(S, P)
        sx = sei(S, P)
        out[nome] = dict(n=int(mask.sum()), A=float(A.mean()), B=float(B.mean()), C=float(C.mean()), F=float(F.mean()),
                         sei={k: float(x.mean()) for k, x in zip(('s12', 's13', 's14', 's23', 's24', 's34'), sx)})
    return out


def nullo(prep, n_perm, seme, blocco=500):
    """Medie A, B, C, F sotto il rimescolamento dei quattro posti dentro ogni bifoglio (una permutazione a caso per bifoglio e per prova):
    se i posti non portano informazione sull'ordine, ogni disposizione e' ugualmente probabile. Restituisce quattro vettori di lunghezza n_perm."""
    S, slot, d = prep['S'], prep['slot'], prep['d']
    P = slot[d >= D_MIN]
    rng = np.random.default_rng(seme)
    A, B, C, F = [], [], [], []
    fatto = 0
    while fatto < n_perm:
        k = min(blocco, n_perm - fatto)
        idx = np.argsort(rng.random((k, len(P), 4)), axis=2)
        PP = np.take_along_axis(np.broadcast_to(P, (k,) + P.shape), idx, axis=2)
        a, b, c, f = contrasti(S, PP)
        A.append(a.mean(axis=1)); B.append(b.mean(axis=1)); C.append(c.mean(axis=1)); F.append(f.mean(axis=1))
        fatto += k
    return np.concatenate(A), np.concatenate(B), np.concatenate(C), np.concatenate(F)


def test(prep, n_perm, seme):
    """Statistiche osservate, p dei 4 test (una coda), verdetto."""
    st = statistiche(prep)
    pr = st['principali']
    if pr is None or pr['n'] < MIN_PRINCIPALI:
        return dict(esito='troppo pochi', statistiche=st)
    nA, nB, nC, nF = nullo(prep, n_perm, seme)
    n = len(nA)
    p = dict(A_piu=(np.sum(nA >= pr['A']) + 1) / (n + 1), B_piu=(np.sum(nB >= pr['B']) + 1) / (n + 1),
             C_piu=(np.sum(nC >= pr['C']) + 1) / (n + 1), F_piu=(np.sum(nF >= pr['F']) + 1) / (n + 1))
    p = {k: float(v) for k, v in p.items()}
    z = {k: float((pr[k] - v.mean()) / (v.std() or 1)) for k, v in (('A', nA), ('B', nB), ('C', nC), ('F', nF))}
    return dict(esito=verdetto(p), statistiche=st, p=p, z=z, n_perm=n)


def verdetto(p, alfa=ALFA_TEST):
    """Regola scritta prima (preregistrazione, sezione 'Regola di lettura')."""
    a, b, c, f = (p['A_piu'] < alfa, p['B_piu'] < alfa, p['C_piu'] < alfa, p['F_piu'] < alfa)
    if not (a or b or c or f):
        return 'nessun ordine distinguibile'
    if b and not c:
        return 'un lato alla volta'
    if f and not b and not c:
        return 'in fila'
    if c and not a and not b:
        return 'annidato'
    return 'misto'


def statistica_G(prep):
    """Misura che non dipende dall'ordine: somiglianza media fra le pagine dello stesso bifoglio meno quella fra pagine di bifogli diversi
    dello stesso fascicolo (solo bifogli ammessi). Serve a tarare la forza della deriva dei libri di prova; non guarda le sei coppie."""
    S, slot, qpag = prep['S'], prep['slot'], prep['qpag']
    N = prep['N']
    dentro = np.mean([S[np.ix_(r, r)][np.triu_indices(4, 1)].mean() for r in slot])
    bif = np.repeat(np.arange(len(slot)), 4)
    mask = (qpag[:, None] == qpag[None, :]) & (bif[:, None] != bif[None, :])
    fuori = S[mask].mean() if mask.any() else float('nan')
    return float(dentro - fuori), float(dentro), float(fuori)


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 4 or x.std() == 0 or y.std() == 0:
        return None
    rx = np.argsort(np.argsort(x, kind='stable'), kind='stable').astype(float)
    ry = np.argsort(np.argsort(y, kind='stable'), kind='stable').astype(float)
    return float(np.corrcoef(rx, ry)[0, 1])


def profondita(prep):
    """Solo descrittivo: correlazione di rango fra profondita' d e (s23 - croce) sui bifogli ammessi."""
    S, slot, d = prep['S'], prep['slot'], prep['d']
    A = contrasti(S, slot)[0]
    return spearman(d, A)
