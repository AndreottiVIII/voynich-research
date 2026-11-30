# -*- coding: utf-8 -*-
"""IA48: i controlli (colonne e scelte finte costruite sul testo che si sta misurando) e il cancello.

Parte A (su un corpus base: il manoscritto nella corsa ufficiale, un mondo finto nelle prove):
  modello "arco + evitamento" adattato al corpus (distribuzione per cella dell'arco, probabilita' a di ripescare);
  - NEGATIVO: colonne del modello senza catena (le prime FINTI_NEG delle FINTI colonne): con il caso "arco" l'asimmetria deve
    avere |z| < 3 in almeno 19 su 20; la struttura si calibra sullo stesso gruppo (la ripesca crea da sola un po' di struttura);
  - POSITIVO: colonne del modello con una catena a senso unico di forza GAMMA: con il caso "arco" l'asimmetria deve dare z >= 5
    in almeno 9 su 10;
  - DOSI (solo descrittivo): quanti z >= 5 con altre forze della catena;
  - SPIEGAZIONE: lo z "vecchio" medio delle FINTI colonne del modello, contro quello del testo.
Parte B: scelte qo/o finte sui gettoni del testo (Bernoulli con l'atteso del testo): nessun legame (negativo), prime parole che
alternano con probabilita' DELTA (positivo), prime parole che si ripetono (negativo per "alterna"). Cancello: positivo >= 90%,
falsi allarmi <= 5% (cioe' al massimo 1 su 20).
Tutto in processi separati (PROCESSI), con semi scritti nel codice.
"""
import os, sys
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import margine_arco as MA
import margine_k as MK

FINTI = 200            # colonne del modello (le prime FINTI_NEG sono i negativi)
FINTI_NEG = 20
SEMI_POS = 10
GAMMA = 0.12           # forza della catena del controllo positivo
DOSI = (0.04, 0.08, 0.12, 0.16)
PERM_ARCO = 1000
PERM_VECCHIO_FINTI = 200
PERM_VECCHIO_CTRL = 300
MONDI_B = 20
DELTA = 0.35           # forza del controllo positivo di B: probabilita' che la scelta della riga sotto sia l'opposto di quella sopra
DOSI_B = (0.15, 0.25)  # descrittivo, 10 mondi ciascuna
MONDI_B_DOSE = 10
PERM_B = 100
BOOT_B = 1000
_BASE = {}


def _inizializza(pars):
    u = MA.unita(pars)
    _BASE['u'] = u
    _BASE['m'] = MA.adatta(u)
    _BASE['g'] = MK.gettoni(pars)
    _BASE['p0'] = MK.attesa(_BASE['g']) if len(_BASE['g'].tok) else None


def lavoro(arg):
    tipo = arg[0]
    u, m, g = _BASE['u'], _BASE['m'], _BASE['g']
    if tipo == 'modello':        # colonna i del modello senza catena
        i = arg[1]
        rng = np.random.default_rng([48, 1, i])
        col = MA.genera(u, m, 1, rng)[0]
        casi = ('arco', 'vecchio') if i < FINTI_NEG else ('vecchio',)
        oss = MA.stat(np.where(u.cls >= 0, col, -1), u.ia, u.ib, u.K)
        out = OrderedDict([('i', i), ('osservato', list(oss))])
        c = np.where(u.cls >= 0, col, -1)
        for caso in casi:
            perms = PERM_ARCO if caso == 'arco' else PERM_VECCHIO_FINTI
            nul = MA.nullo(c, u.ia, u.ib, u.K, MA.prepara_perm(c, u.gruppi[caso]), perms, rng)
            out[caso] = OrderedDict([('z_struttura', MA.z_di(oss[0], nul[:, 0])), ('z_asimmetria', MA.z_di(oss[1], nul[:, 1])),
                                     ('nullo', [float(nul[:, 0].mean()), float(nul[:, 1].mean())])])
        return out
    if tipo == 'catena':         # colonna i del modello con catena gamma
        gamma, i = arg[1], arg[2]
        rng = np.random.default_rng([48, 2, int(round(gamma * 1000)), i])
        col = np.where(u.cls >= 0, MA.genera(u, m, 1, rng, gamma=gamma)[0], -1)
        oss = MA.stat(col, u.ia, u.ib, u.K)
        out = OrderedDict([('gamma', gamma), ('i', i)])
        for caso, perms in (('arco', PERM_ARCO), ('vecchio', PERM_VECCHIO_CTRL)):
            nul = MA.nullo(col, u.ia, u.ib, u.K, MA.prepara_perm(col, u.gruppi[caso]), perms, rng)
            out[caso] = OrderedDict([('z_struttura', MA.z_di(oss[0], nul[:, 0])), ('z_asimmetria', MA.z_di(oss[1], nul[:, 1]))])
        return out
    if tipo == 'mondoB':         # scelte finte
        nome, delta, i = arg[1], arg[2], arg[3]
        rng = np.random.default_rng([48, 3, {'nessuno': 0, 'alterna': 1, 'ripete': 2}[nome], int(round(delta * 100)), i])
        w = MK.mondo(g, rng, _BASE['p0'], delta, 'ripete' if nome == 'ripete' else 'alterna')
        r = MK.misura(w, rng, PERM_B, BOOT_B)
        p, s = r[MK.GRUPPI[0]], r[MK.GRUPPI[1]]
        return OrderedDict([('mondo', nome), ('delta', delta), ('i', i), ('K_prime', p['K_corretto']), ('IC_prime', p['IC95']), ('K_seconde', s['K_corretto']),
                            ('coppie_prime', p['coppie_efficaci']), ('alterna_margine', MK.alterna_margine(p)), ('esito', r['esito'])])
    raise ValueError(tipo)


def esegui(pars, processi, saltaB=False):
    """Tutti i controlli sul corpus `pars`. Ritorna il dizionario dei risultati e il cancello."""
    u0 = MA.unita(pars)
    m0 = MA.adatta(u0)
    g0 = MK.gettoni(pars)
    lavori = [('modello', i) for i in range(FINTI)]
    lavori += [('catena', GAMMA, i) for i in range(SEMI_POS)]
    lavori += [('catena', d, i) for d in DOSI if d != GAMMA for i in range(SEMI_POS)]
    n_coppie_margine = g0.coppie['conti'][MK.GRUPPI[0]]['coppie_efficaci']
    fai_B = (not saltaB) and n_coppie_margine >= MK.MIN_COPPIE_MARGINE and len(g0.tok) > 0
    if fai_B:
        lavori += [('mondoB', 'nessuno', 0.0, i) for i in range(MONDI_B)]
        lavori += [('mondoB', 'alterna', DELTA, i) for i in range(MONDI_B)]
        lavori += [('mondoB', 'ripete', DELTA, i) for i in range(MONDI_B)]
        lavori += [('mondoB', 'alterna', d, i) for d in DOSI_B for i in range(MONDI_B_DOSE)]
    ctx = multiprocessing.get_context('spawn')
    if processi > 1:
        with ProcessPoolExecutor(processi, mp_context=ctx, initializer=_inizializza, initargs=(pars,)) as ex:
            ris = list(ex.map(lavoro, lavori, chunksize=2))
    else:
        _inizializza(pars)
        ris = [lavoro(a) for a in lavori]
    mod = [r for r, a in zip(ris, lavori) if a[0] == 'modello']
    neg = [r for r in mod if r['i'] < FINTI_NEG]
    pos = [r for r, a in zip(ris, lavori) if a[0] == 'catena' and a[1] == GAMMA]
    A = OrderedDict()
    zs = np.array([r['arco']['z_struttura'] for r in neg])
    za = np.array([r['arco']['z_asimmetria'] for r in neg])
    zv_a = np.array([r['vecchio']['z_asimmetria'] for r in neg])
    zv_s = np.array([r['vecchio']['z_struttura'] for r in neg])
    A['modello'] = OrderedDict([('a', m0.a), ('S_vista', m0.S_vista), ('S_attesa_dal_modello', m0.S_attesa), ('gamma_positivo', GAMMA)])
    A['negativo'] = OrderedDict([('colonne', len(neg)),
                                 ('asimmetria_arco_sotto_3', int((np.abs(za) < 3).sum())), ('z_asimmetria_arco_media', float(za.mean())),
                                 ('struttura_arco_sotto_3', int((np.abs(zs) < 3).sum())), ('z_struttura_arco_media', float(zs.mean())),
                                 ('z_struttura_arco_p95', float(np.percentile(zs, 95))),
                                 ('asimmetria_vecchio_sopra_4', int((zv_a > 4).sum())), ('z_asimmetria_vecchio_media', float(zv_a.mean())),
                                 ('struttura_vecchio_sopra_4', int((zv_s > 4).sum()))])
    zp = np.array([r['arco']['z_asimmetria'] for r in pos])
    zpv = np.array([r['vecchio']['z_asimmetria'] for r in pos])
    A['positivo'] = OrderedDict([('colonne', len(pos)), ('asimmetria_arco_almeno_5', int((zp >= 5).sum())), ('z_asimmetria_arco_media', float(zp.mean())),
                                 ('z_asimmetria_vecchio_media', float(zpv.mean()))])
    dosi = OrderedDict()
    for d in DOSI:
        rr = [r for r, a in zip(ris, lavori) if a[0] == 'catena' and a[1] == d]
        z = np.array([r['arco']['z_asimmetria'] for r in rr])
        zv = np.array([r['vecchio']['z_asimmetria'] for r in rr])
        dosi['%.2f' % d] = OrderedDict([('almeno_5', int((z >= 5).sum())), ('z_arco_medio', float(z.mean())), ('z_vecchio_medio', float(zv.mean()))])
    A['dosi'] = dosi
    allz = np.array([[r['vecchio']['z_struttura'], r['vecchio']['z_asimmetria']] for r in mod])
    A['finti_vecchio'] = OrderedDict([('colonne', len(mod)), ('z_struttura_media', float(allz[:, 0].mean())), ('z_asimmetria_media', float(allz[:, 1].mean())),
                                      ('osservato_medio', [float(np.mean([r['osservato'][k] for r in mod])) for k in (0, 1)]),
                                      ('nullo_vecchio_medio', [float(np.mean([r['vecchio']['nullo'][k] for r in mod])) for k in (0, 1)])])
    cancello = OrderedDict()
    cancello['A_negativo'] = A['negativo']['asimmetria_arco_sotto_3'] >= 19
    cancello['A_positivo'] = A['positivo']['asimmetria_arco_almeno_5'] >= 9
    out = OrderedDict([('A', A), ('celle', MA.conteggi_celle(u0)), ('coppie_B', g0.coppie['conti'])])
    if fai_B:
        B = OrderedDict()
        for nome in ('nessuno', 'alterna', 'ripete'):
            rr = [r for r in ris if r.get('mondo') == nome and r['delta'] in (0.0, DELTA)]
            B[nome] = OrderedDict([('mondi', len(rr)), ('alterna_margine', int(sum(r['alterna_margine'] for r in rr))),
                                   ('K_prime_medio', float(np.mean([r['K_prime'] for r in rr]))), ('K_seconde_medio', float(np.mean([r['K_seconde'] for r in rr]))),
                                   ('esiti', OrderedDict((e, sum(1 for r in rr if r['esito'].startswith(e))) for e in ('alterna', 'come il resto', 'incerto', 'poche')))])
        B['dosi'] = OrderedDict()
        for d in DOSI_B:
            rr = [r for r in ris if r.get('mondo') == 'alterna' and r['delta'] == d]
            B['dosi']['%.2f' % d] = OrderedDict([('mondi', len(rr)), ('alterna_margine', int(sum(r['alterna_margine'] for r in rr))),
                                                 ('K_prime_medio', float(np.mean([r['K_prime'] for r in rr])))])
        out['B'] = B
        cancello['B_positivo'] = B['alterna']['alterna_margine'] >= int(np.ceil(0.9 * MONDI_B))
        cancello['B_negativo'] = B['nessuno']['alterna_margine'] <= 1 and B['ripete']['alterna_margine'] <= 1
    else:
        out['B'] = 'non fatta: coppie sul margine %d (meno di %d) o nessun gettone' % (n_coppie_margine, MK.MIN_COPPIE_MARGINE)
        cancello['B_positivo'] = cancello['B_negativo'] = None
    out['cancello'] = cancello
    out['soglia_struttura'] = float(max(3.0, A['negativo']['z_struttura_arco_p95']))
    out['z_vecchio_dei_finti'] = A['finti_vecchio']
    return out
