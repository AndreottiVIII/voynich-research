# -*- coding: utf-8 -*-
"""Esperimento IA50 (ia50): il legame fra somiglianza dei disegni e somiglianza del vocabolario (ia29: r 0,045) viene da pagine scritte nella stessa
seduta e impaginate allo stesso modo, o resta fra fascicoli diversi?

Mandato: RILETTURA_FABLE/MANDATO_R5.md (proposta n. 5 della rilettura di Fable del 30/11/2026). Preregistrazione: preregistrazioni/ia50.md.
Moduli: pagine_dati.py (struttura fisica, impaginazione, sagoma e centro delle pagine), pagine_legame.py (le varianti V0-V6 sullo stesso metodo di ia29),
pagine_controlli.py (Fuchs, dati sintetici con causa comune lenta, legami piantati; lavori dei processi). Di ia29 si importano senza cambiarli
immagini_dati, immagini_vettori, immagini_legame, immagini_controllo e si leggono i vettori in dati/cache/ia29/vettori.
Scrive risultati/ia50_immagini_sedute.json e .md: SOLO numeri e aggregati (nessuna parola, nessuna riga, nessuna immagine). I vettori nuovi stanno in
dati/cache/ia50 (protetti: non si committano).

Fasi (variabile FASI, lettere; predefinito EKNPVS):
  E vettori (Fuchs: sagoma e centro; Voynich: sagoma e centro, anche per le immagini IIIF; l'immagine intera e' quella di ia29)
  K potenza delle varianti sull'erbario di Fuchs a 178 unita' (non decide)        N falsi "si'" sui dati sintetici con causa comune lenta (controllo negativo)
  P legami piantati nella disposizione del Voynich (controllo positivo 2)         V le varianti sul Voynich (e sulla seconda scansione)       S sintesi e lettura
Sul Voynich vero le fasi si fanno in due tappe (il codice lo impone): prima FASI=EKNP, poi, letti i controlli, FASI=VS con RIPRENDI=1.

    nohup bash strumenti/coda.sh ia50 "PY=dati/cache/.venv_immagini/Scripts/python,PROCESSI=4,FASI=EKNP,ETICHETTA=eknp:ia50" > /dev/null 2>&1 &
    SOLO_CONTROLLI=1 PICCOLO50=1 USCITA=<cartella fuori dal repo> python esperimenti/ia50_immagini_sedute.py        (prova, mai sul Voynich)

SOLO_CONTROLLI=1: del Voynich si tengono solo intestazioni (fascicolo, foglio, bifoglio, sezione, mano, lingua) e numeri (parole, righe, paragrafi); testo
latino nella stessa disposizione; vettori visivi finti presi dal controllo Fuchs; quota coperta dai riquadri inventata. Nessuna immagine, nessun
riquadro, nessun vettore e nessuna parola del Voynich.

Variabili (oltre a FASI, PROCESSI, RIPRENDI, SOLO_CONTROLLI, USCITA, ETICHETTA, che esegui.py gia' conosce): CACHE50, PERM50, RIP_POT50, RIP_NEG50, SOTTO50,
PICCOLO50. I valori predefiniti sono quelli preregistrati.
"""
import json, math, os, sys, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
from collections import OrderedDict
from multiprocessing import get_context

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'voynichizzatore'))
import immagini_dati as ID  # noqa: E402
import immagini_legame as L  # noqa: E402
import pagine_dati as PD  # noqa: E402
import pagine_legame as PL  # noqa: E402
import pagine_controlli as PC  # noqa: E402

NOME = 'ia50_immagini_sedute'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
PICCOLO = os.environ.get('PICCOLO50') == '1'
RADICE = os.path.join(QUI, '..')
RISULTATI = os.path.join(RADICE, 'risultati')
USCITA = os.environ.get('USCITA', RISULTATI)
BASE29 = os.path.join(RADICE, 'dati', 'cache', 'ia29')                      # vettori di ia29 e controllo Fuchs (sola lettura)
BASE50 = os.path.join(RADICE, 'dati', 'cache', 'ia50')                      # vettori nuovi di Fuchs (mai del Voynich in SOLO)
CACHE50 = os.environ.get('CACHE50', os.path.join(USCITA, 'ia50_cache') if SOLO else BASE50)   # vettori del Voynich e risultati intermedi
FASI = os.environ.get('FASI', 'EKNPVS')
PROCESSI = int(os.environ.get('PROCESSI', 2))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
SEME = 50
PERM = int(os.environ.get('PERM50', 99 if PICCOLO else 9999))               # permutazioni delle prove sul Voynich
B_K = 99 if PICCOLO else 999                                                # permutazioni nel controllo Fuchs
B_NEG = 29 if PICCOLO else 499                                              # permutazioni per replica nei dati sintetici
B_POT = 49 if PICCOLO else 499                                              # permutazioni per replica nei legami piantati
RIP_POT = int(os.environ.get('RIP_POT50', 3 if PICCOLO else 100))
RIP_NEG = int(os.environ.get('RIP_NEG50', 4 if PICCOLO else 100))
SOTTO = int(os.environ.get('SOTTO50', 3 if PICCOLO else 30))
N_FUCHS = 178                                                               # unita' dei sottocampioni di Fuchs (le pagine del Voynich)
QS = (0.02, 0.03, 0.05)                                                     # forza dei legami piantati; 0,02 = q80 di ia29 (la soglia)
Q_SOGLIA = 0.02
VAR_NEG = ('V0', 'V1', 'V2', 'V3')
VAR_POT = ('V0', 'V1', 'V3', 'V5', 'V6')
# dati sintetici: nome -> (sessione di bifoglio, deriva dentro il fascicolo, deriva del libro, beta, modo); beta calibrato sulla prova (preregistrazioni/ia50.md)
SCENARI_NEG = OrderedDict([('latente', (0.5, 1.0, 0.0, 0.11, 'latente')), ('tempo', (0.5, 1.0, 0.0, 0.6, 'tempo')), ('zero', (0.0, 0.0, 0.0, 0.11, 'latente'))])
SCENARIO_GATE = 'tempo'                                                     # il controllo negativo che decide (la seduta scritta fedelmente); `latente` e' un limite dichiarato
R_IA29 = 0.04459324643635998                                                # r della prova principale di ia29
SOGLIE = OrderedDict([('V0_scarto_massimo', 0.003), ('negativo_si_massimo', 0.10), ('positivo2_minimo', 0.80), ('positivo2_V5_massimo', 0.10),
                      ('alfa_principale', 0.01), ('alfa_grigia', 0.05), ('seduta_V3_r', 0.015), ('seduta_V5_r', 0.03), ('residuo_V1_r', 0.03),
                      ('residuo_V6_su_V5', 0.02)])


def ora():
    return time.strftime('%H:%M:%S')


def log(*a):
    print(ora(), *a, flush=True)


def esegui(funzione, lavori):
    if PROCESSI <= 1 or len(lavori) <= 1:
        return [funzione(a) for a in lavori]
    with get_context('spawn').Pool(PROCESSI) as pool:
        return pool.map(funzione, lavori, chunksize=1)


def mediana(x):
    return float(np.median(x)) if len(x) else None


def tasso(x):
    return float(np.mean(x)) if len(x) else None


def si(p, r, soglia):
    return bool(p <= soglia and r > 0)


# ---------------------------------------------------------------- dati
def carica_voynich():
    """Metadati (con foglio e impaginazione) e testo delle pagine del campione di ia29; con SOLO, testo latino e quota inventata."""
    import ia07_voynich_neurale as I7
    righe = ID.righe_voynich(SOLO)
    if SOLO:
        righe = ID.latino_nel_layout(righe, SEME, I7)
    elenco = PD.arricchisci(ID.elenco_pagine(SOLO, righe))
    if SOLO:
        rng = np.random.default_rng(SEME)
        quota = {x['pagina']: float(np.clip(x['n'] / 600.0 + 0.1 * rng.standard_normal(), 0.02, 0.6)) for x in elenco}
    else:
        quota = PD.quota_voynich(elenco)
    PD.aggiungi_impaginazione(elenco, quota)
    par = ID.pagine_con_parole(righe)
    pagine = [par[x['pagina']] for x in elenco]
    meta = [dict(sezione=x['sezione'], lingua=x['lingua'], mano=x['mano'], fascicolo=x['fascicolo'], bifoglio=x['bifoglio'], foglio=x['foglio'],
                 pos=x['pos'], n=x['n'], righe=x['righe'], paragrafi=x['paragrafi'], parole=x['parole'], etichette=x['etichette'], quota=x['quota'])
            for x in elenco]
    return elenco, pagine, meta


def vettori_voynich(elenco, tipo, sorgente):
    """Vettori DINOv2 (cls, grigio) di una immagine del Voynich. `intero` = quelli di ia29 (mai ricalcolati); `sagoma` e `centro` = nuovi."""
    import immagini_vettori as V
    chiavi = [x['pagina'] for x in elenco]
    if tipo == 'intero':
        def crea(_c):
            raise RuntimeError('mancano i vettori di ia29 (voynich_%s_dino_grigio): non si ricalcolano qui' % sorgente)
        return V.con_cache(os.path.join(BASE29, 'vettori'), 'voynich_%s_dino_grigio' % sorgente, chiavi, crea, 'ia29')['cls']

    def crea(_c):
        return V.vettori(PD.immagini_voynich(elenco, sorgente, tipo), 'dino', 'grigio', fili=PROCESSI)
    return V.con_cache(os.path.join(CACHE50, 'vettori'), 'voynich_%s_dino_grigio_%s' % (sorgente, tipo), chiavi, crea,
                       'Voynich (%s), DINOv2 small, grigio, %s' % (sorgente, tipo))['cls']


def vettori_finti(n, Ef, seme):
    """Prove: n vettori presi a caso dal controllo Fuchs (nessuna immagine del Voynich): intero e sagoma indipendenti, centro = meta' dell'intero."""
    rng = np.random.default_rng(seme)
    Ef = np.asarray(Ef['intero'])
    a = Ef[rng.integers(0, len(Ef), size=n)]
    b = Ef[rng.integers(0, len(Ef), size=n)]
    c = Ef[rng.integers(0, len(Ef), size=n)]
    return {'intero': a, 'sagoma': b, 'centro': 0.6 * a + 0.4 * c}


# ---------------------------------------------------------------- fasi
def fase_K(fuchs):
    """Potenza di ogni variante sull'erbario di Fuchs a 178 unita' (30 sottocampioni). Non e' un controllo che decide: dice quanto vede il metodo."""
    lavori = [(SEME * 1000 + s, N_FUCHS, fuchs['pagine'], fuchs['E'], fuchs['meta_finti'], fuchs['meta_uno'], B_K) for s in range(SOTTO)]
    ris = esegui(PC.lavoro_fuchs, lavori)
    out = OrderedDict([('unita_totali', len(fuchs['pagine'])), ('unita_per_sottocampione', ris[0]['n']), ('sottocampioni', len(ris)), ('permutazioni', B_K)])
    per = OrderedDict()
    for nome in ('V0a',) + PL.PRINCIPALI:
        rr = [x['varianti'][nome] for x in ris]
        n = ris[0]['n']
        d = OrderedDict([('coppie', rr[0]['coppie']), ('quota_coppie', round(rr[0]['coppie'] / (n * (n - 1) / 2.0), 3)), ('r_mediana', mediana([x['r'] for x in rr])),
                         ('rilevazioni_001', tasso([si(x['p_ciclica'], x['r'], 0.01) for x in rr])), ('rilevazioni_005', tasso([si(x['p_ciclica'], x['r'], 0.05) for x in rr]))])
        if nome == 'V0a':
            d['rilevazioni_001_libera'] = tasso([si(x['p_libera'], x['r'], 0.01) for x in rr])
        per[nome] = d
        log('K', nome, dict(d))
    out['per_variante'] = per
    return out


def fase_N(meta):
    """Falsi "si'" sui dati sintetici con causa comune lenta, senza alcun legame col disegno. Tre scenari (SCENARI_NEG): `tempo` (aspetto e parole con stati di seduta indipendenti
    ma con la stessa struttura nel tempo: la "seduta" scritta fedelmente, decide), `latente` (una variabile nascosta per pagina muove insieme aspetto e parole: il
    tipo di ia29; nessuna scelta di coppie la separa dal disegno: LIMITE dichiarato, non un controllo) e `zero` (nessuna causa: taratura)."""
    out = OrderedDict()
    for k, (nome, (sessione, deriva, mondo, beta, modo)) in enumerate(SCENARI_NEG.items()):
        n = RIP_NEG if nome == SCENARIO_GATE else max(3, RIP_NEG // 2)
        lavori = [(meta, SEME * 2000 + 1000 * k + s, sessione, deriva, mondo, beta, B_NEG, VAR_NEG, 'neg', modo) for s in range(n)]
        ris = esegui(PC.lavoro_negativo, lavori)
        d = OrderedDict([('repliche', len(ris)), ('modo', modo), ('sessione', sessione), ('deriva', deriva), ('beta', beta)])
        for v in VAR_NEG:
            x = [r['varianti'][v] for r in ris]
            k005 = sum(si(a['p_ciclica'], a['r'], 0.05) for a in x)
            d[v] = OrderedDict([('si_005', k005 / float(len(x))), ('si_005_intervallo95', PL.wilson(k005, len(x))),
                                ('si_001', tasso([si(a['p_ciclica'], a['r'], 0.01) for a in x])), ('r_medio', float(np.mean([a['r'] for a in x])))])
        out[nome] = d
        log('N', nome, {v: d[v]['si_005'] for v in VAR_NEG})
    return out


def fase_P(pagine, Et, meta):
    """Legami piantati sul disegno `intero` nelle pagine del Voynich: quante volte ogni variante li vede (potenza a 0,01 e a 0,05)."""
    lavori = [(pagine, Et, meta, q, SEME * 3000 + int(q * 1000) * 1000 + s, B_POT, VAR_POT, 'pot') for q in QS for s in range(RIP_POT)]
    ris = esegui(PC.lavoro_potenza, lavori)
    out = OrderedDict([('repliche_per_q', RIP_POT), ('permutazioni', B_POT), ('soglia_q', Q_SOGLIA)])
    per_q = OrderedDict()
    for q in QS:
        rr = [r for r in ris if r['q'] == q]
        d = OrderedDict()
        for v in VAR_POT:
            x = [r['varianti'][v] for r in rr]
            k = sum(si(a['p_ciclica'], a['r'], 0.01) for a in x)
            d[v] = OrderedDict([('r_mediana', mediana([a['r'] for a in x])), ('potenza_001', k / float(len(x))), ('potenza_001_intervallo95', PL.wilson(k, len(x))),
                                ('potenza_005', tasso([si(a['p_ciclica'], a['r'], 0.05) for a in x]))])
        per_q['%.2f' % q] = d
        log('P', q, {v: d[v]['potenza_001'] for v in VAR_POT})
    out['per_q'] = per_q
    return out


def fase_V(pagine, meta, Et, sub, Et_sub, meta_sub, pagine_sub):
    """Le varianti sul Voynich: scansione principale (voynichese.com) e seconda scansione (IIIF, sulle pagine che l'hanno)."""
    out = OrderedDict()
    for chiave, pg, mt, E in (('principale', pagine, meta, Et), ('iiif', pagine_sub, meta_sub, Et_sub)):
        Dy = L.distanza_vocabolario(L.matrice_conteggi(pg)[0])
        Dx = {t: L.distanza_visiva(E[t]) for t in E}
        lavori = [(nome, Dy, Dx[PL.immagine_di(nome)], mt, PERM, SEME * 4000 + 100 * (chiave == 'iiif') + i) for i, nome in enumerate(PL.DEF)]
        ris = PC_esegui(lavori)
        tot = len(mt) * (len(mt) - 1) / 2.0
        d = OrderedDict()
        for r in ris:
            d[r['nome']] = OrderedDict([('pagine', r['pagine']), ('coppie', r['coppie']), ('quota_coppie', round(r['coppie'] / tot, 3)), ('rango_covariate', r['rango_covariate']),
                                        ('r', r['r']), ('p_ciclica', r['p_ciclica']), ('nulla_media', r['nulla_media']), ('nulla_sd', r['nulla_sd'])])
            log('V', chiave, r['nome'], 'coppie', r['coppie'], 'r %.4f' % r['r'], 'p', r['p_ciclica'])
        out[chiave] = d
    return out


def PC_esegui(lavori):
    return esegui(PC.lavoro_variante, lavori)


def sintesi(K, N, P, V):
    """Letture preregistrate (preregistrazioni/ia50.md). Ogni controllo protegge la sua lettura: "seduta e impaginazione" si legge se riescono il metro (V0) e il
    positivo 2; "residuo fra fascicoli diversi, fuori dall'impaginazione" solo se riesce anche il negativo `tempo`."""
    S = OrderedDict()
    mancati_seduta = []
    negativo_ok = None
    if V:
        v0 = V['principale']['V0']
        S['V0_r'] = v0['r']
        S['V0_scarto_da_ia29'] = abs(v0['r'] - R_IA29)
        S['V0_torna'] = bool(S['V0_scarto_da_ia29'] <= SOGLIE['V0_scarto_massimo'])
        if not S['V0_torna']:
            mancati_seduta.append('V0 non torna a 0,045')
    if N:
        n = N[SCENARIO_GATE]
        S['negativo_scenario'] = SCENARIO_GATE
        S['negativo_V1_si_005'], S['negativo_V3_si_005'], S['negativo_V0_si_005'] = n['V1']['si_005'], n['V3']['si_005'], n['V0']['si_005']
        negativo_ok = bool(n['V1']['si_005'] <= SOGLIE['negativo_si_massimo'] and n['V3']['si_005'] <= SOGLIE['negativo_si_massimo'])
        S['negativo_riuscito'] = negativo_ok
        for nome in ('latente', 'zero'):                                      # riportati, non decidono
            if nome in N:
                S['limite_%s_si_005' % nome] = OrderedDict((v, N[nome][v]['si_005']) for v in VAR_NEG)
    if P:
        p = P['per_q']['%.2f' % Q_SOGLIA]
        S['positivo2_V1'], S['positivo2_V6'], S['positivo2_V5'] = p['V1']['potenza_001'], p['V6']['potenza_001'], p['V5']['potenza_001']
        S['positivo2_riuscito'] = bool(p['V1']['potenza_001'] >= SOGLIE['positivo2_minimo'] and p['V6']['potenza_001'] >= SOGLIE['positivo2_minimo']
                                       and p['V5']['potenza_001'] <= SOGLIE['positivo2_V5_massimo'])
        if not S['positivo2_riuscito']:
            mancati_seduta.append('positivo 2: legame piantato non visto da V1 e V6, o visto da V5 (V5 puo vedere il legame piantato sui vettori interi)')
    if K:
        S['potenza_fuchs_V0a'] = K['per_variante']['V0a']['rilevazioni_001_libera']
        S['potenza_fuchs_per_variante_001'] = OrderedDict((k, v['rilevazioni_001']) for k, v in K['per_variante'].items())
    if V and N and P:
        m, ii = V['principale'], V['iiif']
        r1, p1, r3, p3, r5, p5 = m['V1']['r'], m['V1']['p_ciclica'], m['V3']['r'], m['V3']['p_ciclica'], m['V5']['r'], m['V5']['p_ciclica']
        S.update(V1_r=r1, V1_p=p1, V3_r=r3, V3_p=p3, V5_r=r5, V5_p=p5, V6_r=m['V6']['r'], V6_p=m['V6']['p_ciclica'],
                 V5_su_V1_r=m['V5_V1']['r'], V6_su_V1_r=m['V6_V1']['r'], V6_meno_V5_su_V1=m['V6_V1']['r'] - m['V5_V1']['r'],
                 V1_iiif_r=ii['V1']['r'], V1_iiif_p=ii['V1']['p_ciclica'])
        # V5 da sola non indica la seduta: conta solo insieme a V3 (che deve essere sparita)
        seduta = bool((r3 < SOGLIE['seduta_V3_r'] or p3 > SOGLIE['alfa_grigia'])
                      and (p1 > SOGLIE['alfa_grigia'] or (r5 >= SOGLIE['seduta_V5_r'] and p5 <= SOGLIE['alfa_principale'])))
        residuo = bool(r1 >= SOGLIE['residuo_V1_r'] and p1 <= SOGLIE['alfa_principale'] and S['V6_meno_V5_su_V1'] >= SOGLIE['residuo_V6_su_V5']
                       and S['V1_iiif_p'] <= SOGLIE['alfa_grigia'] and S['V1_iiif_r'] > 0)
        S['regola_seduta_e_impaginazione'], S['regola_residuo_fra_fascicoli'] = seduta, residuo
        S['previsione_del_mandato'] = 'seduta e impaginazione'
        S['attesa_aggiornata_di_fable'] = 'V1-V3 vicine a V0, quindi non deciso'
        S['controlli_mancati_seduta'] = mancati_seduta
        S['negativo_tempo_riuscito'] = negativo_ok
        if mancati_seduta:
            S['lettura'] = 'non letto (controlli non riusciti: %s): si riportano i numeri senza scegliere' % '; '.join(mancati_seduta)
        elif seduta and residuo:
            S['lettura'] = 'non deciso (le due regole insieme)'
        elif seduta:
            S['lettura'] = 'seduta e impaginazione'
        elif residuo and negativo_ok:
            S['lettura'] = ('residuo fra fascicoli diversi, fuori dall\'impaginazione (non distingue il disegno da uno stato della pagina: '
                            'inchiostro, penna, stile, giornata; non e\' un appiglio esterno)')
        elif residuo:
            S['lettura'] = 'non deciso (il residuo c\'e, ma il negativo `tempo` non e\' riuscito: la seconda lettura non vale)'
        else:
            S['lettura'] = 'non deciso'
    return S


def scrivi(ris):
    os.makedirs(USCITA, exist_ok=True)
    with open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8') as f:
        json.dump(ris, f, ensure_ascii=False, indent=1)
    o = ['# ia50 — Il legame fra disegni e vocabolario: residuo locale (pagine scritte insieme) o no?', '',
         'Solo numeri e aggregati. Preregistrazione: `preregistrazioni/ia50.md`.%s' % (' **PROVA SOLO SU CONTROLLI (testo latino, immagini finte): non e\' un risultato.**' if SOLO else ''), '']
    S = ris.get('sintesi')
    if S:
        o += ['## Sintesi', ''] + ['- %s: %s' % (k, v) for k, v in S.items()] + ['']
    for k in ('campione', 'controllo_fuchs', 'negativo_sintetico', 'potenza_piantata', 'voynich'):
        if k in ris:
            o += ['## %s' % k, '', '```', json.dumps(ris[k], ensure_ascii=False, indent=1), '```', '']
    with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(o) + '\n')


def main():
    t0 = time.time()
    os.makedirs(CACHE50, exist_ok=True)
    fasi_dir = os.path.join(CACHE50, 'fasi')
    os.makedirs(fasi_dir, exist_ok=True)
    if not SOLO and 'V' in FASI and any(x in FASI for x in 'KNP'):
        sys.exit('ia50: sul Voynich vero la fase V si lancia da sola, dopo aver letto K, N e P (prima FASI=EKNP, poi FASI=VS con RIPRENDI=1)')
    if 'V' in FASI and not all(x in FASI or os.path.exists(os.path.join(fasi_dir, x + '.json')) for x in 'KNP'):
        sys.exit('ia50: la fase V richiede K, N e P gia\' fatte (non trovo i risultati intermedi in %s)' % fasi_dir)
    ris = OrderedDict([('esperimento', 'ia50'), ('solo_controlli', SOLO), ('piccolo', PICCOLO), ('fasi', FASI), ('soglie', SOGLIE), ('permutazioni', PERM),
                       ('tempi_s', OrderedDict())])

    def fatta(nome):
        p = os.path.join(fasi_dir, nome + '.json')
        return json.load(open(p, encoding='utf-8')) if RIPRENDI and os.path.exists(p) else None

    def salva(nome, v):
        json.dump(v, open(os.path.join(fasi_dir, nome + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    def cronometra(nome, f):
        t = time.time()
        r = f()
        ris['tempi_s'][nome] = round(time.time() - t, 1)
        return r

    log('ia50', 'SOLO_CONTROLLI' if SOLO else 'Voynich', 'fasi', FASI, 'processi', PROCESSI)
    elenco, pagine, meta = carica_voynich()
    N = len(elenco)
    ris['campione'] = OrderedDict([('pagine', N), ('fascicoli', len({m['fascicolo'] for m in meta})), ('fogli', len({m['foglio'] for m in meta})),
                                   ('bifogli', len({m['bifoglio'] for m in meta})),
                                   ('coppie_per_variante', OrderedDict((nome, int(len(PL.coppie(meta, PL.DEF[nome][0])[0]))) for nome in PL.DEF)),
                                   ('parole_per_pagina_mediana', mediana([m['n'] for m in meta])),
                                   ('righe_per_pagina_mediana', mediana([m['righe'] for m in meta])), ('quota_riquadri_mediana', mediana([m['quota'] for m in meta]))])
    log('campione', dict(ris['campione']))
    fuchs = None
    if 'K' in FASI or SOLO:
        fuchs = cronometra('E_fuchs', lambda: PC.carica_fuchs(BASE29, BASE50, PROCESSI))
        ris['controllo_unita'] = len(fuchs['unita'])
        log('unita di Fuchs', len(fuchs['unita']))
    K = Nn = P = V = None
    if 'K' in FASI:
        K = fatta('K') or cronometra('K', lambda: fase_K(fuchs))
        salva('K', K)
        ris['controllo_fuchs'] = K
    if 'N' in FASI:
        Nn = fatta('N') or cronometra('N', lambda: fase_N(meta))
        salva('N', Nn)
        ris['negativo_sintetico'] = Nn
    Et = Et_sub = sub = None
    if 'P' in FASI or 'V' in FASI:
        if SOLO:
            Et = vettori_finti(N, fuchs['E'], SEME)
            sub = [i for i in range(N) if i % 6 != 0]
            Et_sub = {t: Et[t][sub] for t in Et}
        else:
            Et = OrderedDict((t, cronometra('E_voynich_' + t, lambda t=t: vettori_voynich(elenco, t, 'voynichese'))) for t in ('intero', 'sagoma', 'centro'))
            sub = PD.elenco_iiif(elenco)
            el_sub = [elenco[i] for i in sub]
            Et_sub = OrderedDict((t, cronometra('E_iiif_' + t, lambda t=t: vettori_voynich(el_sub, t, 'iiif'))) for t in ('intero', 'sagoma', 'centro'))
        ris['campione']['pagine_iiif'] = len(sub)
    if 'P' in FASI:
        P = fatta('P') or cronometra('P', lambda: fase_P(pagine, Et, meta))
        salva('P', P)
        ris['potenza_piantata'] = P
    if 'V' in FASI:
        V = fatta('V') or cronometra('V', lambda: fase_V(pagine, meta, Et, sub, Et_sub, [meta[i] for i in sub], [pagine[i] for i in sub]))
        salva('V', V)
        ris['voynich'] = V
    if 'S' in FASI:
        ris['sintesi'] = sintesi(K or fatta('K'), Nn or fatta('N'), P or fatta('P'), V or fatta('V'))
        ris['controllo_fuchs'] = ris.get('controllo_fuchs') or fatta('K')
        ris['negativo_sintetico'] = ris.get('negativo_sintetico') or fatta('N')
        ris['potenza_piantata'] = ris.get('potenza_piantata') or fatta('P')
        ris['voynich'] = ris.get('voynich') or fatta('V')
    ris['tempi_s']['totale'] = round(time.time() - t0, 1)
    scrivi(ris)
    log('fatto in %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main()
