# -*- coding: utf-8 -*-
"""Esperimento IA63 (ia63): gli elenchi veri (la meta' dell'ipotesi D mai provata). Si comportano come il Voynich nella ripetizione accanto (misura di IA46)?

Mandato: voynich-ia/MANDATO_IA63.md (proposta in coda della revisione di Fable 17); preregistrazione: preregistrazioni/ia63.md.
Cinque elenchi veri e pubblici (nomi, inventario di libri, ingredienti, uffici e reparti, glossario), scelti e scritti prima di misurare; quattro elenchi gia' in IA46
rimisurati come testi descrittivi e come riproduzione. Misura, soglie e controlli sono quelli di IA46, IA58 e IA59 (importati, non modificati); la prova della colonna di IA61
(colonna_misura.py) e' descrittiva. Il Voynich NON si misura: i suoi valori di riferimento stanno nei risultati di IA46 e IA61. Niente reti ne' modelli.

Fasi (`FASI63`, default C,T,K,S):
  C  controlli: Vulgata e lingua di riferimento di IA46 (riproduzione), i quattro elenchi di IA46 (riproduzione), positivo e negativo per ogni elenco (lettura A; B se esiste);
  T  la misura di IA46 su ogni elenco, lettura A (righe finte come il manoscritto) e B (righe stampate, se ci sono almeno 20 righe di 10 parole);
  K  la prova della colonna di IA61, due forme (i: testo tagliato come il manoscritto; ii: righe stampate), e il suo negativo per la forma ii;
  S  scrittura di risultati/ia63_elenchi.json e .md (solo numeri e nomi dei testi: nessun testo delle fonti).

    nohup bash strumenti/coda.sh NOME "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia63" > /dev/null 2>&1 &

Variabili: PROCESSI (4), SOLO_CONTROLLI (1 = prova del codice: lunghezze di riga inventate, niente confronto con IA46 ne' con IA61), FASI63, BOOT63 (2000),
BOOT_CTRL63 (1000), SEMI63 (40), SEMI_K63 (40), CACHE63, USCITA63, RIPRENDI (1 = salta i lavori gia' in cache).
"""
import json
import os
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
import sacco_dati as SD            # noqa: E402
import tavole_misura as TM         # noqa: E402
import colonna_misura as CM        # noqa: E402
import colonna_testi as CT         # noqa: E402
import elenchi_testi as ET         # noqa: E402
import ia46_riga_sacco as I46      # noqa: E402   (riuso: la misura di IA46, senza modificarla)
import ia58_tavole as I58          # noqa: E402   (riuso: Vulgata, lingua di riferimento)
import ia59_tavole as I59          # noqa: E402   (riuso: stato di un testo con il chiarimento di IA59, regola)

CODICE = 'ia63'
NOME = CODICE + '_elenchi'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI63', 'C,T,K,S').split(','))
BOOT = int(os.environ.get('BOOT63', 2000))
BOOT_CTRL = int(os.environ.get('BOOT_CTRL63', 1000))
SEMI = int(os.environ.get('SEMI63', 40))
SEMI_K = int(os.environ.get('SEMI_K63', 40))
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 4)
CACHE = os.environ.get('CACHE63', os.path.join(RADICE, 'dati', 'cache', CODICE, 'lavori'))
USCITA = os.environ.get('USCITA63', os.path.join(RADICE, 'risultati'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RIF_IA46 = os.path.join(RADICE, 'risultati', 'ia46_riga_sacco.json')
RIF_IA61 = os.path.join(RADICE, 'risultati', 'ia61_colonna.json')
TOLLERANZA_RIPRODUZIONE = 0.005
FALSI_MAX, Z_MEDIO_MAX = 0.05, 0.5          # negativo della prova della colonna (come IA61)

_MEM = {}


def seme_di(*parti):
    return 630000 + zlib.crc32('|'.join(str(p) for p in parti).encode()) % 100000


def lunghezze():
    if 'lung' not in _MEM:
        _MEM['lung'] = SD.lunghezze_sintetiche() if SOLO else SD.lunghezze_zl()
    return _MEM['lung']


def struttura():
    if 'str' not in _MEM:
        _MEM['str'] = CT.struttura_sintetica() if SOLO else CT.struttura_voynich()
    return _MEM['str']


def spec(nome):
    return ET.TESTI.get(nome) or ET.VARIANTI[nome]


# --------------------------------------------------------------------------- lavori
def lav_T(nome, lettura):
    rr = ET.righe(nome)
    if lettura == 'A':
        r = TM.misura_A(rr, lunghezze(), BOOT, seme_di(nome, lettura))
    else:
        r = TM.misura_B(rr, BOOT, seme_di(nome, lettura))
    return {'tipo': 'T', 'nome': nome, 'lettura': lettura, 'ris': r, 'forma': ET.forma(nome)}


def _righe_finte_di(flusso):
    rr = SD.righe_finte(flusso[:SD.TETTO_PAROLE], lunghezze())
    return rr, TM.unita_righe(len(rr))


def lav_P(nome, lettura, seme, negativo):
    rr = ET.righe(nome)
    flusso = TM.testo_a_caso(rr, seme_di('ctrl', nome, seme, negativo), senza_ripetere=negativo)
    if lettura == 'A':
        r = TM._misura_righe(*_righe_finte_di(flusso), BOOT_CTRL, seme_di('c', nome, seme), len(flusso), una_modifica=False)
    else:
        righe, k = [], 0
        for x in rr:                      # le stesse lunghezze di riga dell'elenco
            righe.append(flusso[k:k + len(x)])
            k += len(x)
        righe = [r for r in righe if len(r) >= ET.RIGA_LARGA]
        if len(righe) < TM.MIN_RIGHE_VERE:
            r = None
        else:
            r = TM._misura_righe(righe, TM.unita_righe(len(righe)), BOOT_CTRL, seme_di('c', nome, seme), sum(len(x) for x in righe), una_modifica=False)
    return {'tipo': 'N' if negativo else 'P', 'nome': nome, 'lettura': lettura, 'seme': seme, 'ris': r}


def lav_E46(nome):
    """Un elenco di IA46, rimisurato con la funzione di IA46 (stessi semi: deve ridare il suo numero)."""
    r = I46.lav_B(nome, 'elenchi', 'senso', ET.ELENCHI_IA46[nome])
    if 'ris' not in r:
        return {'tipo': 'E46', 'nome': nome, 'errore': r.get('mancante')}
    x = r['ris']['identica']
    return {'tipo': 'E46', 'nome': nome, 'OE1': x['d1']['v'], 'lo': x['d1']['lo'], 'hi': x['d1']['hi'], 'E': x['d1']['E'],
            'd23': x['d2-3'], 'd46': x['d4-6'], 'C': x['C'], 'classe': r['classe'], 'parole': r['ris']['parole'], 'righe': r['ris']['righe']}


def _compatto(celle):
    return [[c['rapporto'], c['z_riga']] for x in celle.values() for c in x.values()]


def _par_colonna(nome, forma_k):
    if forma_k == 'i':
        fl = ET.flusso(nome) if nome in ET.TESTI or nome in ET.VARIANTI else ET.flusso_ia46(nome)
        return CT.testo_in_paragrafi(fl[:SD.TETTO_PAROLE], struttura())
    return ET.paragrafi_stampati(nome)


def lav_K(nome, forma_k):
    par = _par_colonna(nome, forma_k)
    r = CM.misura(par)
    return {'tipo': 'K', 'nome': nome, 'forma': forma_k, 'coppie': r['coppie'], 'etichetta': r['etichetta'], 'segnalate': r['segnalate'], 'rz': _compatto(r['celle'])}


def lav_KN(nome, seme):
    rng = np.random.default_rng(seme_di('kneg', nome, seme))
    r = CM.misura(CM.rimescola_interne(ET.paragrafi_stampati(nome), rng))
    return {'tipo': 'KN', 'nome': nome, 'seme': seme, 'coppie': r['coppie'], 'etichetta': r['etichetta'], 'segnalate': r['segnalate'], 'zr': [x[1] for x in _compatto(r['celle'])]}


def esegui_lavoro(arg):
    try:
        k = arg[0]
        if k == 'T':
            return lav_T(arg[1], arg[2])
        if k == 'P':
            return lav_P(arg[1], arg[2], arg[3], False)
        if k == 'N':
            return lav_P(arg[1], arg[2], arg[3], True)
        if k == 'V':
            return I58.lav_V()
        if k == 'Lg':
            return I58.lav_Lg(arg[1])
        if k == 'E46':
            return lav_E46(arg[1])
        if k == 'K':
            return lav_K(arg[1], arg[2])
        if k == 'KN':
            return lav_KN(arg[1], arg[2])
    except Exception:
        import traceback
        return {'tipo': arg[0], 'errore': traceback.format_exc()[-700:], 'arg': [str(a)[:80] for a in arg]}
    raise KeyError(arg)


def chiave_lavoro(arg):
    return json.dumps(arg, ensure_ascii=False, default=str)


def elenco_lavori():
    L = []
    tutti = list(ET.TESTI) + list(ET.VARIANTI)
    if 'C' in FASI:
        L.append(('V',))
        L.append(('Lg', I58.lingua_di_riferimento()[0]))
        for nome in ET.ELENCHI_IA46:
            L.append(('E46', nome))
        for nome in ET.TESTI:
            for s in range(1, SEMI + 1):
                L += [('P', nome, 'A', s), ('N', nome, 'A', s)]
            if ET.ha_lettura_B(nome):
                for s in range(1, SEMI // 2 + 1):
                    L += [('P', nome, 'B', s), ('N', nome, 'B', s)]
    if 'T' in FASI:
        for nome in tutti:
            L.append(('T', nome, 'A'))
            if ET.ha_lettura_B(nome):
                L.append(('T', nome, 'B'))
    if 'K' in FASI:
        for nome in tutti:
            L += [('K', nome, 'i'), ('K', nome, 'ii')]
        for nome in ET.ELENCHI_IA46:
            L.append(('K', nome, 'i'))
        for nome in ET.TESTI:
            for s in range(1, SEMI_K + 1):
                L.append(('KN', nome, s))
    return L


def esegui_tutti(lavori):
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, 'lavori.jsonl')
    fatti = {}
    if RIPRENDI and os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            d = json.loads(riga)
            if 'errore' not in d['ris']:
                fatti[d['chiave']] = d['ris']
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    print('lavori: %d (%d gia fatti), %d processi, boot %d/%d%s' % (len(lavori), len(lavori) - len(da_fare), PROCESSI, BOOT, BOOT_CTRL, ', SOLO_CONTROLLI' if SOLO else ''), flush=True)
    peso = {'V': 0, 'Lg': 0, 'E46': 0, 'T': 1, 'K': 2, 'KN': 2, 'P': 3, 'N': 3}
    da_fare.sort(key=lambda a: peso[a[0]])
    t0 = time.time()
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, (a, r) in enumerate(zip(da_fare, pool.imap(esegui_lavoro, da_fare, chunksize=1)), 1):
            f.write(json.dumps({'chiave': chiave_lavoro(a), 'ris': r}, ensure_ascii=False, default=float) + '\n')
            f.flush()
            fatti[chiave_lavoro(a)] = r
            if 'errore' in r:
                print('ERRORE in %s: %s' % (a[:3], r['errore'][-300:]), flush=True)
            if i % 50 == 0 or i == len(da_fare):
                print('  %d/%d lavori, %.0f s' % (i, len(da_fare), time.time() - t0), flush=True)
    return fatti


# --------------------------------------------------------------------------- esiti
def _per(fatti, tipo, nome=None, ultimo=None):
    out = []
    for k, r in fatti.items():
        a = json.loads(k)
        if a[0] == tipo and (nome is None or a[1] == nome) and (ultimo is None or a[2] == ultimo) and 'errore' not in r:
            out.append((a, r))
    return out


def controlli(fatti):
    c = OrderedDict()
    v = _per(fatti, 'V')
    if v:
        r = v[0][1]
        c['vulgata'] = OrderedDict(OE1=r['OE1'], lo=r['lo'], hi=r['hi'], E=r['E'], passa=r['passa'])
        if not SOLO and os.path.exists(RIF_IA46):
            ia = json.load(open(RIF_IA46, encoding='utf-8'))['controlli']['positivo2']
            c['vulgata'].update(IA46_OE1=ia['OE1'], scarto_da_IA46=abs(r['OE1'] - ia['OE1']), riprodotta=bool(abs(r['OE1'] - ia['OE1']) <= TOLLERANZA_RIPRODUZIONE))
    lg = _per(fatti, 'Lg')
    if lg and 'OE1' in lg[0][1] and os.path.exists(RIF_IA46):
        r = lg[0][1]
        ref = json.load(open(RIF_IA46, encoding='utf-8'))['parte_B']['testi'][r['nome']]['ris']['identica']['d1']
        c['lingua_di_riferimento'] = OrderedDict(nome=r['nome'], OE1=r['OE1'], lo=r['lo'], hi=r['hi'], IA46_OE1=ref['v'], scarto=abs(r['OE1'] - ref['v']),
                                                 riprodotta=bool(abs(r['OE1'] - ref['v']) <= TOLLERANZA_RIPRODUZIONE))
    e46 = OrderedDict()
    if _per(fatti, 'E46') and os.path.exists(RIF_IA46):
        ref = json.load(open(RIF_IA46, encoding='utf-8'))['parte_B']['testi']
        for a, r in _per(fatti, 'E46'):
            x = ref.get(a[1])
            e46[a[1]] = OrderedDict(OE1=r['OE1'], lo=r['lo'], hi=r['hi'], E=r['E'], d23=r['d23'], d46=r['d46'], C=r['C'], classe=r['classe'], parole=r['parole'],
                                    IA46_OE1=x['ris']['identica']['d1']['v'] if x else None,
                                    scarto=abs(r['OE1'] - x['ris']['identica']['d1']['v']) if x else None,
                                    riprodotta=bool(x and abs(r['OE1'] - x['ris']['identica']['d1']['v']) <= TOLLERANZA_RIPRODUZIONE))
    c['elenchi_IA46'] = e46
    per_t = OrderedDict()
    for nome in ET.TESTI:
        e = OrderedDict()
        for lett in ('A', 'B'):
            e['positivo_' + lett] = TM.valuta_pos([r['ris'] for a, r in _per(fatti, 'P', nome, lett)])
            e['negativo_' + lett] = TM.valuta_neg([r['ris'] for a, r in _per(fatti, 'N', nome, lett)])
        per_t[nome] = e
    c['per_testo'] = per_t
    return c


def stato_testo(nome, T, C):
    """Come `ia59_tavole.stato_tavola` (decide la A se misurabile, altrimenti la B con i suoi controlli)."""
    return I59.stato_tavola(nome, T, {'per_tavola': C['per_testo']})


def esito(stati):
    """Regola scritta prima (preregistrazioni/ia63.md), sui cinque elenchi che contano."""
    come = [n for n, s in stati.items() if s == 'come il Voynich']
    misur = [n for n, s in stati.items() if s in ('come il Voynich', 'non come il Voynich', 'letture discordi')]
    if len(come) >= 2:
        return 'esiste un genere (almeno due elenchi veri nella fascia del Voynich con profilo piatto)'
    if len(misur) >= 2:
        return 'il tratto separa il Voynich anche dagli elenchi' + (' (salvo uno: %s)' % come[0] if come else '')
    return 'non decidibile (meno di due elenchi misurabili)'


def colonna_neg(fatti, nome):
    ks = _per(fatti, 'KN', nome)
    n = len(ks)
    if n == 0:
        return None
    segn = sum(1 for a, r in ks if r['segnalate'])
    zs = np.array([r['zr'] for a, r in ks], dtype=float)
    zmed = np.nanmean(zs, axis=0)
    passa = bool(segn <= FALSI_MAX * n and np.all(np.abs(zmed) <= Z_MEDIO_MAX))
    return OrderedDict(semi=n, semi_con_casella_segnalata=int(segn), z_medio_max=float(np.max(np.abs(zmed))), passa=passa)


def aggrega(fatti):
    ctrl = controlli(fatti)
    tav = OrderedDict()
    for nome in list(ET.TESTI) + list(ET.VARIANTI):
        T = OrderedDict()
        forma = None
        for a, r in _per(fatti, 'T', nome):
            T[(a[2],)] = r['ris']
            forma = forma or r['forma']
        K = OrderedDict((a[2], r) for a, r in _per(fatti, 'K', nome))
        tav[nome] = (T, forma, K)
    stati = OrderedDict()
    for nome in ET.TESTI:
        T = tav[nome][0]
        stati[nome] = stato_testo(nome, T, ctrl)
    cancello = bool(ctrl.get('vulgata', {}).get('passa')) and (SOLO or (ctrl.get('vulgata', {}).get('riprodotta') and ctrl.get('lingua_di_riferimento', {}).get('riprodotta')))
    return ctrl, tav, stati, cancello


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


def f2(x, n=2):
    return '–' if x is None else ('%.' + str(n) + 'f') % x


def cella_md(g):
    return '%s (%s–%s)' % (f2(g['v']), f2(g['lo']), f2(g['hi']))


def riferimento_voynich():
    return I58.riferimento_voynich() if (not SOLO and os.path.exists(RIF_IA46)) else None


def fase_S(fatti):
    ctrl, tav, stati, cancello = aggrega(fatti)
    rif = riferimento_voynich()
    risposta = esito(stati)
    errori = [(k[:90], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    colonne = OrderedDict()
    for nome in list(ET.TESTI) + list(ET.VARIANTI) + list(ET.ELENCHI_IA46):
        col = OrderedDict((forma_k, OrderedDict((k, r[k]) for k in ('coppie', 'etichetta', 'segnalate', 'rz'))) for forma_k in ('i', 'ii') for a, r in _per(fatti, 'K', nome, forma_k))
        if col or nome in ET.TESTI:
            colonne[nome] = OrderedDict([('forme', col), ('negativo_ii', colonna_neg(fatti, nome))])
    rif61 = None
    if not SOLO and os.path.exists(RIF_IA61):
        d = json.load(open(RIF_IA61, encoding='utf-8'))
        rif61 = OrderedDict((k, d[k]) for k in ('esito',) if k in d)
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('boot', BOOT), ('boot_controlli', BOOT_CTRL), ('semi', SEMI), ('semi_colonna', SEMI_K),
                       ('riferimento_voynich_IA46', rif), ('riferimento_IA61', rif61), ('controlli', ctrl), ('cancello', cancello),
                       ('esito', OrderedDict([('etichetta', risposta), ('valido', cancello), ('stati', stati)])),
                       ('testi', OrderedDict((n, OrderedDict([('genere', spec(n)['genere']), ('conta', spec(n)['conta']), ('forma', forma),
                                                              ('letture', OrderedDict((k[0], v) for k, v in T.items()))]))
                                            for n, (T, forma, K) in tav.items())),
                       ('colonna', colonne), ('errori', errori)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(out, tav, ctrl, stati, rif, risposta, cancello, colonne)
    print('esito: %s (valido: %s); errori: %d' % (risposta, cancello, len(errori)), flush=True)
    return out


def scrivi_md(out, tav, ctrl, stati, rif, risposta, cancello, colonne):
    md = ['# IA63 — Gli elenchi veri: si comportano come il Voynich nella ripetizione accanto?', '',
          'Preregistrazione: `preregistrazioni/ia63.md`. Solo numeri e nomi dei testi; nessuna parola delle fonti. Cinque elenchi veri e pubblici (nomi, inventario di libri, ingredienti, '
          'inventario di uffici e reparti, glossario); quattro elenchi di IA46 e una variante come descrittivi.', '',
          'Misura e soglie di IA46 (O/E esatto dentro la riga, parole interne). **Fascia del Voynich:** O/E(1) centrale 0,77–1,20 con almeno 30 ripetizioni attese; '
          '**profilo piatto 2–6:** O/E(2–3) e O/E(4–6) in 0,85–1,20 e O/E(2–3) − O/E(4–6) con intervallo che contiene 0.', '']
    if rif:
        md += ['## Il Voynich (valori di IA46, non rimisurati)', '', '| cella | O/E(1) | O/E(2–3) | O/E(4–6) | C |', '|---|---|---|---|---|']
        for n, x in rif['celle'].items():
            md.append('| %s | %s | %s | %s | %s |' % (n, cella_md(x['d1']), cella_md(x['d2-3']), cella_md(x['d4-6']), cella_md(x['C'])))
        md += ['', 'Esito di IA46: %s.' % rif['esito_IA46'], '']
    md += ['## Controlli', '']
    v = ctrl.get('vulgata')
    if v:
        md.append('- **Vulgata:** O/E(1) %s (%s–%s), attesi %.0f → %s%s.' % (f2(v['OE1']), f2(v['lo']), f2(v['hi']), v['E'], 'passa' if v['passa'] else 'NON passa',
                                                                   '' if 'IA46_OE1' not in v else '; in IA46 %s, scarto %.4f (%s)' % (f2(v['IA46_OE1']), v['scarto_da_IA46'], 'riprodotta' if v['riprodotta'] else 'NON riprodotta')))
    lg = ctrl.get('lingua_di_riferimento')
    if lg:
        md.append('- **Lingua di riferimento di IA46 (%s):** O/E(1) %s (%s–%s); in IA46 %s, scarto %.4f (%s).' % (lg['nome'], f2(lg['OE1']), f2(lg['lo']), f2(lg['hi']), f2(lg['IA46_OE1']), lg['scarto'], 'riprodotta' if lg['riprodotta'] else 'NON riprodotta'))
    md += ['', '| testo | positivo A: medie O/E 1, 2–3, 4–6 · semi ok | negativo A: O/E(1) medio · semi ok | positivo B | negativo B |', '|---|---|---|---|---|']
    for n, e in ctrl['per_testo'].items():
        pa, na, pb, nb = e['positivo_A'], e['negativo_A'], e['positivo_B'], e['negativo_B']
        md.append('| %s | %s · %s/%s %s | %s · %s/%s %s | %s | %s |' % (
            n, ', '.join(f2(pa['medie_OE'][g]) for g in ('d1', 'd2-3', 'd4-6')) if pa.get('medie_OE') else '–', min(pa.get('semi_d1_contiene_1', 0), pa.get('semi_C_contiene_0', 0)), pa['semi'], 'passa' if pa['passa'] else 'NON passa',
            f2(na.get('OE1_medio')), na.get('semi_bene', 0), na['semi'], 'passa' if na['passa'] else 'NON passa',
            ('passa' if pb['passa'] else 'NON passa') if pb['semi'] else 'non misurabile', ('passa' if nb['passa'] else 'NON passa') if nb['semi'] else 'non misurabile'))
    if ctrl.get('elenchi_IA46'):
        md += ['', '**Riproduzione dei quattro elenchi di IA46** (stesse funzioni e semi: devono ridare il loro O/E(1) entro %.3f):' % TOLLERANZA_RIPRODUZIONE, '',
               '| elenco di IA46 | parole | attese | O/E(1) | O/E(2–3) | O/E(4–6) | IA46 O/E(1) | scarto | riprodotto | classe |', '|---|---|---|---|---|---|---|---|---|---|']
        for n, x in ctrl['elenchi_IA46'].items():
            md.append('| %s | %d | %.0f | %s (%s–%s) | %s | %s | %s | %s | %s | %s |' % (n, x['parole'], x['E'] or 0, f2(x['OE1']), f2(x['lo']), f2(x['hi']), cella_md(x['d23']), cella_md(x['d46']),
                                                                                f2(x['IA46_OE1']), f2(x['scarto'], 4), 'sì' if x['riprodotta'] else 'NO', x['classe']))
    md += ['', '**Cancello:** %s.' % ('aperto' if cancello else 'CHIUSO: gli esiti non valgono'), '', '## I testi', '',
           '| testo | genere | righe stampate | parole | distinte | righe con ≥10 parole | stato |', '|---|---|---|---|---|---|---|']
    for n, (T, forma, K) in tav.items():
        if forma:
            md.append('| %s | %s | %d | %d | %d | %d | %s |' % (n, spec(n)['genere'], forma['righe_stampate'], forma['parole'], forma['parole_distinte'], forma['righe_con_almeno_10_parole'],
                                                         stati.get(n, '(descrittivo, non conta)')))
    for lett, titolo in (('A', 'Lettura A — righe finte lunghe come quelle del manoscritto (decide)'), ('B', 'Lettura B — righe stampate (solo righe con almeno 10 parole)')):
        md += ['', '### ' + titolo, '', '| testo | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |', '|---|---|---|---|---|---|---|---|---|---|---|']
        for n, (T, forma, K) in tav.items():
            r = T.get((lett,))
            if r is None:
                continue
            i, g = r['identica'], r['giudizio']
            md.append('| %s | %d | %.0f | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                n, r['righe'], i['d1']['E'] or 0, cella_md(i['d1']), cella_md(i['d2-3']), cella_md(i['d4-6']), cella_md(i['C']), cella_md(r['C23']),
                '–' if g['fascia'] is None else ('sì' if g['fascia'] else 'no'), '–' if g['piatto'] is None else ('sì' if g['piatto'] else 'no'),
                'pochi dati' if not g['misurabile'] else ('SÌ' if g['come_voynich'] else 'no')))
    md += ['', '### Prova della colonna di IA61 (descrittiva): etichetta, coppie, caselle segnalate (* = forte)', '',
           '| testo | forma i (testo tagliato come il manoscritto) | forma ii (righe stampate) | negativo ii |', '|---|---|---|---|']
    for n, c in colonne.items():
        fi, fii = c['forme'].get('i'), c['forme'].get('ii')
        ng = c['negativo_ii']

        def cel(x):
            return '–' if x is None else '%s, %d coppie%s' % (x['etichetta'], x['coppie'], ('; ' + ', '.join(q.replace('|', ' · ') for q in x['segnalate'])) if x['segnalate'] else '')
        md.append('| %s | %s | %s | %s |' % (n, cel(fi), cel(fii), '–' if ng is None else '%s (%d/%d semi con una casella segnalata, z medio massimo in valore assoluto %s)' % ('passa' if ng['passa'] else 'NON passa', ng['semi_con_casella_segnalata'], ng['semi'], f2(ng['z_medio_max']))))
    md += ['', '## Esito', '', '**%s**%s.' % (risposta, '' if cancello else ' (ma il cancello dei controlli è chiuso: non vale)'), '']
    for n, s in stati.items():
        md.append('- %s: %s' % (n, s))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def main():
    t0 = time.time()
    if not SOLO or 'T' in FASI or 'C' in FASI:
        ET.verifica_fonti()                    # le fonti (una volta, con ripresa e impronte)
    lavori = elenco_lavori()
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
