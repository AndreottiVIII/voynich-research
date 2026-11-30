# -*- coding: utf-8 -*-
"""Esperimento IA47 (ia47): le "forme nuove" del Voynich sono una popolazione a parte o la coda della stessa catena di segni?

Mandato R2 della rilettura di Fable del 30/11/2026 (RILETTURA_FABLE/MANDATO_R2.md, QUADRO.md 5.2 e 4.2). Si prende il Voynich (ZL; Takahashi come
replica), lo si fa riscrivere 5 volte dalla sua catena di segni di ordine 2 (riga per riga, stessa struttura di pagine e righe) e sulle parole che
compaiono una volta sola si misurano, nel vero e nelle riscritture, le proprieta' (a)-(g) del mandato: coppie di segni da confine di parola, segni
rari, errori, parole attaccate (due definizioni), bordi della riga, quantita', dispersione fra bifogli. Regola per ogni misura: z = (vero - media
delle riscritture) / radice(varianza fra riscritture + errore del vero^2); "rifatta" |z| <= 2; "non rifatta" |z| >= 4 e scarto >= 20% del vero.
Controlli: positivo 1 (300 coppie di parole unite), positivo 2 (segni rari piantati nel 5% delle uniche), positivo 3 (la dispersione fra bifogli
non deve essere rifatta), negativo (riscrittura contro riscrittura), metro (valori del vero contro le voci del quaderno). Colonne descrittive:
24 libri v21, libri a sorgenti di ia27, libri M1 di ia20 (T = 1,0) e ia25 (T = 0,9).

L'errore del vero e di ogni riscrittura e' un jackknife per gruppi di bifogli (N_FOLD47 parti): ricampionando con ripetizione le parole uniche
verrebbero contate due volte e smetterebbero di essere uniche.

    nohup bash strumenti/coda.sh ia47 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia47" > /dev/null 2>&1 &

Variabili: PROCESSI (non cambia i risultati), RIPRENDI=1 (riprende i lavori gia' fatti), TESTO47=prova (solo prove di codice: il vero e' un libro v21,
niente Voynich, niente replica; scrive in dati/cache/ia47_prove), CACHE47, USCITA47, N_FOLD47, N_RISC47, N_PERM47, N_ATT47, QUOTA_RARI47,
REPLICA47 (0 = niente Takahashi), LIBRI47 (gruppi di libri finti separati da virgola, vuoto = nessuno), N_LIBRI47 (massimo per gruppo),
LIBRO_PROVA47 (nome del libro v21 usato come vero in prova).

Preregistrazione: preregistrazioni/ia47.md. Scrive risultati/ia47_forme_nuove_catena.json e .md (solo numeri: nessuna parola della trascrizione).
"""
import json
import math
import os
import sys
import time
from collections import OrderedDict
from multiprocessing import get_context

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
sys.path.insert(0, QUI)
import forme_dati as FD         # noqa: E402
import forme_misure as FM       # noqa: E402
import forme_controlli as FC    # noqa: E402

NOME = 'ia47_forme_nuove_catena'
PROVA = os.environ.get('TESTO47') == 'prova'
CACHE = os.environ.get('CACHE47', os.path.join(RADICE, 'dati', 'cache', 'ia47_prove' if PROVA else 'ia47'))
USCITA = os.environ.get('USCITA47', CACHE if PROVA else os.path.join(RADICE, 'risultati'))
PROCESSI = max(1, int(os.environ.get('PROCESSI', 4)))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
N_FOLD = int(os.environ.get('N_FOLD47', 40))
N_RISC = int(os.environ.get('N_RISC47', 5))
N_PERM = int(os.environ.get('N_PERM47', 500))
DOSI_ATT = tuple(int(x) for x in os.environ.get('N_ATT47', '300,1000,2000').split(','))        # coppie di parole unite (la prima e' la dose del mandato)
DOSI_RARI = tuple(float(x) for x in os.environ.get('QUOTA_RARI47', '0.05,0.10,0.20').split(','))  # quota di uniche con un segno raro piantato (la prima e' quella del mandato)
REPLICA = os.environ.get('REPLICA47', '0' if PROVA else '1') == '1'
LIBRI = [g for g in os.environ.get('LIBRI47', ','.join(FD.GRUPPI_LIBRI)).split(',') if g]
N_LIBRI = int(os.environ.get('N_LIBRI47', 0)) or None
LIBRO_PROVA = os.environ.get('LIBRO_PROVA47', 'v21_a13')
SEME_PIEGHE, SEME_RISC, SEME_ATT, SEME_RARI = 4747, 47000, 47101, 47102

# le misure che entrano nel verdetto, per lettera del mandato; le altre si riportano e basta
PRINCIPALI = OrderedDict([
    ('a', ('a_nuove',)),
    ('b', ('b_quota_segni', 'b_uniche_con_raro')),
    ('c', ('c_errori',)),
    ('d', ('d1_nuove', 'd2_uniche')),
    ('e', ('e_prima', 'e_ultima', 'e_togli_primo', 'e_togli_ultimo')),
    ('f', ('f_uniche_100', 'f_nuove_100')),
    ('g', ('g_rapporto_errori', 'g_rapporto_nuove'))])
EXTRA_D = ('d4_nuove', 'd5_viste')      # misure (d) aggiunte dopo le prove sui libri finti (vedi preregistrazione); non entrano nella lettura della lettera
PREVISIONE = OrderedDict([('a', 'in parte'), ('b', 'non rifatta'), ('c', 'rifatta'), ('d', 'rifatta'), ('e', 'rifatta'), ('f', 'rifatta'), ('g', 'non rifatta')])

# valori delle voci del quaderno (tolleranza 1% relativo): (misura, valore, voce)
METRO = (('a_nuove', 0.345, 'e363: forme nuove con giuntura 34,5%'), ('a_comuni', 0.073, 'e363: comuni 7,3%'),
         ('d1_nuove', 0.487, 'e361: forme nuove attaccate 48,7%'), ('d1_comuni', 0.762, 'e361: comuni 76,2%'),
         ('e_prima', 0.215, 'e365: forme nuove in prima posizione 21,5%'), ('e_ultima', 0.203, 'e365: in ultima 20,3%'),
         ('g_rapporto_errori', 1.05, 'e357: errori 1,05'), ('g_rapporto_nuove', 4.04, 'e357: forme nuove 4,04'),
         ('d2_uniche', 0.81, 'e407: uniche che si leggono come due parole unite 81%'), ('d3_coppie', 0.088, 'e407: coppie la cui unione e\' attestata 8,8%'),
         ('n_nuove363', 3371, 'e363: 3.371 forme nuove'), ('n_nuove361', 3090, 'e361: 3.090 forme nuove (>= 5 segni)'),
         ('n_uniche', 4776, 'e403: 4.776 parole uniche'), ('d5_viste', 0.162, 'e361: parti attaccate viste altrove come coppia 16,2%'),
         ('d5_fondo', 0.089, 'e361: fondo con le parti accoppiate a caso 8,9% (stima a 200 estrazioni: tolleranza 3%)'))
TOLLERANZA_METRO = {'d5_fondo': 0.03}


# ---------------------------------------------------------------- lavori (eseguiti nei processi)
_CTX = {}


def contesto(testo):
    if testo in _CTX:
        return _CTX[testo]
    if testo == 'prova':
        nome, percorso, lettore = [x for x in FD.elenco_libri('v21') if x[0] == LIBRO_PROVA][0]
        libro = lettore(percorso)
    else:
        libro = FD.libro_trascrizione(testo)
    meta = FD.meta_pagine()
    c = {'libro': libro, 'meta': meta, 'rari': FM.segni_rari(libro), 'tab': FC.catena(libro), 'libri': {},
         'pieghe': FC.assegna_pieghe(libro, meta, N_FOLD, SEME_PIEGHE)}
    _CTX[testo] = c
    return c


def libro_di(testo, cosa):
    c = contesto(testo)
    if cosa not in c['libri']:
        if cosa == 'vero':
            c['libri'][cosa] = c['libro']
        elif cosa[0] == 'r':
            c['libri'][cosa] = FC.riscrivi(c['libro'], c['tab'], SEME_RISC + int(cosa[1:]))
        elif cosa.startswith('p1:'):
            c['libri'][cosa] = FC.pianta_attaccate(libro_di(testo, 'r0'), int(cosa[3:]), SEME_ATT)[0]
        elif cosa.startswith('p2:'):
            c['libri'][cosa] = FC.pianta_rari(libro_di(testo, 'r0'), c['rari'], float(cosa[3:]), SEME_RARI)[0]
        else:
            raise ValueError(cosa)
    return c['libri'][cosa]


def lavoro(args):
    """args = ('mis', testo, cosa, piega) con piega -1 = libro intero; oppure ('libro', testo_riferimento, nome)."""
    t0 = time.time()
    if args[0] == 'mis':
        _, testo, cosa, piega = args
        c = contesto(testo)
        libro = libro_di(testo, cosa)
        if piega >= 0:
            libro = FC.sotto_libro(libro, c['pieghe'], piega)
        val = FM.misure_libro(libro, c['meta'], c['rari'], N_PERM)
    else:
        _, testo, nome = args
        c = contesto(testo)
        gruppo = nome.rsplit('@', 1)[0]
        _, percorso, lettore = [x for x in FD.elenco_libri(gruppo, N_LIBRI) if x[0] == nome.split('@')[1]][0]
        val = FM.misure_libro(lettore(percorso), c['meta'], c['rari'], N_PERM)
    val['secondi'] = round(time.time() - t0, 2)
    return list(args), val


def elenco_lavori(testo_vero):
    """I lavori della corsa; il primo testo e' il vero principale (ZL, o 'prova')."""
    lav = []
    testi = [(testo_vero, True)] + ([('IT', False)] if (REPLICA and not PROVA) else [])
    for testo, completo in testi:
        cose = ['vero'] + ['r%d' % i for i in range(N_RISC)] + (['p1:%d' % d for d in DOSI_ATT] + ['p2:%g' % q for q in DOSI_RARI] if completo else [])
        for cosa in cose:
            for piega in [-1] + list(range(N_FOLD)):
                lav.append(('mis', testo, cosa, piega))
        if completo:
            for g in LIBRI:
                for nome, _, _ in FD.elenco_libri(g, N_LIBRI):
                    lav.append(('libro', testo, '%s@%s' % (g, nome)))
    return lav


# ---------------------------------------------------------------- lettura dei risultati
def riepilogo(testo, ris, con_controlli):
    """Tabelle del vero contro le riscritture e controlli (da `ris`: {tuple(args): valori})."""
    R = lambda cosa, p: ris[('mis', testo, cosa, p)]
    nomi = list(FM.NOMI)
    cos = ['vero'] + ['r%d' % i for i in range(N_RISC)] + (['p1:%d' % d for d in DOSI_ATT] + ['p2:%g' % q for q in DOSI_RARI] if con_controlli else [])
    pieno = {c: R(c, -1) for c in cos}
    err = {c: {k: FC.errore_jackknife([R(c, f)[k] for f in range(N_FOLD)]) for k in nomi + list(FM.CONTEGGI)} for c in cos}
    risc = ['r%d' % i for i in range(N_RISC)]
    stat = {k: FC.media_var([pieno[c][k] for c in risc]) for k in nomi}
    tab = OrderedDict()
    for k in nomi:
        z, sc, et = FC.verdetto(pieno['vero'][k], stat[k][0], stat[k][1], err['vero'][k])
        tab[k] = OrderedDict([('vero', pieno['vero'][k]), ('errore_vero', err['vero'][k]), ('riscritture_media', stat[k][0]),
                              ('riscritture_sd', math.sqrt(stat[k][1])), ('riscritture', [pieno[c][k] for c in risc]), ('z', z), ('scarto', sc), ('verdetto', et)])
    out = OrderedDict([('misure', tab), ('conteggi_vero', OrderedDict((k, pieno['vero'][k]) for k in FM.CONTEGGI)),
                       ('conteggi_riscritture_media', OrderedDict((k, sum(pieno[c][k] for c in risc) / len(risc)) for k in FM.CONTEGGI))])
    # lettera per lettera
    lettere = OrderedDict()
    for L, ks in PRINCIPALI.items():
        v = [tab[k]['verdetto'] for k in ks]
        et = v[0] if len(set(v)) == 1 else 'mista'
        lettere[L] = OrderedDict([('misure', list(ks)), ('verdetti', v), ('lettura', et), ('previsione_Fable', PREVISIONE[L])])
    out['lettere'] = lettere
    # controllo del metro
    metro = []
    for k, atteso_, voce in METRO:
        x = pieno['vero'][k]
        rel = abs(x - atteso_) / abs(atteso_)
        metro.append(OrderedDict([('misura', k), ('voce', voce), ('valore_voce', atteso_), ('ricalcolato', x), ('scarto_relativo', rel), ('entro_1pc', rel <= TOLLERANZA_METRO.get(k, 0.01))]))
    out['metro'] = metro
    if con_controlli:
        out['controlli'] = controlli(pieno, err, stat, risc, nomi, tab)
        out['lettura_complessiva'] = lettura_complessiva(lettere, out['controlli'], tab)
    return out


def lettura_complessiva(lettere, ctl, tab):
    """La lettura scritta prima (preregistrazione): vale solo se passano i controlli di potenza (positivo 3, negativo) e, per (a) e (b), il cancello di dose.
    Ritorna un dizionario con i cancelli e una delle etichette: 'coda della catena', 'qualcosa in piu', 'misto', 'non si legge'."""
    cancelli = OrderedDict([('positivo3', ctl['positivo3_dispersione']['passato']), ('negativo', ctl['negativo']['passato']),
                            ('cancello_a', ctl['positivo1_attaccate']['passato_cancello_a']), ('cancello_b', ctl['positivo2_segni_rari']['passato_cancello_b'])])
    tutti = {k: v['verdetto'] for k, v in tab.items()}
    no_a = [k for k in PRINCIPALI['a'] if tutti[k] == 'non rifatta']
    no_b = [k for k in PRINCIPALI['b'] if tutti[k] == 'non rifatta']
    altre_non = [k for L in 'cdef' for k in PRINCIPALI[L] if tutti[k] == 'non rifatta']
    if not (cancelli['positivo3'] and cancelli['negativo']):
        et = 'non si legge'
    elif no_a and cancelli['cancello_a'] or no_b and cancelli['cancello_b']:
        et = 'qualcosa in piu'
    elif all(tutti[k] == 'rifatta' for k in PRINCIPALI['a'] + PRINCIPALI['b']) and cancelli['cancello_a'] and cancelli['cancello_b'] and not altre_non:
        et = 'coda della catena'
    else:
        et = 'misto'
    return OrderedDict([('cancelli', cancelli), ('a_non_rifatta', no_a), ('b_non_rifatta', no_b), ('c_f_non_rifatte', altre_non), ('etichetta', et)])


# cancello di lettura (scritto prima, vedi preregistrazione): la misura di una lettera si legge solo se il controllo positivo la vede (non rifatta)
# a una dose non oltre queste; altrimenti il verdetto "rifatta" vale solo come "nessuna differenza visibile alla dose minima che il controllo vede"
CANCELLO_ATT, CANCELLO_RARI = 2000, 0.20
MISURE_D = ('d1_nuove', 'd2_uniche', 'd4_nuove', 'd5_viste')
SALITA_MIN = 0.05


def dose_equivalente(vero, base, curva):
    """Dose alla quale la misura piantata raggiunge il valore del vero (interpolazione lineare fra le dosi); None se fuori dalla curva."""
    pts = [(0.0, base)] + sorted(curva)
    if not (min(v for _, v in pts) <= vero <= max(v for _, v in pts)):
        return None
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if (v0 <= vero <= v1 or v1 <= vero <= v0) and v1 != v0:
            return d0 + (vero - v0) * (d1 - d0) / (v1 - v0)
    return None


def controlli(pieno, err, stat, risc, nomi, tab):
    ctl = OrderedDict()
    r0 = pieno['r0']
    p1 = OrderedDict()
    for d in DOSI_ATT:
        c = 'p1:%d' % d
        righe = OrderedDict()
        for k in nomi:
            z, sc, et = FC.verdetto(pieno[c][k], stat[k][0], stat[k][1], err[c][k])
            righe[k] = OrderedDict([('piantato', pieno[c][k]), ('non_toccata_r0', r0[k]), ('salita', pieno[c][k] - r0[k]), ('z', z), ('verdetto', et)])
        vista = lambda k: righe[k]['salita'] >= SALITA_MIN and righe[k]['verdetto'] == 'non rifatta'
        p1[str(d)] = OrderedDict([('a_nuove_vista', vista('a_nuove')), ('misure_d_viste', [k for k in MISURE_D if vista(k)]), ('misure', righe)])
    dose_a = next((d for d in DOSI_ATT if p1[str(d)]['a_nuove_vista']), None)
    ctl['positivo1_attaccate'] = OrderedDict([
        ('dosi', list(DOSI_ATT)), ('per_dose', p1), ('dose_minima_vista_a', dose_a),
        ('passato_dose_mandato', all(k in p1[str(DOSI_ATT[0])]['misure_d_viste'] for k in ('d1_nuove', 'd2_uniche')) and p1[str(DOSI_ATT[0])]['a_nuove_vista']),
        ('dose_minima_vista_d', OrderedDict((k, next((d for d in DOSI_ATT if k in p1[str(d)]['misure_d_viste']), None)) for k in MISURE_D)),
        ('passato_cancello_a', dose_a is not None and dose_a <= CANCELLO_ATT),
        ('curva_a_nuove', [(d, pieno['p1:%d' % d]['a_nuove']) for d in DOSI_ATT]),
        ('dose_equivalente_del_vero_a', dose_equivalente(pieno['vero']['a_nuove'], stat['a_nuove'][0], [(d, pieno['p1:%d' % d]['a_nuove']) for d in DOSI_ATT]))])
    p2 = OrderedDict()
    for q in DOSI_RARI:
        c = 'p2:%g' % q
        righe = OrderedDict()
        for k in nomi:
            z, sc, et = FC.verdetto(pieno[c][k], stat[k][0], stat[k][1], err[c][k])
            righe[k] = OrderedDict([('piantato', pieno[c][k]), ('non_toccata_r0', r0[k]), ('salita', pieno[c][k] - r0[k]), ('z', z), ('verdetto', et)])
        p2['%g' % q] = OrderedDict([('viste', [k for k in ('b_quota_segni', 'b_uniche_con_raro') if righe[k]['verdetto'] == 'non rifatta' and righe[k]['salita'] > 0]), ('misure', righe)])
    dose_b = next((q for q in DOSI_RARI if len(p2['%g' % q]['viste']) == 2), None)
    ctl['positivo2_segni_rari'] = OrderedDict([
        ('dosi', list(DOSI_RARI)), ('per_dose', p2), ('dose_minima_vista_b', dose_b),
        ('passato_dose_mandato', len(p2['%g' % DOSI_RARI[0]]['viste']) == 2), ('passato_cancello_b', dose_b is not None and dose_b <= CANCELLO_RARI),
        ('curva_b_uniche_con_raro', [(q, pieno['p2:%g' % q]['b_uniche_con_raro']) for q in DOSI_RARI]),
        ('dose_equivalente_del_vero_b', dose_equivalente(pieno['vero']['b_uniche_con_raro'], stat['b_uniche_con_raro'][0], [(q, pieno['p2:%g' % q]['b_uniche_con_raro']) for q in DOSI_RARI]))])
    g_ris = {k: [pieno[c][k] for c in risc] for k in ('g_rapporto_errori', 'g_rapporto_nuove', 'g_rapporto_uniche')}
    medie = {k: sum(v) / len(v) for k, v in g_ris.items()}
    ok3 = tab['g_rapporto_nuove']['verdetto'] != 'rifatta' and 0.7 <= medie['g_rapporto_nuove'] <= 1.4
    ctl['positivo3_dispersione'] = OrderedDict([('rapporti_riscritture_media', medie), ('rapporti_vero', OrderedDict((k, pieno['vero'][k]) for k in g_ris)),
                                                ('verdetto_vero', OrderedDict((k, tab[k]['verdetto']) for k in g_ris)), ('passato', ok3)])
    # negativo: riscrittura contro riscrittura, tutte le coppie ordinate (riferimento: l'altra riscrittura, varianza = quella delle 5)
    celle = []
    for i in risc:
        for j in risc:
            if i == j:
                continue
            for k in nomi:
                if pieno[i][k] != pieno[i][k] or pieno[j][k] != pieno[j][k]:
                    continue
                z, sc, et = FC.verdetto(pieno[i][k], pieno[j][k], stat[k][1], err[i][k])
                celle.append((i, j, k, z, et))
    non = [c for c in celle if c[4] == 'non rifatta']
    per_misura = OrderedDict((k, sum(c[4] == 'non rifatta' for c in celle if c[2] == k)) for k in nomi)
    # variante: una contro la media delle altre quattro (come la regola vera)
    celle_l = []
    for i in risc:
        altri = [j for j in risc if j != i]
        for k in nomi:
            if pieno[i][k] != pieno[i][k]:
                continue
            m, v = FC.media_var([pieno[j][k] for j in altri])
            celle_l.append((i, k, FC.verdetto(pieno[i][k], m, v, err[i][k])[2]))
    n_l = sum(c[2] == 'non rifatta' for c in celle_l)
    ctl['negativo'] = OrderedDict([('caselle_coppie', len(celle)), ('non_rifatta_coppie', len(non)), ('quota_coppie', len(non) / max(len(celle), 1)),
                                   ('non_rifatta_per_misura', per_misura), ('caselle_una_contro_quattro', len(celle_l)),
                                   ('non_rifatta_una_contro_quattro', n_l), ('quota_una_contro_quattro', n_l / max(len(celle_l), 1)),
                                   ('passato', len(non) / max(len(celle), 1) <= 0.05)])
    return ctl


def libri_descrittivi(ris, testo):
    """Per gruppo di libri finti: media (min-max) delle misure principali."""
    out = OrderedDict()
    per_gruppo = OrderedDict()
    for a, v in ris.items():
        if a[0] == 'libro' and a[1] == testo:
            g, nome = a[2].split('@')
            per_gruppo.setdefault(g, OrderedDict())[nome] = v
    for g, libri in per_gruppo.items():
        voci = OrderedDict()
        for k in FM.NOMI:
            xs = [v[k] for v in libri.values() if v[k] == v[k]]
            if xs:
                voci[k] = OrderedDict([('media', sum(xs) / len(xs)), ('min', min(xs)), ('max', max(xs))])
        out[g] = OrderedDict([('libri', len(libri)), ('misure', voci), ('per_libro', libri)])
    return out


# ---------------------------------------------------------------- scrittura
def fmt(x):
    if isinstance(x, float) and x != x:
        return 'n.d.'
    return '%.3f' % x


def scrivi_md(o, percorso):
    md = ['# ia47 — Le forme nuove sono una popolazione a parte o la coda della stessa catena di segni?', '',
          'Mandato R2 (rilettura di Fable, 30/11/2026). Preregistrazione: `preregistrazioni/ia47.md`. Vero = Voynich ZL (sulle parole che compaiono una volta sola); '
          'riscritture = %d, scritte dalla catena di segni di ordine 2 addestrata sul vero, stessa struttura di righe; errore del vero = jackknife per gruppi di bifogli '
          '(%d parti). z = (vero − media riscritture) / √(varianza fra riscritture + errore²); rifatta |z| ≤ 2; non rifatta |z| ≥ 4 e scarto ≥ 20%% del vero. Solo numeri.' % (N_RISC, N_FOLD), '']
    for testo in o['testi']:
        t = o['testi'][testo]
        md += ['## %s' % ('Voynich ZL' if testo == 'ZL' else ('Replica Takahashi (IT)' if testo == 'IT' else 'PROVA (libro finto come vero)')), '']
        c = t['conteggi_vero']
        md += ['Parole %d, tipi %d, uniche %d (errori %d); forme nuove %d (≥ 3 segni) e %d (≥ 5 segni); bifogli per (g): %d.' % (
            c['n_parole'], c['n_tipi'], c['n_uniche'], c['n_errori'], c['n_nuove363'], c['n_nuove361'], c['n_bifogli_g']), '',
            '| misura | vero | errore | riscritture (media ± sd) | z | verdetto |', '|---|---|---|---|---|---|']
        for L, ks in PRINCIPALI.items():
            for k in ks + (EXTRA_D if L == 'd' else ()):
                x = t['misure'][k]
                md.append('| (%s) %s | %s | %s | %s ± %s | %.1f | **%s** |' % (L, k, fmt(x['vero']), fmt(x['errore_vero']), fmt(x['riscritture_media']), fmt(x['riscritture_sd']), x['z'], x['verdetto']))
        if 'lettura_complessiva' in t:
            lc = t['lettura_complessiva']
            md += ['', 'Lettura complessiva (regola scritta prima): **%s**. Cancelli: %s. (a) non rifatta: %s; (b) non rifatta: %s; (c)-(f) non rifatte: %s.' % (
                lc['etichetta'], ', '.join('%s %s' % (a, 'sì' if b else 'NO') for a, b in lc['cancelli'].items()), lc['a_non_rifatta'] or '–', lc['b_non_rifatta'] or '–', lc['c_f_non_rifatte'] or '–')]
        md += ['', '| lettera | lettura | prevista da Fable |', '|---|---|---|']
        md += ['| (%s) | %s | %s |' % (L, x['lettura'], x['previsione_Fable']) for L, x in t['lettere'].items()]
        md += ['', 'Altre misure (stesso metro):', '', '| misura | vero | riscritture | z | verdetto |', '|---|---|---|---|---|']
        princ = {k for ks in PRINCIPALI.values() for k in ks} | set(EXTRA_D)
        for k, x in t['misure'].items():
            if k not in princ:
                md.append('| %s | %s | %s | %.1f | %s |' % (k, fmt(x['vero']), fmt(x['riscritture_media']), x['z'], x['verdetto']))
        if testo == 'ZL':
            md += ['', 'Controllo del metro (valori del vero ricalcolati contro le voci, tolleranza 1%%)%s:' % (' — in PROVA il vero è un libro finto: il confronto non ha senso' if testo == 'prova' else ''), '', '| voce | voce | ricalcolato | scarto | entro 1% |', '|---|---|---|---|---|']
            md += ['| %s | %s | %s | %.1f%% | %s |' % (m['misura'], m['valore_voce'], fmt(m['ricalcolato']), 100 * m['scarto_relativo'], 'sì' if m['entro_1pc'] else 'NO') for m in t['metro']]
        if 'controlli' in t:
            k = t['controlli']
            p1, p2 = k['positivo1_attaccate'], k['positivo2_segni_rari']
            md += ['', 'Controlli:', '', 'Positivo 1 (parole unite piantate in una riscrittura; salita rispetto alla riscrittura non toccata, verdetto contro le 5 riscritture):', '',
                   '| coppie unite | ' + ' | '.join('%s: salita (verdetto)' % m for m in ('a_nuove',) + MISURE_D) + ' |', '|---|' + '---|' * (1 + len(MISURE_D))]
            for d, x in p1['per_dose'].items():
                md.append('| %s | ' % d + ' | '.join('%+.3f (%s)' % (x['misure'][m]['salita'], x['misure'][m]['verdetto']) for m in ('a_nuove',) + MISURE_D) + ' |')
            md += ['', 'Dose minima che il controllo vede: (a) %s; (d) %s. Alla dose del mandato (%d): %s. Cancello (a ≤ %d): %s. Dose equivalente del vero per (a): %s.' % (
                p1['dose_minima_vista_a'], dict(p1['dose_minima_vista_d']), DOSI_ATT[0], 'PASSATO' if p1['passato_dose_mandato'] else 'NON passato', CANCELLO_ATT,
                'PASSATO' if p1['passato_cancello_a'] else 'NON passato', ('%.0f coppie' % p1['dose_equivalente_del_vero_a']) if p1['dose_equivalente_del_vero_a'] is not None else 'fuori dalla curva'),
                '', 'Positivo 2 (un segno raro piantato in una quota delle uniche):', '', '| quota | b_quota_segni: salita (verdetto) | b_uniche_con_raro: salita (verdetto) |', '|---|---|---|']
            for q, x in p2['per_dose'].items():
                md.append('| %s | ' % q + ' | '.join('%+.3f (%s)' % (x['misure'][m]['salita'], x['misure'][m]['verdetto']) for m in ('b_quota_segni', 'b_uniche_con_raro')) + ' |')
            md += ['', 'Dose minima che il controllo vede: %s. Alla dose del mandato (%g): %s. Cancello (≤ %g): %s. Dose equivalente del vero per (b): %s.' % (
                p2['dose_minima_vista_b'], DOSI_RARI[0], 'PASSATO' if p2['passato_dose_mandato'] else 'NON passato', CANCELLO_RARI, 'PASSATO' if p2['passato_cancello_b'] else 'NON passato',
                ('%.3f' % p2['dose_equivalente_del_vero_b']) if p2['dose_equivalente_del_vero_b'] is not None else 'fuori dalla curva'),
                '', '- positivo 3 (dispersione fra bifogli non rifatta): %s; rapporti nelle riscritture %s, nel vero %s' % (
                    'PASSATO' if k['positivo3_dispersione']['passato'] else 'NON passato',
                    {a: round(b, 2) for a, b in k['positivo3_dispersione']['rapporti_riscritture_media'].items()},
                    {a: round(b, 2) for a, b in k['positivo3_dispersione']['rapporti_vero'].items()}),
                '- negativo (riscrittura contro riscrittura): %d caselle non rifatte su %d (%.1f%%; soglia 5%%): %s; una contro le altre quattro: %.1f%%' % (
                    k['negativo']['non_rifatta_coppie'], k['negativo']['caselle_coppie'], 100 * k['negativo']['quota_coppie'],
                    'PASSATO' if k['negativo']['passato'] else 'NON passato', 100 * k['negativo']['quota_una_contro_quattro'])]
        md.append('')
    if o.get('libri'):
        md += ['## Libri finti (colonne descrittive: media e intervallo delle misure principali)', '']
        princ = [k for ks in PRINCIPALI.values() for k in ks]
        md += ['| gruppo | libri | ' + ' | '.join(princ) + ' |', '|---|---|' + '---|' * len(princ)]
        vero = o['testi'][next(iter(o['testi']))]['misure']
        md.append('| vero | – | ' + ' | '.join(fmt(vero[k]['vero']) for k in princ) + ' |')
        md.append('| riscritture | %d | ' % N_RISC + ' | '.join(fmt(vero[k]['riscritture_media']) for k in princ) + ' |')
        for g, x in o['libri'].items():
            md.append('| %s | %d | ' % (g, x['libri']) + ' | '.join('%s (%s–%s)' % (fmt(x['misure'][k]['media']), fmt(x['misure'][k]['min']), fmt(x['misure'][k]['max'])) for k in princ) + ' |')
    open(percorso, 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def main():
    t0 = time.time()
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(USCITA, exist_ok=True)
    testo_vero = 'prova' if PROVA else 'ZL'
    if PROVA:
        print('PROVA DI CODICE: il vero e\' il libro %s, niente Voynich; uscite in %s' % (LIBRO_PROVA, USCITA), flush=True)
    lavori = elenco_lavori(testo_vero)
    giornale = os.path.join(CACHE, 'lavori.jsonl')
    ris = {}
    if RIPRENDI and os.path.exists(giornale):
        for l in open(giornale, encoding='utf-8'):
            a, v = json.loads(l)
            ris[tuple(a)] = v
    elif os.path.exists(giornale):
        os.remove(giornale)
    da_fare = [a for a in lavori if a not in ris]
    print('lavori %d, da fare %d, processi %d' % (len(lavori), len(da_fare), PROCESSI), flush=True)
    if da_fare:
        with get_context('spawn').Pool(PROCESSI) as pool, open(giornale, 'a', encoding='utf-8') as g:
            for k, (a, v) in enumerate(pool.imap_unordered(lavoro, da_fare, chunksize=1), 1):
                ris[tuple(a)] = v
                g.write(json.dumps([a, v], ensure_ascii=False) + '\n')
                g.flush()
                if k % 20 == 0 or k == len(da_fare):
                    print('%d/%d lavori, %.0f s' % (k, len(da_fare), time.time() - t0), flush=True)
    o = OrderedDict([('testi', OrderedDict()), ('impostazioni', OrderedDict([('N_FOLD', N_FOLD), ('N_RISC', N_RISC), ('N_PERM', N_PERM), ('DOSI_ATT', list(DOSI_ATT)), ('DOSI_RARI', list(DOSI_RARI)),
                                                                                 ('soglia_segno_raro', FM.SOGLIA_RARO), ('prova', PROVA)]))])
    for testo, completo in [(testo_vero, True)] + ([('IT', False)] if (REPLICA and not PROVA) else []):
        o['testi'][testo] = riepilogo(testo, ris, completo)
        o['testi'][testo]['segni_rari'] = sorted(contesto(testo)['rari'])
        o['testi'][testo]['metro_tutto_entro_1pc'] = all(m['entro_1pc'] for m in o['testi'][testo]['metro'])
    o['libri'] = libri_descrittivi(ris, testo_vero)
    o['durata_secondi'] = round(time.time() - t0, 1)
    with open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    scrivi_md(o, os.path.join(USCITA, NOME + '.md'))
    print('fatto in %.0f s; uscite in %s' % (time.time() - t0, USCITA), flush=True)


if __name__ == '__main__':
    main()
