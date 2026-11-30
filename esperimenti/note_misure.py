# -*- coding: utf-8 -*-
"""IA54: misure di tipicita' di una parola voynichese rispetto al resto del testo. Niente reti, niente modelli addestrati: conti.

Forma (misura principale). Modello a catena di segni (unita' EVA: ch, sh, cth... contano come uno), ordine 3 (due segni di contesto),
interpolazione di Witten-Bell, con i margini di parola. Punteggio di una parola = bit totali (-log2 P) con il marcatore di fine.
Il punteggio dipende dalla lunghezza: la parola si confronta SOLO con parole vere della stessa lunghezza (in segni, da 2 a 9 e oltre).
Coda p = (n. di parole vere di riferimento con almeno gli stessi bit + 1) / (n + 1): piccolo = piu' insolita di quasi tutte.
Ogni parola, di controllo o di nota, e' punteggiata da un modello che NON ha visto il suo folio (si toglie il folio, si conta, si rimette).
Frequenza (misura secondaria): la parola compare in altri folii del corpo? Posizione/contesto: riferimento di soli paragrafi (R1) o di sole
etichette (R2).
"""
import math
import random
from collections import defaultdict, Counter

import numpy as np

SOGLIA_CODA = 0.05            # una parola e' "fuori norma" se la coda p e' sotto questa
LUNG_MIN, LUNG_MAX = 2, 9     # secchi di lunghezza (in segni): 1 si unisce a 2, 10 e oltre a 9
S_FUORI = 0.01                # insieme di note: "fuori norma" se la coda binomiale e' sotto questa
MIN_PAROLE = 5                # sotto questo numero di parole: "troppo poche", ci si ferma


def secchio(n):
    return max(LUNG_MIN, min(LUNG_MAX, n))


class Modello:
    """Catena di segni di ordine 3, Witten-Bell, aggiunta e rimozione di parole (per il folio lasciato fuori)."""

    def __init__(self, n_simboli):
        self.V = n_simboli + 2                       # i segni del corpo, il marcatore di fine e uno per i segni mai visti
        self.c = [dict(), dict(), dict()]            # ordine k: contesto (k segni) -> {segno: conteggio}
        self.t = [dict(), dict(), dict()]            # ordine k: contesto -> totale

    def _cambia(self, unita, d):
        seq = ('^', '^') + tuple(unita) + ('$',)
        for i in range(2, len(seq)):
            s = seq[i]
            for k in range(3):
                ctx = seq[i - k:i]
                dd = self.c[k].get(ctx)
                if dd is None:
                    if d < 0:
                        raise ValueError('rimozione di una parola mai aggiunta')
                    dd = self.c[k][ctx] = {}
                    self.t[k][ctx] = 0
                n = dd.get(s, 0) + d
                if n > 0:
                    dd[s] = n
                elif n == 0:
                    dd.pop(s, None)
                else:
                    raise ValueError('conteggio negativo')
                self.t[k][ctx] += d
                if not dd:
                    del self.c[k][ctx]
                    del self.t[k][ctx]

    def aggiungi(self, unita):
        self._cambia(unita, 1)

    def togli(self, unita):
        self._cambia(unita, -1)

    def bit(self, unita):
        seq = ('^', '^') + tuple(unita) + ('$',)
        tot = 0.0
        c, t = self.c, self.t
        for i in range(2, len(seq)):
            s = seq[i]
            pr = 1.0 / self.V
            for k in range(3):
                ctx = seq[i - k:i]
                dd = c[k].get(ctx)
                if dd:
                    T = len(dd)
                    pr = (dd.get(s, 0) + T * pr) / (t[k][ctx] + T)
            tot -= math.log2(pr)
        return tot


def alfabeto(corpo):
    return sorted({u for w in corpo for u in w.unita})


def _chiave_lingua(lingua, per_lingua):
    if per_lingua and lingua in ('A', 'B'):
        return lingua
    return 'tutti'


def modelli_folio_fuori(corpo, per_lingua=False):
    """Punteggi (bit) di ogni parola del corpo con il modello che non ha visto il suo folio. Se per_lingua, il modello e' addestrato solo
    sulla stessa lingua di Currier (A o B) del folio della parola (i folii senza lingua: tutto il corpo).
    Ritorna (bit per parola, {chiave: modello completo})."""
    n_sim = len(alfabeto(corpo))
    chiavi = ['tutti', 'A', 'B'] if per_lingua else ['tutti']
    modelli = {k: Modello(n_sim) for k in chiavi}
    per_folio = defaultdict(list)
    for i, w in enumerate(corpo):
        per_folio[w.ifolio].append(i)
        for k in chiavi:
            if k == 'tutti' or w.lingua == k:
                modelli[k].aggiungi(w.unita)
    bit = np.zeros(len(corpo))
    for f, idx in per_folio.items():
        lingua = corpo[idx[0]].lingua
        k = _chiave_lingua(lingua, per_lingua)
        m = modelli[k]
        for i in idx:
            m.togli(corpo[i].unita)
        for i in idx:
            bit[i] = m.bit(corpo[i].unita)
        for i in idx:
            m.aggiungi(corpo[i].unita)
    return bit, modelli


def bit_nota(parola, modelli, corpo, per_lingua=False):
    """Bit di una parola di nota col modello che non ha visto il suo folio (se il folio ha parole nel corpo)."""
    k = _chiave_lingua(parola.lingua, per_lingua)
    m = modelli[k]
    mie = [w for w in corpo if w.ifolio == parola.ifolio and (k == 'tutti' or w.lingua == k)]
    for w in mie:
        m.togli(w.unita)
    b = m.bit(parola.unita)
    for w in mie:
        m.aggiungi(w.unita)
    return b


class Riferimento:
    """Distribuzione dei bit delle parole vere, per secchio di lunghezza. `solo` = indici del corpo che ne fanno parte."""

    def __init__(self, corpo, bit, solo):
        self.v = defaultdict(list)
        for i in solo:
            self.v[secchio(len(corpo[i].unita))].append(bit[i])
        self.v = {k: np.sort(np.array(x)) for k, x in self.v.items()}

    def coda(self, n_unita, b):
        a = self.v[secchio(n_unita)]
        n_ge = len(a) - int(np.searchsorted(a, b, side='left'))     # quanti hanno bit >= b
        return (n_ge + 1.0) / (len(a) + 1.0)


def attestata_altrove(corpo):
    """Per ogni parola del corpo: la stessa stringa compare in un altro folio? (e quante volte)."""
    per_parola = defaultdict(Counter)
    for w in corpo:
        per_parola[w.parola][w.ifolio] += 1
    tot = {p: sum(c.values()) for p, c in per_parola.items()}
    return per_parola, tot


def altrove(parola, ifolio, per_parola, tot):
    return tot.get(parola, 0) - per_parola.get(parola, Counter()).get(ifolio, 0)


# ---------------------------------------------------------------- coda binomiale e regola d'insieme
def binom_coda(k, n, p):
    """P(X >= k) per X binomiale(n, p), esatta."""
    return float(sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1)))


def k_minimo(n, p=SOGLIA_CODA, s=S_FUORI):
    for k in range(0, n + 2):
        if binom_coda(k, n, p) < s:
            return k
    return n + 1


def verdetto(k, n, d_debole):
    """Regola dell'insieme di n parole con k fuori norma (coda sotto SOGLIA_CODA). `d_debole` = quota di stringhe piantate riconosciute
    fuori norma dalla famiglia piu' debole del cancello (misurata nei controlli).
    - n < MIN_PAROLE: 'troppo poche'
    - coda binomiale di k su n con p = 0,05 sotto 0,01: 'fuori norma'
    - k <= 1 e, se tutte le n parole fossero piantate col tasso d_debole, vedere k <= 1 avrebbe probabilita' <= 0,05: 'normali'
    - altrimenti 'incerto'"""
    if n < MIN_PAROLE:
        return 'troppo poche'
    if binom_coda(k, n, SOGLIA_CODA) < S_FUORI:
        return 'fuori norma'
    if k <= 1 and (1.0 - binom_coda(2, n, d_debole)) <= 0.05:
        return 'normali'
    return 'incerto'


# ---------------------------------------------------------------- stringhe piantate (fuori norma per costruzione)
def lunghezze(corpo):
    return [len(w.unita) for w in corpo]


def piantate_unigramma(corpo, n, seme):
    """Stringhe con le sole frequenze dei segni: lunghezza dalla distribuzione vera, segni indipendenti."""
    r = random.Random(seme)
    cont = Counter(u for w in corpo for u in w.unita)
    sim = sorted(cont)
    peso = [cont[s] for s in sim]
    lung = lunghezze(corpo)
    return [tuple(r.choices(sim, weights=peso, k=r.choice(lung))) for _ in range(n)]


def piantate_rimescolate(corpo, n, seme):
    """Parole vere (almeno 3 segni) con i segni rimescolati dentro la parola (stesse frequenze, ordine diverso dall'originale)."""
    r = random.Random(seme)
    cand = [w.unita for w in corpo if len(w.unita) >= 3]
    out = []
    while len(out) < n:
        u = list(r.choice(cand))
        for _ in range(20):
            v = u[:]
            r.shuffle(v)
            if v != u:
                out.append(tuple(v))
                break
    return out


def piantate_altra_lingua(corpo, parole_lingua, n, seme):
    """Parole di un'altra lingua (lettere latine) scritte con i segni del Voynich: ogni lettera -> un segno EVA, per rango di frequenza
    (la lettera piu' frequente al segno piu' frequente, ecc.). E' una sostituzione semplice: non e' una lettura ne' un cifrario."""
    r = random.Random(seme)
    cont_s = Counter(u for w in corpo for u in w.unita)
    segni = [s for s, _ in cont_s.most_common()]
    cont_l = Counter(c for w in parole_lingua for c in w)
    lettere = [c for c, _ in cont_l.most_common()]
    mappa = {c: segni[i % len(segni)] for i, c in enumerate(lettere)}
    cand = [tuple(mappa[c] for c in w) for w in parole_lingua if 2 <= len(w) <= 12]
    return [r.choice(cand) for _ in range(n)]
