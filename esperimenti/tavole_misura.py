# -*- coding: utf-8 -*-
"""IA58 (ia58): la misura di IA46 applicata alle tavole (senza toccare `sacco_misura.py`), i testi di controllo e i giudizi.

Parola = casella (per le tavole calcolate: il numero romano intero, la lettera/e domenicale/i, l'etichetta della data; per le tavole vere:
il pezzo di casella separato da spazio, senza punteggiatura agli estremi). Segni = lettere/cifre (una per segno). Tutto il resto e' IA46:
parole interne (tolta la prima e l'ultima della riga), righe con almeno 8 interne, atteso esatto dentro la riga, O/E a distanza 1..6,
gruppi d1, d2-3, d4-6, C = O/E(1-3) - O/E(4-6), intervalli al 95% ricampionando blocchi di 25 righe (2.000 ricampionamenti).

Due letture di ogni tavola:
  A  "righe finte": le caselle in ordine di lettura (riga per riga) tagliate in righe lunghe come quelle del manoscritto (metodo della
     parte B di IA46, uguale per tutti i testi di confronto; al massimo 60.000 parole);
  B  "righe vere": ogni riga della tavola e' una riga (solo righe con almeno 10 caselle: 8 interne), blocchi di 25 righe.

Giudizi (soglie scritte in preregistrazioni/ia58.md):
  fascia del Voynich      O/E(1) centrale fra 0,77 e 1,20, con almeno 30 ripetizioni attese a distanza 1;
  profilo piatto 2-6      O/E(2-3) e O/E(4-6) fra 0,85 e 1,20 e intervallo di O/E(2-3) - O/E(4-6) che contiene 0;
  "come il Voynich"       tutte e due.
"""
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import sacco_dati as SD       # noqa: E402
import sacco_misura as SM     # noqa: E402

FASCIA = (0.77, 1.20)         # 0,77 = la cella piu' bassa del Voynich in IA46 (ZL severa); 1,20 = il tetto della banda "sacco" di IA46
BANDA_PIATTO = (0.85, 1.20)   # la banda "sacco" di IA46
E_MINIMI = 30                 # ripetizioni attese a distanza 1 (come la parte B di IA46)
MIN_RIGHE_VERE = 20           # righe vere con almeno 10 caselle perche' la lettura B si faccia
POS_TOLLERANZA = 0.05         # controllo positivo: la media dei semi di ogni O/E sta a meno di max(0,05; 2 errori standard) da 1
NEG_OE1, NEG_HI = 0.6, 0.8    # controllo negativo (evitamento): O/E(1) <= 0,6 con estremo alto sotto 0,8 (come il positivo 2 di IA46)
SEMI_MIN = 16                 # su 20 semi (positivo: copertura degli intervalli); per il negativo vedi valuta_neg


def flusso_di(righe):
    return [w for r in righe for w in r]


def con_un_segno_in_piu(righe):
    """Variante di sensibilita': ogni casella riceve un segno finale ('.') cosi' che anche le caselle di un segno (I, V, X, A-G...) facciano coppia.
    L'identita' fra caselle non cambia; il vicinato 'a una modifica' non si legge in questa variante."""
    return [[tuple(w) + ('.',) for w in r] for r in righe]


def profilo_C23(S, boot, rng):
    """O/E(2-3) - O/E(4-6) per l'identica: valore e intervallo al 95% ricampionando le unita' (le stesse di `analisi`)."""
    if len(S) == 0:
        return {'v': None, 'lo': None, 'hi': None}
    tot = S.sum(0)

    def val(t):
        o, e = t[0], t[1]
        return o[[1, 2]].sum() / e[[1, 2]].sum() - o[[3, 4, 5]].sum() / e[[3, 4, 5]].sum()
    with np.errstate(divide='ignore', invalid='ignore'):
        v = float(val(tot))
        U = len(S)
        b = []
        for _ in range(boot // 250):
            ii = rng.integers(0, U, (250, U))
            T = S[ii].sum(1)
            o, e = T[:, 0, :], T[:, 1, :]
            b.append(o[:, [1, 2]].sum(1) / e[:, [1, 2]].sum(1) - o[:, [3, 4, 5]].sum(1) / e[:, [3, 4, 5]].sum(1))
    b = np.concatenate(b)
    b = b[np.isfinite(b)]
    if len(b) < boot / 2 or not np.isfinite(v):
        return {'v': None, 'lo': None, 'hi': None}
    return {'v': v, 'lo': float(np.percentile(b, 2.5)), 'hi': float(np.percentile(b, 97.5))}


def _ridotto(x):
    out = {t: {g: x[t][g] for g in ('d1', 'd2-3', 'd4-6', 'd1-3', 'C')} for t in ('identica', 'una modifica') if t in x}
    out['unita'] = x.get('unita')
    out['coppie'] = x.get('coppie')
    return out


def unita_righe(n):
    """Unita' di ricampionamento per le righe vere: blocchi di 25 righe, ma almeno circa 10 unita' (blocchi piu' piccoli se le righe sono poche)."""
    bl = max(1, min(SD.BLOCCO, n // 10))
    return [i // bl for i in range(n)]


def misura_A(righe_tab, lunghezze, boot, seed, tetto=SD.TETTO_PAROLE, una_modifica=True):
    """Lettura A: righe finte. Ritorna il dizionario dei risultati o None se non ci sono abbastanza righe."""
    flusso = flusso_di(righe_tab)[:tetto]
    rr = SD.righe_finte(flusso, lunghezze)
    return _misura_righe(rr, unita_righe(len(rr)), boot, seed, len(flusso), una_modifica)


def misura_B(righe_tab, boot, seed, una_modifica=True):
    """Lettura B: righe vere (quelle con almeno 10 caselle)."""
    rr = [list(r) for r in righe_tab if len(r) >= 10]
    if len(rr) < MIN_RIGHE_VERE:
        return None
    return _misura_righe(rr, unita_righe(len(rr)), boot, seed, sum(len(r) for r in rr), una_modifica)


def _misura_righe(rr, un, boot, seed, n_parole, una_modifica=True):
    nb = SM.vicini({w for r in rr for w in r}) if una_modifica else {}
    S, n = SM.per_unita(rr, un, nb, 1, 1)
    if len(S) < 2:
        return None
    rng = np.random.default_rng(seed)
    x = SM.analisi(S, boot, rng, tipi=(0, 1) if una_modifica else (0,))
    x['righe'] = int(n.sum())
    x['parole'] = n_parole
    x['C23'] = profilo_C23(S, boot, np.random.default_rng(seed + 1))
    x = {**_ridotto(x), 'righe': x['righe'], 'parole': x['parole'], 'C23': x['C23']}
    x['giudizio'] = giudizio(x)
    return x


def giudizio(x):
    """Classi e criteri per una misura (dizionario di `_misura_righe`)."""
    i = x['identica']
    d1, d23, d46, C, C23 = i['d1'], i['d2-3'], i['d4-6'], i['C'], x['C23']
    E1 = d1['E']
    if E1 is None or E1 < E_MINIMI or d1['v'] is None:
        return {'misurabile': False, 'attese_d1': E1, 'come_voynich': None, 'fascia': None, 'piatto': None}
    fascia = bool(FASCIA[0] <= d1['v'] <= FASCIA[1])
    piatto = bool(d23['v'] is not None and d46['v'] is not None and BANDA_PIATTO[0] <= d23['v'] <= BANDA_PIATTO[1]
                  and BANDA_PIATTO[0] <= d46['v'] <= BANDA_PIATTO[1]
                  and C23['lo'] is not None and C23['lo'] <= 0 <= C23['hi'])
    # classe di IA46 per il solo O/E(1) (parte B): 'non evita', 'ripete piu del caso', 'evita', 'incerto'
    if d1['lo'] is None or d1['hi'] is None:
        classe = 'incerto'
    elif d1['v'] >= 0.90 and d1['lo'] <= 1 <= d1['hi']:
        classe = 'non evita'
    elif d1['v'] >= 0.90 and d1['lo'] > 1:
        classe = 'ripete piu del caso'
    elif d1['hi'] < 0.90:
        classe = 'evita'
    else:
        classe = 'incerto'
    return {'misurabile': True, 'attese_d1': E1, 'fascia': fascia, 'piatto': piatto, 'come_voynich': bool(fascia and piatto), 'classe_IA46': classe}


# --------------------------------------------------------------------------- controlli
def testo_a_caso(righe_tab, seme, senza_ripetere=False):
    """Controllo positivo: lo stesso numero di caselle, estratte a caso e indipendenti dalla frequenza delle caselle della tavola
    (la ripetizione accanto e' al livello del caso per costruzione). Con `senza_ripetere` (controllo negativo): una casella uguale alla
    precedente si estrae di nuovo (fino a 30 volte), cosi' la ripetizione accanto viene evitata."""
    flusso = flusso_di(righe_tab)
    tipi = sorted(set(flusso))
    freq = np.array([0.0] * len(tipi))
    idx = {w: i for i, w in enumerate(tipi)}
    for w in flusso:
        freq[idx[w]] += 1
    p = freq / freq.sum()
    rng = np.random.default_rng(seme)
    ii = rng.choice(len(tipi), size=len(flusso), p=p)
    if senza_ripetere:
        ii = list(ii)
        for k in range(1, len(ii)):
            n = 0
            while ii[k] == ii[k - 1] and n < 30:
                ii[k] = rng.choice(len(tipi), p=p)
                n += 1
    return [tipi[i] for i in ii]


def _contiene(iv, x):
    return iv['lo'] is not None and iv['hi'] is not None and iv['lo'] <= x <= iv['hi']


def valuta_pos(per_seme):
    """per_seme: lista di misure (lettura A o B su testi a caso). Passa se per O/E(1), O/E(2-3), O/E(4-6) la media dei semi sta a meno di
    max(0,05; 2 errori standard della media dei semi) da 1, e in almeno 16 semi su 20 (la quota equivalente) l'intervallo di O/E(1) contiene 1 e
    quello di C contiene 0. (Preregistrazione ia58: IA46 usava la banda fissa 0,95-1,05 e 17 su 20; con poche ripetizioni attese l'errore della media
    dei semi supera 0,025 e gli intervalli a percentile coprono meno del 95%: sono state allargate dopo le prove del codice, prima della corsa vera.)"""
    ok = [m for m in per_seme if m]
    n = len(ok)
    if n == 0:
        return {'semi': 0, 'passa': False}
    medie, tolleranze, dentro = {}, {}, True
    for g in ('d1', 'd2-3', 'd4-6'):
        v = np.array([m['identica'][g]['v'] for m in ok], dtype=float)
        medie[g] = float(v.mean())
        tolleranze[g] = max(POS_TOLLERANZA, 2.0 * float(v.std(ddof=1)) / np.sqrt(n)) if n > 1 else POS_TOLLERANZA
        dentro = dentro and abs(medie[g] - 1.0) <= tolleranze[g]
    # correzione dopo l'errore della prima corsa (30/11): un intervallo non calcolabile (None) conta come 'non contiene' (scelta prudente)
    n1 = sum(1 for m in ok if _contiene(m['identica']['d1'], 1))
    nC = sum(1 for m in ok if _contiene(m['identica']['C'], 0))
    soglia = SEMI_MIN * n // 20
    passa = bool(dentro and n1 >= soglia and nC >= soglia)
    return {'semi': n, 'medie_OE': medie, 'tolleranze': tolleranze, 'semi_d1_contiene_1': n1, 'semi_C_contiene_0': nC, 'passa': passa}


def valuta_neg(per_seme):
    """Passa se in almeno 17 semi su 20 O/E(1) <= 0,6 con estremo alto sotto 0,8."""
    ok = [m for m in per_seme if m]
    n = len(ok)
    if n == 0:
        return {'semi': 0, 'passa': False}
    bene = sum(1 for m in ok if m['identica']['d1']['v'] is not None and m['identica']['d1']['hi'] is not None
               and m['identica']['d1']['v'] <= NEG_OE1 and m['identica']['d1']['hi'] < NEG_HI)
    return {'semi': n, 'OE1_medio': float(np.nanmean(np.array([m['identica']['d1']['v'] for m in ok], dtype=float))), 'semi_bene': bene, 'passa': bool(bene >= 17 * n // 20)}
