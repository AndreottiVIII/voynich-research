# -*- coding: utf-8 -*-
"""Esperimento IA49 (ia49): lo "stato breve" del Voynich e' una concordanza? Il raccordo e' un sandhi? Le prove fatte contro gli
scribi (e3b49, e3b15, e3c48, e3c55, e3b58, e3c60), rifatte contro le lingue.

Mandato R4 della rilettura di Fable (RILETTURA_FABLE/MANDATO_R4.md). Preregistrazione: preregistrazioni/ia49.md. Non e' una
decifrazione: un esito dice solo se una prova sul Voynich separa o no la sua scelta da quella di una lingua.

Parte A (una scelta fra due forme, per le lingue con almeno 2.000 coppie accanto): A1 profilo (K corretto a 1 e a 2-3 parole), A2 parole
diverse (distanza 4+), A3 la scelta e' della parola? (risparmio in bit oltre la catena di ordine 2), A4 quanto e' libera (quota di
incertezza tolta). Parte B (raccordo): informazione fra una scelta di bordo e il segno della parola vicina, effetto diviso incertezza.

Fasi (un solo comando le fa tutte):
  C  controlli (mondi finti P1 stato libero, P2 concordanza, P3 e P3b raccordo; negativo con le scelte rimescolate sulle lingue;
     controllo del metro con tutto Plinio), `dati/cache/ia49/controlli.jsonl` (ripresa con RIPRENDI=1);
  G  il cancello: per ogni parte dice se i controlli passano (soglie scritte nella preregistrazione);
  M  le misure sui testi: Voynich (ZL, Takahashi) solo con cancello aperto e senza SENZA_VOYNICH49=1; lingue sempre;
  S  `risultati/ia49_stato_concordanza.md` e `.json`: solo numeri (mai i segni ne' il testo della trascrizione o delle lingue,
     tranne le coppie di segni delle alternanze scelte dalla regola automatica).

    nohup bash strumenti/coda.sh ia49 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia49" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): CACHE49 (cartella dei lavori), USCITA49 (dove scrivere i risultati), PERM49
(rimescolamenti della misura K sui testi, 50), PERM_C49 (idem nei controlli, 20), BOOT49 (ricampionamenti delle pagine, 2000),
PERM_B49 (rimescolamenti del raccordo, 1000), N_SEMI49 (semi per mondo finto, 10), N_NEG49 (rimescolamenti del negativo per testo, 3),
FASE49 (C, G, M, S o tutto), PAROLE_PARI49 (taglia dei campioni "alla pari" per A3 e A4; vuoto = parole del Voynich ZL; 38000 con
SENZA_VOYNICH49=1), PAROLE_GRANDE49 (taglia dei campioni per A1, A2 e B; 200000), SENZA_VOYNICH49 (1 = il manoscritto non si legge:
per le prove del codice).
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
import sandhi_dati as SD          # noqa: E402
import sandhi_scelte as SC        # noqa: E402
import sandhi_misure as M         # noqa: E402
import sandhi_controlli as CT     # noqa: E402

NOME = 'ia49_stato_concordanza'
CACHE = os.environ.get('CACHE49', os.path.join(RADICE, 'dati', 'cache', 'ia49'))
USCITA = os.environ.get('USCITA49', os.path.join(RADICE, 'risultati'))
PERM = int(os.environ.get('PERM49', 50))
PERM_C = int(os.environ.get('PERM_C49', 20))
BOOT = int(os.environ.get('BOOT49', 2000))
PERM_B = int(os.environ.get('PERM_B49', 1000))
N_SEMI = int(os.environ.get('N_SEMI49', 10))
N_NEG = int(os.environ.get('N_NEG49', 3))
FASE = os.environ.get('FASE49', 'tutto')
PAROLE_GRANDE = int(os.environ.get('PAROLE_GRANDE49', 200000))
_pari = os.environ.get('PAROLE_PARI49', '')
PAROLE_PARI = int(_pari) if _pari else (38000 if SD.SENZA_VOYNICH else 0)      # 0 = come il Voynich ZL (si legge nella fase M)
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 8)
RIPRENDI = os.environ.get('RIPRENDI') == '1'

LINGUE_A = ('Plinio', 'Vulgata', 'Diodati', 'swahili NT')
LINGUE_B = ('Plinio', 'Vulgata', 'Diodati', 'swahili NT', 'sanscrito, Mahabharata', 'sanscrito, Charaka', 'sanscrito, Mahabharata (caratteri)',
            'sanscrito, Charaka (caratteri)', 'tagalog NT', 'tagalog, tubercolosi')
VOYNICH = ('Voynich ZL', 'Voynich IT')
RIPETIZIONE = ('sanscrito, Mahabharata', 'sanscrito, Charaka', 'tagalog NT', 'tagalog, tubercolosi')     # riga descrittiva (aggiunta del coordinatore)
MIN_COPPIE = 2000          # coppie accanto (A) e eventi (B) per valutare una lingua
MIN_EVENTI = 2000          # eventi di una scelta per entrare in A3, A4 e nell'esito di B
# soglie degli esiti e dei controlli (preregistrazione)
S_A3_ALTRO, S_A4_ALTRO = 0.010, 0.36
S_A3_UGUALE, S_A4_UGUALE, S_Z_A2 = 0.005, 0.25, 3.0
S_B_VOY, S_B_Z, S_B_SCRIBI = 0.03, 5.0, 0.015
S_P1 = dict(k=0.05, a3=0.005, a4=0.15)
S_P2 = dict(k=0.05, a3=0.02, a4=0.30)
S_P3, S_P3B, S_NEG_B = 0.10, 0.03, 0.005
QUOTA_SEMI = 0.9           # "in almeno 9 semi su 10"
METRO_PLINIO = (0.148, 0.104, 0.064)
TOLL_PLINIO = 0.02


# ------------------------------------------------------------------------------------------------------ utilita'
def _j(x):
    if isinstance(x, dict):
        return OrderedDict((str(k), _j(v)) for k, v in x.items())
    if isinstance(x, (list, tuple)):
        return [_j(v) for v in x]
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, float):
        return None if not np.isfinite(x) else x
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(_j(dati), f, ensure_ascii=False, indent=1)
        f.write('\n')


def seme(*parti):
    return zlib.crc32('|'.join(str(p) for p in parti).encode('utf-8')) % (2 ** 31)


_VOY = {}


def voynich(nome):
    if not _VOY:
        _VOY.update(SD.voynich_testi())
    return _VOY[nome]


def parole_pari():
    """Taglia dei campioni 'alla pari': le parole del Voynich ZL, se non e' data."""
    if PAROLE_PARI:
        return PAROLE_PARI
    return SD.n_parole(voynich('Voynich ZL'))


def campioni(chiave, n_pari):
    """(grande, pari): due campioni a pagine finte intere, a passo regolare lungo il testo, dalle stesse righe finte."""
    lung = SD.lunghezze_righe()
    rr = SD.righe_finte(SD.leggi_parole(chiave), lung)
    return SD.testo_da_righe(chiave, rr, PAROLE_GRANDE), SD.testo_da_righe(chiave, rr, n_pari)


def campione_grande(chiave):
    return SD.testo_da_righe(chiave, SD.righe_finte(SD.leggi_parole(chiave), SD.lunghezze_righe()), PAROLE_GRANDE)


def scelte_di(chiave, grande):
    """Le scelte di un testo, trovate sul campione grande: (a mano, automatiche di fine, automatiche d'inizio, aggiunte, coppie)."""
    righe = SD.righe_testo(grande)
    if chiave in VOYNICH:
        mano = SC.classi_voynich()
        extra = OrderedDict([('-l/-r', SC.classe_lr())])
    else:
        mano = SC.classi_a_mano(chiave, righe)
        extra = SC.classi_extra(chiave, righe)
    cf, sf, pf = SC.classi_automatiche(righe, 'fine')
    ci, si, pi = SC.classi_automatiche(righe, 'inizio')
    coppie = OrderedDict([('fine', [list(map(str, c)) for c in sf]), ('coppie_minime_fine', pf), ('inizio', [list(map(str, c)) for c in si]), ('coppie_minime_inizio', pi)])
    return mano, cf, ci, extra, coppie


def _unisci(*dd):
    out = OrderedDict()
    for d in dd:
        out.update(d)
    return out


# ------------------------------------------------------------------------------------------------------ lavori
def lavoro_mondo(arg):
    nome, s = arg
    testo, scelta, _ = CT.mondo(nome, s)
    rng = np.random.default_rng(seme('mondo', nome, s))
    cl = OrderedDict([('x', scelta)])
    if nome in ('P1', 'P2'):
        k = M.misura_k(SD.pagine_k(testo), cl, rng, perm=PERM_C, boot=300)
        a3 = M.a3(testo, cl, seme('a3', nome, s))['x']
        a4 = M.a4(testo, cl)['x']
        return dict(tipo='mondo', mondo=nome, seme=s, K1=k['K1'], K23=k['K23'], A3=a3['A3'], A4=a4['insieme'], A4_parola=a4['parola'], A4_contesto=a4['contesto'])
    r = M.raccordo(M.unita_righe(testo), scelta, 'fine', rng, perm=min(PERM_B, 500))
    return dict(tipo='mondo', mondo=nome, seme=s, eff=r['effetto_su_entropia'], z=r['z'], eventi=r['eventi'])


def lavoro_negativo(arg):
    chiave, k = arg
    rng = np.random.default_rng(seme('neg', chiave, k))
    if chiave in VOYNICH:
        grande = voynich(chiave)
    else:
        grande = campione_grande(chiave)
    mano, cf, ci, extra, _ = scelte_di(chiave, grande)
    if chiave in VOYNICH:
        mano_k = OrderedDict((n, mano[n]) for n in SC.TRE_VOYNICH)
    else:
        mano_k = mano
    cmp_k = OrderedDict(mano_k)
    sh = M.rimescola_testo(grande, cmp_k, rng)
    kk = M.misura_k(SD.pagine_k(sh), cmp_k, rng, perm=PERM_C, boot=500)
    out = dict(tipo='neg', testo=chiave, k=k)
    if kk.get('valutabile'):
        out.update(K1_z=kk['K1_z'], K23_z=kk['K23_z'], K4_z=kk['distanza 4+']['z'], K1=kk['K1'])
    primo = next(iter(cf.items()))
    sh2 = M.rimescola_testo(grande, OrderedDict([primo]), rng, dentro='pagina')
    r = M.raccordo(M.unita_righe(sh2), primo[1], 'fine', rng, perm=min(PERM_B, 500))
    if r.get('valutabile'):
        out.update(B_eff=r['effetto_su_entropia'], B_z=r['z'])
    return out


def lavoro_metro_plinio(_):
    """K corretto (hand -us/-a) su TUTTO Plinio, per i tre primi intervalli di distanza: confronto con e3c49 (+0,148 / +0,104 / +0,064)."""
    rng = np.random.default_rng(seme('metro', 'Plinio'))
    lung = SD.lunghezze_righe()
    rr = SD.righe_finte(SD.leggi_parole('Plinio'), lung)
    t = SD.testo_da_righe('Plinio (tutto)', rr, 0)
    cl = SC.classi_a_mano('Plinio', rr)
    k = M.misura_k(SD.pagine_k(t), cl, rng, perm=PERM_C, boot=300)
    return dict(tipo='metro', K_per_d=k['K_per_d'], coppie_d1=k['coppie_d1'])


def misura_testo(chiave, n_pari):
    """Tutte le misure di un testo (Voynich o lingua): A1/A2 e B sul campione grande, A3 e A4 su quello alla pari."""
    t0 = time.time()
    if chiave in VOYNICH:
        grande = pari = voynich(chiave)
    else:
        grande, pari = campioni(chiave, n_pari)
    mano, cf, ci, extra, coppie = scelte_di(chiave, grande)
    rng = np.random.default_rng(seme('testo', chiave))
    out = OrderedDict([('parole_grande', SD.n_parole(grande)), ('parole_pari', SD.n_parole(pari)), ('pagine_grande', len(grande.pagine)), ('alternanze', coppie),
                       ('nomi', OrderedDict([('mano', list(mano)), ('automatiche', list(cf)), ('aggiunte', list(extra))]))])
    # A1 e A2: insiemi di scelte
    insiemi = OrderedDict()
    if chiave in VOYNICH:
        insiemi['tre a mano (k/t, sh/ch, -ey/-dy)'] = OrderedDict((n, mano[n]) for n in SC.TRE_VOYNICH)
        for n in mano:
            insiemi['sola ' + n] = OrderedDict([(n, mano[n])])
    elif mano:
        insiemi['a mano'] = mano
    if cf:
        insiemi['automatiche di fine'] = cf
    if extra and chiave not in VOYNICH:
        insiemi['aggiunta'] = extra
    pk = SD.pagine_k(grande)
    out['A1A2'] = OrderedDict()
    for nome, cl in insiemi.items():
        out['A1A2'][nome] = M.misura_k(pk, cl, rng, perm=PERM, boot=BOOT)
    # A3 e A4: ogni scelta a mano + le automatiche di fine (+ le aggiunte)
    ca = _unisci(mano, cf, extra)
    out['A3'] = M.a3(pari, ca, seme('a3', chiave)) if ca else OrderedDict()
    out['A4'] = M.a4(pari, ca) if ca else OrderedDict()
    # B: scelte di bordo (automatiche inizio e fine, piu' le a mano al bordo)
    ub = M.unita_righe(grande)
    out['B'] = OrderedDict()
    cb = [(n, f, 'fine', 'automatica') for n, f in cf.items()] + [(n, f, 'inizio', 'automatica') for n, f in ci.items()]
    for n, f in _unisci(mano, extra).items():
        if n in SC.DOVE:
            cb.append((n, f, SC.DOVE[n], 'a mano' if n in mano else 'aggiunta'))
    for n, f, dove, tipo in cb:
        r = M.raccordo(ub, f, dove, rng, perm=PERM_B)
        r['dove'], r['tipo'] = dove, tipo
        out['B'][n] = r
    if chiave in RIPETIZIONE:
        out['ripetizione'] = ripetizione_tutto(chiave)
    out['tempo_s'] = round(time.time() - t0, 1)
    return out


def ripetizione_tutto(chiave):
    """Riga DESCRITTIVA (fuori dai criteri e dal cancello): ripetizione della stessa parola accanto, O/E con atteso esatto, parole interne
    (una per lato tolta), come in IA46 (sacco_misura.misura_righe), su TUTTO il testo (righe finte lunghe come quelle del Voynich, blocchi
    di 25 righe), non sul campione."""
    import sacco_misura as SM
    rr = SD.righe_finte(SD.leggi_parole(chiave), SD.lunghezze_righe())
    unita = [i // 25 for i in range(len(rr))]
    r, _ = SM.misura_righe(rr, unita, 1, BOOT, seme('ripetizione', chiave))
    out = OrderedDict([('parole', sum(len(x) for x in rr)), ('righe_tenute', r.get('righe')), ('coppie_per_distanza', r.get('coppie'))])
    for tipo in ('identica', 'una modifica'):
        if tipo in r:
            out[tipo] = OrderedDict((g, r[tipo][g]) for g in ('d1', 'd2-3', 'd4-6'))
    return out


def lavoro_testo(arg):
    chiave, n_pari = arg
    return dict(tipo='testo', testo=chiave, ris=misura_testo(chiave, n_pari))


def lavoro(arg):
    tipo = arg[0]
    if tipo == 'mondo':
        d = lavoro_mondo(arg[1:])
    elif tipo == 'neg':
        d = lavoro_negativo(arg[1:])
    elif tipo == 'metro':
        d = lavoro_metro_plinio(None)
    else:
        d = lavoro_testo(arg[1:])
    d['_chiave'] = chiave_lavoro(arg)
    return d


def chiave_lavoro(arg):
    return 'testo|%s' % arg[1] if arg[0] == 'testo' else '|'.join(str(a) for a in arg[:3])


def esegui_lavori(lavori, nome_file):
    percorso = os.path.join(CACHE, nome_file)
    fatti = OrderedDict()
    if RIPRENDI and os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            for riga in f:
                d = json.loads(riga)
                fatti[d['_chiave']] = d
    elif os.path.exists(percorso):
        os.remove(percorso)
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    os.makedirs(CACHE, exist_ok=True)
    print('%d lavori (%d gia fatti), %d processi' % (len(da_fare), len(fatti), PROCESSI), flush=True)
    t0 = time.time()
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, d in enumerate(pool.imap_unordered(lavoro, da_fare, chunksize=1)):
            fatti[d['_chiave']] = d
            f.write(json.dumps(_j(d), ensure_ascii=False) + '\n')
            f.flush()
            if (i + 1) % 10 == 0 or i + 1 == len(da_fare):
                print('  %d/%d (%.0f s)' % (i + 1, len(da_fare), time.time() - t0), flush=True)
    return list(fatti.values())


# ------------------------------------------------------------------------------------------------------ fase C e G
def lavori_controlli():
    lv = [('metro',)]
    lv += [('mondo', m, s) for m in CT.MONDI for s in range(1, N_SEMI + 1)]
    lv += [('neg', c, k) for c in LINGUE_A for k in range(1, N_NEG + 1)]
    return lv


def fase_C():
    t0 = time.time()
    res = esegui_lavori(lavori_controlli(), 'controlli.jsonl')
    print('fase C finita in %.0f s' % (time.time() - t0), flush=True)
    return res


def quota(lista, cond):
    return sum(1 for x in lista if cond(x)) / len(lista) if lista else None


def fase_G(res):
    mondi = {m: [d for d in res if d['tipo'] == 'mondo' and d['mondo'] == m] for m in CT.MONDI}
    p1 = {'K': quota(mondi['P1'], lambda d: d['K1'] > S_P1['k'] and d['K23'] > S_P1['k']), 'A3': quota(mondi['P1'], lambda d: d['A3'] <= S_P1['a3']),
          'A4': quota(mondi['P1'], lambda d: d['A4'] < S_P1['a4'])}
    p2 = {'K': quota(mondi['P2'], lambda d: d['K1'] > S_P2['k']), 'A3': quota(mondi['P2'], lambda d: d['A3'] >= S_P2['a3']),
          'A4': quota(mondi['P2'], lambda d: d['A4'] > S_P2['a4'])}
    p3 = quota(mondi['P3'], lambda d: d['eff'] >= S_P3)
    p3b = quota(mondi['P3b'], lambda d: d['eff'] >= S_P3B)
    neg = [d for d in res if d['tipo'] == 'neg']
    zs = [abs(d[k]) for d in neg for k in ('K1_z', 'K23_z', 'K4_z') if d.get(k) is not None]
    neg_k = dict(prove=len(zs), sotto_2=quota(zs, lambda z: z < 2), massimo=max(zs) if zs else None)
    effs = [d['B_eff'] for d in neg if d.get('B_eff') is not None]
    neg_b = dict(prove=len(effs), massimo=max(effs) if effs else None, tutti_sotto=all(abs(e) < S_NEG_B for e in effs) if effs else None)
    metro = [d for d in res if d['tipo'] == 'metro']
    mp = None
    if metro:
        kd = metro[0]['K_per_d']
        mp = dict(K_per_d=kd, atteso=METRO_PLINIO, entro=all(abs(a - b) <= TOLL_PLINIO for a, b in zip(kd, METRO_PLINIO)))
    ok = lambda d: all(v is not None and v >= QUOTA_SEMI for v in d.values())
    parte_a = bool(ok(p1) and ok(p2) and neg_k['sotto_2'] is not None and neg_k['sotto_2'] >= 0.85 and (neg_k['massimo'] or 0) < 3)
    parte_b = bool(p3 is not None and p3 >= QUOTA_SEMI and p3b is not None and p3b >= QUOTA_SEMI and neg_b['tutti_sotto'])
    g = OrderedDict([('P1', p1), ('P2', p2), ('P3_quota_semi', p3), ('P3b_quota_semi', p3b), ('negativo_K', neg_k), ('negativo_raccordo', neg_b),
                     ('metro_Plinio', mp), ('parte_A_ammessa', parte_a), ('parte_B_ammessa', parte_b)])
    medie = OrderedDict()
    for m, lst in mondi.items():
        medie[m] = OrderedDict((k, float(np.mean([d[k] for d in lst]))) for k in lst[0] if k not in ('tipo', 'mondo', 'seme', '_chiave')) if lst else None
    g['medie_mondi'] = medie
    print('cancello: parte A %s, parte B %s' % ('AMMESSA' if parte_a else 'NON ammessa', 'AMMESSA' if parte_b else 'NON ammessa'), flush=True)
    print(json.dumps(_j(g), ensure_ascii=False, indent=1), flush=True)
    _scrivi(os.path.join(CACHE, 'cancello.json'), g)
    return g


# ------------------------------------------------------------------------------------------------------ fase M
def fase_M(g):
    leggi_voy = not SD.SENZA_VOYNICH and (g['parte_A_ammessa'] or g['parte_B_ammessa'])
    if not leggi_voy and not SD.SENZA_VOYNICH:
        print('fase M: il cancello non ammette niente: il Voynich non si tocca', flush=True)
    testi = list(LINGUE_B)
    if leggi_voy:
        testi = list(VOYNICH) + testi
    n_pari = PAROLE_PARI if PAROLE_PARI else (parole_pari() if leggi_voy else 38000)
    lavori = [('testo', t, n_pari) for t in testi]
    if leggi_voy:
        lavori += [('neg', t, k) for t in VOYNICH for k in range(1, N_NEG + 1)]
    t0 = time.time()
    res = esegui_lavori(lavori, 'testi.jsonl')
    print('fase M finita in %.0f s' % (time.time() - t0), flush=True)
    return res, n_pari, leggi_voy


# ------------------------------------------------------------------------------------------------------ esiti
def valuta_insieme(r, nomi, chiave_k):
    """Esito di un insieme di scelte (a mano oppure automatiche di fine) di un testo: A3 e A4 massimi fra le scelte con almeno
    MIN_EVENTI eventi, A2 sull'insieme preso insieme (K a distanza 4+), coppie accanto dell'insieme."""
    k = r['A1A2'].get(chiave_k)
    out = OrderedDict([('coppie_accanto', k['coppie_d1'] if k else 0), ('A2_z', k['distanza 4+']['z'] if k and k.get('valutabile') else None), ('scelte', [])])
    sv = OrderedDict()
    for c in nomi:
        x, a4 = r['A3'].get(c, {}), r['A4'].get(c, {})
        if x.get('valutabile') and x['occorrenze'] >= MIN_EVENTI and a4.get('valutabile'):
            sv[c] = (x['A3'], a4['insieme'])
    out['scelte'] = list(sv)
    if sv:
        out['A3_max'], out['A4_max'] = max(v[0] for v in sv.values()), max(v[1] for v in sv.values())
    if not k or not k.get('valutabile') or k['coppie_d1'] < MIN_COPPIE:
        out['esito'] = 'non valutabile'
        out['motivo'] = 'coppie accanto %d (< %d)' % (out['coppie_accanto'], MIN_COPPIE)
        return out
    if not sv:
        out['esito'] = 'non valutabile'
        out['motivo'] = 'nessuna scelta con almeno %d eventi' % MIN_EVENTI
        return out
    a3m, a4m, z2 = out['A3_max'], out['A4_max'], out['A2_z']
    if a3m >= S_A3_ALTRO or a4m >= S_A4_ALTRO:
        out['esito'] = 'di un altro genere'
    elif a3m < S_A3_UGUALE and a4m < S_A4_UGUALE and z2 is not None and z2 >= S_Z_A2:
        out['esito'] = 'non si distinguono'
    else:
        out['esito'] = 'incerto'
    return out


def chiave_mano(chiave):
    return 'tre a mano (k/t, sh/ch, -ey/-dy)' if chiave in VOYNICH else 'a mano'


def esito_a_testo(chiave, r):
    """Esito principale: le scelte a mano (e3b91, e3b93); esito secondario: le tre alternanze automatiche di fine."""
    return OrderedDict([('mano', valuta_insieme(r, r['nomi']['mano'], chiave_mano(chiave))),
                        ('automatiche', valuta_insieme(r, r['nomi']['automatiche'], 'automatiche di fine'))])


def esito_b_testo(r):
    valide = [(n, x) for n, x in r['B'].items() if x.get('tipo') == 'automatica' and x.get('valutabile')]
    if not valide:
        return OrderedDict([('esito', 'non valutabile')])
    eff = lambda x: x['effetto_su_entropia'] if x.get('effetto_su_entropia') is not None else 0.0
    come_voy = [n for n, x in valide if eff(x) >= S_B_VOY and x['z'] >= S_B_Z and x['eventi'] >= MIN_EVENTI]
    if come_voy:
        e = 'raccordo come il Voynich'
    elif all(eff(x) <= S_B_SCRIBI for n, x in valide):
        e = 'come gli scribi'
    else:
        e = 'in mezzo'
    return OrderedDict([('esito', e), ('scelte_come_voynich', come_voy), ('massimo', max(eff(x) for n, x in valide))])


def controllo_metro(r):
    """Controllo del metro sul Voynich ZL (soglie della preregistrazione)."""
    out = OrderedDict()
    k = r['A1A2']['tre a mano (k/t, sh/ch, -ey/-dy)']
    out['A1: K corretto accanto +0,10 / +0,15'] = bool(0.10 <= k['K1'] <= 0.15)
    out['A1: K corretto a 2-3 parole +0,07 / +0,11'] = bool(0.07 <= k['K23'] <= 0.11)
    out['A3 k/t <= +0,005'] = bool(r['A3']['k/t']['A3'] <= 0.005)
    a4 = max(r['A4'][c]['insieme'] for c in SC.TRE_VOYNICH + ('qo/o',))
    out['A4 fra 2% e 18% (massimo delle quattro)'] = bool(0.02 <= a4 <= 0.18)
    out['raccordo qo/o 0,058 +- 0,015'] = bool(abs(r['B']['qo/o']['effetto_su_entropia'] - 0.058) <= 0.015)
    auto = [x['effetto_su_entropia'] for n, x in r['B'].items() if x.get('tipo') == 'automatica' and x.get('valutabile')]
    out['almeno una scelta di bordo automatica >= 0,03'] = bool(auto and max(auto) >= 0.03)
    return out


def riepilogo(res_c, g, res_m, n_pari, leggi_voy):
    testi = OrderedDict((d['testo'], d['ris']) for d in res_m if d['tipo'] == 'testo')
    neg_voy = [d for d in res_m if d['tipo'] == 'neg']
    es = OrderedDict()
    es['A'] = OrderedDict((t, esito_a_testo(t, testi[t])) for t in LINGUE_A if t in testi)
    es['B'] = OrderedDict((t, esito_b_testo(testi[t])) for t in testi)
    per_lingua = OrderedDict()
    for t, e in es['B'].items():
        if t in SD.TESTI:
            per_lingua.setdefault(SD.TESTI[t][1], []).append(e['esito'])
    es['B_lingua'] = OrderedDict()
    for lingua, lista in per_lingua.items():
        validi = [x for x in lista if x != 'non valutabile']
        if not validi:
            v = 'non valutabile'
        elif 'raccordo come il Voynich' in validi:
            v = 'raccordo come il Voynich'
        elif all(x == 'come gli scribi' for x in validi):
            v = 'come gli scribi'
        else:
            v = 'in mezzo'
        es['B_lingua'][lingua] = OrderedDict([('esito', v), ('testi', lista)])
    voy = testi.get('Voynich ZL')
    if voy:
        es['metro_Voynich'] = controllo_metro(voy)
        es['Voynich'] = OrderedDict((ins, valuta_insieme(voy, voy['nomi'][chiave], chiave_mano('Voynich ZL') if ins == 'mano' else 'automatiche di fine'))
                                    for ins, chiave in (('mano', 'mano'), ('automatiche', 'automatiche')))
        es['Voynich_resta_ai_suoi_valori'] = OrderedDict(
            (ins, bool(v.get('A3_max') is not None and v['A3_max'] < S_A3_ALTRO and v['A4_max'] < S_A4_ALTRO)) for ins, v in es['Voynich'].items())
    es['A_insieme'] = OrderedDict()
    for ins in ('mano', 'automatiche'):
        vv = [e[ins]['esito'] for e in es['A'].values() if e[ins]['esito'] != 'non valutabile']
        cont = {e: vv.count(e) for e in set(vv)}
        glob = next((e for e, n in cont.items() if n >= 3), 'incerto')
        es['A_insieme'][ins] = OrderedDict([('esito', glob), ('conteggio', cont), ('lingue_valutate', len(vv))])
    return testi, neg_voy, es


# ------------------------------------------------------------------------------------------------------ fase S
def fmt(x, d=3, segno=True):
    if x is None:
        return '–'
    return ('%+.' + str(d) + 'f') % x if segno else ('%.' + str(d) + 'f') % x


def fase_S(res_c, g, res_m, n_pari, leggi_voy):
    testi, neg_voy, es = riepilogo(res_c, g, res_m, n_pari, leggi_voy)
    out = OrderedDict([('esperimento', 'ia49'), ('parametri', OrderedDict([('PERM', PERM), ('PERM_C', PERM_C), ('BOOT', BOOT), ('PERM_B', PERM_B), ('N_SEMI', N_SEMI), ('N_NEG', N_NEG),
                                                                           ('parole_pari', n_pari), ('parole_grande', PAROLE_GRANDE), ('voynich_letto', leggi_voy)])),
                       ('cancello', g), ('negativo_voynich', neg_voy), ('testi', testi), ('esiti', es)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    L = ['# ia49 — Lo "stato breve" e il raccordo del Voynich contro le lingue', '',
         'Preregistrazione: `preregistrazioni/ia49.md`. Solo numeri: né la trascrizione né i testi delle lingue stanno qui; delle alternanze scelte dalla regola '
         'automatica si danno le coppie di segni. **Non è una decifrazione.** Campioni: "alla pari" %d parole (A3, A4), "grande" fino a %d parole (A1, A2, B); '
         'pagine finte di 25 righe per le lingue.' % (n_pari, PAROLE_GRANDE), '',
         '## Controlli', '']
    p1, p2 = g['P1'], g['P2']
    L += ['| controllo | quota di semi che passa | medie |', '|---|---|---|',
          '| P1 stato libero: K(1) e K(2-3) > 0,05 / A3 <= 0,005 / A4 < 15%% | %s / %s / %s | %s |' % (fmt(p1['K'], 2, False), fmt(p1['A3'], 2, False), fmt(p1['A4'], 2, False), ', '.join('%s %s' % (k, fmt(v, 3)) for k, v in g['medie_mondi']['P1'].items())),
          '| P2 concordanza: K(1) > 0,05 / A3 >= 0,02 / A4 > 30%% | %s / %s / %s | %s |' % (fmt(p2['K'], 2, False), fmt(p2['A3'], 2, False), fmt(p2['A4'], 2, False), ', '.join('%s %s' % (k, fmt(v, 3)) for k, v in g['medie_mondi']['P2'].items())),
          '| P3 raccordo finto (50%%): effetto/incertezza >= 0,10 | %s | %s |' % (fmt(g['P3_quota_semi'], 2, False), ', '.join('%s %s' % (k, fmt(v, 3)) for k, v in g['medie_mondi']['P3'].items())),
          '| P3b raccordo finto più debole (35%%): >= 0,03 | %s | %s |' % (fmt(g['P3b_quota_semi'], 2, False), ', '.join('%s %s' % (k, fmt(v, 3)) for k, v in g['medie_mondi']['P3b'].items())),
          '| negativo, K: |z| < 2 | %s su %d prove (massimo |z| %s) | |' % (fmt(g['negativo_K']['sotto_2'], 2, False), g['negativo_K']['prove'], fmt(g['negativo_K']['massimo'], 2, False)),
          '| negativo, raccordo: |effetto| < 0,005 | %s (massimo %s su %d prove) | |' % (g['negativo_raccordo']['tutti_sotto'], fmt(g['negativo_raccordo']['massimo'], 4), g['negativo_raccordo']['prove'])]
    mp = g.get('metro_Plinio')
    if mp:
        L += ['', 'Controllo del metro, tutto Plinio (-us/-a), K corretto a 1, 2, 3 parole: %s (e3c49: %s), entro 0,02: %s.' % (', '.join(fmt(x) for x in mp['K_per_d']), ', '.join(fmt(x) for x in mp['atteso']), mp['entro'])]
    L += ['', 'Cancello: parte A **%s**, parte B **%s**.' % ('ammessa' if g['parte_A_ammessa'] else 'NON ammessa', 'ammessa' if g['parte_B_ammessa'] else 'NON ammessa')]
    if not leggi_voy:
        L += ['', 'Il Voynich non è stato letto in questa corsa.']
    if 'metro_Voynich' in es:
        L += ['', '## Controllo del metro sul Voynich (ZL)', ''] + ['- %s: %s' % (k, 'sì' if v else '**NO**') for k, v in es['metro_Voynich'].items()]
        for ins, v in es['Voynich'].items():
            L += ['- Voynich, scelte %s: A3 massimo %s, A4 massimo %s; resta ai suoi valori (A3 < %.3f e A4 < %.0f%%): %s' % (
                'a mano' if ins == 'mano' else 'automatiche di fine', fmt(v.get('A3_max'), 3), fmt(v.get('A4_max'), 3, False), S_A3_ALTRO, 100 * S_A4_ALTRO,
                'sì' if es['Voynich_resta_ai_suoi_valori'][ins] else '**NO**')]
    # parte A
    L += ['', '## Parte A — A1 (profilo) e A2 (parole diverse)', '',
          '| testo | insieme di scelte | eventi | coppie accanto | K a 1 parola (IC 95%) | K a 2-3 parole (IC 95%) | K distanza 4+ (z) | K distanza 2 / 3 |', '|---|---|---|---|---|---|---|---|']
    for t, r in testi.items():
        for nome, k in r['A1A2'].items():
            if not k.get('valutabile'):
                L.append('| %s | %s | %d | %d | n.v. | | | |' % (t, nome, k['eventi'], k['coppie_d1']))
                continue
            L.append('| %s | %s | %d | %d | %s (%s – %s) | %s (%s – %s) | %s (z %.1f) | %s / %s |' % (
                t, nome, k['eventi'], k['coppie_d1'], fmt(k['K1']), fmt(k['K1_IC95'][0]), fmt(k['K1_IC95'][1]), fmt(k['K23']), fmt(k['K23_IC95'][0]), fmt(k['K23_IC95'][1]),
                fmt(k['distanza 4+']['K']), k['distanza 4+']['z'] or 0.0, fmt(k['distanza 2']['K']), fmt(k['distanza 3']['K'])))
    L += ['', '## Parte A — A3 (la scelta è della parola?) e A4 (quanto è libera?)', '',
          '| testo | scelta | eventi | risparmio vero (bit) | catena: massimo di 5 | **A3** | A4 parola | A4 contesto | **A4 insieme** |', '|---|---|---|---|---|---|---|---|---|']
    for t, r in testi.items():
        for c, x in r.get('A3', {}).items():
            a4 = r['A4'].get(c, {})
            if not x.get('valutabile'):
                L.append('| %s | %s | %d | n.v. | | | | | |' % (t, c, x['occorrenze']))
                continue
            L.append('| %s | %s | %d | %s | %s | **%s** | %s | %s | **%s** |' % (t, c, x['occorrenze'], fmt(x['risparmio'], 4), fmt(x['catena_max'], 4), fmt(x['A3'], 4),
                                                                          fmt(a4.get('parola'), 3, False), fmt(a4.get('contesto'), 3, False), fmt(a4.get('insieme'), 3, False)))
    L += ['', '## Esiti della parte A', '', 'Esito principale: le scelte a mano (e3b91, e3b93). Esito secondario: le tre alternanze automatiche di fine parola. Sotto le 2.000 coppie accanto '
          "l'esito è \"non valutabile\" e i valori sono solo descrittivi.", '',
          '| lingua | scelte | esito | A3 massimo | A4 massimo | A2 (z) | coppie accanto |', '|---|---|---|---|---|---|---|']
    for t, e in es['A'].items():
        for ins, nome in (('mano', 'a mano'), ('automatiche', 'automatiche di fine')):
            x = e[ins]
            L.append('| %s | %s | **%s** | %s | %s | %s | %s |' % (t, nome, x['esito'], fmt(x.get('A3_max'), 3), fmt(x.get('A4_max'), 3, False), fmt(x.get('A2_z'), 1, False), x['coppie_accanto']))
    for ins, nome in (('mano', 'a mano (principale)'), ('automatiche', 'automatiche di fine (secondario)')):
        a_ = es['A_insieme'][ins]
        L += ['', "Lettura d'insieme, scelte %s (almeno 3 lingue su 4 con lo stesso esito): **%s** (%s su %d lingue valutate)." % (nome, a_['esito'], a_['conteggio'], a_['lingue_valutate'])]
    if not g['parte_A_ammessa']:
        L += ['', '**La parte A non è ammessa dal cancello: gli esiti qui sopra non valgono.**']
    # riga descrittiva
    rip = [(t, r['ripetizione']) for t, r in testi.items() if 'ripetizione' in r]
    if rip:
        L += ['', '## Riga descrittiva: la stessa parola accanto (O/E, atteso esatto, parole interne, tutto il testo)', '',
              'Fuori dai criteri e dal cancello. Come in IA46 (`sacco_misura.py`): una parola per lato tolta, righe finte, blocchi di 25 righe.', '',
              '| testo | parole | righe tenute | identica, accanto: O / E (O/E, IC 95%) | identica, 2-3 parole | una modifica, accanto |', '|---|---|---|---|---|---|']
        for t, x in rip:
            f = lambda y: '–' if not y or y.get('v') is None else '%.0f / %.1f (%.2f; %.2f – %.2f)' % (y['O'], y['E'], y['v'], y['lo'] if y['lo'] is not None else float('nan'), y['hi'] if y['hi'] is not None else float('nan'))
            L.append('| %s | %d | %s | %s | %s | %s |' % (t, x['parole'], x['righe_tenute'], f(x.get('identica', {}).get('d1')), f(x.get('identica', {}).get('d2-3')), f(x.get('una modifica', {}).get('d1'))))
    # parte B
    L += ['', '## Parte B — il raccordo', '', 'Alternanze scelte dalla regola automatica (coppie di segni, coppie minime):', '']
    for t, r in testi.items():
        a = r['alternanze']
        L.append('- %s: fine %s (%s); inizio %s (%s)' % (t, ' '.join('/'.join(c) for c in a['fine']), ', '.join(str(n) for n in a['coppie_minime_fine']),
                                                         ' '.join('/'.join(c) for c in a['inizio']), ', '.join(str(n) for n in a['coppie_minime_inizio'])))
    L += ['', '| testo | scelta | tipo | dove | eventi | quota forma 1 | effetto / incertezza | z |', '|---|---|---|---|---|---|---|---|']
    for t, r in testi.items():
        for n, x in r['B'].items():
            if not x.get('valutabile'):
                L.append('| %s | %s | %s | %s | %d | n.v. | | |' % (t, n, x.get('tipo'), x.get('dove'), x['eventi']))
                continue
            L.append('| %s | %s | %s | %s | %d | %.2f | **%s** | %.1f |' % (t, n, x['tipo'], x['dove'], x['eventi'], x['quota_1'], fmt(x['effetto_su_entropia'], 3), x['z']))
    L += ['', '## Esiti della parte B', '', '| testo | esito | massimo effetto / incertezza | scelte come il Voynich |', '|---|---|---|---|']
    for t, e in es['B'].items():
        L.append('| %s | **%s** | %s | %s |' % (t, e['esito'], fmt(e.get('massimo'), 3), ', '.join(e.get('scelte_come_voynich', [])) or '–'))
    L += ['', 'Per lingua (basta un testo o una segmentazione "come il Voynich"; "come gli scribi" solo se tutti lo sono):', '', '| lingua | esito | testi (esiti) |', '|---|---|---|']
    for lingua, x in es['B_lingua'].items():
        L.append('| %s | **%s** | %s |' % (lingua, x['esito'], '; '.join(x['testi'])))
    if not g['parte_B_ammessa']:
        L += ['', '**La parte B non è ammessa dal cancello: gli esiti qui sopra non valgono.**']
    if neg_voy:
        L += ['', '## Negativo sul Voynich (scelte rimescolate fra le occorrenze della stessa parola nella pagina)', '', '| testo | rimescolamento | z K(1) | z K(2-3) | z K(4+) | raccordo effetto / incertezza |', '|---|---|---|---|---|---|']
        for d in neg_voy:
            L.append('| %s | %d | %s | %s | %s | %s |' % (d['testo'], d['k'], fmt(d.get('K1_z'), 2), fmt(d.get('K23_z'), 2), fmt(d.get('K4_z'), 2), fmt(d.get('B_eff'), 4)))
    with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('scritti %s.md e .json in %s' % (NOME, USCITA), flush=True)
    return out


# ------------------------------------------------------------------------------------------------------ principale
def carica_controlli():
    percorso = os.path.join(CACHE, 'controlli.jsonl')
    with open(percorso, encoding='utf-8') as f:
        return [json.loads(r) for r in f]


def main():
    if SD.SENZA_VOYNICH:
        print('SENZA_VOYNICH49=1: le fasi sulle lingue girano, il manoscritto no', flush=True)
    t0 = time.time()
    if FASE in ('C', 'tutto'):
        res_c = fase_C()
    else:
        res_c = carica_controlli()
    g = fase_G(res_c)
    if FASE == 'G':
        return
    if FASE in ('M', 'S', 'tutto'):
        res_m, n_pari, leggi_voy = fase_M(g)
        fase_S(res_c, g, res_m, n_pari, leggi_voy)
    print('ia49 finito in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
