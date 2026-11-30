# -*- coding: utf-8 -*-
"""IA62 (ia62): prove di codice. Solo testi di controllo (sacchi, tavole) e strutture inventate: non legge il manoscritto (nemmeno le lunghezze delle righe).

    PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python esperimenti/colonna2_prove.py
"""
import os
import sys

os.environ['SOLO_CONTROLLI'] = '1'
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import colonna_misura as CM      # noqa: E402
import colonna_testi as CT       # noqa: E402
import colonna2_dati as CD       # noqa: E402
import colonna2_misura as C2     # noqa: E402

ok_tot = []


def prova(nome, ok, dettaglio=''):
    ok_tot.append(bool(ok))
    print(('OK   ' if ok else 'FALLITA ') + nome + ((' - ' + dettaglio) if dettaglio else ''), flush=True)


def testo_piccolo(n_pagine=45, seme=3):
    """Un testo a sacco piccolo con la struttura inventata (prime pagine); ogni riga prende meta' delle parole interne dalla riga prima (piu' covarianza)."""
    S = CD.struttura_sintetica_pagine()
    # prime pagine di sezioni diverse: una ogni 5
    pagine = []
    for p, _, _ in S:
        if p not in pagine:
            pagine.append(p)
    scelte = set(pagine[::max(1, len(pagine) // n_pagine)][:n_pagine])
    S = [x for x in S if x[0] in scelte]
    rng = np.random.default_rng(seme)
    t = CD.testo_sacco(S, CT.sacco('zipf'), rng)
    for _, _, righe in t:
        for i in range(1, len(righe)):
            k = min(len(righe[i]), len(righe[i - 1])) // 2
            righe[i][1:1 + k] = righe[i - 1][1:1 + k]
    return t


def prova_conteggi():
    t = testo_piccolo()
    T = C2.Testo(t)
    # coppie per genere, a mano
    el = []
    for k_par, (pg, sz, rows) in enumerate(t):
        for i, r in enumerate(rows):
            if i >= 1 and len(r) >= 5:
                el.append((pg, sz, k_par, i))
    nb = sum(1 for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][0] == el[b][0] and el[a][2] != el[b][2])
    nc = sum(1 for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][1] == el[b][1] and el[a][0] != el[b][0])
    prova('righe che entrano: quelle con almeno 5 parole e non prime del paragrafo (%d)' % len(el), T.R == len(el))
    prova('coppie "pagina" e "lontane" come a mano (%d e %d)' % (nb, nc), int(round(T.N['pagina'])) == nb and int(round(T.N['lontane'])) == nc)
    st = CM.statistiche([rows for _, _, rows in t])
    prova('coppie "fila" come l\'e3a29 (%d)' % st['parola uguale']['coppie'], T.N['fila'] == st['parola uguale']['coppie'])
    # osservate, attese e varianza di riga di "fila" uguali a quelle di IA61
    cnt0, cnt1 = T.conteggi(0), T.conteggi(1)
    for ki, (nome, cnt) in enumerate((('stessi primi 2 segni', cnt0), ('parola uguale', cnt1))):
        s = st[nome]
        oss = [int(round(cnt['fila']['O'][:, j].sum())) for j in range(4)]
        att, var = T.varianza(ki, 'fila')
        prova('fila (%s): osservate per colonna come in IA61 (%s)' % (nome, oss), oss == s['osservate'])
        prova('fila (%s): attese e varianza di riga come in IA61 (%.2f e %.2f)' % (nome, att, var), abs(att - s['attese']) < 1e-8 and abs(var - s['var_riga']) < 1e-6 * max(1, s['var_riga']))
    # attese dei tre generi: la somma delle m a mano (primo caso: chiave "stessi primi 2 segni")
    P = T.P[0].toarray()
    ids = {}
    for pos, (pg, sz, k_par, i) in enumerate(el):
        ids[pos] = (pg, sz, k_par)
    M = P @ P.T
    Eb = sum(M[a, b] for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][0] == el[b][0] and el[a][2] != el[b][2])
    Ec = sum(M[a, b] for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][1] == el[b][1] and el[a][0] != el[b][0])
    prova('attese di "pagina" e "lontane" come la somma delle m a mano (%.2f e %.2f)' % (Eb, Ec),
          abs(cnt0['pagina']['E'].sum() - Eb) < 1e-8 and abs(0.5 * cnt0['lontane']['E'].sum() - Ec) < 1e-8)
    for g in C2.GENERI:
        a, v = T.varianza(0, g)
        e = cnt0[g]['E'].sum() if g != 'lontane' else 0.5 * cnt0[g]['E'].sum()
        prova('varianza (%s): le attese del calcolo della varianza ridanno le altre (%.3f)' % (g, a), abs(a - e) < 1e-8 and v > 0)
    # osservate a mano
    Y = T.Y[0]
    Ob = sum(Y[a, 0] == Y[b, 0] for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][0] == el[b][0] and el[a][2] != el[b][2])
    Oc = sum(Y[a, 0] == Y[b, 0] for a in range(len(el)) for b in range(a + 1, len(el)) if el[a][1] == el[b][1] and el[a][0] != el[b][0])
    prova('osservate di "pagina" e "lontane" (colonna 2) come a mano (%d e %d)' % (Ob, Oc),
          int(round(cnt0['pagina']['O'][:, 0].sum())) == int(Ob) and int(round(0.5 * cnt0['lontane']['O'][0].sum())) == int(Oc))


def prova_nullo_esatto(n=500):
    """Media e varianza esatte dei tre generi contro i rimescolamenti delle parole interne (ogni riga una volta sola)."""
    t = testo_piccolo()
    T = C2.Testo(t)
    exact = {}
    for ki in (0, 1):
        for g in C2.GENERI:
            exact[(ki, g)] = T.varianza(ki, g)
    rng = np.random.default_rng(12)
    oss = {(ki, g): [] for ki in (0, 1) for g in C2.GENERI}
    for _ in range(n):
        nuovo = []
        for (pg, sz, rows), r2 in zip(t, CM.rimescola_interne([rows for _, _, rows in t], rng)):
            nuovo.append((pg, sz, r2))
        Ts = C2.Testo(nuovo)
        for ki in (0, 1):
            c = Ts.conteggi(ki)
            oss[(ki, 'fila')].append(c['fila']['O'][:, 0].sum())
            oss[(ki, 'pagina')].append(c['pagina']['O'][:, 0].sum())
            oss[(ki, 'lontane')].append(0.5 * c['lontane']['O'][0].sum())
    for ki, nome in ((0, 'stessi primi 2 segni'), (1, 'parola uguale')):
        for g in C2.GENERI:
            a, v = exact[(ki, g)]
            x = np.array(oss[(ki, g)])
            print('  %s, %s: attese %.2f (MC %.2f); varianza esatta %.2f (MC %.2f)' % (nome, g, a, x.mean(), v, x.var(ddof=1)), flush=True)
            prova('nullo esatto = rimescolamenti (%s, %s): media entro 4 errori standard' % (nome, g), abs(x.mean() - a) < 4 * np.sqrt(v / n) + 1e-9)
            prova('nullo esatto = rimescolamenti (%s, %s): varianza entro il 20%%' % (nome, g), abs(x.var(ddof=1) - v) / v < 0.20)


def prova_taratura():
    S = CD.struttura_sintetica_pagine()
    zp = CT.sacco('zipf')
    lung = CD.lunghezze_coppie(S)
    print('  struttura inventata: %d coppie di fila, %d pagine' % (len(lung), len({p for p, _, _ in S})), flush=True)
    for b in (1.12, 1.25):
        lam = CD.lam_per_rapporto(zp, lung, b)
        att = CD.rapporto_atteso_posizione(zp, lam, lung)
        prova('posizione: lam per rapporto %.2f = %.4f, rapporto atteso %.4f' % (b, lam, att), abs(att - b) < 1e-6)
    lam = CD.lam_per_rapporto(zp, lung, 1.25)
    pos = CD.SaccoPosizione(zp, lam)
    rf, rl = [], []
    for sd in range(10):
        t = CD.testo_sacco(S, zp, np.random.default_rng(900 + sd), pos)
        r = C2.misura(C2.Testo(t), B=0, con_varianza=False)
        c = r['celle']['stessi primi 2 segni']['colonna 2']
        rf.append(c['fila']['rapporto'])
        rl.append(c['lontane']['rapporto'])
    print('  posizione tarata 1,25 (10 semi): rapporto fila %.3f (sd %.3f), lontane %.3f (sd %.3f)' % (np.mean(rf), np.std(rf, ddof=1), np.mean(rl), np.std(rl, ddof=1)), flush=True)
    prova('posizione: rapporto di fila medio fra 1,20 e 1,30', 1.20 <= np.mean(rf) <= 1.30)
    prova('posizione: rapporto fra righe lontane uguale a quello di fila (entro 0,05)', abs(np.mean(rf) - np.mean(rl)) < 0.05)


def prova_vicinanza():
    S = CD.struttura_sintetica_pagine()
    zp = CT.sacco('zipf')
    for nome, lab in ((CD.TAV_FN, 'F-N'), (CD.TAV_E1, 'E1')):
        rf, rl, qt = [], [], []
        for sd in range(10):
            t, pian = CD.testo_vicinanza(S, CT.tavola(nome), 0.05, zp, np.random.default_rng(700 + sd))
            r = C2.misura(C2.Testo(t), B=0, con_varianza=False)
            c = r['celle']['stessi primi 2 segni']['colonna 2']
            rf.append(c['fila']['rapporto'])
            rl.append(c['lontane']['rapporto'])
            qt.append(pian / CD.coppie_di_fila(S))
        print('  vicinanza %s al 5%% (10 semi): quota di tavola %.3f, rapporto fila %.3f (sd %.3f), lontane %.3f (sd %.3f)' % (lab, np.mean(qt), np.mean(rf), np.std(rf, ddof=1), np.mean(rl), np.std(rl, ddof=1)), flush=True)
        prova('vicinanza %s: la quota di tavola e\' vicina al 5%%' % lab, 0.04 <= np.mean(qt) <= 0.08)
        prova('vicinanza %s: righe lontane molto meno di quelle di fila' % lab, np.mean(rl) < np.mean(rf) - 0.1)


def prova_bootstrap_nullo():
    """Sacco semplice: la copertura dell'intervallo e il z esatto (media 0, sd 1)."""
    S = CD.struttura_sintetica_pagine()
    zp = CT.sacco('zipf')
    cop = {g: 0 for g in C2.GENERI}
    zs = {g: [] for g in C2.GENERI}
    n = 60
    for sd in range(n):
        t = CD.testo_sacco(S, zp, np.random.default_rng(1100 + sd))
        r = C2.misura(C2.Testo(t), B=300, seme=sd)
        d = r['intervalli']['stessi primi 2 segni | colonna 2']
        for g in C2.GENERI:
            ic = d['rapporto'][g]['0.95']
            cop[g] += ic[0] <= 1.0 <= ic[1]
            zs[g].append(r['celle']['stessi primi 2 segni']['colonna 2'][g]['z_esatto'])
    for g in C2.GENERI:
        z = np.array(zs[g])
        print('  negativo (%d semi), %s: intervallo 95%% contiene 1 in %d; z esatto media %.2f sd %.2f' % (n, g, cop[g], z.mean(), z.std(ddof=1)), flush=True)
        prova('negativo, %s: z esatto con media vicina a 0 (|media| < 0,5) e sd fra 0,7 e 1,3' % g, abs(z.mean()) < 0.5 and 0.7 < z.std(ddof=1) < 1.3)
        prova('negativo, %s: l\'intervallo 95%% contiene 1 in almeno 54 semi su %d' % (g, n), cop[g] >= 54)


def prova_regola():
    e = C2.etichetta
    prova('regola: lontane sopra 1 e differenza con 0 dentro = posizione', e(1.25, [1.10, 1.40], [1.12, 1.38], [-0.1, 0.1]) == 'posizione')
    prova('regola: lontane con 1, fila oltre l intervallo delle lontane = vicinanza', e(1.25, [1.10, 1.40], [0.92, 1.08], [0.05, 0.45]) == 'vicinanza')
    prova('regola: lontane con 1, fila con 1 = nessun eccesso', e(1.04, [0.90, 1.18], [0.92, 1.08], [-0.1, 0.2]) == 'nessun eccesso')
    prova('regola: lontane sopra 1 e differenza che esclude 0 = misto', e(1.40, [1.20, 1.60], [1.05, 1.20], [0.05, 0.35]) == 'misto')
    prova('regola: lontane sotto 1 = misto', e(1.25, [1.10, 1.40], [0.80, 0.95], [0.2, 0.5]) == 'misto')
    prova('regola letterale: lontane con 1 e differenza che esclude 0 = vicinanza (anche con fila non oltre l intervallo)', C2.etichetta_letterale([1.05, 1.40], [0.92, 1.08], [0.02, 0.4]) == 'vicinanza')
    prova('regola: stesso caso, con la regola preregistrata ma fila dentro l intervallo delle lontane = non vicinanza', e(1.07, [0.95, 1.20], [0.92, 1.08], [0.02, 0.4]) != 'vicinanza')


def prova_percorso_V():
    """Il percorso della fase V e la scrittura del rapporto, con un testo a sacco al posto del manoscritto (nessun dato del manoscritto)."""
    import tempfile
    import ia62_colonna2 as I
    S = CD.struttura_sintetica_pagine()
    CD.testo_voynich = lambda: CD.testo_sacco(S, CT.sacco('zipf'), np.random.default_rng(5))
    I.BOOT_V = 300
    r = I.lav_V()
    ok = ('etichette' in r and 'regola_ia61' in r and set(r['per_sezione']) == {'H', 'B', 'P', 'S', 'A', 'C', 'Z', 'T'} and len(r['celle']) == 24
          and all(('rapporti' in x) or ('nota' in x) for x in r['per_sezione'].values()))
    prova('percorso V (con un testo a sacco): etichette, regola di IA61, otto sezioni, 24 celle', ok, 'etichetta %s, IA61 %s, riprodotta %s' % (r['etichette'][I.LIV], r['regola_ia61']['etichetta'], r['riproduzione_e3a29']['riprodotta']))
    d = tempfile.mkdtemp(dir=os.path.join(QUI, '..', 'dati', 'cache'))
    I.USCITA = d
    out = I.fase_S({I.chiave_lavoro(('V',)): r})
    prova('scrittura di json e md con il manoscritto presente', os.path.exists(os.path.join(d, 'ia62_colonna2.md')) and os.path.exists(os.path.join(d, 'ia62_colonna2.json')) and out['voynich'] is not None)
    # nessuna parola nei file scritti: le parole del sacco sono lettere a-t
    testo = open(os.path.join(d, 'ia62_colonna2.json'), encoding='utf-8').read()
    prova('nei file scritti non ci sono parole (solo numeri e nomi di caselle)', 'abcde' not in testo and '"fila"' in testo)


if __name__ == '__main__':
    prova_conteggi()
    prova_nullo_esatto()
    prova_taratura()
    prova_vicinanza()
    prova_bootstrap_nullo()
    prova_regola()
    prova_percorso_V()
    print('%d prove, %d riuscite' % (len(ok_tot), sum(ok_tot)))
    sys.exit(0 if all(ok_tot) else 1)
