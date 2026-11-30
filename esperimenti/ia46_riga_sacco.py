# -*- coding: utf-8 -*-
"""Esperimento IA46 (ia46): la riga e' un sacco di parole? Ripetizione per distanza con un solo atteso, e chi non evita di ripetere.

Mandato R1 (RILETTURA_FABLE/MANDATO_R1.md), preregistrazioni/ia46.md. Niente reti ne' modelli: conti esatti e ricampionamenti.
Due voci del quaderno si contraddicono: e3a87-e3a91 ("la stessa parola torna a 1-4 parole e quasi mai da 7") ed e3c88 ("fra parole
accanto 1,04 volte l'atteso"). Parte A: tolte le parole di bordo e confrontando dentro le STESSE righe, la ripetizione dipende
dalla distanza? Parte B: quali testi non evitano di ripetere (O/E a distanza 1)?

Fasi (un solo comando le fa tutte):
  C  controlli: positivo 1 (10 semi), positivo 2 (Vulgata), negativo 1 (20 semi: manoscritto con le interne rimescolate) e
     negativo 2 (la misura vecchia di e3a87 sugli stessi testi rimescolati);
  A  manoscritto: ZL e Takahashi, variante normale e severa, descrittivo per lingua, mano e sezione, e la misura vecchia;
  B  confronti: lingue, versi, elenchi, preghiere, ricette, scribi, generati (v21, Naibbe, U2, U3, Timm e Schinner,
     voynich-fingerprint, reti di ia07, ia20, ia35), gibberish;
  S  scrittura di risultati/ia46_riga_sacco.json e .md (solo numeri e nomi dei testi pubblici: niente testo della trascrizione).

    nohup bash strumenti/coda.sh ia46 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia46" > /dev/null 2>&1 &

Variabili: PROCESSI (4), SOLO_CONTROLLI (1 = prova del codice: nessun dato del manoscritto, mondi inventati al posto di ZL e
Takahashi), FASI46 (C,A,B,S o un sottoinsieme; le fasi S rilegge i lavori gia' fatti), BOOT46 (ricampionamenti, 2000), CACHE46
(cartella dei lavori), USCITA46 (dove scrivere), TESTI46 (parte B: solo i testi il cui nome contiene una di queste parti separate da
'|'), RIPRENDI (1 = salta i lavori gia' in cache).
"""
import json
import os
import statistics
import sys
import time
import zlib
from collections import OrderedDict
from multiprocessing import get_context

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import sacco_dati as SD          # noqa: E402
import sacco_misura as SM        # noqa: E402
import sacco_controlli as SC     # noqa: E402

CODICE = 'ia46'
NOME = CODICE + '_riga_sacco'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI46', 'C,A,B,S').split(','))
BOOT = int(os.environ.get('BOOT46', 2000))
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 8)
CACHE = os.environ.get('CACHE46', os.path.join(RADICE, 'dati', 'cache', CODICE))
USCITA = os.environ.get('USCITA46', os.path.join(RADICE, 'risultati'))
FILTRO = [x for x in os.environ.get('TESTI46', '').split('|') if x]
RIPRENDI = os.environ.get('RIPRENDI') == '1'
SEMI_POS1, SEMI_NEG = 10, 20
# --- soglie dell'esito sul manoscritto (preregistrazioni/ia46.md)
SACCO_BANDA = (0.85, 1.20)
MEMORIA_C = 0.20
EVITA_OE1, EVITA_HI = 0.80, 0.95
# --- parte B
NON_EVITA_OE1, E_MINIMI = 0.90, 30
NEG1_UFFICIALE = 'calibrato'      # 'calibrato' (preregistrazioni/ia46.md) oppure 'lettera' (mandato alla lettera): tutti e due si riportano


# --------------------------------------------------------------------------- dati in memoria (per processo)
_MEM = {}


def lunghezze():
    if 'lung' not in _MEM:
        _MEM['lung'] = SD.lunghezze_sintetiche() if SOLO else SD.lunghezze_zl()
    return _MEM['lung']


def testa():
    if 'testa' not in _MEM:
        _MEM['testa'] = SD.intestazioni_zl()
    return _MEM['testa']


def linee(quale):
    if quale not in _MEM:
        _MEM[quale] = SD.linee_trascrizione(quale)
    return _MEM[quale]


def unita_ms(pagina):
    return SD.unita_bifoglio(pagina, testa())


# --------------------------------------------------------------------------- lavori
def lav_pos1(seme):
    ls = SC.memoria_corta(1000 + seme, lunghezze=lunghezze())
    r = SC.misura_linee(ls, SC.unita_sintetica, 1, BOOT, 461000 + seme)
    return {'tipo': 'pos1', 'seme': seme, 'ris': r, 'passa': SC.pos1_passa(r)}


def lav_pos2():
    # Vulgata latina tagliata in righe finte lunghe come quelle del manoscritto
    _, flusso = SD.carica_B(('meaningful', 'Historical - Latin - Literary - NT (Vulgate).txt'))
    rr = SD.righe_finte(flusso, lunghezze())
    r, _ = SM.misura_righe(rr, SD.unita_blocchi(len(rr)), 1, BOOT, 462000)
    return {'tipo': 'pos2', 'ris': r, 'passa': SC.pos2_passa(r)}


def lav_neg(seme):
    import sacco_vecchia as SV
    base = SC.falso_manoscritto(2000 + seme, lunghezze=lunghezze()) if SOLO else linee('ZL')
    mesc = SC.rimescola_interne(base, 463000 + seme, 1)
    fn = SC.unita_sintetica if SOLO else unita_ms
    r = SC.misura_linee(mesc, fn, 1, BOOT, 464000 + seme)
    pag = SD.pagine_strutturate(mesc)
    v = SV.profilo(pag, 465000 + seme)
    v['profilo'] = {d: x for d, x in v['profilo'].items() if d <= 12}
    return {'tipo': 'neg', 'seme': seme, 'ris': r, 'vecchia': v}


GRUPPI_DESCR = ('lingua', 'mano', 'sezione')


def lav_ms(quale, tolti):
    if SOLO:
        ls = SC.falso_manoscritto(7, lunghezze=lunghezze())
        fn = SC.unita_sintetica
    else:
        ls = linee(quale)
        fn = unita_ms
    r = SC.misura_linee(ls, fn, tolti, BOOT, 466000 + (0 if quale == 'ZL' else 10) + tolti)
    out = {'tipo': 'ms', 'quale': quale, 'tolti': tolti, 'ris': r, 'descrittivo': {}}
    if quale == 'ZL' and tolti == 1:
        for campo in GRUPPI_DESCR:
            for val in sorted({getattr(l, campo) for l in ls if getattr(l, campo)}):
                sub = [l for l in ls if getattr(l, campo) == val]
                rr = SC.misura_linee(sub, fn, 1, BOOT, 467000 + zlib.crc32(('%s %s' % (campo, val)).encode()) % 1000)
                out['descrittivo']['%s %s' % (campo, val)] = rr
    return out


def lav_vecchia_ms():
    import sacco_vecchia as SV
    pag = SD.pagine_strutturate(SC.falso_manoscritto(7, lunghezze=lunghezze()) if SOLO else linee('ZL'))
    v = SV.profilo(pag, 465999)
    v['profilo'] = {d: x for d, x in v['profilo'].items() if d <= 12}
    return {'tipo': 'vecchia_ms', 'vecchia': v}


def classe_B(x):
    """Classe di un testo dalla sua O/E(1) (parole interne)."""
    d1 = x['identica']['d1']
    if d1['E'] is None or d1['E'] < E_MINIMI:
        return 'pochi dati'
    if d1['v'] is None or d1['lo'] is None:
        return 'pochi dati'
    if d1['v'] >= NON_EVITA_OE1 and d1['lo'] <= 1 <= d1['hi']:
        return 'non evita'
    if d1['v'] >= NON_EVITA_OE1 and d1['lo'] > 1:
        return 'ripete piu del caso'
    if d1['hi'] < NON_EVITA_OE1:
        return 'evita'
    return 'incerto'


def lav_B(nome, categoria, genere, chiave):
    t0 = time.time()
    try:
        proprie, flusso = SD.carica_B(chiave)
    except Exception as e:                                   # testo che manca o formato diverso: si dichiara
        return {'tipo': 'B', 'nome': nome, 'categoria': categoria, 'genere': genere, 'mancante': '%s: %s' % (type(e).__name__, str(e)[:120])}
    rr = SD.righe_finte(flusso, lunghezze())
    un = SD.unita_blocchi(len(rr))
    nb = SM.vicini({w for r in rr for w in r})
    S1, n1 = SM.per_unita(rr, un, nb, 1, 1)
    S0, n0 = SM.per_unita(rr, un, nb, 0, 1)
    rng = np.random.default_rng(468000)
    x = SM.analisi(S1, BOOT, rng)
    x['righe'] = int(n1.sum()) if len(n1) else 0
    x['parole'] = len(flusso)
    x['tutte'] = SM.analisi(S0, BOOT, np.random.default_rng(468001), tipi=(0,)) if len(S0) else None
    if x['tutte'] is not None:
        x['tutte'] = {'identica': {g: x['tutte']['identica'][g] for g in ('d1', 'd2-3', 'd4-6', 'C')}, 'unita': x['tutte']['unita']}
    # solo i gruppi che servono, per non gonfiare il file
    for t in ('identica', 'una modifica'):
        if t in x:
            x[t] = {g: x[t][g] for g in ('d1', 'd2-3', 'd4-6', 'd1-3', 'C')}
    out = {'tipo': 'B', 'nome': nome, 'categoria': categoria, 'genere': genere, 'ris': x, 'classe': classe_B(x)}
    if proprie:
        un2 = SD.unita_blocchi(len(proprie))
        nb2 = SM.vicini({w for r in proprie for w in r})
        S2, n2 = SM.per_unita(proprie, un2, nb2, 1, 1)
        if len(S2):
            y = SM.analisi(S2, BOOT, np.random.default_rng(468002), tipi=(0,))
            out['proprie'] = {'righe': int(n2.sum()), 'identica': {g: y['identica'][g] for g in ('d1', 'd2-3', 'd4-6', 'C')}}
            out['proprie']['classe'] = classe_B({'identica': y['identica']})
    out['secondi'] = round(time.time() - t0, 1)
    return out


def esegui_lavoro(arg):
    tipo = arg[0]
    try:
        if tipo == 'pos1':
            return lav_pos1(arg[1])
        if tipo == 'pos2':
            return lav_pos2()
        if tipo == 'neg':
            return lav_neg(arg[1])
        if tipo == 'ms':
            return lav_ms(arg[1], arg[2])
        if tipo == 'vecchia_ms':
            return lav_vecchia_ms()
        if tipo == 'B':
            return lav_B(*arg[1:])
    except Exception as e:
        import traceback
        return {'tipo': tipo, 'errore': traceback.format_exc()[-600:], 'arg': [str(a)[:80] for a in arg]}
    raise KeyError(tipo)


def chiave_lavoro(arg):
    return json.dumps(arg, ensure_ascii=False, default=str)


# --------------------------------------------------------------------------- coda dei lavori
def elenco_lavori():
    L = []
    if 'C' in FASI:
        L += [('pos1', s) for s in range(1, SEMI_POS1 + 1)] + [('pos2',)] + [('neg', s) for s in range(1, SEMI_NEG + 1)]
    if 'A' in FASI:
        L += [('vecchia_ms',)] + [('ms', q, t) for q in ('ZL', 'IT') for t in (1, 2)]
    if 'B' in FASI:
        for nome, cat, gen, chiave in SD.registro_B(solo_prove=SOLO):
            if FILTRO and not any(f in nome for f in FILTRO):
                continue
            L.append(('B', nome, cat, gen, chiave))
    return L


def esegui_tutti(lavori):
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, 'lavori.jsonl')
    fatti = {}
    if os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            for riga in f:
                d = json.loads(riga)
                if 'errore' not in d['ris']:
                    fatti[d['chiave']] = d['ris']
    if not RIPRENDI:
        fatti = {}      # si rifa' tutto; il file si allunga e la fase S tiene l'ultima riga di ogni lavoro
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    print('lavori: %d (%d gia fatti), %d processi, boot %d%s' % (len(lavori), len(lavori) - len(da_fare), PROCESSI, BOOT, ', SOLO_CONTROLLI' if SOLO else ''), flush=True)
    t0 = time.time()
    # i lavori pesanti per primi (neg, vecchia_ms, ms), poi la parte B
    da_fare.sort(key=lambda a: {'neg': 0, 'vecchia_ms': 0, 'ms': 1, 'pos1': 2, 'pos2': 2, 'B': 3}[a[0]])
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, (a, r) in enumerate(zip(da_fare, pool.imap(esegui_lavoro, da_fare, chunksize=1)), 1):
            f.write(json.dumps({'chiave': chiave_lavoro(a), 'ris': r}, ensure_ascii=False, default=float) + '\n')
            f.flush()
            fatti[chiave_lavoro(a)] = r
            if 'errore' in r:
                print('ERRORE in %s: %s' % (a[:3] if a[0] != 'B' else a[1], r['errore'][-300:]), flush=True)
            if i % 20 == 0 or i == len(da_fare):
                print('  %d/%d lavori, %.0f s' % (i, len(da_fare), time.time() - t0), flush=True)
    return fatti


# --------------------------------------------------------------------------- esiti
def cella(r):
    """Criteri dell'esito sul manoscritto per una cella (trascrizione x variante), sull'identica."""
    x = r['identica']
    d1, d23, d46, C = x['d1'], x['d2-3'], x['d4-6'], x['C']
    sacco = (all(g['v'] is not None and SACCO_BANDA[0] <= g['v'] <= SACCO_BANDA[1] for g in (d1, d23, d46))
             and C['lo'] is not None and C['lo'] <= 0 <= C['hi'])
    memoria = C['v'] is not None and C['v'] >= MEMORIA_C and C['lo'] is not None and C['lo'] > 0
    evita = d1['v'] is not None and d1['v'] <= EVITA_OE1 and d1['hi'] is not None and d1['hi'] < EVITA_HI
    sod = [n for n, b in (('sacco', sacco), ('memoria corta', memoria), ('evita accanto', evita)) if b]
    return sod[0] if len(sod) == 1 else ('incerto' if not sod else 'incerto (criteri in conflitto: %s)' % ', '.join(sod))


def esiti_controlli(fatti):
    out = OrderedDict()
    p1 = [r for a, r in ((json.loads(k), v) for k, v in fatti.items()) if a[0] == 'pos1' and 'errore' not in r]
    p2 = [r for k, r in fatti.items() if json.loads(k)[0] == 'pos2' and 'errore' not in r]
    ng = sorted([r for k, r in fatti.items() if json.loads(k)[0] == 'neg' and 'errore' not in r], key=lambda r: r['seme'])
    if p1:
        out['positivo1'] = OrderedDict([('semi', len(p1)), ('semi_passati', sum(r['passa'] for r in p1)),
                                         ('C_medio', float(np.mean([r['ris']['identica']['C']['v'] for r in p1]))),
                                         ('passa', sum(r['passa'] for r in p1) >= SC.S_POS1_SEMI * len(p1) // 10)])
    if p2:
        d1 = p2[0]['ris']['identica']['d1']
        out['positivo2'] = OrderedDict([('OE1', d1['v']), ('lo', d1['lo']), ('hi', d1['hi']), ('E', d1['E']), ('passa', p2[0]['passa'])])
    if ng:
        n1 = SC.valuta_neg1([r['ris'] for r in ng])
        rap = [r['vecchia']['rapporto'] for r in ng]
        valutabili = [x for x in rap if x is not None]
        sotto = sum(1 for x in valutabili if x < SC.S_NEG2_RAPPORTO)
        n2 = OrderedDict([('semi', len(ng)), ('rapporto_per_seme', rap), ('semi_valutabili', len(valutabili)), ('semi_sotto_0_5', sotto),
                          ('mediana', float(np.median(valutabili)) if valutabili else None),
                          ('eccesso_1_4_medio', float(np.mean([r['vecchia']['eccesso_1_4'] for r in ng if r['vecchia']['eccesso_1_4'] is not None])) if ng else None),
                          ('eccesso_7_10_medio', float(np.mean([r['vecchia']['eccesso_7_10'] for r in ng if r['vecchia']['eccesso_7_10'] is not None])) if ng else None),
                          ('artefatto_dimostrato', bool(len(valutabili) >= SC.S_NEG2_VALUTABILI * len(ng) // 20 and float(np.median(valutabili)) < SC.S_NEG2_RAPPORTO))])
        out['negativo1'] = n1
        out['negativo2'] = n2
    if 'positivo1' in out and 'positivo2' in out and 'negativo1' in out:
        neg1_ok = out['negativo1']['passa_calibrato'] if NEG1_UFFICIALE == 'calibrato' else out['negativo1']['passa_alla_lettera']
        out['cancello'] = bool(out['positivo1']['passa'] and out['positivo2']['passa'] and neg1_ok)
    return out


def esiti_manoscritto(fatti):
    celle = OrderedDict()
    for k, r in fatti.items():
        a = json.loads(k)
        if a[0] == 'ms' and 'errore' not in r:
            celle['%s, %s' % ('ZL' if a[1] == 'ZL' else 'Takahashi', 'normale' if a[2] == 1 else 'severa')] = r
    es = OrderedDict((n, cella(r['ris'])) for n, r in sorted(celle.items()))
    valori = set(es.values())
    if len(es) == 4:
        if len(valori) == 1:
            finale = next(iter(valori))
        else:
            finale = 'incerto (le celle non concordano)'
    else:
        finale = 'incompleto'
    return celle, es, finale


def riassunto_B(fatti):
    B = [r for k, r in fatti.items() if json.loads(k)[0] == 'B']
    ok = [r for r in B if 'ris' in r]
    mancanti = [(r['nome'], r['mancante']) for r in B if 'mancante' in r]
    per_cat = OrderedDict()
    for r in ok:
        c = per_cat.setdefault(r['categoria'], {'testi': 0, 'classi': {}, 'OE1': []})
        c['testi'] += 1
        c['classi'][r['classe']] = c['classi'].get(r['classe'], 0) + 1
        if r['classe'] != 'pochi dati':
            c['OE1'].append(r['ris']['identica']['d1']['v'])
    for c in per_cat.values():
        v = [x for x in c['OE1'] if x is not None]
        c['OE1_min'], c['OE1_mediana'], c['OE1_max'] = (min(v), statistics.median(v), max(v)) if v else (None, None, None)
        del c['OE1']
    senso = [r['nome'] for r in ok if r['genere'] == 'senso' and r['classe'] in ('non evita', 'ripete piu del caso')]
    scritti = [r['nome'] for r in ok if r['genere'] in ('scritto', 'cifrato') and r['classe'] in ('non evita', 'ripete piu del caso')]
    # lingue: mediana per lingua (come e3c84)
    import e3c84_confronti_per_lingua as e3c84
    per_l = {}
    for r in ok:
        if r['categoria'] == 'lingue' and r['classe'] != 'pochi dati':
            cat, ling = e3c84.etichetta(r['nome'])
            per_l.setdefault(ling, []).append(r['ris']['identica']['d1']['v'])
    lingue = OrderedDict((l, float(statistics.median(v))) for l, v in sorted(per_l.items()))
    return OrderedDict([('per_categoria', per_cat), ('lingue_mediana_OE1', lingue), ('testi_con_senso_che_non_evitano', senso),
                        ('scribi_che_non_evitano', scritti), ('mancanti', mancanti), ('testi', len(ok))]), ok


# --------------------------------------------------------------------------- scrittura
def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


def f2(x, n=2):
    return '–' if x is None else ('%.' + str(n) + 'f') % x


def riga_ois(nome, g):
    return '| %s | %s (%s – %s) | %.0f | %.0f |' % (nome, f2(g['v']), f2(g['lo']), f2(g['hi']), g['O'], g['E'])


def scrivi_md(ctrl, celle, es, finale, vecchia_ms, riass, ok_B):
    md = ['# IA46 — La riga è un sacco di parole? Ripetizione per distanza con un solo atteso, e chi non evita di ripetere', '',
          'Preregistrazione: `preregistrazioni/ia46.md`. Solo numeri e nomi di testi pubblici; nessun testo della trascrizione.', '',
          'O/E = coppie identiche osservate diviso coppie attese se le parole stanno in ordine a caso dentro la riga (atteso esatto, senza simulazioni). '
          'Parole di bordo tolte; righe con almeno 8 parole interne. Intervalli al 95% ricampionando i bifogli (per i testi di confronto blocchi di 25 righe).', '']
    md += ['## Controlli', '']
    if 'positivo1' in ctrl:
        p = ctrl['positivo1']
        md.append('- **Positivo 1 (memoria corta piantata):** C medio %.2f, passati %d semi su %d → %s.' % (p['C_medio'], p['semi_passati'], p['semi'], 'passa' if p['passa'] else 'NON passa'))
    if 'positivo2' in ctrl:
        p = ctrl['positivo2']
        md.append('- **Positivo 2 (Vulgata in righe finte):** O/E(1) %s (%s – %s), attesi %.0f → %s.' % (f2(p['OE1']), f2(p['lo']), f2(p['hi']), p['E'], 'passa' if p['passa'] else 'NON passa'))
    if 'negativo1' in ctrl:
        n = ctrl['negativo1']
        md.append('- **Negativo 1 (sacco: interne rimescolate, %d semi):** media di O/E per d: %s. Semi con tutte le d in 0,95–1,05: %d; semi con C che contiene 0: %d; '
                  'alla lettera del mandato (tutte le d e C, 19 semi su 20): %d semi → %s; criterio calibrato (preregistrazione): %s.' % (
                      n['semi'], ', '.join('d%s %s' % (k[1:], f2(v, 3)) for k, v in n['media_OE_per_d'].items()), n['semi_banda_ogni_d'], n['semi_C_contiene_0'],
                      n['semi_alla_lettera'], 'passa' if n['passa_alla_lettera'] else 'non passa', 'passa' if n['passa_calibrato'] else 'NON passa'))
    if 'negativo2' in ctrl:
        n = ctrl['negativo2']
        md.append('- **Negativo 2 (la misura vecchia sullo stesso testo rimescolato):** rapporto del calo (eccesso a 7–10 su eccesso a 1–4) mediana %s; sotto 0,5 in %d semi su %d '
                  '(valutabili %d). Eccesso medio 1–4 %s, 7–10 %s. **Artefatto %s.**' % (
                      f2(n['mediana']), n['semi_sotto_0_5'], n['semi'], n['semi_valutabili'], f2(n['eccesso_1_4_medio'], 5), f2(n['eccesso_7_10_medio'], 5),
                      'dimostrato' if n['artefatto_dimostrato'] else 'NON dimostrato'))
    md.append('- **Cancello dei controlli:** %s.' % ({True: 'aperto', False: 'CHIUSO: gli esiti sul manoscritto non valgono'}.get(ctrl.get('cancello'), 'non valutato')))
    md += ['', '## Parte A — manoscritto', '', 'Esito (ZL e Takahashi, normale e severa, devono concordare): **%s**%s.' % (
        finale, '' if ctrl.get('cancello') in (True, None) else ' (ma il cancello dei controlli è chiuso)'), '']
    md += ['| cella | righe | unità | coppie per d=1..6 | O/E(1) | O/E(2–3) | O/E(4–6) | C = O/E(1–3) − O/E(4–6) | esito |', '|---|---|---|---|---|---|---|---|---|']
    for n, r in celle.items():
        x = r['ris']['identica']
        md.append('| %s | %d | %d | %s | %s (%s–%s) | %s (%s–%s) | %s (%s–%s) | %s (%s–%s) | %s |' % (
            n, r['ris']['righe'], r['ris']['unita'], ', '.join(str(c) for c in r['ris']['coppie']),
            f2(x['d1']['v']), f2(x['d1']['lo']), f2(x['d1']['hi']), f2(x['d2-3']['v']), f2(x['d2-3']['lo']), f2(x['d2-3']['hi']),
            f2(x['d4-6']['v']), f2(x['d4-6']['lo']), f2(x['d4-6']['hi']), f2(x['C']['v'], 3), f2(x['C']['lo'], 3), f2(x['C']['hi'], 3), es[n]))
    md += ['', 'Ripetizioni attese (E) e osservate (O) per gruppo, parole identiche, ZL normale:', '', '| gruppo | O/E (IC) | O | E |', '|---|---|---|---|']
    z = celle.get('ZL, normale')
    if z:
        for g in ('d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd2-3', 'd4-6'):
            md.append(riga_ois(g, z['ris']['identica'][g]))
        md += ['', 'Coppie "a una modifica" (descrittivo, stesso disegno): ' + '; '.join(
            '%s: %s (%s–%s)' % (g, f2(z['ris']['una modifica'][g]['v']), f2(z['ris']['una modifica'][g]['lo']), f2(z['ris']['una modifica'][g]['hi'])) for g in ('d1', 'd2-3', 'd4-6')) + '.']
        md += ['', '### Descrittivo (ZL normale): lingua, mani, sezioni', '', '| gruppo | righe | unità | E(1–6) | O/E(1) | O/E(2–3) | O/E(4–6) | C |', '|---|---|---|---|---|---|---|---|']
        for n, x in z['descrittivo'].items():
            if x.get('unita'):
                i = x['identica']
                md.append('| %s | %d | %d | %.0f | %s | %s | %s | %s (%s–%s) |' % (n, x['righe'], x['unita'], i['d1-6']['E'], f2(i['d1']['v']), f2(i['d2-3']['v']), f2(i['d4-6']['v']),
                                                                              f2(i['C']['v'], 3), f2(i['C']['lo'], 3), f2(i['C']['hi'], 3)))
    if vecchia_ms:
        v = vecchia_ms['vecchia']
        md += ['', '### Accanto: la misura vecchia (e3a87) sul manoscritto', '',
               'Eccesso medio a 1–4 parole %s, a 7–10 parole %s, rapporto (calo) **%s**. Sul testo rimescolato (negativo 2) il rapporto mediano è %s.' % (
                   f2(v['eccesso_1_4'], 5), f2(v['eccesso_7_10'], 5), f2(v['rapporto']), f2(ctrl.get('negativo2', {}).get('mediana')))]
        md += ['', '| d | coppie | quota vera | quota riscritta | eccesso |', '|---|---|---|---|---|']
        for d, x in sorted(v['profilo'].items(), key=lambda t: int(t[0])):
            md.append('| %s | %d | %s | %s | %s |' % (d, x['coppie'], f2(x['vero'], 5), f2(x['base'], 5), f2(x['eccesso'], 5)))
    md += ['', '## Parte B — chi non evita di ripetere', '',
           'Testi tagliati in righe finte lunghe come quelle del manoscritto (fino a %d parole per testo); O/E(1) con le parole interne; "non evita" = O/E(1) ≥ 0,90 con intervallo che contiene 1 e almeno %d ripetizioni attese; '
           'con meno, "pochi dati".' % (SD.TETTO_PAROLE, E_MINIMI), '']
    md += ['| categoria | testi | classi | O/E(1) min – mediana – max |', '|---|---|---|---|']
    for c, x in riass['per_categoria'].items():
        md.append('| %s | %d | %s | %s – %s – %s |' % (c, x['testi'], ', '.join('%s %d' % (k, v) for k, v in sorted(x['classi'].items())), f2(x['OE1_min']), f2(x['OE1_mediana']), f2(x['OE1_max'])))
    md += ['', '**Testi con senso che non evitano (o ripetono più del caso):** %s.' % (', '.join(riass['testi_con_senso_che_non_evitano']) or 'nessuno'),
           '**Scritti a mano che non evitano:** %s.' % (', '.join(riass['scribi_che_non_evitano']) or 'nessuno'),
           '**Mancanti o non letti:** %s.' % ('; '.join('%s (%s)' % x for x in riass['mancanti']) or 'nessuno'),
           '**Testi di numeri (calendari, computi, tavole):** non c\'è nel corpus nessun testo fatto di sole tabelle di numeri; il più vicino è la lista di anni e consoli dei Fasti di Idazio.', '',
           '### Per testo (esclusi i libri delle reti, riassunti per gruppo nel file json)', '', '| testo | categoria | righe | O/E(1) (IC) | attesi | classe | tutte le parole |', '|---|---|---|---|---|---|---|']
    for r in ok_B:
        if r['categoria'].startswith('reti') or r['categoria'] == 'v21':
            continue
        d1 = r['ris']['identica']['d1']
        t = r['ris'].get('tutte') and r['ris']['tutte']['identica']['d1']
        md.append('| %s | %s | %d | %s (%s–%s) | %.0f | %s | %s |' % (r['nome'], r['categoria'], r['ris']['righe'], f2(d1['v']), f2(d1['lo']), f2(d1['hi']), d1['E'] or 0, r['classe'], f2(t['v']) if t else '–'))
    gruppi = OrderedDict()
    for r in ok_B:
        if r['categoria'].startswith('reti') or r['categoria'] == 'v21':
            gruppi.setdefault(r['categoria'], []).append(r)
    if gruppi:
        md += ['', '### Libri generati (v21 e reti): per gruppo', '', '| gruppo | libri | O/E(1) min – mediana – max | classi |', '|---|---|---|---|']
        for g, rs in gruppi.items():
            v = [r['ris']['identica']['d1']['v'] for r in rs if r['classe'] != 'pochi dati' and r['ris']['identica']['d1']['v'] is not None]
            cl = {}
            for r in rs:
                cl[r['classe']] = cl.get(r['classe'], 0) + 1
            md.append('| %s | %d | %s – %s – %s | %s |' % (g, len(rs), f2(min(v)) if v else '–', f2(statistics.median(v)) if v else '–', f2(max(v)) if v else '–', ', '.join('%s %d' % kv for kv in sorted(cl.items()))))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def fase_S(fatti):
    ctrl = esiti_controlli(fatti)
    celle, es, finale = esiti_manoscritto(fatti)
    vm = next((r for k, r in fatti.items() if json.loads(k)[0] == 'vecchia_ms' and 'errore' not in r), None)
    riass, ok_B = riassunto_B(fatti)
    errori = [(k[:80], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    if finale not in ('incompleto',) and ctrl.get('cancello') is False:
        valido = False
    else:
        valido = True
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('boot', BOOT), ('controlli', ctrl),
                       ('manoscritto', OrderedDict([('esito', finale), ('esito_valido', valido), ('celle', es),
                                                    ('dettaglio', OrderedDict((n, r['ris'] | {'descrittivo': r['descrittivo']}) for n, r in celle.items())),
                                                    ('vecchia', vm['vecchia'] if vm else None)])),
                       ('parte_B', OrderedDict([('riassunto', riass), ('testi', OrderedDict((r['nome'], {k: v for k, v in r.items() if k not in ('nome', 'tipo')}) for r in ok_B))])),
                       ('errori', errori)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(ctrl, celle, es, finale, vm, riass, ok_B)
    print('esito sul manoscritto: %s (valido: %s); cancello: %s; errori: %d' % (finale, valido, ctrl.get('cancello'), len(errori)), flush=True)
    return out


def main():
    t0 = time.time()
    lavori = elenco_lavori()
    # la fase S rilegge sempre l'intera cache, anche se questa corsa fa solo una parte
    fatti = esegui_tutti(lavori) if lavori else {}
    if 'S' in FASI:
        percorso = os.path.join(CACHE, 'lavori.jsonl')
        tutto = {}
        if os.path.exists(percorso):
            for riga in open(percorso, encoding='utf-8'):
                d = json.loads(riga)
                tutto[d['chiave']] = d['ris']
        fase_S(tutto)
    print('fine, %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
