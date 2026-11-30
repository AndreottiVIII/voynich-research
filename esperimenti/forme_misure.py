# -*- coding: utf-8 -*-
"""Supporto di ia47 (modulo, non e' un esperimento): le misure (a)-(g) sulle parole che compaiono una volta sola nel libro, tutte
calcolate sullo stesso libro (una lista di righe `(pagina, inizio, [parola come tupla di segni])`) e con le definizioni degli esperimenti
di origine, cosi' che il Voynich vero, le riscritture della catena e i libri finti si leggano con lo stesso metro.

Definizioni (le sigle sono le voci del quaderno):
- parola unica (hapax) = compare una volta sola nel libro; "errore" = unica a una modifica (sostituzione, aggiunta, tolta di un segno) da una
  parola con almeno 20 occorrenze (e296, e357); "forma nuova" = unica che non e' un errore. La lunghezza minima dipende dalla misura d'origine
  (e363 e e366: 3 segni; e361: 5; e357 e e365: nessuna).
- (a) e363: quota di forme nuove (>= 3 segni) con dentro, lontano dal primo e dall'ultimo posto, una coppia di segni "da confine fra parole"
  (comune: fra le parole adiacenti almeno 20 volte e almeno 5 volte piu' spesso che dentro le parole viste due volte o piu'). Confronto con le
  parole comuni (>= 5 occorrenze) della stessa lunghezza: valore atteso esatto (e363 lo stimava con 1000 estrazioni).
- (b) e403 (conteggio sul Voynich): i "segni rari" sono i segni con frequenza sotto l'1% nel libro di riferimento (il vero), poi gli stessi per tutti
  i testi. b_quota_segni = quota dei segni rari del libro che sta nelle parole uniche (le uniche hanno b_base = la loro quota di tutti i segni);
  b_uniche_con_raro = quota di uniche con almeno un segno raro; b_altre_con_raro = quota dei tipi non unici con almeno un segno raro.
- (c) e296, e357: c_errori = errori / uniche.
- (d) e361: d1 = quota di forme nuove (>= 5 segni) che si tagliano in due parole con almeno 3 occorrenze ciascuna (parti di almeno 2 segni),
  confronto con le comuni (>= 5 occorrenze, >= 5 segni) della stessa lunghezza. e407 (conteggio): d2 = quota di uniche (>= 2 segni) che si
  tagliano in due parole attestate nel libro (>= 1 occorrenza; d2b >= 2; d2c >= 3). d3 = quota di coppie di parole adiacenti la cui unione e'
  una parola attestata (e227, e407: 8,8% nel vero); d3_uniche = quota di coppie la cui unione e' una parola unica (2,7 punti).
- (e) e365: quota di forme nuove (senza minimo di lunghezza) in prima e in ultima posizione della riga, accanto a quella delle altre parole; e366:
  fra le forme nuove (>= 3 segni) la quota che diventa parola nota (>= 2 occorrenze) togliendo il primo segno (quelle in prima posizione,
  righe non d'inizio paragrafo, riga di almeno 2 parole) o l'ultimo (quelle in ultima posizione), accanto alle forme nuove in mezzo.
- (f) quantita': uniche su 100 parole, forme nuove su 100 parole, uniche sui tipi.
- (g) e357: sui bifogli con almeno 150 parole (pagine con quaderno noto), varianza degli scarti della quota di uniche / errori / forme nuove dalla
  media del suo strato (sezione-lingua), divisa per quella che si ottiene rimescolando le categorie fra i bifogli dello strato (n_perm
  rimescolamenti): 1 = come il caso, 4 = quattro volte il caso.
"""
import os
import sys
from collections import Counter, OrderedDict, defaultdict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)

SOGLIA_FREQ = 20
SOGLIA_RARO = 0.01
MIN_PAROLE_BIFOGLIO = 150
SEME_G = 357

NOMI = ('a_nuove', 'a_comuni', 'a_differenza',
        'b_quota_segni', 'b_base', 'b_uniche_con_raro', 'b_altre_con_raro',
        'c_errori',
        'd1_nuove', 'd1_comuni', 'd1_differenza', 'd4_nuove', 'd4_comuni', 'd5_viste', 'd5_fondo', 'd2_uniche', 'd2_comuni', 'd2_differenza', 'd2b_uniche', 'd2c_uniche', 'd3_coppie', 'd3_uniche',
        'e_prima', 'e_ultima', 'e_prima_altre', 'e_ultima_altre', 'e_togli_primo', 'e_togli_primo_mezzo', 'e_togli_ultimo', 'e_togli_ultimo_mezzo',
        'f_uniche_100', 'f_nuove_100', 'f_uniche_tipi',
        'g_rapporto_uniche', 'g_rapporto_errori', 'g_rapporto_nuove')
CONTEGGI = ('n_parole', 'n_tipi', 'n_uniche', 'n_errori', 'n_nuove363', 'n_nuove361', 'n_rari_tot', 'n_bifogli_g')


def segni_rari(libro, soglia=SOGLIA_RARO):
    """Segni (unita' EVA) con frequenza relativa sotto la soglia nel libro."""
    c = Counter(u for _, _, ws in libro for w in ws for u in w)
    tot = sum(c.values())
    return frozenset(u for u, n in c.items() if n / tot < soglia)


def errori_di(uniche, freq):
    """Fra le parole uniche, quelle a una modifica da una parola con >= SOGLIA_FREQ occorrenze (stesso risultato di e350.simili_globali, ma
    indicizzando solo le parole frequenti)."""
    F = [w for w, n in freq.items() if n >= SOGLIA_FREQ]
    Fs = set(F)
    jolly, canc = set(), set()
    for v in F:
        for i in range(len(v)):
            jolly.add(v[:i] + (None,) + v[i + 1:])
            canc.add(v[:i] + v[i + 1:])
    err = set()
    for w in uniche:
        if w in canc or any(w[:i] + (None,) + w[i + 1:] in jolly or w[:i] + w[i + 1:] in Fs for i in range(len(w))):
            err.add(w)
    return err


def atteso(lunghezze, gruppi, f):
    """Valore atteso di f su parole comuni di pari lunghezza (come e361/e363: la lunghezza L, altrimenti L-1, L+1, altrimenti tutte)."""
    tutte = [w for g in gruppi.values() for w in g]
    memo, tot = {}, 0.0
    for L in lunghezze:
        if L not in memo:
            pool = gruppi.get(L) or gruppi.get(L - 1) or gruppi.get(L + 1) or tutte
            memo[L] = sum(f(w) for w in pool) / len(pool) if pool else 0.0
        tot += memo[L]
    return tot / len(lunghezze) if lunghezze else 0.0


def per_lunghezza(parole):
    g = defaultdict(list)
    for w in parole:
        g[len(w)].append(w)
    return g


def media(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def taglia_in_due(w, ok, k_min, k_max_escluso):
    return any(w[:k] in ok and w[k:] in ok for k in range(k_min, k_max_escluso))


def analizza_parole(libro, rari):
    """(a)-(f) sul libro; restituisce (misure, conteggi)."""
    righe = [ws for _, _, ws in libro]
    ini = [i for _, i, _ in libro]
    freq = Counter(w for r in righe for w in r)
    n_tok = sum(freq.values())
    H = [w for w, n in freq.items() if n == 1]
    err = errori_di(H, freq)
    nuove = [w for w in H if w not in err]
    nuove_set = set(nuove)
    m = OrderedDict()
    # (a) coppie di confine, e363
    fra, dentro = Counter(), Counter()
    for r in righe:
        for a, b in zip(r, r[1:]):
            fra[(a[-1], b[0])] += 1
    for w, n in freq.items():
        if n >= 2:
            for i in range(len(w) - 1):
                dentro[(w[i], w[i + 1])] += n
    nf, nd = sum(fra.values()), max(sum(dentro.values()), 1)
    confine = {k for k, c in fra.items() if c >= 20 and (c / nf) >= 5 * ((dentro[k] + 0.5) / nd)}
    ha_giu = lambda w: any((w[i], w[i + 1]) in confine for i in range(1, len(w) - 2))
    n363 = [w for w in nuove if len(w) >= 3]
    comuni3 = per_lunghezza([w for w, n in freq.items() if n >= 5 and len(w) >= 3])
    m['a_nuove'] = media(ha_giu(w) for w in n363)
    m['a_comuni'] = atteso([len(w) for w in n363], comuni3, ha_giu)
    m['a_differenza'] = m['a_nuove'] - m['a_comuni']
    # (b) segni rari
    tot_rari = sum(n * sum(1 for u in w if u in rari) for w, n in freq.items())
    in_h = sum(sum(1 for u in w if u in rari) for w in H)
    tot_u = sum(n * len(w) for w, n in freq.items())
    altri = [w for w, n in freq.items() if n >= 2]
    m['b_quota_segni'] = in_h / tot_rari if tot_rari else 0.0
    m['b_base'] = sum(len(w) for w in H) / tot_u
    m['b_uniche_con_raro'] = media(any(u in rari for u in w) for w in H)
    m['b_altre_con_raro'] = media(any(u in rari for u in w) for w in altri)
    # (c) errori
    m['c_errori'] = len(err) / len(H) if H else 0.0
    # (d) attaccate: e361 (parti con >= 3 occorrenze), e407 (parti attestate), coppie e227
    F3 = {w for w, n in freq.items() if n >= 3}
    n361 = [w for w in nuove if len(w) >= 5]
    tagli361 = lambda w: taglia_in_due(w, F3, 2, len(w) - 1)
    comuni5 = per_lunghezza([w for w, n in freq.items() if n >= 5 and len(w) >= 5])
    m['d1_nuove'] = media(tagli361(w) for w in n361)
    m['d1_comuni'] = atteso([len(w) for w in n361], comuni5, tagli361)
    m['d1_differenza'] = m['d1_comuni'] - m['d1_nuove']
    # d4: le due parti sono parole frequenti (>= 20 occorrenze); d5: la coppia di parti compare altrove come due parole vicine (e361: 16,2% contro 8,9%)
    F20 = {w for w, n in freq.items() if n >= SOGLIA_FREQ}
    tagli20 = lambda w: taglia_in_due(w, F20, 2, len(w) - 1)
    m['d4_nuove'] = media(tagli20(w) for w in n361)
    m['d4_comuni'] = atteso([len(w) for w in n361], comuni5, tagli20)
    coppie_c = Counter((a, b) for r in righe for a, b in zip(r, r[1:]))
    att = [w for w in n361 if tagli361(w)]
    primi = [[(w[:k], w[k:]) for k in range(2, len(w) - 1) if w[:k] in F3 and w[k:] in F3] for w in att]
    m['d5_viste'] = media(any(coppie_c[t] > 0 for t in ts) for ts in primi)
    ca, cb = Counter(ts[0][0] for ts in primi), Counter(ts[0][1] for ts in primi)
    n_att = len(primi)
    m['d5_fondo'] = (sum(ca[a] * cb[b] for (a, b) in coppie_c if a in ca and b in cb) / (n_att * n_att)) if n_att else 0.0
    F1, F2 = set(freq), {w for w, n in freq.items() if n >= 2}
    H2 = [w for w in H if len(w) >= 2]
    tagli407 = lambda w: taglia_in_due(w, F1, 1, len(w))
    comuni2 = per_lunghezza([w for w, n in freq.items() if n >= 5 and len(w) >= 2])
    m['d2_uniche'] = media(tagli407(w) for w in H2)
    m['d2_comuni'] = atteso([len(w) for w in H2], comuni2, tagli407)
    m['d2_differenza'] = m['d2_comuni'] - m['d2_uniche']
    m['d2b_uniche'] = media(taglia_in_due(w, F2, 1, len(w)) for w in H2)
    m['d2c_uniche'] = media(taglia_in_due(w, F3, 1, len(w)) for w in H2)
    coppie = [(a, b) for r in righe for a, b in zip(r, r[1:])]
    m['d3_coppie'] = media((a + b) in freq for a, b in coppie)
    m['d3_uniche'] = media(freq.get(a + b, 0) == 1 for a, b in coppie)
    # (e) bordi della riga: e365 (posizione) e e366 (segno tolto)
    pos_n, pos_a = Counter(), Counter()
    for r in righe:
        n = len(r)
        for j, w in enumerate(r):
            p = 'prima' if j == 0 else ('ultima' if j == n - 1 else 'altro')
            (pos_n if w in nuove_set else pos_a)[p] += 1
    sn, sa = max(sum(pos_n.values()), 1), max(sum(pos_a.values()), 1)
    m['e_prima'], m['e_ultima'] = pos_n['prima'] / sn, pos_n['ultima'] / sn
    m['e_prima_altre'], m['e_ultima_altre'] = pos_a['prima'] / sa, pos_a['ultima'] / sa
    gruppi = {'prima': [], 'ultima': [], 'mezzo': []}
    for i, r in zip(ini, righe):
        n = len(r)
        for j, w in enumerate(r):
            if w not in nuove_set or len(w) < 3:
                continue
            if j == 0 and not i and n >= 2:
                gruppi['prima'].append(w)
            elif j == n - 1 and n >= 2:
                gruppi['ultima'].append(w)
            elif 0 < j < n - 1:
                gruppi['mezzo'].append(w)
    nota = lambda s: freq.get(s, 0) >= 2
    m['e_togli_primo'] = media(nota(w[1:]) for w in gruppi['prima'])
    m['e_togli_primo_mezzo'] = media(nota(w[1:]) for w in gruppi['mezzo'])
    m['e_togli_ultimo'] = media(nota(w[:-1]) for w in gruppi['ultima'])
    m['e_togli_ultimo_mezzo'] = media(nota(w[:-1]) for w in gruppi['mezzo'])
    # (f) quantita'
    m['f_uniche_100'] = 100.0 * len(H) / n_tok
    m['f_nuove_100'] = 100.0 * len(nuove) / n_tok
    m['f_uniche_tipi'] = len(H) / len(freq)
    c = OrderedDict([('n_parole', n_tok), ('n_tipi', len(freq)), ('n_uniche', len(H)), ('n_errori', len(err)), ('n_nuove363', len(n363)),
                     ('n_nuove361', len(n361)), ('n_rari_tot', tot_rari)])
    return m, c


def dispersione(libro, meta, n_perm, seme=SEME_G):
    """(g), come e357: rapporto fra la varianza degli scarti per bifoglio dallo strato e quella del rimescolamento dentro lo strato."""
    tok = [(p, w) for p, _, ws in libro if (meta.get(p) or {}).get('Q') for w in ws]
    if not tok:
        return OrderedDict((k, float('nan')) for k in NOMI if k.startswith('g_')), 0
    freq = Counter(w for _, w in tok)
    H = [w for w, n in freq.items() if n == 1]
    err = errori_di(H, freq)
    Hset = set(H)
    bif, strato_pag = OrderedDict(), {}
    for p, w in tok:
        v = meta[p]
        strato_pag.setdefault(p, v['strato'])
        bif.setdefault((v['Q'], v['B']), []).append((p, w))
    grandi = [b for b, ws in bif.items() if len(ws) >= MIN_PAROLE_BIFOGLIO]
    per_st = OrderedDict()
    for b in grandi:
        st = Counter(strato_pag[p] for p, _ in bif[b]).most_common(1)[0][0]
        per_st.setdefault(st, []).append(b)
    usati = [bs for bs in per_st.values() if len(bs) >= 2]
    nome = ('g_rapporto_uniche', 'g_rapporto_errori', 'g_rapporto_nuove')
    if not usati:
        return OrderedDict((k, float('nan')) for k in nome), len(grandi)
    classi, starts, dimensioni, strato_di = [], [], [], []
    for si, bs in enumerate(usati):
        for b in bs:
            cl = [(1 if w in err else (2 if w in Hset else 0)) for _, w in bif[b]]
            starts.append(len(classi))
            dimensioni.append(len(cl))
            strato_di.append(si)
            classi += cl
    classi = np.array(classi)
    ind = np.vstack([classi != 0, classi == 1, classi == 2]).astype(np.float64)
    starts, dimensioni, strato_di = np.array(starts), np.array(dimensioni, dtype=float), np.array(strato_di)
    n_st = len(usati)
    conta_st = np.bincount(strato_di, minlength=n_st).astype(float)
    # estremi di ogni strato nell'array lungo
    st_ini = np.array([starts[strato_di == s][0] for s in range(n_st)])
    st_fine = np.array([starts[strato_di == s][-1] + dimensioni[strato_di == s][-1] for s in range(n_st)], dtype=int)

    def varianza(I):
        q = np.add.reduceat(I, starts, axis=1) / dimensioni
        out = []
        for k in range(3):
            mst = np.bincount(strato_di, weights=q[k], minlength=n_st) / conta_st
            out.append(float(np.mean((q[k] - mst[strato_di]) ** 2)))
        return np.array(out)
    vero = varianza(ind)
    rng = np.random.default_rng(seme)
    nul = np.zeros((n_perm, 3))
    N = ind.shape[1]
    for t in range(n_perm):
        idx = np.arange(N)
        for s in range(n_st):
            a, b = int(st_ini[s]), int(st_fine[s])
            idx[a:b] = a + rng.permutation(b - a)
        nul[t] = varianza(ind[:, idx])
    nm = nul.mean(0)
    return OrderedDict((nome[k], float(vero[k] / nm[k]) if nm[k] > 0 else float('nan')) for k in range(3)), len(grandi)


def misure_libro(libro, meta, rari, n_perm=200):
    """Tutte le misure di un libro: dict nome -> valore (piu' i conteggi)."""
    m, c = analizza_parole(libro, rari)
    g, ng = dispersione(libro, meta, n_perm)
    m.update(g)
    c['n_bifogli_g'] = ng
    out = OrderedDict((k, float(m[k])) for k in NOMI)
    out.update((k, float(c[k])) for k in CONTEGGI)
    return out
