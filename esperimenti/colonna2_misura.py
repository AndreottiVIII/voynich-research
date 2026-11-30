# -*- coding: utf-8 -*-
"""IA62 (ia62): la misura "colonna 2" con tre generi di coppie di righe, nullo esatto e intervalli per pagine.

Misura di IA61 (`colonna_misura.py`, non modificato): righe con almeno 5 parole, colonne 2, 3, 4 e penultima, due chiavi ("stessi primi 2 segni", "parola uguale"),
nullo = parole interne rimescolate dentro la riga (prima e ultima ferme). Per ogni colonna una riga contribuisce una sola parola, che nel nullo e' una parola interna
a caso della riga: le righe sono indipendenti, quindi per una coppia (a, b) la probabilita' di coincidere e' m_ab = somma_k p_a(k) p_b(k) (p = frequenze delle chiavi fra
le parole interne), uguale per le quattro colonne, qualunque sia la coppia (vicina o lontana). La media attesa e' la somma delle m; la varianza esatta di un insieme
qualunque di coppie e' (coppie che condividono una riga): somma m(1-m) + 2 somma, per ogni riga v, su coppie di spigoli (v,u_i), (v,u_j) di [somma_k p_v p_ui p_uj - m_i m_j].

Righe che entrano: tutte quelle con almeno 5 parole e non prime del loro paragrafo (la prima coppia di ogni paragrafo, riga 1 con riga 0, non si conta, come nell'e3a29).
Tre generi di coppie:
  fila     righe di fila nello stesso paragrafo (la misura di IA61: deve ridare 1,25 sul manoscritto);
  pagina   righe della stessa pagina, in paragrafi diversi (intermedio, descrittivo);
  lontane  righe di pagine diverse della stessa sezione (la decisione).
Intervalli: bootstrap "a perno" sulle pagine (si ricampionano le pagine con rimpiazzo; una coppia di righe di una pagina pesa w_p, una coppia fra pagine p e q pesa w_p w_q).
La differenza fila meno lontane si calcola negli stessi ricampionamenti (le due misure condividono le stesse righe: l'incertezza della differenza e' piu' piccola di quella
di ognuna).
Niente testo in uscita: solo numeri.
"""
import numpy as np
import scipy.sparse as sp

import colonna_misura as CM

MIN = CM.MIN_PAROLE
COL = CM.COLONNE
NOMI_COL = CM.NOMI_COLONNE
CHIAVI = list(CM.CHIAVI.items())
GENERI = ('fila', 'pagina', 'lontane')
LIVELLI = (0.90, 0.95, 0.98)
DECISIVA = (0, 0)                      # (chiave "stessi primi 2 segni", colonna 2)
CH = 300                               # righe per blocco nel calcolo di sum m^2


def _inc(indici, n, R):
    """Matrice di incidenza (n x R): 1 in (indici[r], r)."""
    return sp.csr_matrix((np.ones(R), (indici, np.arange(R))), shape=(n, R))


class Testo:
    """Le righe che entrano nella misura (con pagina, paragrafo, sezione) e, per ogni chiave, la matrice P delle frequenze interne e gli id Y delle quattro colonne."""

    def __init__(self, paragrafi):
        pag_id, sez_id, pag_sez = {}, {}, {}
        righe, par_di_riga, ia, ib = [], [], [], []
        for k_par, (pg, sz, rows) in enumerate(paragrafi):
            prev = None
            for i, r in enumerate(rows):
                if i >= 1 and len(r) >= MIN:
                    ip = pag_id.setdefault(pg, len(pag_id))
                    pag_sez[ip] = sez_id.setdefault(sz, len(sez_id))
                    rid = len(righe)
                    righe.append((ip, r))
                    par_di_riga.append(k_par)
                    if i >= 2 and prev is not None:
                        ia.append(rid)
                        ib.append(prev)
                    prev = rid
                else:
                    prev = None
        self.R = R = len(righe)
        self.npag = len(pag_id)
        self.nsez = len(sez_id)
        self.pag = np.array([x[0] for x in righe], dtype=np.int64)
        _, self.par = np.unique(np.array(par_di_riga, dtype=np.int64), return_inverse=True)
        self.par = self.par.astype(np.int64)
        self.npar = int(self.par.max()) + 1 if R else 0
        self.pag_sez = np.array([pag_sez[p] for p in range(self.npag)], dtype=np.int64)
        self.sez = self.pag_sez[self.pag]
        self.par_pag = np.zeros(self.npar, dtype=np.int64)
        self.par_pag[self.par] = self.pag
        self.ia, self.ib = np.array(ia, dtype=np.int64), np.array(ib, dtype=np.int64)
        self.PGpag, self.PGpar, self.PGsez = _inc(self.pag, self.npag, R), _inc(self.par, self.npar, R), _inc(self.sez, self.nsez, R)
        self.PPpar = sp.csr_matrix((np.ones(self.npar), (self.par_pag, np.arange(self.npar))), shape=(self.npag, self.npar))
        self.P, self.Y, self.K = [], [], []
        for _, kf in CHIAVI:
            ids, ri, ci, va = {}, [], [], []
            Y = np.empty((R, len(COL)), dtype=np.int64)
            for rid, (_, w) in enumerate(righe):
                inv = 1.0 / (len(w) - 2)
                for x in w[1:-1]:
                    k = kf(x)
                    j = ids.get(k)
                    if j is None:
                        j = ids[k] = len(ids)
                    ri.append(rid)
                    ci.append(j)
                    va.append(inv)
                for c, col in enumerate(COL):
                    k = kf(w[col])
                    j = ids.get(k)
                    if j is None:
                        j = ids[k] = len(ids)
                    Y[rid, c] = j
            K = len(ids)
            self.P.append(sp.csr_matrix((va, (ri, ci)), shape=(R, K)))
            self.Y.append(Y)
            self.K.append(K)
        # numero di coppie per genere
        n_pag = np.bincount(self.pag, minlength=self.npag).astype(float)
        n_par = np.bincount(self.par, minlength=self.npar).astype(float)
        n_sez = np.bincount(self.sez, minlength=self.nsez).astype(float)
        self.N = {'fila': len(self.ia),
                  'pagina': 0.5 * float((n_pag ** 2).sum() - (n_par ** 2).sum()),
                  'lontane': 0.5 * float((n_sez ** 2).sum() - (n_pag ** 2).sum())}
        self.maschera_sez = (self.pag_sez[:, None] == self.pag_sez[None, :]) & ~np.eye(self.npag, dtype=bool)

    # ------------------------------------------------------------------ conteggi osservati e attesi, per pagina
    def conteggi(self, ki):
        """Per la chiave ki: dict genere -> {'O': osservate per pagina (npag x 4) o per coppia di pagine (4 x npag x npag), 'E': attese (idem, senza colonne)}."""
        P, Y, K, R = self.P[ki], self.Y[ki], self.K[ki], self.R
        out = {}
        # --- fila
        ia, ib = self.ia, self.ib
        m_e = np.asarray(P[ia].multiply(P[ib]).sum(1)).ravel() if len(ia) else np.zeros(0)
        X = (Y[ia] == Y[ib]) if len(ia) else np.zeros((0, len(COL)), dtype=bool)
        pg = self.pag[ia]
        O = np.stack([np.bincount(pg, weights=X[:, j].astype(float), minlength=self.npag) for j in range(len(COL))], 1)
        out['fila'] = {'O': O, 'E': np.bincount(pg, weights=m_e, minlength=self.npag), 'm_e': m_e}
        # --- pagina (stessa pagina, paragrafi diversi)
        Gpar = (self.PGpar @ P).tocsr()
        Gp = (self.PPpar @ Gpar).tocsr()
        E_b = 0.5 * (np.asarray(Gp.multiply(Gp).sum(1)).ravel() - np.bincount(self.par_pag, weights=np.asarray(Gpar.multiply(Gpar).sum(1)).ravel(), minlength=self.npag))
        O_b = np.zeros((self.npag, len(COL)))
        for j in range(len(COL)):
            C = sp.csr_matrix((np.ones(R), (self.par, Y[:, j])), shape=(self.npar, K))
            Cp = (self.PPpar @ C).tocsr()
            O_b[:, j] = 0.5 * (np.asarray(Cp.multiply(Cp).sum(1)).ravel() - np.bincount(self.par_pag, weights=np.asarray(C.multiply(C).sum(1)).ravel(), minlength=self.npag))
        out['pagina'] = {'O': O_b, 'E': E_b}
        # --- lontane (pagine diverse, stessa sezione): matrici pagina x pagina (coppie ordinate)
        Gg = (self.PGpag @ P).tocsr()
        E_c = (Gg @ Gg.T).toarray() * self.maschera_sez
        O_c = np.zeros((len(COL), self.npag, self.npag))
        for j in range(len(COL)):
            C = sp.csr_matrix((np.ones(R), (np.arange(R), Y[:, j])), shape=(R, K))
            Np = (self.PGpag @ C).tocsr()
            O_c[j] = (Np @ Np.T).toarray() * self.maschera_sez
        out['lontane'] = {'O': O_c, 'E': E_c}
        return out

    # ------------------------------------------------------------------ varianza esatta
    def varianza(self, ki, genere, m_e=None):
        """Varianza esatta (sotto il nullo) del numero di coincidenze di un genere di coppie; ritorna (attese, varianza)."""
        P, R = self.P[ki], self.R
        P2 = P.multiply(P).tocsr()
        Pc = P.tocoo()
        rv, kv, pv = Pc.row, Pc.col, Pc.data
        if genere == 'fila':
            ia, ib = self.ia, self.ib
            if m_e is None:
                m_e = np.asarray(P[ia].multiply(P[ib]).sum(1)).ravel()
            W = sp.csr_matrix((np.ones(2 * len(ia)), (np.concatenate([ia, ib]), np.concatenate([ib, ia]))), shape=(R, R))
            S = (W @ P).tocsr()
            Q = (W @ P2).tocsr()
            Sv = np.asarray(S[rv, kv]).ravel()
            Qv = np.asarray(Q[rv, kv]).ravel()
            c = np.bincount(ia, weights=m_e, minlength=R) + np.bincount(ib, weights=m_e, minlength=R)
            d = np.bincount(ia, weights=m_e ** 2, minlength=R) + np.bincount(ib, weights=m_e ** 2, minlength=R)
        else:
            if genere == 'pagina':
                bigr, smallr = self.pag, self.par
                Gb, Gs = (self.PGpag @ P).toarray(), (self.PGpar @ P).toarray()
                Gb2, Gs2 = (self.PGpag @ P2).toarray(), (self.PGpar @ P2).toarray()
            else:
                bigr, smallr = self.sez, self.pag
                Gb, Gs = (self.PGsez @ P).toarray(), (self.PGpag @ P).toarray()
                Gb2, Gs2 = (self.PGsez @ P2).toarray(), (self.PGpag @ P2).toarray()
            Sv = Gb[bigr[rv], kv] - Gs[smallr[rv], kv]
            Qv = Gb2[bigr[rv], kv] - Gs2[smallr[rv], kv]
            c = np.zeros(R)
            d = np.zeros(R)
            PT = P.T.tocsc()
            for s in range(0, R, CH):
                Mc = (P[s:s + CH] @ PT).tocoo()
                r, cc, v = Mc.row + s, Mc.col, Mc.data
                msk = (bigr[r] == bigr[cc]) & (smallr[r] != smallr[cc])
                c += np.bincount(r[msk], weights=v[msk], minlength=R)
                d += np.bincount(r[msk], weights=v[msk] ** 2, minlength=R)
        T = np.bincount(rv, weights=pv * (Sv ** 2 - Qv), minlength=R)
        attese = 0.5 * float(c.sum())
        var = 0.5 * float((c - d).sum()) + float((T - (c ** 2 - d)).sum())
        return attese, var


def intervallo(replicati, livello):
    a = (1 - livello) / 2
    lo, hi = np.percentile(replicati, [100 * a, 100 * (1 - a)])
    return [float(lo), float(hi)]


def etichetta(r_fila, ic_fila, ic_lontane, ic_diff):
    """Regola di IA62 (preregistrazioni/ia62.md), intervalli tutti allo stesso livello; r_fila e' il rapporto osservato fra righe di fila, ic_diff l'intervallo di fila - lontane.
      posizione      lontane: l'intervallo sta sopra 1, e la differenza con le righe di fila contiene 0;
      vicinanza      lontane: l'intervallo contiene 1, e il rapporto osservato di fila sta sopra quell'intervallo (la differenza fila - lontane e' positiva rispetto all'incertezza
                     delle sole righe lontane: l'eccesso di fila si da' per stabilito, e3a29, e IA62 chiede se c'e' anche lontano);
      nessun eccesso lontane contiene 1, fila contiene 1, e non e' vicinanza;
      misto          altrimenti."""
    lontane_sopra = ic_lontane[0] > 1.0
    lontane_con_1 = ic_lontane[0] <= 1.0 <= ic_lontane[1]
    diff_con_0 = ic_diff[0] <= 0.0 <= ic_diff[1]
    if lontane_sopra and diff_con_0:
        return 'posizione'
    if lontane_con_1 and r_fila is not None and r_fila > ic_lontane[1]:
        return 'vicinanza'
    if lontane_con_1 and ic_fila[0] <= 1.0 <= ic_fila[1]:
        return 'nessun eccesso'
    return 'misto'


def etichetta_letterale(ic_fila, ic_lontane, ic_diff):
    """La regola del mandato alla lettera (vicinanza = lontane contiene 1 e la differenza fila - lontane non contiene 0), con 'nessun eccesso' quando tutto e' intorno a 1."""
    lontane_sopra = ic_lontane[0] > 1.0
    lontane_con_1 = ic_lontane[0] <= 1.0 <= ic_lontane[1]
    diff_con_0 = ic_diff[0] <= 0.0 <= ic_diff[1]
    if lontane_sopra and diff_con_0:
        return 'posizione'
    if lontane_con_1 and not diff_con_0:
        return 'vicinanza'
    if lontane_con_1 and diff_con_0 and ic_fila[0] <= 1.0 <= ic_fila[1]:
        return 'nessun eccesso'
    return 'misto'


def misura(testo, B=1000, seme=0, tutte=False, con_varianza=True, ritorna_replicati=False):
    """Misura tutti e tre i generi. Intervalli (bootstrap) per la casella decisiva, o per tutte le otto se `tutte`."""
    rng = np.random.default_rng(seme)
    npag = testo.npag
    Wb = rng.multinomial(npag, np.full(npag, 1.0 / npag), size=B).astype(float) if B else None
    combos = [(ki, j) for ki in range(len(CHIAVI)) for j in range(len(COL))] if tutte else [DECISIVA]
    out = {'coppie': {g: testo.N[g] for g in GENERI}, 'righe': testo.R, 'pagine': testo.npag, 'paragrafi': testo.npar, 'sezioni': testo.nsez, 'celle': {}, 'intervalli': {}}
    rep = {}
    for ki, (knome, _) in enumerate(CHIAVI):
        cnt = testo.conteggi(ki)
        attese, var = {}, {}
        for g in GENERI:
            if g == 'lontane':
                attese[g] = 0.5 * float(cnt[g]['E'].sum())
            else:
                attese[g] = float(cnt[g]['E'].sum())
            if con_varianza:
                _, var[g] = testo.varianza(ki, g, cnt['fila'].get('m_e') if g == 'fila' else None)
        out['celle'][knome] = {}
        for j, col in enumerate(NOMI_COL):
            x = {}
            for g in GENERI:
                if g == 'lontane':
                    O = 0.5 * float(cnt[g]['O'][j].sum())
                else:
                    O = float(cnt[g]['O'][:, j].sum())
                E = attese[g]
                z = ((O - E) / np.sqrt(var[g])) if (con_varianza and var[g] > 0) else None
                x[g] = {'osservate': O, 'attese': E, 'rapporto': (O / E) if E > 0 else None, 'z_esatto': z}
            out['celle'][knome][col] = x
            if (ki, j) in combos and B:
                R_ = {}
                for g in GENERI:
                    # bootstrap linearizzato: il denominatore (le attese) resta quello del testo; si ricampionano i residui O - R E (stima di varianza dei rapporti)
                    if g == 'lontane':
                        Oj, Ej = cnt[g]['O'][j], cnt[g]['E']
                        R0 = Oj.sum() / Ej.sum()
                        num = ((Wb @ (Oj - R0 * Ej)) * Wb).sum(1)
                    else:
                        Oj, Ej = cnt[g]['O'][:, j], cnt[g]['E']
                        R0 = Oj.sum() / Ej.sum()
                        num = Wb @ (Oj - R0 * Ej)
                    R_[g] = R0 + num / Ej.sum()
                rep[(knome, col)] = R_
    for (knome, col), R_ in rep.items():
        y = {'se_rapporto': {g: float(np.std(R_[g], ddof=1)) for g in GENERI},
             'rapporto': {g: {str(l): intervallo(R_[g], l) for l in LIVELLI} for g in GENERI},
             'fila_meno_lontane': {'valore': None, 'se': float(np.std(R_['fila'] - R_['lontane'], ddof=1)), 'ic': {str(l): intervallo(R_['fila'] - R_['lontane'], l) for l in LIVELLI}},
             'fila_meno_pagina': {'valore': None, 'se': float(np.std(R_['fila'] - R_['pagina'], ddof=1)), 'ic': {str(l): intervallo(R_['fila'] - R_['pagina'], l) for l in LIVELLI}},
             'pagina_meno_lontane': {'valore': None, 'se': float(np.std(R_['pagina'] - R_['lontane'], ddof=1)), 'ic': {str(l): intervallo(R_['pagina'] - R_['lontane'], l) for l in LIVELLI}}}
        c = out['celle'][knome][col]
        rf, rl, rp = c['fila']['rapporto'], c['lontane']['rapporto'], c['pagina']['rapporto']
        if rf is not None and rl is not None:
            y['fila_meno_lontane']['valore'] = rf - rl
        if rf is not None and rp is not None:
            y['fila_meno_pagina']['valore'] = rf - rp
        if rp is not None and rl is not None:
            y['pagina_meno_lontane']['valore'] = rp - rl
        out['intervalli']['%s | %s' % (knome, col)] = y
    if ritorna_replicati:
        out['_replicati'] = rep.get((CHIAVI[DECISIVA[0]][0], NOMI_COL[DECISIVA[1]]))
    d = out['intervalli'].get('%s | %s' % (CHIAVI[DECISIVA[0]][0], NOMI_COL[DECISIVA[1]]))
    if d:
        c = out['celle'][CHIAVI[DECISIVA[0]][0]][NOMI_COL[DECISIVA[1]]]
        rf = c['fila']['rapporto']
        out['etichette'] = {str(l): etichetta(rf, d['rapporto']['fila'][str(l)], d['rapporto']['lontane'][str(l)], d['fila_meno_lontane']['ic'][str(l)]) for l in LIVELLI}
        out['etichette_letterali'] = {str(l): etichetta_letterale(d['rapporto']['fila'][str(l)], d['rapporto']['lontane'][str(l)], d['fila_meno_lontane']['ic'][str(l)]) for l in LIVELLI}
    return out
