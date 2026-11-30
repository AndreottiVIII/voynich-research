# -*- coding: utf-8 -*-
"""Esperimento IA61 (ia61): la prova della colonna (chiusura dell'ipotesi D).

Ipotesi D: «una riga del Voynich e' una riga di tavola». Una tavola ha colonne: la stessa posizione in due righe di fila contiene cose dello stesso tipo
(ripete molto piu' del caso, oppure non ripete mai). Vale per ogni tavola, anche di soli numeri, e non dipende da quante ripetizioni attese ci sono.
Misura: quella dell'e3a29 (colonne 2, 3, 4 e penultima di due righe consecutive con almeno 5 parole; due chiavi; caso = parole interne rimescolate dentro
la riga), letta nei due versi. Il Voynich NON si rimisura con criteri nuovi: si rifa' l'e3a29 come riproduzione e deve ridare i suoi numeri.

Mandato: voynich-ia/MANDATO_IA61.md; preregistrazione: preregistrazioni/ia61.md. Moduli: `colonna_misura.py` (misura e regola), `colonna_testi.py` (le otto tavole,
i sacchi, il testo con righe piantate), prove `colonna_prove.py`. Niente reti ne' modelli: conti esatti. Nessun download.

Fasi (`FASI61`, default C,T,V,S):
  C  controlli: negativo (ogni tavola con le caselle interne rimescolate dentro la riga), positivo con tetto (righe di tavola piantate a dosi calanti in un testo a
     sacco con la struttura del manoscritto), dose zero;
  T  le otto tavole nelle righe vere (e, come verifica, il codice dell'e3a29 con i rimescolamenti sulle stesse tavole);
  V  riproduzione dell'e3a29 sul Voynich (codice e seme dell'e3a29: deve ridare i suoi numeri);
  S  scrittura di risultati/ia61_colonna.json e .md (solo numeri e nomi di tavole: nessun testo delle fonti).

    nohup bash strumenti/coda.sh ia_AV "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia61" > /dev/null 2>&1 &

Variabili: PROCESSI (4), SOLO_CONTROLLI (1 = prova del codice: struttura inventata, niente Voynich), FASI61, SEMI_NEG61 (40), SEMI_PIANTA61 (30), SEMI_VULG61 (10),
SEMI_ZERO61 (40), MC61 (1000), CACHE61, USCITA61, RIPRENDI (1 = salta i lavori gia' in cache).
"""
import json
import os
import random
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
import colonna_misura as CM    # noqa: E402
import colonna_testi as CT     # noqa: E402

CODICE = 'ia61'
NOME = CODICE + '_colonna'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI61', 'C,T,V,S').split(','))
SEMI_NEG = int(os.environ.get('SEMI_NEG61', 40))
SEMI_PIANTA = int(os.environ.get('SEMI_PIANTA61', 30))
SEMI_VULG = int(os.environ.get('SEMI_VULG61', 10))
SEMI_ZERO = int(os.environ.get('SEMI_ZERO61', 40))
MC = int(os.environ.get('MC61', 1000))
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 4)
CACHE = os.environ.get('CACHE61', os.path.join(RADICE, 'dati', 'cache', CODICE, 'lavori'))
USCITA = os.environ.get('USCITA61', os.path.join(RADICE, 'risultati'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RIF_E3A29 = CT.RIF_E3A29
DOSI = (1.0, 0.5, 0.25, 0.1, 0.05, 0.02, 0.01)
VISIBILE = 0.9                       # quota di semi in cui una casella e' segnalata perche' la dose si dica "visibile"
FALSI_MAX = 0.05                     # dose zero e negativo: quota massima di semi con una casella segnalata (2 su 40)
Z_MEDIO_MAX = 0.5                    # negativo: la media dei z di ogni casella sta entro questo valore da zero
SEME_E3A29 = 3129
TOLL_RAPPORTO, TOLL_Z = 0.02, 0.3   # riproduzione dell'e3a29

_MEM = {}


def seme_di(*parti):
    return 610000 + zlib.crc32('|'.join(str(p) for p in parti).encode()) % 100000


def struttura():
    if 'str' not in _MEM:
        _MEM['str'] = CT.struttura_sintetica() if SOLO else CT.struttura_voynich()
    return _MEM['str']


# --------------------------------------------------------------------------- il codice dell'e3a29 (rimescolamenti), per la riproduzione e per le tavole
def mc_e3a29(coppie, rnd, n):
    """Quello che fa `main` dell'e3a29, con le sue funzioni (`quote`, `interne`, `COLONNE`) e la sua sequenza di numeri casuali; ritorna le stesse cifre."""
    import statistics
    import e3a29_colonne_interne as E
    ris = OrderedDict()
    for nome, chiave in (('stessi primi 2 segni', lambda w: w[:2]), ('parola uguale', lambda w: w)):
        vero = E.quote(coppie, chiave)
        nul = [E.quote([(E.interne(a, rnd), E.interne(b, rnd)) for a, b in coppie], chiave) for _ in range(n)]
        x = OrderedDict()
        for k, c in enumerate(E.COLONNE):
            xs = [m[k] for m in nul]
            m, sd = statistics.mean(xs), statistics.pstdev(xs)
            r = vero[k] / m if m else None
            z = (vero[k] - m) / sd if sd else 0.0
            es = 'ripete nella stessa colonna' if r is not None and r > 1.2 and z > 3 else ('evita' if r is not None and r < 0.8 and z < -3 else 'indifferente')
            x['colonna %s' % ('penultima' if c == -2 else c + 1)] = OrderedDict([('osservata', vero[k]), ('nullo', m), ('rapporto', r), ('z', z), ('esito', es)])
        ris[nome] = x
    return ris


def lav_V():
    """Riproduzione dell'e3a29 sul manoscritto: stesso codice, stesso seme, stesso ordine delle coppie."""
    import e3a29_colonne_interne as E
    rnd = random.Random(SEME_E3A29)
    coppie = []
    for pp in E.e341.pagine().values():
        for par in pp:
            rr = [[w for w in (tuple(E.D(x)) for x in r) if w] for r in par]
            for i in range(2, len(rr)):
                if len(rr[i]) >= 5 and len(rr[i - 1]) >= 5:
                    coppie.append((rr[i], rr[i - 1]))
    ris = mc_e3a29(coppie, rnd, 1000)
    ref = json.load(open(RIF_E3A29, encoding='utf-8'))
    confronto, ok = OrderedDict(), True
    for nome, x in ris.items():
        for col, v in x.items():
            r0 = ref['misure'][nome][col]
            d = OrderedDict([('osservata_uguale', bool(abs(v['osservata'] - r0['osservata']) < 1e-9)), ('scarto_rapporto', abs(v['rapporto'] - r0['rapporto'])),
                             ('scarto_z', abs(v['z'] - r0['z'])), ('esito_uguale', v['esito'] == r0['esito'])])
            d['ok'] = bool(d['osservata_uguale'] and d['scarto_rapporto'] <= TOLL_RAPPORTO and d['scarto_z'] <= TOLL_Z and d['esito_uguale'])
            ok = ok and d['ok']
            confronto['%s | %s' % (nome, col)] = d
    return {'tipo': 'V', 'coppie_di_righe': len(coppie), 'coppie_e3a29': ref['coppie_di_righe'], 'misure': ris, 'confronto': confronto,
            'riprodotta': bool(ok and len(coppie) == ref['coppie_di_righe'])}


# --------------------------------------------------------------------------- lavori
def _compatto(celle):
    """Rapporto e z di riga di ogni casella, nell'ordine chiavi x colonne."""
    return [[c['rapporto'], c['z_riga']] for x in celle.values() for c in x.values()]


def lav_T(nome):
    r = CM.misura(CT.paragrafi_tavola(nome))
    r['forma'] = CT.forma(nome)
    return {'tipo': 'T', 'nome': nome, 'ris': r}


def lav_MC(nome):
    coppie = CM.coppie_e3a29(CT.paragrafi_tavola(nome))
    if len(coppie) < 2:
        return {'tipo': 'MC', 'nome': nome, 'coppie': len(coppie), 'ris': None}
    return {'tipo': 'MC', 'nome': nome, 'coppie': len(coppie), 'ris': mc_e3a29(coppie, random.Random(SEME_E3A29), MC)}


def lav_N(nome, seme):
    rng = np.random.default_rng(seme_di('neg', nome, seme))
    r = CM.misura(CM.rimescola_interne(CT.paragrafi_tavola(nome), rng))
    return {'tipo': 'N', 'nome': nome, 'seme': seme, 'coppie': r['coppie'], 'etichetta': r['etichetta'], 'segnalate': r['segnalate'], 'zr': [x[1] for x in _compatto(r['celle'])]}


def lav_P(nome, dose, seme, nome_sacco):
    rng = np.random.default_rng(seme_di('pianta', nome, dose, seme, nome_sacco))
    m = CT.costruisci_misto(struttura(), CT.tavola(nome), dose, CT.sacco(nome_sacco), rng)
    if m is None:
        return {'tipo': 'P', 'nome': nome, 'dose': dose, 'seme': seme, 'sacco': nome_sacco, 'errore_tavola': 'nessuna coppia nella tavola'}
    par, piantate = m
    r = CM.misura(par)
    return {'tipo': 'P', 'nome': nome, 'dose': dose, 'seme': seme, 'sacco': nome_sacco, 'piantate': piantate, 'coppie': r['coppie'],
            'etichetta': r['etichetta'], 'segnalate': r['segnalate'], 'rz': _compatto(r['celle'])}


def lav_Z(nome_sacco, seme):
    rng = np.random.default_rng(seme_di('zero', nome_sacco, seme))
    par, _ = CT.costruisci_misto(struttura(), [], 0.0, CT.sacco(nome_sacco), rng)
    r = CM.misura(par)
    return {'tipo': 'Z', 'sacco': nome_sacco, 'seme': seme, 'coppie': r['coppie'], 'etichetta': r['etichetta'], 'segnalate': r['segnalate'], 'rz': _compatto(r['celle'])}


def lav_L(nome):
    """Controllo descrittivo: un testo con senso (non Voynich), parole in ordine, tagliato in righe e paragrafi come il manoscritto (solo le lunghezze)."""
    import sacco_dati as SD
    _, flusso = SD.carica_B(('meaningful', nome))
    par = CT.testo_in_paragrafi([tuple(w) for w in flusso], struttura())
    r = CM.misura(par)
    return {'tipo': 'L', 'nome': nome, 'parole': int(sum(len(x) for p in par for x in p)), 'coppie': r['coppie'], 'etichetta': r['etichetta'], 'segnalate': r['segnalate'],
            'rz': _compatto(r['celle'])}


def esegui_lavoro(arg):
    try:
        k = arg[0]
        if k == 'V':
            return lav_V()
        if k == 'T':
            return lav_T(arg[1])
        if k == 'MC':
            return lav_MC(arg[1])
        if k == 'N':
            return lav_N(arg[1], arg[2])
        if k == 'P':
            return lav_P(arg[1], arg[2], arg[3], arg[4])
        if k == 'Z':
            return lav_Z(arg[1], arg[2])
        if k == 'L':
            return lav_L(arg[1])
    except Exception:
        import traceback
        return {'tipo': arg[0], 'errore': traceback.format_exc()[-700:], 'arg': [str(a)[:80] for a in arg]}
    raise KeyError(arg)


def chiave_lavoro(arg):
    return json.dumps(arg, ensure_ascii=False, default=str)


def elenco_lavori():
    L = []
    if 'V' in FASI and not SOLO:
        L.append(('V',))
    if 'T' in FASI:
        for nome in CT.TAVOLE:
            L += [('T', nome), ('MC', nome)]
    if 'C' in FASI:
        for nome in CT.TAVOLE:
            for s in range(1, SEMI_NEG + 1):
                L.append(('N', nome, s))
            for dose in DOSI:
                for s in range(1, SEMI_PIANTA + 1):
                    L.append(('P', nome, dose, s, 'zipf'))
                for s in range(1, SEMI_VULG + 1):
                    L.append(('P', nome, dose, s, 'vulgata'))
        for sc in ('zipf', 'vulgata'):
            for s in range(1, SEMI_ZERO + 1):
                L.append(('Z', sc, s))
        for nome in CT.LINGUE:
            L.append(('L', nome))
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
    print('lavori: %d (%d gia fatti), %d processi%s' % (len(lavori), len(lavori) - len(da_fare), PROCESSI, ', SOLO_CONTROLLI' if SOLO else ''), flush=True)
    peso = {'V': 0, 'MC': 1, 'T': 2, 'L': 2, 'N': 3, 'P': 3, 'Z': 3}
    da_fare.sort(key=lambda a: peso[a[0]])
    t0 = time.time()
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, (a, r) in enumerate(zip(da_fare, pool.imap(esegui_lavoro, da_fare, chunksize=1)), 1):
            f.write(json.dumps({'chiave': chiave_lavoro(a), 'ris': r}, ensure_ascii=False, default=float) + '\n')
            f.flush()
            fatti[chiave_lavoro(a)] = r
            if 'errore' in r:
                print('ERRORE in %s: %s' % (a[:3], r['errore'][-300:]), flush=True)
            if i % 100 == 0 or i == len(da_fare):
                print('  %d/%d lavori, %.0f s' % (i, len(da_fare), time.time() - t0), flush=True)
    return fatti


# --------------------------------------------------------------------------- esiti
def _per(fatti, tipo, **filtri):
    out = []
    for k, r in fatti.items():
        a = json.loads(k)
        if a[0] == tipo and 'errore' not in r:
            if all(r.get(c) == v for c, v in filtri.items()):
                out.append(r)
    return out


def controllo_negativo(fatti, nome, coppie):
    ns = _per(fatti, 'N', nome=nome)
    if coppie < CM.COPPIE_MIN:
        return OrderedDict([('semi', len(ns)), ('misurabile', False), ('passa', None)])
    con = sum(1 for r in ns if r['segnalate'])
    zr = np.array([r['zr'] for r in ns], dtype=float) if ns else np.zeros((0, 8))
    zm = zr.mean(0).tolist() if len(ns) else []
    ok = bool(len(ns) > 0 and con <= FALSI_MAX * len(ns) and all(abs(z) <= Z_MEDIO_MAX for z in zm))
    return OrderedDict([('semi', len(ns)), ('misurabile', True), ('semi_con_segnalate', con), ('z_medio_massimo', max((abs(z) for z in zm), default=None)), ('passa', ok)])


def curve_dose(fatti, nome, sacco_nome):
    out = OrderedDict()
    for dose in DOSI:
        rs = _per(fatti, 'P', nome=nome, dose=dose, sacco=sacco_nome)
        rs_ok = [r for r in rs if 'segnalate' in r]
        if not rs_ok:
            continue
        vis = sum(1 for r in rs_ok if r['segnalate'])
        forti = sum(1 for r in rs_ok if any(s.endswith('*') for s in r['segnalate']))
        rr = [r['rz'][0][0] for r in rs_ok if r['rz'][0][0] is not None]
        out[dose] = OrderedDict([('semi', len(rs_ok)), ('visibili', vis), ('quota', vis / len(rs_ok)), ('con_casella_forte', forti),
                                 ('coppie_piantate', rs_ok[0]['piantate']), ('rapporto_medio_prefisso_colonna2', float(np.mean(rr)) if rr else None)])
    return out


def tetto(curva):
    """La dose piu' alta non visibile (quota < 90%); None se tutte le dosi provate sono visibili; 'nessuna' se nemmeno il 100% lo e'."""
    if not curva:
        return None
    non_vis = [d for d, x in curva.items() if x['quota'] < VISIBILE]
    if not non_vis:
        return OrderedDict([('dose', None), ('lettura', 'visibile a tutte le dosi provate (tetto sotto %.0f%%)' % (100 * min(curva)))])
    d = max(non_vis)
    return OrderedDict([('dose', d), ('lettura', 'non visibile nemmeno al 100%' if d >= 1.0 else 'la dose piu\' alta non visibile e\' %.0f%%' % (100 * d)),
                        ('coppie', curva[d]['coppie_piantate'])])


def dose_equivalente(curva, bersaglio):
    """Dose (quota delle coppie) che porta il rapporto medio della casella 'stessi primi 2 segni, colonna 2' al valore `bersaglio` (interpolazione sul logaritmo
    della dose fra due dosi provate); None se il bersaglio sta fuori dalle dosi provate. Serve a leggere la sola casella debole dell'e3a29 (rapporto 1,25)."""
    import math
    punti = [(d, x['rapporto_medio_prefisso_colonna2']) for d, x in sorted(curva.items()) if x.get('rapporto_medio_prefisso_colonna2') is not None]
    for (d0, r0), (d1, r1) in zip(punti, punti[1:]):
        if (r0 - bersaglio) * (r1 - bersaglio) <= 0 and r1 != r0:
            t = (bersaglio - r0) / (r1 - r0)
            return math.exp(math.log(d0) + t * (math.log(d1) - math.log(d0)))
    return None


def esito(etichette, origini, voynich_forte, cancello):
    """Regola preregistrata."""
    conta = [n for n, e in etichette.items() if e in ('colonne forti', 'colonne deboli', 'nessuna colonna')]
    ciechi = [n for n in conta if etichette[n] == 'nessuna colonna']
    deboli = [n for n in conta if etichette[n] == 'colonne deboli']
    vere = [n for n in conta if origini[n] == 'vera']
    if not cancello:
        return 'non valido (cancello dei controlli chiuso)', conta
    if ciechi:
        return 'la misura non vede una tavola; D resta aperta per quel genere (%s)' % '; '.join(CT.sigla(n) for n in ciechi), conta
    if len(conta) < 3 or not vere:
        return 'non decidibile', conta
    if voynich_forte:
        return 'il Voynich ha caselle forti (da guardare a mano)', conta
    if deboli:
        return 'la colonna separa il Voynich dalle tavole, in parte (solo colonne deboli per: %s)' % '; '.join(CT.sigla(n) for n in deboli), conta
    return 'la colonna separa il Voynich dalle tavole', conta


def aggrega(fatti):
    V = (_per(fatti, 'V') or [None])[0]
    rif = json.load(open(RIF_E3A29, encoding='utf-8'))
    tavole = OrderedDict()
    for nome in CT.TAVOLE:
        T = (_per(fatti, 'T', nome=nome) or [None])[0]
        MCr = (_per(fatti, 'MC', nome=nome) or [None])[0]
        if T is None:
            continue
        r = T['ris']
        mc = None
        if MCr and MCr['ris']:
            scarti = [abs(MCr['ris'][n][col]['z'] - r['celle'][n][col]['z_coppia']) / max(1.0, abs(r['celle'][n][col]['z_coppia']))
                      for n in MCr['ris'] for col in MCr['ris'][n]]
            mc = OrderedDict([('coppie_e3a29', MCr['coppie']), ('scarto_relativo_massimo_z', max(scarti)), ('misure', MCr['ris'])])
        neg = controllo_negativo(fatti, nome, r['coppie'])
        c_z, c_v = curve_dose(fatti, nome, 'zipf'), curve_dose(fatti, nome, 'vulgata')
        tavole[nome] = OrderedDict([('origine', CT.TAVOLE[nome]), ('forma', r['forma']), ('coppie', r['coppie']), ('etichetta', r['etichetta']),
                                    ('segnalate', r['segnalate']), ('celle', r['celle']), ('verifica_e3a29_rimescolamenti', mc), ('negativo', neg),
                                    ('curva_zipf', c_z), ('tetto_zipf', tetto(c_z)),
                                    ('dose_equivalente_al_rapporto_1_25_di_colonna_2', dose_equivalente(c_z, 1.25)),
                                    ('curva_vulgata', c_v), ('tetto_vulgata', tetto(c_v))])
    zero = OrderedDict()
    for sc in ('zipf', 'vulgata'):
        zs = _per(fatti, 'Z', sacco=sc)
        con = sum(1 for r in zs if r['segnalate'])
        zero[sc] = OrderedDict([('semi', len(zs)), ('semi_con_segnalate', con), ('passa', bool(zs and con <= FALSI_MAX * len(zs)))])
    lingue = OrderedDict()
    for r in _per(fatti, 'L'):
        rap = [x[0] for x in r['rz'] if x[0] is not None]
        lingue[r['nome']] = OrderedDict([('parole', r['parole']), ('coppie', r['coppie']), ('etichetta', r['etichetta']), ('segnalate', r['segnalate']),
                                         ('rapporto_massimo', max(rap, default=None)), ('rapporto_minimo', min(rap, default=None))])
    # coerenza: una tavola con colonne fuori dal sacco deve essere visibile al 100% nel sacco
    coerenza = OrderedDict()
    for nome, t in tavole.items():
        if t['etichetta'] in ('colonne forti', 'colonne deboli') and 1.0 in t['curva_zipf']:
            coerenza[nome] = bool(t['curva_zipf'][1.0]['quota'] >= VISIBILE)
    neg_ok = all(t['negativo']['passa'] for t in tavole.values() if t['negativo']['misurabile'])
    zero_ok = all(z['passa'] for z in zero.values()) if zero else False
    coer_ok = all(coerenza.values())
    riprod = None if SOLO else bool(V and V['riprodotta'])
    cancello = bool(neg_ok and zero_ok and coer_ok and (SOLO or riprod))
    etichette = OrderedDict((n, t['etichetta']) for n, t in tavole.items())
    origini = OrderedDict((n, t['origine']) for n, t in tavole.items())
    # il Voynich: nessuna casella con rapporto >= 2 o <= 0,5 (dal suo file)
    rapporti = [c['rapporto'] for x in rif['misure'].values() for c in x.values()]
    voynich_forte = bool(any(r >= CM.FORTE_SU or r <= CM.FORTE_GIU for r in rapporti))
    etichetta, conta = esito(etichette, origini, voynich_forte, cancello)
    return OrderedDict([('tavole', tavole), ('zero', zero), ('lingue_con_senso', lingue), ('coerenza', coerenza), ('riproduzione', V), ('cancello', cancello), ('negativo_ok', neg_ok), ('zero_ok', zero_ok),
                        ('coerenza_ok', coer_ok), ('riprodotta', riprod), ('rapporti_voynich_e3a29', [min(rapporti), max(rapporti)]), ('voynich_forte', voynich_forte),
                        ('esito', etichetta), ('tavole_che_contano', conta)])


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


def f2(x, nd=2):
    return '–' if x is None else ('%.' + str(nd) + 'f') % x


def scrivi_md(a, N0):
    md = ['# IA61 — La prova della colonna (chiusura dell\'ipotesi D)', '',
          'Preregistrazione: `preregistrazioni/ia61.md`. Solo numeri e nomi di tavole; nessun testo delle fonti. Le tavole E1, C2, N1, M1 sono **ricostruite col calcolo, non trascritte**; '
          'V-F, V-L, V-K, F-N sono **tavole vere** (Project Gutenberg n. 29622, 1912). Misura dell\'e3a29 (colonne 2, 3, 4 e penultima; coppie di righe con almeno 5 parole), nullo esatto, '
          'regola sul rapporto con la soglia di Bonferroni (z ≥ %.2f, coda ≤ %.6f).' % (CM.Z_C, CM.ALFA), '']
    V = a['riproduzione']
    md += ['## Il Voynich rifatto con il codice dell\'e3a29 (riproduzione)', '']
    if V:
        md += ['Coppie di righe: %d (e3a29: %d). **%s**.' % (V['coppie_di_righe'], V['coppie_e3a29'], 'Riprodotta' if V['riprodotta'] else 'NON riprodotta'), '',
               '| chiave · colonna | osservata | nullo | rapporto | z | esito | scarto rapporto | scarto z |', '|---|---|---|---|---|---|---|---|']
        for nome, x in V['misure'].items():
            for col, v in x.items():
                c = V['confronto']['%s | %s' % (nome, col)]
                md.append('| %s · %s | %.4f | %.4f | %.2f | %.1f | %s | %.4f | %.3f |' % (nome, col, v['osservata'], v['nullo'], v['rapporto'], v['z'], v['esito'], c['scarto_rapporto'], c['scarto_z']))
    else:
        md.append('(non fatta in questa corsa)')
    md += ['', 'Rapporti del Voynich nel file dell\'e3a29: da %s a %s (nessuno ≥ 2 o ≤ 0,5).' % (f2(a['rapporti_voynich_e3a29'][0]), f2(a['rapporti_voynich_e3a29'][1])), '',
           '## Le tavole', '', '| tavola | origine | righe | caselle | coppie | etichetta | caselle segnalate |', '|---|---|---|---|---|---|---|']
    for n, t in a['tavole'].items():
        md.append('| %s | %s | %d | %d | %d | **%s** | %s |' % (n, t['origine'], t['forma']['righe'], t['forma']['caselle'], t['coppie'], t['etichetta'], '; '.join(s.replace('|', ' · ') for s in t['segnalate']) or '–'))
    md += ['', '### Valori colonna per colonna', '', '| tavola | chiave | colonna | osservate | attese | rapporto | z di riga | esito |', '|---|---|---|---|---|---|---|---|']
    for n, t in a['tavole'].items():
        for ch, x in t['celle'].items():
            for col, c in x.items():
                md.append('| %s | %s | %s | %d | %.1f | %s | %s | %s%s |' % (CT.sigla(n), ch, col, c['osservate'], c['attese'], f2(c['rapporto']), f2(c['z_riga'], 1), c['esito'], ' (forte)' if c['forte'] else ''))
    md += ['', '## Controlli', '', '- **Negativo** (caselle interne rimescolate dentro la riga): ' +
           '; '.join('%s %s' % (CT.sigla(n), ('non misurabile' if not t['negativo']['misurabile'] else '%d/%d semi con segnalate, |z medio| max %s, %s' % (
               t['negativo']['semi_con_segnalate'], t['negativo']['semi'], f2(t['negativo']['z_medio_massimo']), 'passa' if t['negativo']['passa'] else 'NON passa')))
                      for n, t in a['tavole'].items()),
           '- **Dose zero** (solo sacco): ' + '; '.join('%s %d/%d semi con segnalate, %s' % (sc, z['semi_con_segnalate'], z['semi'], 'passa' if z['passa'] else 'NON passa') for sc, z in a['zero'].items()),
           '- **Coerenza** (una tavola con colonne è visibile al 100%% nel sacco): %s' % ('; '.join('%s %s' % (CT.sigla(n), 'sì' if v else 'NO') for n, v in a['coerenza'].items()) or '–'),
           '', '**Cancello:** %s.' % ('aperto' if a['cancello'] else 'CHIUSO: gli esiti non valgono'), '',
           '## Il tetto: righe di tavola nascoste senza essere viste (sacco con la struttura del manoscritto, %d coppie)' % N0, '',
           'Quota di semi in cui almeno una casella è segnalata, per dose di coppie di tavola piantate (blocchi di %d righe consecutive). Visibile = almeno il %d%%.' % (CT.BLOCCO, int(100 * VISIBILE)), '']
    for sc, chiave in (('zipf', 'curva_zipf'), ('vulgata', 'curva_vulgata')):
        md += ['### Sacco %s' % ('a Zipf (tassi tarati sui nulli dell\'e3a29)' if sc == 'zipf' else 'di latino (Vulgata a caso)'), '',
               '| tavola | ' + ' | '.join('%.0f%%' % (100 * d) for d in DOSI) + ' | tetto |', '|---|' + '---|' * (len(DOSI) + 1)]
        for n, t in a['tavole'].items():
            c = t[chiave]
            if not c:
                md.append('| %s | %s | – |' % (CT.sigla(n), ' | '.join('–' for _ in DOSI)))
                continue
            tt = t['tetto_' + sc]
            md.append('| %s | %s | %s |' % (CT.sigla(n), ' | '.join(('%.2f' % c[d]['quota']) if d in c else '–' for d in DOSI),
                                            tt['lettura'] + ((' (circa %d coppie)' % tt['coppie']) if tt.get('coppie') else '') if tt else '–'))
        md.append('')
    md += ['### Che quota di righe di tavola basterebbe a dare la sola casella debole del Voynich?', '',
           'Dose che porta il rapporto medio di «stessi primi 2 segni, colonna 2» a 1,25 (il valore dell\'e3a29), per interpolazione fra le dosi provate (sacco a Zipf): ' +
           '; '.join('%s %s' % (CT.sigla(n), ('%.1f%%' % (100 * t['dose_equivalente_al_rapporto_1_25_di_colonna_2'])) if t['dose_equivalente_al_rapporto_1_25_di_colonna_2'] else 'fuori dalle dosi provate')
                     for n, t in a['tavole'].items()) + '.', '',
           '## Testi con senso tagliati come il manoscritto (descrittivo, fuori dal cancello)', '',
           '| testo | parole | coppie | etichetta | rapporto minimo – massimo | caselle segnalate |', '|---|---|---|---|---|---|']
    for n, x in a['lingue_con_senso'].items():
        md.append('| %s | %d | %d | %s | %s – %s | %s |' % (n.replace('.txt', ''), x['parole'], x['coppie'], x['etichetta'], f2(x['rapporto_minimo']), f2(x['rapporto_massimo']),
                                                          '; '.join(s.replace('|', ' · ') for s in x['segnalate']) or '–'))
    md += ['', '## Esito', '', '**%s**.' % a['esito'], '', 'Tavole che contano: %s.' % ('; '.join(CT.sigla(n) for n in a['tavole_che_contano']) or 'nessuna'), '',
           'Limite: una tavola le cui colonne non hanno tipo fisso (caselle indipendenti) non si vedrebbe; e le tavole ricostruite col calcolo sono scelte da noi. Non è una decifrazione.', '']
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def fase_S(fatti):
    a = aggrega(fatti)
    N0 = sum(CM.paia(p) for p in struttura())
    errori = [(k[:90], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('coppie_del_sacco', N0), ('semi', OrderedDict([('negativo', SEMI_NEG), ('pianta_zipf', SEMI_PIANTA),
                       ('pianta_vulgata', SEMI_VULG), ('zero', SEMI_ZERO)])), ('dosi', list(DOSI)), ('soglie', OrderedDict([('z', CM.Z_C), ('alfa', CM.ALFA), ('ripete', CM.RIPETE),
                       ('non_ripete', CM.NON_RIPETE), ('forte_su', CM.FORTE_SU), ('forte_giu', CM.FORTE_GIU), ('attese_min', CM.ATTESE_MIN)])),
                       ('tassi_sacco_zipf', CT.sacco('zipf').tassi), ('tassi_voynich_e3a29', CT.tassi_voynich())])
    out.update(a)
    ref_coppie = json.load(open(RIF_E3A29, encoding='utf-8'))['coppie_di_righe']
    out['coppie_del_sacco_uguali_a_quelle_dell_e3a29'] = bool(SOLO or N0 == ref_coppie)
    out['errori'] = errori
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(a, N0)
    print('esito: %s (cancello %s); errori: %d' % (a['esito'], 'aperto' if a['cancello'] else 'chiuso', len(errori)), flush=True)
    return out


def main():
    t0 = time.time()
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
