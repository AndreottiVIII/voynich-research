# -*- coding: utf-8 -*-
"""IA55 (ia55): la lista delle coppie (fissata prima), la taratura sui manoscritti veri (Menota), i controlli e il cancello.

Tutti i controlli girano su testi NON Voynich: manoscritti Menota con i segni di abbreviazione marcati, testi di lingue con i segni piantati
a mano, un mondo finto in cui i segni hanno posizioni forti per conto loro.
"""
import numpy as np

import abbrev_dati as AD
import abbrev_misure as AM

# ------------------------------------------------------------------------------------------------------ la lista (preregistrazione)
# (id, segno del Voynich, classe attesa dal latino, grado, gruppo Menota che la tara)
COPPIE = [
    ('P1', 'y', 'fin', 'A', 'us'),       # il "9" sopra la riga = -us/-os, in fondo alla parola
    ('P2', 'y', 'ini', 'A', 'con'),      # il "9" sulla riga = con-/com-, in principio
    ('P3', 'r', 'fin', 'B', 'rum'),      # r rotonda barrata = -rum, in fondo
    ('P4', 'g', 'fin', 'B', 'zsup'),     # segno a 3/z = -et/-m/-bus, in fondo
    ('P5', 'm', 'fin', 'B', 'msup'),     # m (soprascritta, o con segno) = -m/-um, in fondo
    ('P6', 'p', 'ini', 'B', 'pflour'),   # p con tratto o ricciolo = per-/pro-, in principio
]
# entita' Menota di ogni gruppo di taratura
MENOTA_GRUPPI = {
    'us': ('fin', ['&us;', '&usbase;']),
    'con': ('ini', ['&conbase;', '&CONbase;']),
    'rum': ('fin', ['&rum;']),
    'zsup': ('fin', ['&zsup;']),
    'msup': ('fin', ['&msup;']),
    'pflour': ('ini', ['&pflour;']),
}
TARA_QUOTA = 0.70          # una coppia e' "tarata" se nei manoscritti veri almeno il 70% dei suoi segni sta nella classe attesa
TARA_MIN = 40              # ... e se i segni sono almeno 40
MIN_OCC = 200              # occorrenze minime di un segno (in parole di 2+ segni) perche' la voce sia valutabile (e per stare nel pool)
MIN_OCC_MENOTA = 40
ALFA = 0.01                # soglia sul nullo A
# soglie del cancello (scritte prima)
G_MENOTA_GRUPPI = 4        # K1: tutti i manoscritti Menota insieme, p < ALFA con almeno 4 gruppi valutabili
G_PIANTATO_1 = 0.90        # K2: rilevati almeno il 90% (rho = 1) ...
G_PIANTATO_05 = 0.80       # ... e l'80% (rho = 0,5) delle prove
G_FALSI = 0.03             # K2b, K2c, K3a, K3b: falsi positivi al piu' il 3%
G_MONDO_RIL = 0.80         # K3b: rilevati almeno l'80% col segnale piantato a q = 0,05


def nome_segno_menota(g):
    return g.upper()


# ------------------------------------------------------------------------------------------------------ taratura sui manoscritti veri
def mappa_menota():
    m = {}
    for g, (_, ents) in MENOTA_GRUPPI.items():
        for e in ents:
            m[e] = nome_segno_menota(g)
    return m


def parole_menota_mappate(nome):
    m = mappa_menota()
    return [tuple(m.get(t, t) for t in w) for w in AD.menota(nome)]


def taratura(nomi=None):
    """Quota dei segni di ogni gruppo nella classe attesa, sommando tutti i manoscritti Menota. Numeri veri, non Voynich."""
    nomi = nomi or AD.menota_nomi()
    N = {g: np.zeros(3) for g in MENOTA_GRUPPI}
    E = {g: np.zeros(3) for g in MENOTA_GRUPPI}
    for nm in nomi:
        pr = AM.Profilo(parole_menota_mappate(nm))
        for g in MENOTA_GRUPPI:
            s = nome_segno_menota(g)
            if s in pr.N:
                N[g] += pr.N[s]
                E[g] += pr.E[s]
    out = {}
    for g, (cl, _) in MENOTA_GRUPPI.items():
        n = float(N[g].sum())
        c = AM.IC[cl]
        q = float(N[g][c] / n) if n else None
        out[g] = {'classe': cl, 'segni': int(n), 'quota': q, 'attesa': float(E[g][c] / n) if n else None,
                  'tarata': bool(n >= TARA_MIN and q is not None and q >= TARA_QUOTA)}
    return out


def voci_famiglia(tara, solo_tarate=True):
    """Le voci [(id, segno, classe)] della famiglia (solo le coppie tarate, oppure tutte)."""
    return [(i, s, c) for (i, s, c, _, g) in COPPIE if (not solo_tarate or tara[g]['tarata'])]


def prova_menota(nome, tara, rnd, n_nulla):
    pr = AM.Profilo(parole_menota_mappate(nome))
    voci = [(g, nome_segno_menota(g), MENOTA_GRUPPI[g][0]) for g in MENOTA_GRUPPI if tara[g]['tarata']]
    r = AM.prova(pr, voci, rnd, n_nulla, MIN_OCC_MENOTA)
    return {'parole': pr.parole, 'T': r['T'], 'p': r['p'], 'gruppi': r.get('gruppi', 0), 'voci': {
        k: {x: v.get(x) for x in ('occorrenze', 'valutabile', 'quota', 'attesa', 'd', 'p_voce')} for k, v in r['voci'].items()}}


# ------------------------------------------------------------------------------------------------------ segni piantati nei testi di lingue
PIANTATI = [('A', 'fin'), ('A', 'ini'), ('C', 'fin'), ('B', 'fin'), ('D', 'fin')]   # stessa forma della famiglia tarata: due classi per A


def voci_piantate():
    return [('#%s%s' % (s, c), '#' + s, c) for (s, c) in PIANTATI]


def pianta_latino(parole, rho, rnd):
    """Latino con i segni piantati nei posti dell'abbreviazione latina (ciascun posto con probabilita' rho):
    -us -> #A (fine), con- -> #A (inizio), -bus -> #C (fine), -rum -> #B (fine), -is -> #D (fine), per-/pro- -> #E (inizio)."""
    out = []
    for w in parole:
        L = len(w)
        pre, testa, suf, coda = 0, [], 0, []
        if L >= 4 and w[:3] == ('c', 'o', 'n') and rnd.random() < rho:
            pre, testa = 3, ['#A']
        elif L >= 4 and w[:3] in (('p', 'e', 'r'), ('p', 'r', 'o')) and rnd.random() < rho:
            pre, testa = 3, ['#E']
        if L >= 4 and w[-3:] == ('b', 'u', 's'):
            k, nome = 3, '#C'
        elif L >= 3 and w[-2:] == ('u', 's'):
            k, nome = 2, '#A'
        elif L >= 4 and w[-3:] == ('r', 'u', 'm'):
            k, nome = 3, '#B'
        elif L >= 3 and w[-2:] == ('i', 's'):
            k, nome = 2, '#D'
        else:
            k, nome = 0, None
        if k and pre + k <= L - 1 and rnd.random() < rho:
            suf, coda = k, [nome]
        elif k and pre + k > L - 1:
            pass
        out.append(tuple(testa) + tuple(w[pre:L - suf]) + tuple(coda))
    return out


# ------------------------------------------------------------------------------------------------------ mondo finto con posizioni forti
def mondo_posizioni(rnd, n_parole, n_segni=22, q=0.0):
    """Mondo finto: ogni segno ha la sua frequenza e un profilo di posizione forte (Dirichlet 0,4) per conto suo. Lunghezze 2 + Poisson(3).
    Con q > 0 si piantano #A #B #C #D in fine (ciascuno con probabilita' q a parola) e #A in principio (q/2), nelle parole di 3+ segni."""
    freq = 1.0 / np.arange(1, n_segni + 1) ** 0.9
    prof = rnd.dirichlet([0.4, 0.4, 0.4], size=n_segni)
    cum = []
    for c in range(3):
        p = freq * prof[:, c]
        cum.append(np.cumsum(p / p.sum()))
    lung = np.minimum(2 + rnd.poisson(3.0, n_parole), 10)
    inizi = np.concatenate([[0], np.cumsum(lung)])
    tot = int(inizi[-1])
    cl = np.ones(tot, dtype=int)
    cl[inizi[:-1]] = 0
    cl[inizi[1:] - 1] = 2
    u = rnd.random(tot)
    ids = np.empty(tot, dtype=int)
    for c in range(3):
        m = cl == c
        ids[m] = np.minimum(np.searchsorted(cum[c], u[m]), n_segni - 1)
    parole = []
    for i in range(n_parole):
        w = ['s%d' % x for x in ids[inizi[i]:inizi[i + 1]]]
        if q > 0 and lung[i] >= 3:
            v = rnd.random()
            if v < 4 * q:
                w[-1] = '#' + 'ABCD'[int(v // q)]
            if rnd.random() < q / 2:
                w[0] = '#A'
        parole.append(tuple(w))
    return parole


# ------------------------------------------------------------------------------------------------------ i controlli
def _tasso(lista):
    return float(np.mean(lista)) if lista else None


def ctrl_K1_menota(tara, rnd, n_nulla):
    """K1: tutti i manoscritti Menota insieme (i segni sono rari: nel singolo manoscritto di solito se ne puo' valutare uno solo);
    per manoscritto solo descrittivo."""
    tutti = []
    for nm in AD.menota_nomi():
        tutti += parole_menota_mappate(nm)
    pr = AM.Profilo(tutti)
    voci = [(g, nome_segno_menota(g), MENOTA_GRUPPI[g][0]) for g in MENOTA_GRUPPI if tara[g]['tarata']]
    r = AM.prova(pr, voci, rnd, n_nulla, MIN_OCC_MENOTA)
    comune = {'parole': pr.parole, 'T': r['T'], 'p': r['p'], 'gruppi': r.get('gruppi', 0),
              'voci': {k: {x: v.get(x) for x in ('occorrenze', 'valutabile', 'quota', 'attesa', 'd', 'p_voce', 'rango_tutti')} for k, v in r['voci'].items()},
              'passa': bool(r['p'] is not None and r['p'] < ALFA and r.get('gruppi', 0) >= G_MENOTA_GRUPPI)}
    singoli = {}
    for nm in AD.menota_nomi():
        x = prova_menota(nm, tara, rnd, n_nulla)
        singoli[nm] = {'parole': x['parole'], 'p': x['p'], 'gruppi': x['gruppi']}
    return {'insieme': comune, 'manoscritti': singoli, 'passa': comune['passa']}


def ctrl_K2_piantato(testi, n_semi, n_parole, rhos, n_nulla, seme):
    """testi = {nome: parole}. Ritorna rilevazione (p < ALFA) per rho; K2b = classi opposte; K2c = segni sbagliati."""
    out = {'rilevati': {}, 'K2b_falsi': [], 'K2c_falsi': [], 'dettaglio': {}}
    for rho in rhos:
        out['rilevati'][str(rho)] = []
    for nome, parole in testi.items():
        for k in range(n_semi):
            rnd = np.random.default_rng([seme, 2, k, sum(map(ord, nome))])
            fe = AD.fetta(parole, n_parole, rnd)
            for rho in rhos:
                pl = pianta_latino(fe, rho, rnd)
                pr = AM.Profilo(pl)
                voci = voci_piantate()
                r = AM.prova(pr, voci, rnd, n_nulla, MIN_OCC, con_B=False)
                ril = bool(r['p'] is not None and r['p'] < ALFA and r['gruppi'] >= 3)
                out['rilevati'][str(rho)].append(ril)
                out['dettaglio']['%s|%d|%s' % (nome, k, rho)] = {'p': r['p'], 'T': r['T'], 'gruppi': r.get('gruppi', 0),
                                                                  'voci_valutabili': r['n_voci_valutabili']}
                if rho == 1.0:
                    # K2b: gli stessi segni piantati con la classe opposta (fin <-> ini): non si deve vedere niente
                    inv = {'fin': 'ini', 'ini': 'fin'}
                    voci_b = [(i, s, inv[c]) for (i, s, c) in voci]
                    rb = AM.prova(pr, voci_b, rnd, n_nulla, MIN_OCC, con_B=False)
                    out['K2b_falsi'].append(bool(rb['p'] is not None and rb['p'] < ALFA and rb['gruppi'] >= 3))
                    # K2c: le classi giuste date a segni sbagliati (lettere vere del testo, non piantate): 10 scelte per fetta
                    for _ in range(10):
                        out['K2c_falsi'].append(_falso_casuale(pr, rnd, n_nulla))
    return out


def _scegli_segni(pr, rnd, k=4):
    ok = [s for s in pr.segni if pr.n[s] >= MIN_OCC and not s.startswith('#')]
    if len(ok) < k + 5:
        return None
    return [ok[i] for i in rnd.choice(len(ok), k, replace=False)]


def _falso_casuale(pr, rnd, n_nulla):
    sc = _scegli_segni(pr, rnd)
    if sc is None:
        return False
    voci = [('a', sc[0], 'fin'), ('b', sc[0], 'ini'), ('c', sc[1], 'fin'), ('d', sc[2], 'fin'), ('e', sc[3], 'fin')]
    r = AM.prova(pr, voci, rnd, n_nulla, MIN_OCC, con_B=False)
    return bool(r['p'] is not None and r['p'] < ALFA and r['gruppi'] >= 3)


def ctrl_K3a_falsi(testi, n_fette, n_prove, n_parole, n_nulla, seme):
    """Testi di lingue senza segni piantati: segni scelti a caso con la forma della famiglia. Quota di falsi positivi."""
    out = {}
    for nome, parole in testi.items():
        v = []
        for k in range(n_fette):
            rnd = np.random.default_rng([seme, 3, k, sum(map(ord, nome))])
            pr = AM.Profilo(AD.fetta(parole, n_parole, rnd))
            for _ in range(n_prove):
                v.append(_falso_casuale(pr, rnd, n_nulla))
        out[nome] = {'falsi': _tasso(v), 'prove': len(v)}
    return out


def ctrl_K3b_mondo(n_semi, n_parole, qs, n_prove, n_nulla, seme):
    """Mondo con posizioni forti per conto loro: falsi positivi (segni a caso) e rilevazione del segnale piantato."""
    falsi, ril = [], {str(q): [] for q in qs}
    for k in range(n_semi):
        rnd = np.random.default_rng([seme, 4, k])
        pr0 = AM.Profilo(mondo_posizioni(rnd, n_parole, q=0.0))
        for _ in range(n_prove):
            falsi.append(_falso_casuale(pr0, rnd, n_nulla))
        for q in qs:
            rnd2 = np.random.default_rng([seme, 5, k, int(q * 1000)])
            pr = AM.Profilo(mondo_posizioni(rnd2, n_parole, q=q))
            r = AM.prova(pr, voci_piantate(), rnd2, n_nulla, MIN_OCC, con_B=False)
            ril[str(q)].append(bool(r['p'] is not None and r['p'] < ALFA and r['gruppi'] >= 3))
    return {'falsi': _tasso(falsi), 'prove_falsi': len(falsi), 'rilevati': {q: _tasso(v) for q, v in ril.items()}}


def cancello(k1, k2, k3a, k3b):
    """Cancello: se un controllo non passa, gli esiti sul Voynich non valgono."""
    c = {}
    c['K1 manoscritti Menota insieme: p < %.2f con almeno %d gruppi' % (ALFA, G_MENOTA_GRUPPI)] = k1['passa']
    c['K2 piantato rho=1: >= %.0f%%' % (100 * G_PIANTATO_1)] = _tasso(k2['rilevati']['1.0']) >= G_PIANTATO_1
    c['K2 piantato rho=0,5: >= %.0f%%' % (100 * G_PIANTATO_05)] = _tasso(k2['rilevati']['0.5']) >= G_PIANTATO_05
    c['K2b classi opposte: falsi <= %.0f%%' % (100 * G_FALSI)] = _tasso(k2['K2b_falsi']) <= G_FALSI
    c['K2c segni sbagliati: falsi <= %.0f%%' % (100 * G_FALSI)] = _tasso(k2['K2c_falsi']) <= G_FALSI
    c['K3a lingue senza segni piantati: falsi <= %.0f%% (ogni testo)' % (100 * G_FALSI)] = all(v['falsi'] <= G_FALSI for v in k3a.values())
    c['K3b mondo a posizioni forti: falsi <= %.0f%%' % (100 * G_FALSI)] = k3b['falsi'] <= G_FALSI
    c['K3b mondo a posizioni forti: rilevato a q=0,05 >= %.0f%%' % (100 * G_MONDO_RIL)] = k3b['rilevati']['0.05'] >= G_MONDO_RIL
    return {'voci': c, 'passa': all(c.values())}

