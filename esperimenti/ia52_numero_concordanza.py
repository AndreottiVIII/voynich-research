# -*- coding: utf-8 -*-
"""Esperimento IA52 (ia52): lo "stato breve" del Voynich non e' un accordo di GENERE (IA49): e' anche non un accordo di NUMERO?
Le quattro prove della parte A di IA49 (A1 profilo, A2 parole diverse, A3 la scelta e' della parola?, A4 quanto e' libera?), rifatte
su un accordo di numero: italiano -o/-i e -a/-e, latino -us/-i e -a/-ae, spagnolo -o/-os e -a/-as; in piu' il numero swahili (m-/wa-,
ki-/vi-) gia' misurato in IA49.

Riusa IA49 senza cambiarlo: `ia49_stato_concordanza.py` (soglie, esiti, mondi finti P1 e P2, Voynich) e i moduli `sandhi_*`. Nuovo:
le scelte di numero, la lista dei testi, due mondi finti con le scelte di numero (N1, N2), il negativo, la lettura per il paper.
Preregistrazione: preregistrazioni/ia52.md. Non e' una decifrazione. I valori del Voynich sono GIA' pubblici da IA49
(risultati/ia49_stato_concordanza.json): qui si rifanno con lo stesso codice (devono tornare uguali) come termine di confronto.

Fasi (un solo comando le fa tutte):
  C  controlli: P1 e P2 di IA49, N1 e N2 (numero), negativo sulle scelte di numero (scelte rimescolate);
  G  cancello (soglie di IA49);
  M  misure: le quattro lingue, lo swahili e il Voynich (ZL, Takahashi);
  S  `risultati/ia52_numero_concordanza.{md,json}`: solo numeri (mai segni ne' testo della trascrizione o delle lingue).

    nohup bash strumenti/coda.sh ia52 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia52" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): CACHE52, USCITA52, PERM52 (rimescolamenti di K sui testi, 50), BOOT52 (2000),
N_SEMI52 (semi per mondo finto, 10), N_NEG52 (rimescolamenti del negativo per testo, 3), FASE52 (C, G, M, S o tutto), PAROLE_PARI52
(taglia "alla pari" per A3 e A4; vuoto = parole del Voynich ZL), PAROLE_GRANDE52 (200000), SENZA_VOYNICH52 (1 = il manoscritto non si
legge: solo per le prove del codice), PROCESSI (2 per le prove, 4 nella corsa; al massimo 8).
"""
import json
import os
import sys
import time
from collections import Counter, OrderedDict
from multiprocessing import get_context

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
if os.environ.get('SENZA_VOYNICH52') == '1':
    os.environ['SENZA_VOYNICH49'] = '1'          # i moduli sandhi_* leggono questa
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import sandhi_dati as SD                   # noqa: E402
import sandhi_scelte as SC                 # noqa: E402
import sandhi_misure as M                  # noqa: E402
import sandhi_controlli as CT              # noqa: E402
import ia49_stato_concordanza as I49       # noqa: E402

NOME = 'ia52_numero_concordanza'
CACHE = os.environ.get('CACHE52', os.path.join(RADICE, 'dati', 'cache', 'ia52'))
USCITA = os.environ.get('USCITA52', os.path.join(RADICE, 'risultati'))
PERM = int(os.environ.get('PERM52', 50))
BOOT = int(os.environ.get('BOOT52', 2000))
N_SEMI = int(os.environ.get('N_SEMI52', 10))
N_NEG = int(os.environ.get('N_NEG52', 3))
FASE = os.environ.get('FASE52', 'tutto')
PAROLE_GRANDE = int(os.environ.get('PAROLE_GRANDE52', 200000))
_pari = os.environ.get('PAROLE_PARI52', '')
PAROLE_PARI = int(_pari) if _pari else (38000 if SD.SENZA_VOYNICH else 0)      # 0 = come il Voynich ZL (si legge nella fase M)
PROCESSI = min(int(os.environ.get('PROCESSI', 2)), 8)
RIPRENDI = os.environ.get('RIPRENDI') == '1'

# soglie di IA49 (preregistrazioni/ia49.md): il codice di IA49 non deve essere cambiato
assert (I49.S_A3_ALTRO, I49.S_A4_ALTRO, I49.S_A3_UGUALE, I49.S_A4_UGUALE, I49.S_Z_A2) == (0.010, 0.36, 0.005, 0.25, 3.0)
assert (I49.MIN_COPPIE, I49.MIN_EVENTI, I49.QUOTA_SEMI) == (2000, 2000, 0.9)
assert (I49.S_P1, I49.S_P2) == (dict(k=0.05, a3=0.005, a4=0.15), dict(k=0.05, a3=0.02, a4=0.30))

MIN_FORME = 2          # paradigma: il tronco compare almeno 2 volte con il singolare E almeno 2 volte con il plurale
LUNG_TRONCO = 2        # tronco di almeno 2 segni
S_N2 = dict(a3=0.02, a4=0.30)      # N2 (numero legato alla parola, entrambe le forme presenti): come P2
PREFERENZA_N2 = 0.90               # N2: ogni tronco ha una forma preferita, scelta con questa probabilita'

# lo spagnolo (Nuovo Testamento) non e' fra i testi di IA49: si aggiunge qui, solo in memoria (sandhi_dati non si tocca)
SD.TESTI['Spagnolo NT'] = ('Historical - Spanish - Literary - NT - Sagradas Escrituras.txt', 'spagnolo', 'latina')

# alternanze di numero: (nome, singolare, plurale); valore 1 = plurale
_IT = [('-o/-i', ('o',), ('i',)), ('-a/-e', ('a',), ('e',))]
_LA = [('-us/-i', ('u', 's'), ('i',)), ('-a/-ae', ('a',), ('a', 'e'))]
_ES = [('-o/-os', ('o',), ('o', 's')), ('-a/-as', ('a',), ('a', 's'))]
NUMERO = OrderedDict([('Plinio', _LA), ('Vulgata', _LA), ('Diodati', _IT), ('Spagnolo NT', _ES)])
SWAHILI = 'swahili NT'            # numero con i prefissi (m-/wa-, ki-/vi-), scelte di IA49 (sandhi_scelte.swahili)
LINGUE = tuple(NUMERO) + (SWAHILI,)
VOYNICH = I49.VOYNICH
INS_P, INS_L = 'numero', 'numero larga'      # principale (solo tronchi del paradigma) e secondario (ogni parola che finisce cosi')


# ------------------------------------------------------------------------------------------------------ le scelte di numero
def numero(coppie, ammessi=None):
    """Scelta di numero su una o piu' alternanze (nome, sg, pl): valore 0 = singolare, 1 = plurale; parola coperta = tronco + '*'.
    Con `ammessi` solo i tronchi del paradigma. Ricostruisce con le finali della prima alternanza (serve solo al negativo)."""
    sg0, pl0 = coppie[0][1], coppie[0][2]

    def f(w):
        for _, sg, pl in coppie:
            for suf, v in ((sg, 0), (pl, 1)):
                k = len(suf)
                if len(w) >= k + LUNG_TRONCO and w[-k:] == suf:
                    st = w[:-k]
                    if ammessi is not None and st not in ammessi:
                        return None
                    return (v, st + ('*',))
        return None

    def costruisci(cop, v):
        i = cop.index('*')
        return cop[:i] + (pl0 if v else sg0) + cop[i + 1:]
    return SC.Scelta(f, costruisci)


def paradigmi(righe, sg, pl, minimo=MIN_FORME):
    """Tronchi visti almeno `minimo` volte con il singolare E almeno `minimo` volte con il plurale."""
    c = Counter(w for r in righe for w in r)
    ns = len(sg)
    out = set()
    for w, n in c.items():
        if n >= minimo and len(w) >= ns + LUNG_TRONCO and w[-ns:] == sg:
            st = w[:-ns]
            if c.get(st + pl, 0) >= minimo:
                out.add(st)
    return out


def classi_numero(chiave, righe):
    """(principali, larghe, singole): le scelte di numero di un testo, trovate sulle righe del campione grande.
    principali: una scelta unita ('numero', tronchi del paradigma di una qualsiasi alternanza); larghe: ogni parola che finisce cosi';
    singole: ogni alternanza da sola, solo paradigma (descrittive, fuori dall'esito). Per lo swahili: le due scelte di IA49."""
    if chiave == SWAHILI:
        return SC.swahili(righe), OrderedDict(), OrderedDict()
    amm = set()
    singole = OrderedDict()
    for nome, sg, pl in NUMERO[chiave]:
        a = paradigmi(righe, sg, pl)
        amm |= a
        singole[nome] = numero([(nome, sg, pl)], a)
    return OrderedDict([(INS_P, numero(NUMERO[chiave], amm))]), OrderedDict([(INS_L, numero(NUMERO[chiave]))]), singole


# ------------------------------------------------------------------------------------------------------ campioni e misure
def campioni(chiave, n_pari):
    """(grande, pari), come IA49: pagine finte intere a passo regolare, dalle stesse righe finte lunghe come quelle del Voynich."""
    rr = SD.righe_finte(SD.leggi_parole(chiave), SD.lunghezze_righe())
    return SD.testo_da_righe(chiave, rr, PAROLE_GRANDE), SD.testo_da_righe(chiave, rr, n_pari)


def misura_numero(chiave, n_pari):
    """Le quattro prove su un testo di lingua: A1/A2 sul campione grande, A3 e A4 su quello alla pari."""
    t0 = time.time()
    grande, pari = campioni(chiave, n_pari)
    pri, lar, sing = classi_numero(chiave, SD.righe_testo(grande))
    rng = np.random.default_rng(I49.seme('numero', chiave))
    out = OrderedDict([('parole_grande', SD.n_parole(grande)), ('parole_pari', SD.n_parole(pari)), ('pagine_grande', len(grande.pagine)),
                       ('nomi', OrderedDict([(INS_P, list(pri))] + ([(INS_L, list(lar))] if lar else []) + [('singole', list(sing))]))])
    pk = SD.pagine_k(grande)
    out['A1A2'] = OrderedDict()
    for nome, cl in ((INS_P, pri), (INS_L, lar)):
        if cl:
            out['A1A2'][nome] = M.misura_k(pk, cl, rng, perm=PERM, boot=BOOT)
    ca = OrderedDict(list(pri.items()) + list(lar.items()) + list(sing.items()))
    out['A3'] = M.a3(pari, ca, I49.seme('a3', chiave))
    out['A4'] = M.a4(pari, ca)
    out['tempo_s'] = round(time.time() - t0, 1)
    return out


def misura_voynich(chiave):
    """Il Voynich con le stesse misure di IA49 (A1/A2 sulla terna a mano e sulle singole; A3 e A4 delle quattro scelte a mano), stesso seme e
    stesso ordine di IA49: i numeri devono tornare uguali a quelli gia' pubblici. Niente B e niente scelte automatiche."""
    t0 = time.time()
    grande = I49.voynich(chiave)
    mano = SC.classi_voynich()
    rng = np.random.default_rng(I49.seme('testo', chiave))
    out = OrderedDict([('parole_grande', SD.n_parole(grande)), ('parole_pari', SD.n_parole(grande)), ('pagine_grande', len(grande.pagine)),
                       ('nomi', OrderedDict([('mano', list(mano))]))])
    insiemi = OrderedDict([('tre a mano (k/t, sh/ch, -ey/-dy)', OrderedDict((n, mano[n]) for n in SC.TRE_VOYNICH))])
    for n in mano:
        insiemi['sola ' + n] = OrderedDict([(n, mano[n])])
    pk = SD.pagine_k(grande)
    out['A1A2'] = OrderedDict((nome, M.misura_k(pk, cl, rng, perm=I49.PERM, boot=I49.BOOT)) for nome, cl in insiemi.items())
    out['A3'] = M.a3(grande, mano, I49.seme('a3', chiave))
    out['A4'] = M.a4(grande, mano)
    out['tempo_s'] = round(time.time() - t0, 1)
    return out


def confronto_ia49(r, chiave):
    """Il Voynich rifatto qui contro il file di IA49 (risultati/ia49_stato_concordanza.json): stessi numeri? Solo con i parametri ufficiali."""
    percorso = os.path.join(RADICE, 'risultati', 'ia49_stato_concordanza.json')
    if not os.path.exists(percorso):
        return OrderedDict([('confronto', 'file di IA49 assente')])
    if (I49.PERM, I49.BOOT) != (50, 2000):
        return OrderedDict([('confronto', 'parametri non ufficiali: non si confronta')])
    with open(percorso, encoding='utf-8') as f:
        v = json.load(f)['testi'][chiave]
    diff = []
    for nome, k in r['A1A2'].items():
        for c in ('K1', 'K23'):
            diff.append(abs(k[c] - v['A1A2'][nome][c]))
    for c, x in r['A3'].items():
        diff.append(abs(x['A3'] - v['A3'][c]['A3']))
        diff.append(abs(r['A4'][c]['insieme'] - v['A4'][c]['insieme']))
    return OrderedDict([('confronto', 'ok' if max(diff) < 1e-6 else 'DIVERSO'), ('scarto_massimo', max(diff)), ('numeri_confrontati', len(diff))])


# ------------------------------------------------------------------------------------------------------ mondi finti di numero
def lessico_numero(rng, n_tipi=1500, quota=0.40):
    """Come CT.lessico, ma con un alfabeto piccolo (10 segni, mai o ne' s) e tronchi di 3-6 segni: cosi' i due segni prima della finale non
    bastano a riconoscere il tronco (come in una lingua), e A3 puo' vedere la parola."""
    alfabeto = list('bcdfgjklpq')
    visti, tronchi = set(), []
    while len(tronchi) < n_tipi:
        t = tuple(str(x) for x in rng.choice(alfabeto, size=int(rng.integers(3, 7))))
        if t not in visti:
            visti.add(t)
            tronchi.append(t)
    pesi = 1.0 / np.arange(1, n_tipi + 1)
    pesi /= pesi.sum()
    return tronchi, pesi, rng.random(n_tipi) < quota


def mondo_numero(nome, seme, n_parole=40000):
    """(Testo, [alternanza]): parole inventate (stesso lessico e stessa forma dei mondi P1 e P2 di IA49), con il numero in -o / -os.
    N1: il numero segue uno stato che dura (come P1), non dipende dalla parola. N2: ogni tronco ha una forma preferita (PREFERENZA_N2),
    ma le due forme compaiono entrambe (come in una lingua: il paradigma c'e'); non c'e' stato."""
    rng = np.random.default_rng(520000 + 100 * ('N1', 'N2').index(nome) + seme)
    tronchi, pesi, porta = lessico_numero(rng)
    n_t = len(tronchi)
    tipo = rng.choice(n_t, size=n_parole, p=pesi)
    lung = SD.LUNGHEZZE_PROVA
    righe, i, k = [], 0, 0
    while i < n_parole:
        n = lung[k % len(lung)]
        righe.append(list(tipo[i:i + n]))
        i += n
        k += 1
    pref = rng.integers(0, 2, size=n_t)
    parole = []
    for r in righe:
        stato, rr = int(rng.integers(0, 2)), []
        for t in r:
            if nome == 'N1':
                if rng.random() > CT.PERS:
                    stato = int(rng.integers(0, 2))
                v = stato if rng.random() < CT.EMI else int(rng.integers(0, 2))
            else:
                v = int(pref[t]) if rng.random() < PREFERENZA_N2 else 1 - int(pref[t])
            w = tronchi[t]
            rr.append(w + (('o', 's') if v else ('o',)) if porta[t] else w)
        parole.append(rr)
    return SD.testo_da_righe('%s seme %d' % (nome, seme), parole, 0), [('x', ('o',), ('o', 's'))]


def lavoro_mondo_numero(arg):
    nome, s = arg
    testo, coppie = mondo_numero(nome, s)
    sg, pl = coppie[0][1], coppie[0][2]
    cl = OrderedDict([('x', numero(coppie, paradigmi(SD.righe_testo(testo), sg, pl)))])
    rng = np.random.default_rng(I49.seme('mondoN', nome, s))
    k = M.misura_k(SD.pagine_k(testo), cl, rng, perm=I49.PERM_C, boot=300)
    a3 = M.a3(testo, cl, I49.seme('a3', nome, s))['x']
    a4 = M.a4(testo, cl)['x']
    return dict(tipo='mondoN', mondo=nome, seme=s, K1=k.get('K1'), K23=k.get('K23'), A3=a3.get('A3'), A4=a4.get('insieme'), eventi=a3['occorrenze'])


# ------------------------------------------------------------------------------------------------------ lavori
def lavoro_negativo(arg):
    """Testo con le scelte di numero (principali) rimescolate fra le occorrenze dello stesso tronco nello stesso testo (gli stessi gruppi del
    nullo di K): K deve dare zero entro il rumore."""
    chiave, k = arg
    rng = np.random.default_rng(I49.seme('neg52', chiave, k))
    rr = SD.righe_finte(SD.leggi_parole(chiave), SD.lunghezze_righe())
    grande = SD.testo_da_righe(chiave, rr, PAROLE_GRANDE)
    pri, _, _ = classi_numero(chiave, SD.righe_testo(grande))
    sh = M.rimescola_testo(grande, pri, rng)
    kk = M.misura_k(SD.pagine_k(sh), pri, rng, perm=I49.PERM_C, boot=500)
    out = dict(tipo='neg', testo=chiave, k=k)
    if kk.get('valutabile'):
        out.update(K1_z=kk['K1_z'], K23_z=kk['K23_z'], K4_z=kk['distanza 4+']['z'], K1=kk['K1'])
    return out


def chiave_lavoro(a):
    return '|'.join(str(x) for x in (a[:2] if a[0] in ('testo', 'voy') else a[:3]))


def lavoro(arg):
    tipo = arg[0]
    if tipo == 'mondo':
        d = I49.lavoro_mondo(arg[1:])
    elif tipo == 'mondoN':
        d = lavoro_mondo_numero(arg[1:])
    elif tipo == 'neg':
        d = lavoro_negativo(arg[1:])
    elif tipo == 'voy':
        d = dict(tipo='testo', testo=arg[1], ris=misura_voynich(arg[1]))
    else:
        d = dict(tipo='testo', testo=arg[1], ris=misura_numero(arg[1], arg[2]))
    d['_chiave'] = chiave_lavoro(arg)
    return d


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
            f.write(json.dumps(I49._j(d), ensure_ascii=False) + '\n')
            f.flush()
            if (i + 1) % 5 == 0 or i + 1 == len(da_fare):
                print('  %d/%d (%.0f s)' % (i + 1, len(da_fare), time.time() - t0), flush=True)
    return list(fatti.values())


# ------------------------------------------------------------------------------------------------------ fasi C e G
def lavori_controlli():
    lv = [('mondo', m, s) for m in ('P1', 'P2') for s in range(1, N_SEMI + 1)]
    lv += [('mondoN', m, s) for m in ('N1', 'N2') for s in range(1, N_SEMI + 1)]
    return lv + [('neg', c, k) for c in LINGUE for k in range(1, N_NEG + 1)]


def fase_C():
    t0 = time.time()
    res = esegui_lavori(lavori_controlli(), 'controlli.jsonl')
    print('fase C finita in %.0f s' % (time.time() - t0), flush=True)
    return res


def carica_controlli():
    with open(os.path.join(CACHE, 'controlli.jsonl'), encoding='utf-8') as f:
        return [json.loads(r) for r in f]


def fase_G(res):
    """Cancello (soglie di IA49): P1, P2, N1, N2 in almeno 9 semi su 10; negativo sulle scelte di numero: |z| < 2 in almeno l'85% e mai >= 3."""
    q = I49.quota
    mondi = {m: [d for d in res if d['tipo'] in ('mondo', 'mondoN') and d['mondo'] == m] for m in ('P1', 'P2', 'N1', 'N2')}
    pos = lambda x: x is not None
    p1 = {'K': q(mondi['P1'], lambda d: d['K1'] > I49.S_P1['k'] and d['K23'] > I49.S_P1['k']), 'A3': q(mondi['P1'], lambda d: d['A3'] <= I49.S_P1['a3']),
          'A4': q(mondi['P1'], lambda d: d['A4'] < I49.S_P1['a4'])}
    p2 = {'K': q(mondi['P2'], lambda d: d['K1'] > I49.S_P2['k']), 'A3': q(mondi['P2'], lambda d: d['A3'] >= I49.S_P2['a3']),
          'A4': q(mondi['P2'], lambda d: d['A4'] > I49.S_P2['a4'])}
    n1 = {'K': q(mondi['N1'], lambda d: pos(d['K1']) and pos(d['K23']) and d['K1'] > I49.S_P1['k'] and d['K23'] > I49.S_P1['k']),
          'A3': q(mondi['N1'], lambda d: pos(d['A3']) and d['A3'] <= I49.S_P1['a3']), 'A4': q(mondi['N1'], lambda d: pos(d['A4']) and d['A4'] < I49.S_P1['a4'])}
    n2 = {'A3': q(mondi['N2'], lambda d: pos(d['A3']) and d['A3'] >= S_N2['a3']), 'A4': q(mondi['N2'], lambda d: pos(d['A4']) and d['A4'] > S_N2['a4'])}
    neg = [d for d in res if d['tipo'] == 'neg']
    zs = [abs(d[k]) for d in neg for k in ('K1_z', 'K23_z', 'K4_z') if d.get(k) is not None]
    neg_k = dict(prove=len(zs), sotto_2=q(zs, lambda z: z < 2), massimo=max(zs) if zs else None)
    ok = lambda d: all(v is not None and v >= I49.QUOTA_SEMI for v in d.values())
    ammessa = bool(ok(p1) and ok(p2) and ok(n1) and ok(n2) and neg_k['sotto_2'] is not None and neg_k['sotto_2'] >= 0.85 and (neg_k['massimo'] or 0) < 3)
    g = OrderedDict([('P1', p1), ('P2', p2), ('N1', n1), ('N2', n2), ('negativo_K', neg_k), ('parte_ammessa', ammessa)])
    medie = OrderedDict()
    for m, lst in mondi.items():
        medie[m] = OrderedDict((k, float(np.mean([d[k] for d in lst if d.get(k) is not None]))) for k in lst[0] if k not in ('tipo', 'mondo', 'seme', '_chiave')) if lst else None
    g['medie_mondi'] = medie
    print('cancello: %s' % ('AMMESSO' if ammessa else 'NON ammesso'), flush=True)
    print(json.dumps(I49._j(g), ensure_ascii=False, indent=1), flush=True)
    I49._scrivi(os.path.join(CACHE, 'cancello.json'), g)
    return g


# ------------------------------------------------------------------------------------------------------ fase M
def fase_M(g):
    leggi_voy = not SD.SENZA_VOYNICH and g['parte_ammessa']
    if not leggi_voy and not SD.SENZA_VOYNICH:
        print('fase M: il cancello non ammette: il Voynich non si rifa', flush=True)
    n_pari = PAROLE_PARI if PAROLE_PARI else (SD.n_parole(I49.voynich('Voynich ZL')) if not SD.SENZA_VOYNICH else 38000)
    lavori = [('testo', t, n_pari) for t in LINGUE]
    if leggi_voy:
        lavori = [('voy', t) for t in VOYNICH] + lavori
    t0 = time.time()
    res = esegui_lavori(lavori, 'testi.jsonl')
    print('fase M finita in %.0f s' % (time.time() - t0), flush=True)
    return res, n_pari, leggi_voy


# ------------------------------------------------------------------------------------------------------ esiti
def valuta_numero(r, nomi, chiave_k):
    """Esito di un testo con la regola di IA49 (soglie uguali, stesso ordine), tranne un punto: non si chiedono 2.000 coppie accanto (le sole parole
    di paradigma ne lasciano 300-1.200). Valutabile se almeno una scelta ha >= 2.000 eventi (A3 e A4 sulla scelta con il valore piu' alto);
    "non si distinguono" chiede ancora z >= 3 sulle parole diverse (A2): con poche coppie z e' basso e l'esito resta "incerto"."""
    k = r['A1A2'].get(chiave_k)
    out = OrderedDict([('coppie_accanto', k['coppie_d1'] if k else 0), ('A2_z', k['distanza 4+']['z'] if k and k.get('valutabile') else None), ('scelte', [])])
    sv = OrderedDict()
    for c in nomi:
        x, a4 = r['A3'].get(c, {}), r['A4'].get(c, {})
        if x.get('valutabile') and x['occorrenze'] >= I49.MIN_EVENTI and a4.get('valutabile'):
            sv[c] = (x['A3'], a4['insieme'])
    out['scelte'] = list(sv)
    if not sv:
        out['esito'] = 'non valutabile'
        return out
    a3m, a4m, z2 = max(v[0] for v in sv.values()), max(v[1] for v in sv.values()), out['A2_z']
    out['A3_max'], out['A4_max'] = a3m, a4m
    if a3m >= I49.S_A3_ALTRO or a4m >= I49.S_A4_ALTRO:
        out['esito'] = 'di un altro genere'
    elif a3m < I49.S_A3_UGUALE and a4m < I49.S_A4_UGUALE and z2 is not None and z2 >= I49.S_Z_A2:
        out['esito'] = 'non si distinguono'
    else:
        out['esito'] = 'incerto'
    return out


def lettura_paper(eu, sw):
    """Che cosa si puo' scrivere nel paper (regola scritta prima). eu = esito d'insieme delle quattro lingue europee, sw = esito dello swahili."""
    if eu == 'di un altro genere' and sw != 'non si distinguono':
        return 'si può scrivere «lo stato non è un accordo» (né di genere né di numero): A3 e A4 separano ogni accordo di numero provato'
    if eu == 'di un altro genere':
        return ('«non è un accordo di genere né un accordo di numero come quello delle lingue europee provate»; non scrivere «non è un accordo»: '
                'A3 e A4 non separano il numero swahili (m-/wa-), il solo libero dalla parola')
    return 'solo «non è un accordo di genere»: A3 e A4 non separano il Voynich da un accordo di numero (esito delle lingue europee: %s)' % eu


def esiti(testi):
    """Esito di ogni lingua (principale con la regola del numero; secondario con la regola completa di IA49), d'insieme e lettura per il paper."""
    es = OrderedDict()
    es['lingue'] = OrderedDict()
    for t in LINGUE:
        if t not in testi:
            continue
        r = testi[t]
        e = OrderedDict([(INS_P, valuta_numero(r, r['nomi'][INS_P], INS_P))])
        if INS_L in r['A1A2']:
            e[INS_L] = I49.valuta_insieme(r, r['nomi'][INS_L], INS_L)
        es['lingue'][t] = e
    eu = [e[INS_P]['esito'] for t, e in es['lingue'].items() if t != SWAHILI and e[INS_P]['esito'] != 'non valutabile']
    cont = {x: eu.count(x) for x in set(eu)}
    glob = next((x for x, n in cont.items() if n >= 3), 'incerto')
    es['insieme_europee'] = OrderedDict([('esito', glob), ('conteggio', cont), ('lingue_valutate', len(eu))])
    voy = testi.get('Voynich ZL')
    if voy:
        es['Voynich'] = I49.valuta_insieme(voy, voy['nomi']['mano'], 'tre a mano (k/t, sh/ch, -ey/-dy)')
        es['Voynich_resta_ai_suoi_valori'] = bool(es['Voynich'].get('A3_max') is not None and es['Voynich']['A3_max'] < I49.S_A3_ALTRO and es['Voynich']['A4_max'] < I49.S_A4_ALTRO)
    sw = es['lingue'].get(SWAHILI, {}).get(INS_P, {}).get('esito', 'non valutabile')
    es['lettura_per_il_paper'] = lettura_paper(glob, sw)
    return es


# ------------------------------------------------------------------------------------------------------ fase S
fmt = I49.fmt


def fase_S(res_c, g, res_m, n_pari, leggi_voy):
    testi = OrderedDict((d['testo'], d['ris']) for d in res_m if d['tipo'] == 'testo')
    es = esiti(testi)
    rip = OrderedDict((t, confronto_ia49(testi[t], t)) for t in VOYNICH if t in testi)
    out = OrderedDict([('esperimento', 'ia52'), ('parametri', OrderedDict([('PERM', PERM), ('BOOT', BOOT), ('N_SEMI', N_SEMI), ('N_NEG', N_NEG), ('parole_pari', n_pari),
                                                                           ('parole_grande', PAROLE_GRANDE), ('voynich_rifatto', leggi_voy)])),
                       ('cancello', g), ('riproduzione_ia49', rip), ('testi', testi), ('esiti', es)])
    I49._scrivi(os.path.join(USCITA, NOME + '.json'), out)
    L = ['# ia52 — Lo "stato breve" del Voynich contro un accordo di NUMERO', '',
         'Preregistrazione: `preregistrazioni/ia52.md`. Solo numeri: né la trascrizione né i testi delle lingue stanno qui. **Non è una decifrazione.** '
         'Le quattro prove di IA49 (parte A) sulle alternanze di numero. I valori del Voynich sono già pubblici da IA49: qui sono rifatti con lo stesso codice come '
         'termine di confronto. Campioni: "alla pari" %d parole (A3, A4), "grande" fino a %d (A1, A2); pagine finte di 25 righe.' % (n_pari, PAROLE_GRANDE), '',
         '## Controlli', '', '| controllo | quota di semi che passa | medie |', '|---|---|---|']
    mm = lambda m: ', '.join('%s %s' % (k, fmt(v, 3)) for k, v in g['medie_mondi'][m].items())
    f2 = lambda d: ' / '.join(fmt(v, 2, False) for v in d.values())
    L += ['| P1 stato libero (IA49): K(1) e K(2-3) > 0,05 / A3 <= 0,005 / A4 < 15%% | %s | %s |' % (f2(g['P1']), mm('P1')),
          '| P2 concordanza legata alla parola (IA49): K(1) > 0,05 / A3 >= 0,02 / A4 > 30%% | %s | %s |' % (f2(g['P2']), mm('P2')),
          '| N1 numero libero dalla parola, forme -o / -os, solo tronchi del paradigma: K / A3 <= 0,005 / A4 < 15%% | %s | %s |' % (f2(g['N1']), mm('N1')),
          '| N2 numero con forma preferita dal tronco, entrambe le forme presenti: A3 >= 0,02 / A4 > 30%% | %s | %s |' % (f2(g['N2']), mm('N2')),
          '| negativo sulle scelte di numero, K: \\|z\\| < 2 | %s su %d prove (massimo \\|z\\| %s) | |' % (fmt(g['negativo_K']['sotto_2'], 2, False), g['negativo_K']['prove'], fmt(g['negativo_K']['massimo'], 2, False))]
    L += ['', 'Cancello: **%s**.' % ('ammesso' if g['parte_ammessa'] else 'NON ammesso: gli esiti non valgono')]
    if rip:
        L += ['', '## Il Voynich rifatto contro IA49 (stesso codice, stesso seme)', ''] + ['- %s: %s (scarto massimo %s su %s numeri)' % (t, x['confronto'], fmt(x.get('scarto_massimo'), 8, False), x.get('numeri_confrontati', '–')) for t, x in rip.items()]
    L += ['', '## A1 (profilo) e A2 (parole diverse)', '',
          '| testo | insieme di scelte | eventi | coppie accanto | K a 1 parola (IC 95%) | K a 2-3 parole (IC 95%) | K distanza 4+ (z) | K distanza 2 / 3 |', '|---|---|---|---|---|---|---|---|']
    for t, r in testi.items():
        for nome, k in r['A1A2'].items():
            if not k.get('valutabile'):
                L.append('| %s | %s | %d | %d | n.v. | | | |' % (t, nome, k['eventi'], k['coppie_d1']))
                continue
            L.append('| %s | %s | %d | %d | %s (%s – %s) | %s (%s – %s) | %s (z %.1f) | %s / %s |' % (
                t, nome, k['eventi'], k['coppie_d1'], fmt(k['K1']), fmt(k['K1_IC95'][0]), fmt(k['K1_IC95'][1]), fmt(k['K23']), fmt(k['K23_IC95'][0]), fmt(k['K23_IC95'][1]),
                fmt(k['distanza 4+']['K']), k['distanza 4+']['z'] or 0.0, fmt(k['distanza 2']['K']), fmt(k['distanza 3']['K'])))
    L += ['', '## A3 (la scelta è della parola?) e A4 (quanto è libera?)', '',
          '| testo | scelta | eventi | risparmio vero (bit) | catena: massimo di 5 | **A3** | A4 parola | A4 contesto | **A4 insieme** |', '|---|---|---|---|---|---|---|---|---|']
    for t, r in testi.items():
        for c, x in r['A3'].items():
            a4 = r['A4'].get(c, {})
            if not x.get('valutabile'):
                L.append('| %s | %s | %d | n.v. | | | | | |' % (t, c, x['occorrenze']))
                continue
            L.append('| %s | %s | %d | %s | %s | **%s** | %s | %s | **%s** |' % (t, c, x['occorrenze'], fmt(x['risparmio'], 4), fmt(x['catena_max'], 4), fmt(x['A3'], 4),
                                                                          fmt(a4.get('parola'), 3, False), fmt(a4.get('contesto'), 3, False), fmt(a4.get('insieme'), 3, False)))
    L += ['', '## Esiti (soglie di IA49)', '', 'Principale: scelta unita di numero con i soli tronchi del paradigma (per lo swahili le due scelte di IA49). Secondario: ogni parola che '
          'finisce così, regola completa di IA49 (2.000 coppie accanto). Le scelte singole (-o/-i, -a/-e ...) sono solo descrittive.', '',
          '| lingua | scelte | esito | A3 massimo | A4 massimo | A2 (z) | coppie accanto | scelte con ≥ 2.000 eventi |', '|---|---|---|---|---|---|---|---|']
    for t, e in es['lingue'].items():
        for ins, x in e.items():
            L.append('| %s | %s | **%s** | %s | %s | %s | %s | %s |' % (t, ins, x['esito'], fmt(x.get('A3_max'), 3), fmt(x.get('A4_max'), 3, False), fmt(x.get('A2_z'), 1, False), x['coppie_accanto'], ', '.join(x['scelte']) or '–'))
    a_ = es['insieme_europee']
    L += ['', "Lettura d'insieme, quattro lingue europee, scelta principale (almeno 3 su 4 con lo stesso esito): **%s** (%s su %d testi valutati)." % (a_['esito'], a_['conteggio'], a_['lingue_valutate'])]
    if 'Voynich' in es:
        v = es['Voynich']
        L += ['', 'Voynich ZL (scelte a mano, come IA49): A3 massimo %s, A4 massimo %s; resta ai suoi valori (A3 < %.3f e A4 < %.0f%%): %s.' % (
            fmt(v.get('A3_max'), 3), fmt(v.get('A4_max'), 3, False), I49.S_A3_ALTRO, 100 * I49.S_A4_ALTRO, 'sì' if es['Voynich_resta_ai_suoi_valori'] else '**NO**')]
    L += ['', '**Lettura per il paper (regola scritta prima):** %s.' % es['lettura_per_il_paper']]
    if not g['parte_ammessa']:
        L += ['', '**Il cancello non ammette: gli esiti qui sopra non valgono.**']
    with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('scritti %s.md e .json in %s' % (NOME, USCITA), flush=True)
    return out


# ------------------------------------------------------------------------------------------------------ principale
def main():
    if SD.SENZA_VOYNICH:
        print('SENZA_VOYNICH52=1: le fasi sulle lingue girano, il manoscritto no', flush=True)
    t0 = time.time()
    res_c = fase_C() if FASE in ('C', 'tutto') else carica_controlli()
    g = fase_G(res_c)
    if FASE == 'G':
        return
    if FASE in ('M', 'S', 'tutto'):
        res_m, n_pari, leggi_voy = fase_M(g)
        fase_S(res_c, g, res_m, n_pari, leggi_voy)
    print('ia52 finito in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
