# -*- coding: utf-8 -*-
"""Esperimento IA57 (ia57): chiudere bene IA51, il Naibbe "da scriba". NON e' una decifrazione: si ripete IA51 dopo aver corretto il motore
(il positivo 1 di IA51 non passava) e si misura la famiglia NS con riempitivi quasi assenti (nu fra 0 e 0,005).

Mandato: voynich-ia/MANDATO_IA57.md, revisione di Fable 11 (voynich-ia/REVIEW_FABLE_11.md). Preregistrazione: `preregistrazioni/ia57.md`.
Riusa senza modificarli `ia51_scriba_naibbe.py` (importato come modulo: le sue funzioni di misura e di lettura), `scriba_*.py`, `ia28_*`, `abc_*`.

Che cosa cambia rispetto a IA51 (diagnosi in `scriba2_diagnosi.py`, correzione in `scriba2_motore.py`):
  - le statistiche dei testi simulati (tabella, controlli, verifiche predittive) si misurano con i GRUPPI delle loro pagine, come il vero (ia28
    le misurava senza gruppi): tutte le simulazioni si rifanno, per le quattro famiglie (nessun pezzo di ia28 si riusa);
  - il positivo 1 usa 8 libri NS piantati (i 3 di IA51 + 5), criterio per l'insieme, e salva di quanto fallisce;
  - il Voynich (le sue statistiche) si legge SOLO se il positivo 1 passa (fase V dopo il cancello);
  - la famiglia NS0: gli stessi libri della posteriore di NS con nu fissato a 0, 0,002 e 0,005; sei misure mirate, 21 tenute fuori, verifica
    predittiva e la stessa regola di lettura di IA51.

Fasi (variabile FASI57, lettere; predefinito PDSCVMTL; la fase P gira sempre per prima):
  P prove del codice
  D diagnosi del positivo 1 su libri piantati (NS con parametri noti; CV, NB e VT alla mediana dell'a priori): quali statistiche cambiano fra
    il testo "da tabella" e il libro "come il vero" (con/senza gruppi), e quanto
  S simulazioni per la tabella (4 famiglie, con i gruppi)
  C motore a 4 famiglie, C1-C4, positivo 1 (8 libri), NS(0,0,0) = NB; CANCELLO: senza positivo 1 non si va oltre
  V il vero (4 quarti, 4 famiglie con verifica predittiva, parametri di NS, verifica predittiva con nu fissato)
  M misure mirate: 8 libri NS (posteriore), NSmax, NSVmax, NB0, NSc, vero, catena, scansioni, NS0 (nu 0 / 0,002 / 0,005)
  T 21 misure tenute fuori sui libri NS e NS0
  L letture: risultati/ia57_scriba_corretto.json e .md (solo numeri)

    nohup bash strumenti/coda.sh ia57 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=12:ia57" > /dev/null 2>&1 &
    SOLO_CONTROLLI=1 (prova: latino, o con PROVA_REALISTICA57=1 un libro simulato su un impaginazione inventata al posto del vero): vedi la preregistrazione.

Variabili d'ambiente nuove (da aggiungere a VARIABILI di esegui.py, non toccato): FASI57, N_TABELLA57, N_CONTROLLO57, N_PPC57, N_PPC_CTRL57,
N_LIBRI57, NT57, COMPONENTI57, CACHE57, USCITA57, N_EQUIV57, N_CATENA57, N_NSC57, N_SCAN57, N_PIANTATI57, N_PPC_PIANTATI57, N_DIAG57, N_NU57,
PROVA_REALISTICA57, PROVA_LAYOUT_LIBRO57, PROVA_SENZA_GRUPPI57. Gia' presenti: PROCESSI, RIPRENDI, SOLO_CONTROLLI. I valori predefiniti sono quelli preregistrati.
"""
import json
import math
import os
import pickle
import random
import re
import sys
import time
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(QUI, '..'))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

NOME = 'ia57_scriba_corretto'
SOLO_CONTROLLI = os.environ.get('SOLO_CONTROLLI') == '1'


def _int(nome, d):
    return int(os.environ.get(nome, d))


FASI57 = os.environ.get('FASI57', 'PDSCVMTL')
CACHE57 = os.environ.get('CACHE57', os.path.join(REPO, 'dati', 'cache', 'ia57_prove' if SOLO_CONTROLLI else 'ia57'))
USCITA57 = os.environ.get('USCITA57', os.path.join(REPO, 'risultati'))
N_TABELLA = _int('N_TABELLA57', 20000)
N_CONTROLLO = _int('N_CONTROLLO57', 100)
N_PPC = _int('N_PPC57', 200)
N_PPC_CTRL = _int('N_PPC_CTRL57', 20)
N_LIBRI = _int('N_LIBRI57', 8)
NT = _int('NT57', 300)
COMPONENTI = os.environ.get('COMPONENTI57', 'XRSD')
N_EQUIV = _int('N_EQUIV57', 200)
N_CATENA = _int('N_CATENA57', 3)
N_NSC = _int('N_NSC57', 4)
N_SCAN = _int('N_SCAN57', 4)
N_PIANTATI = _int('N_PIANTATI57', 8)
N_PPC_PIANTATI = _int('N_PPC_PIANTATI57', 200)
N_DIAG = _int('N_DIAG57', 40)
N_NU = _int('N_NU57', 8)
PROVA_REALISTICA = SOLO_CONTROLLI and os.environ.get('PROVA_REALISTICA57') == '1'
PROVA_LAYOUT_LIBRO = os.environ.get('PROVA_LAYOUT_LIBRO57', '') if SOLO_CONTROLLI else ''     # solo prove: lunghezze di pagina da un libro SIMULATO salvato (testo scartato)
PROVA_SENZA_GRUPPI = SOLO_CONTROLLI and os.environ.get('PROVA_SENZA_GRUPPI57') == '1'      # solo prove: rifa' IA51 (tabella senza gruppi, vero con)

# le variabili di ia51 (che a loro volta fissano quelle di ia28) si fissano qui, prima di importare ia51
for _a, _b in (('FASI51', 'PSCVMTL'), ('N_TABELLA51', str(N_TABELLA)), ('N_CONTROLLO51', str(N_CONTROLLO)), ('N_PPC51', str(N_PPC)),
               ('N_PPC_CTRL51', str(N_PPC_CTRL)), ('N_LIBRI51', str(N_LIBRI)), ('NT51', str(NT)), ('COMPONENTI51', COMPONENTI),
               ('CACHE51', CACHE57), ('USCITA51', USCITA57), ('N_EQUIV51', str(N_EQUIV)), ('N_CATENA51', str(N_CATENA)),
               ('N_NSC51', str(N_NSC)), ('N_SCAN51', str(N_SCAN)), ('CACHE_VECCHIA51', ''), ('VECCHI51', '')):
    os.environ[_a] = _b
import ia51_scriba_naibbe as A  # noqa: E402  (le sue funzioni di misura e di lettura; il suo main non si chiama)
import scriba2_diagnosi as DG  # noqa: E402
import scriba2_motore as SM2  # noqa: E402
import scriba_famiglia as SF  # noqa: E402
import scriba_misure as SM  # noqa: E402

CACHE_VERO_IA28 = os.path.join(REPO, 'dati', 'cache', 'ia28')            # i 21 valori del vero (misure sul testo, non dipendono dalle tabelle)
RISULTATI_IA28 = os.path.join(REPO, 'risultati', 'ia28_abc_procedimenti.json')
SOGLIA_PPC = 0.05
QUARTI_MIN = 3
# ---- positivo 1 (criterio dell'insieme, fissato nella preregistrazione)
SOGLIA_COPERTURA_P1 = 0.80        # quota dei parametri stimabili (di tutti i libri) dentro l'intervallo al 90%
SOGLIA_QUARTI_P1 = 0.80           # quota dei (libro, quarto) con verifica predittiva passata (p >= 0,05)
SOGLIA_LIBRI_P1 = 0.75            # quota dei libri con la verifica passata in almeno 3 quarti su 4
NU_FISSI = [0.0, 0.002, 0.005]
PIANTATI = [OrderedDict(beta=1.5, pi=0.30, nu=0.003, conc=4.0, p_eco=0.13, q_tema=0.44),     # i tre di IA51
            OrderedDict(beta=3.0, pi=0.60, nu=0.010, conc=2.0, p_eco=0.25, q_tema=0.70),
            OrderedDict(beta=0.6, pi=0.10, nu=0.000, conc=10.0, p_eco=0.08, q_tema=0.20),
            OrderedDict(beta=2.0, pi=0.45, nu=0.002, conc=6.0, p_eco=0.18, q_tema=0.30),     # cinque nuovi
            OrderedDict(beta=5.0, pi=0.55, nu=0.005, conc=3.0, p_eco=0.10, q_tema=0.60),
            OrderedDict(beta=1.0, pi=0.70, nu=0.000, conc=1.0, p_eco=0.30, q_tema=0.50),
            OrderedDict(beta=4.0, pi=0.20, nu=0.020, conc=8.0, p_eco=0.20, q_tema=0.85),
            OrderedDict(beta=2.5, pi=0.35, nu=0.040, conc=15.0, p_eco=0.40, q_tema=0.15)]


def cartella(nome):
    d = os.path.join(CACHE57, nome)
    os.makedirs(d, exist_ok=True)
    return d


def con_cache(nome, funzione):
    """Un risultato lungo (solo numeri) si salva in cache e si riprende con RIPRENDI=1 (la stessa parola d'ordine di ia51)."""
    percorso = os.path.join(cartella('modello'), nome + '.json')
    if A.RIPRENDI and os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            return json.load(f, object_pairs_hook=OrderedDict)
    r = funzione()
    scrivi_json(percorso, r)
    return r


def fmt(x, d=3):
    return A.fmt(x, d)


def scrivi_json(percorso, dati):
    A.scrivi_json(percorso, dati)


# ---------------------------------------------------------------- il testo "vero" delle prove

def vero_di_prova(I):
    """Solo con SOLO_CONTROLLI e PROVA_REALISTICA57=1: al posto del vero un libro SIMULATO (NB con i parametri alla mediana dell'a priori) su
    un'impaginazione INVENTATA con pagine di lunghezze molto diverse e gruppi inventati (`scriba2_diagnosi.layout_realistico`). Con
    PROVA_LAYOUT_LIBRO57=<pickle di un libro simulato> le lunghezze di pagina (solo quelle: il testo si scarta) e i nomi vengono da quel libro e i
    gruppi si inventano dal numero di foglio. Niente testo del Voynich."""
    import abc_famiglie as F
    if PROVA_LAYOUT_LIBRO:
        with open(PROVA_LAYOUT_LIBRO, 'rb') as f:
            vecchio = pickle.load(f)
        lay = F.layout_di(OrderedDict((p, [(bool(i), [tuple(w) for w in ws]) for i, ws in rows]) for p, rows in vecchio.items()))
        tipo = OrderedDict()
        for p, _ in lay:
            m = re.match(r'f(\d+)', p)
            n = int(m.group(1)) if m else 0
            sez = 'H' if n <= 66 else 'A' if n <= 74 else 'B' if n <= 84 else 'R' if n <= 86 else 'P' if n <= 102 else 'S'
            tipo[p] = (sez, 'A' if (n // 7) % 3 else 'B')
    else:
        lay, tipo = DG.layout_realistico()
    pag, _ = F.genera('NB', mediane_a_priori('NB'), lay, F.seme28('prova57', 'vero'))
    I._C['vero'] = dict(pagine=pag, tipo=tipo, layout=lay, lay_q=F.quarti(lay, I.N_QUARTI), pag_q=F.quarti_pagine(pag, I.N_QUARTI))
    return pag


def mediane_a_priori(fam):
    import abc_famiglie as F
    th = OrderedDict()
    for k, (t, lo, hi) in F.PRIORI[fam].items():
        th[k] = math.exp((math.log(lo) + math.log(hi)) / 2) if t == 'lu' else (int(round((lo + hi) / 2)) if t == 'i' else (lo + hi) / 2)
    return th


# ---------------------------------------------------------------- positivo 1

def positivo1(I, M, v, lay_q):
    """Libri NS piantati (parametri noti) passati come 'vero': libro intero, diviso in quarti a giro, 29 statistiche con i gruppi, motore,
    posteriore, verifica predittiva. Si salva anche di quanto sbaglia: errore con segno dei parametri (scala [0,1]), p e rms_z della verifica,
    statistiche mancate. Criterio dell'insieme (SOGLIA_*_P1); si riporta anche il criterio letterale di IA51 sui primi tre libri."""
    import abc_famiglie as F
    import abc_statistiche as S
    fi = list(F.FAMIGLIE).index('NS')
    stim = M.stimabili(fi)
    nomi = F.nomi_parametri('NS')
    SM2._G['fams_ppc'] = ('NS',)
    libri = []
    try:
        for j, th in enumerate(PIANTATI[:N_PIANTATI]):
            pag, _ = F.genera('NS', th, v['layout'], F.seme28('piantato57', j))
            Sq = I.vettore_quarti(pag, v['tipo'])
            oss = [(('piantato57', j, q), Sq[q], q) for q in range(len(lay_q))]
            an = I.analizza_osservazioni(M, oss, lay_q, N_PPC_PIANTATI, etichetta='ppc piantato %d' % j)
            quarti = [an[o[0]] for o in oss]
            mix = np.vstack([q['post']['NS']['camp'] for q in quarti])
            riass = M.riassunto(mix)
            u_vero = F.a_unita('NS', th)
            par = OrderedDict()
            for k, nome in enumerate(nomi):
                if stim[k]:
                    par[nome] = OrderedDict(vero=th[nome], vero_unita=u_vero[k], mediana_unita=riass[k][0], q05=riass[k][1], q95=riass[k][2],
                                            errore_con_segno_unita=float(riass[k][0] - u_vero[k]), dentro=bool(riass[k][1] <= u_vero[k] <= riass[k][2]))
            pp = [q['post']['NS'].get('ppc') for q in quarti]
            p_q = [(x['p'] if x else None) for x in pp]
            ok = int(sum(1 for x in p_q if x is not None and x >= SOGLIA_PPC))
            quota = float(np.mean([x['dentro'] for x in par.values()])) if par else 0.0
            manc = OrderedDict()
            for x in pp:
                for m in (x['mancate'] if x else []):
                    manc[m] = manc.get(m, 0) + 1
            libri.append(OrderedDict(
                parametri=th, stimabili=par, quota_dentro=quota, quarti_ppc_ok=ok, p_ppc=p_q,
                rms_z=[(x['rms_z'] if x else None) for x in pp], mancate=manc,
                prob_NS_per_quarto=[float(q['scelta']['prob'][fi]) for q in quarti],
                passato_ia51=bool(quota >= 0.80 and ok >= QUARTI_MIN)))
    finally:
        SM2._G['fams_ppc'] = None
    tutti = [x['dentro'] for L in libri for x in L['stimabili'].values()]
    q_tot = [p for L in libri for p in L['p_ppc'] if p is not None]
    cop = float(np.mean(tutti)) if tutti else 0.0
    quota_q = float(np.mean([p >= SOGLIA_PPC for p in q_tot])) if q_tot else 0.0
    quota_l = float(np.mean([L['quarti_ppc_ok'] >= QUARTI_MIN for L in libri])) if libri else 0.0
    err = OrderedDict()
    for nome in nomi:
        e = [L['stimabili'][nome]['errore_con_segno_unita'] for L in libri if nome in L['stimabili']]
        if e:
            err[nome] = OrderedDict(mediana=float(np.median(e)), media=float(np.mean(e)), libri=len(e),
                                    dentro=float(np.mean([L['stimabili'][nome]['dentro'] for L in libri if nome in L['stimabili']])))
    return OrderedDict(
        libri=libri, copertura_insieme=cop, quota_quarti_ppc=quota_q, quota_libri_3_su_4=quota_l, errore_per_parametro=err,
        criterio=OrderedDict(copertura=SOGLIA_COPERTURA_P1, quarti=SOGLIA_QUARTI_P1, libri=SOGLIA_LIBRI_P1),
        passato_ia51_primi_tre=bool(all(L['passato_ia51'] for L in libri[:3])) if len(libri) >= 3 else None,
        superato=bool(cop >= SOGLIA_COPERTURA_P1 and quota_q >= SOGLIA_QUARTI_P1 and quota_l >= SOGLIA_LIBRI_P1))


# ---------------------------------------------------------------- verifica predittiva con nu fissato (solo per NS0)

def ppc_nu_fisso(I, quarti_vero, Sq, lay_q):
    """Per ogni valore di nu in NU_FISSI e per ogni quarto: n_ppc testi NS dalla posteriore del quarto con la coordinata di nu fissata, e il
    valore p della verifica (come per le altre famiglie). Le altre cinque coordinate restano quelle della posteriore con nu libero."""
    import abc_famiglie as F
    import abc_inferenza as INF
    import abc_statistiche as S
    j_nu = F.nomi_parametri('NS').index('nu')
    lo, hi = F.PRIORI['NS']['nu'][1:]
    lavori, chiavi = [], {}
    for val in NU_FISSI:
        for q, qd in enumerate(quarti_vero):
            camp = np.asarray(qd['post']['NS']['camp'])
            rng = np.random.default_rng(F.seme28('ppcnu', val, q) % (2 ** 32))
            righe = camp[rng.choice(len(camp), size=N_PPC, replace=len(camp) < N_PPC)].copy()
            righe[:, j_nu] = (val - lo) / float(hi - lo)
            chiave = ('nu', val, q)
            lavori.append((chiave, 'NS', q, righe.tolist(), F.seme28('ppcnu', val, q, 'pp')))
    ris = OrderedDict((val, [None] * len(quarti_vero)) for val in NU_FISSI)
    for chiave, fam, Mat in I.pool_lavori(I.lavoro_ppc, lavori, lay_q, etichetta='ppc nu fisso'):
        _, val, q = chiave
        ris[val][q] = INF.ppc(Sq[q], Mat, S.NOMI) if len(Mat) >= 20 else None
    out = OrderedDict()
    for val, lista in ris.items():
        out['nu=%g' % val] = OrderedDict(p=[(x['p'] if x else None) for x in lista], rms_z=[(x['rms_z'] if x else None) for x in lista],
                                         quarti_ppc_ok=int(sum(1 for x in lista if x is not None and x['p'] >= SOGLIA_PPC)),
                                         mancate=OrderedDict((m, int(sum(1 for x in lista if x and m in x['mancate']))) for m in
                                                             sorted({m for x in lista if x for m in x['mancate']})))
    return out


# ---------------------------------------------------------------- misure mirate e tenute fuori, anche per NS0

def etichetta_nu(val):
    return 'NSnu=%g' % val


def nome_libro_nu(val, i):
    return 'NSn%s_%d' % (('%g' % val).replace('.', 'p'), i)


def lavori_nu(th_libri):
    L = []
    for val in NU_FISSI:
        for i in range(min(N_NU, len(th_libri))):
            L.append((etichetta_nu(val), 'NS', i, SM2.variante_nu(th_libri[i], val), A.seme_libro(i), False, nome_libro_nu(val, i)))
    return L


def tenute_fuori_gruppo(I, nomi, th_libri, lay_full, vere, intesa_v, vero_ia28):
    """Come `ia51.fase_tenute_fuori_ns`, per un gruppo di libri con nomi dati (i libri si scrivono se mancano). `vero_ia28`: i 21 valori veri."""
    import abc_tenute_fuori as TF
    TF.LIBRI_DIR, TF.MISURE_DIR = cartella('libri'), cartella('misure_fuori')
    os.environ['LIBRI_DIR28'], os.environ['MISURE_DIR28'] = TF.LIBRI_DIR, TF.MISURE_DIR
    import scriba_motore as SMo
    for n, th in zip(nomi, th_libri):
        if not os.path.exists(TF.percorso_libro(n)):
            i = int(n.rsplit('_', 1)[1])
            TF.salva_libro(n, SMo.libro_condizione('NS', th, A.seme_libro(i), lay_full, vere, intesa_v, i))
    vero = vero_ia28
    nativi = list(nomi) + ([] if vero else ['vere'])
    lavori = []
    if 'X' in COMPONENTI:
        lavori += [('X', n) for n in nativi]
    if 'R' in COMPONENTI:
        lavori += [('R', n, t, 1) for n in nativi for t in ('R', 'K')]
    if 'S' in COMPONENTI:
        lavori += [('S', n) for n in nativi]
    if 'D' in COMPONENTI:
        lavori += [('D', f, list(nomi)) for f in range(I.PIEGHE_K)]
    percorso = os.path.join(CACHE57, 'corse_fuori.jsonl')
    fatte = {}
    if A.RIPRENDI and os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            if riga.strip():
                r = json.loads(riga)
                if 'errore' not in r:
                    fatte[r['lavoro']] = r
    import zlib

    def ident(a):
        return '|'.join(str(x) if not isinstance(x, (list, tuple)) else '#%08x' % (zlib.crc32('|'.join(x).encode('utf-8')) & 0xffffffff) for x in a)
    da_fare = [a for a in lavori if ident(a) not in fatte]
    print('tenute fuori (%s...): %d lavori, %d da fare' % (nomi[0], len(lavori), len(da_fare)), flush=True)
    if da_fare:
        from multiprocessing import get_context
        inizio = time.time()
        with get_context('spawn').Pool(min(max(A.PROCESSI, 1), len(da_fare)), initializer=TF.avvia_processo) as pool:
            for k, r in enumerate(pool.imap_unordered(TF.lavoro, da_fare), 1):
                with open(percorso, 'a', encoding='utf-8', newline='\n') as f:
                    f.write(json.dumps(r, ensure_ascii=False, default=float) + '\n')
                if 'errore' in r:
                    print('ERRORE %s: %s\n%s' % (r['lavoro'], r['errore'], r.get('traccia', '')), flush=True)
                else:
                    fatte[r['lavoro']] = r
                if k % 5 == 0 or k == len(da_fare):
                    print('[tenute fuori %d/%d, %.1f min]' % (k, len(da_fare), (time.time() - inizio) / 60), flush=True)
    per_libro, D = {}, {}
    for lav, r in fatte.items():
        t, n = r['tipo'], r.get('nome')
        if t in ('X', 'S', 'R') and n in nativi:
            per_libro.setdefault(n, {}).update({k: x for k, x in r.items() if k not in ('lavoro', 'tipo', 'nome', 'secondi', 'traccia')})
        elif t == 'D' and lav in {ident(a) for a in lavori if a[0] == 'D'}:
            for k, a in r['D'].items():
                if k in nomi:
                    D.setdefault(k, []).append(a)
    for n, liste in D.items():
        per_libro.setdefault(n, {})['D'] = I._D_da_pieghe(liste)
    if vero is None:
        vero = {k: x for k, x in per_libro.get('vere', {}).items() if isinstance(x, (int, float))}
    per_col = {m: [per_libro.get(n, {}).get(m) for n in nomi] for m in I.MISURE_FUORI}
    quota, tot, mancate = I.quota_al_vero(per_col, vero, I.MISURE_FUORI)
    dettaglio = OrderedDict()
    for m in I.MISURE_FUORI:
        mu, se, nn = I.media_se(per_col[m])
        dettaglio[m] = OrderedDict(media=mu, se=se, libri=nn, vero=vero.get(m), al_vero=I.al_vero(per_col[m], vero.get(m)))
    return OrderedDict(quota_al_vero=quota, misure_confrontate=tot, mancate=mancate,
                       al_vero=(None if quota is None or tot < 8 else bool(quota >= A.SOGLIA_TENUTE_FUORI)), per_misura=dettaglio,
                       lavori_con_errore=[r['lavoro'] for r in fatte.values() if 'errore' in r], componenti=COMPONENTI)


def lettura_gruppo(R, cond, ppc_ok, tf_gruppo, rip_libri):
    """La regola di lettura di IA51 (`ia51.esito_lettura`) applicata a una condizione (NS con nu fissato): stesse sei misure, stessa verifica
    predittiva (quarti passati con quel nu), stesse tenute fuori. I controlli sono quelli della corsa."""
    mm = R['misure_mirate']
    R2 = dict(controlli=R['controlli'], vero=dict(ppc_NS_quarti_ok=ppc_ok), tenute_fuori=tf_gruppo,
              misure_mirate=dict(NS=mm['sintesi'][cond], NSmax=mm['NSmax'], NS_per_libro_ripetizione=rip_libri))
    et, motivo, mancate = A.esito_lettura(R2)
    return OrderedDict(etichetta=et, motivo=motivo, mancate=mancate)


# ---------------------------------------------------------------- relazione

def scrivi_md57(R, percorso):
    L = []
    w = L.append
    w('# IA57 (ia57): il Naibbe "da scriba" dopo la correzione del motore (solo numeri)')
    w('')
    w('Non e\' una decifrazione. Modalita: %s. Tabella: %d testi per famiglia, misurati con i gruppi delle loro pagine.' % (
        'prova (non e\' il Voynich)' if R['solo_controlli'] else 'testo vero', R['n_tabella']))
    w('')
    w('## Esito: **%s**' % R['esito']['etichetta'])
    w('')
    w(R['esito']['motivo'] + '.')
    if R['esito'].get('mancate'):
        w('')
        w('Misure mirate non raggiunte alla posteriore: %s.' % ', '.join(R['esito']['mancate']))
    w('')
    if R.get('diagnosi'):
        w('## Diagnosi: quali statistiche cambiano fra il testo da tabella e il libro come il vero')
        w('')
        w('Libri piantati (%d libri, %d quarti per caso; scarti di media in errori standard, soglia 3,5).' % (R['diagnosi']['n_libri'], 4 * R['diagnosi']['n_libri']))
        w('')
        w('| caso | Q contro T | Qn contro T | Q contro Qn | TG contro T | Q contro TG |')
        w('|---|---|---|---|---|---|')
        for fam, d in R['diagnosi']['casi'].items():
            c = d['confronti']
            w('| %s | %s | %s | %s | %s | %s |' % (fam, *('%d oltre soglia (max %.1f)' % (c[k]['n_oltre_3_5'], c[k]['massimo_abs_z'])
                                                       for k in ('Q_contro_T', 'Qn_contro_T', 'Q_contro_Qn', 'TG_contro_T', 'Q_contro_TG'))))
        w('')
        w('T = testo lungo un quarto senza gruppi (come la tabella di ia28); Q = libro intero in quarti con i gruppi (come il vero); Qn = lo stesso libro '
          'senza gruppi; TG = testo T misurato con i gruppi.')
        w('')
    p1 = R.get('positivo1')
    if p1:
        w('## Positivo 1 (libri NS piantati): %s' % ('superato' if p1['superato'] else 'NON superato'))
        w('')
        w('Parametri stimabili dentro l\'intervallo: %s (soglia %s); quarti con verifica passata: %s (soglia %s); libri con almeno 3 quarti su 4: %s (soglia %s). '
          'Criterio letterale di IA51 sui primi tre libri: %s.' % (
              fmt(p1['copertura_insieme'], 2), fmt(p1['criterio']['copertura'], 2), fmt(p1['quota_quarti_ppc'], 2), fmt(p1['criterio']['quarti'], 2),
              fmt(p1['quota_libri_3_su_4'], 2), fmt(p1['criterio']['libri'], 2), fmt(p1['passato_ia51_primi_tre'])))
        w('')
        w('| libro | beta | pi | nu | conc | p_eco | q_tema | quota dentro | quarti verifica ok | p per quarto |')
        w('|---|---|---|---|---|---|---|---|---|---|')
        for j, b in enumerate(p1['libri']):
            t = b['parametri']
            w('| %d | %s | %s | %s | %s | %s | %s | %s | %d | %s |' % (j + 1, fmt(t['beta'], 2), fmt(t['pi'], 2), fmt(t['nu'], 3), fmt(t['conc'], 1), fmt(t['p_eco'], 2),
                                                                     fmt(t['q_tema'], 2), fmt(b['quota_dentro'], 2), b['quarti_ppc_ok'],
                                                                     ' '.join(fmt(x, 3) for x in b['p_ppc'])))
        w('')
        w('Errore con segno della mediana (scala [0,1], mediana sui libri): ' + '; '.join(
            '%s %s (dentro %s)' % (n, fmt(e['mediana'], 3), fmt(e['dentro'], 2)) for n, e in p1['errore_per_parametro'].items()) + '.')
        w('')
    if R.get('controlli'):
        w('## Controlli')
        w('')
        w('| controllo | esito |')
        w('|---|---|')
        for k, v in R['controlli']['valide'].items():
            w('| %s | %s |' % (k, 'superato' if v else 'NON superato'))
        w('')
    ver = R.get('vero')
    if ver:
        w('## Verifica di ia28 e scelta fra le famiglie (con i gruppi)')
        w('')
        w('Esito: %s. NS: verifica predittiva passata in %d quarti su 4.' % (ver['verdetto']['esito'], ver['ppc_NS_quarti_ok']))
        w('')
        w('| famiglia | prob. media | quarti preferita | quarti con verifica passata | rms z medio |')
        w('|---|---|---|---|---|')
        for f, x in ver['verdetto']['per_famiglia'].items():
            w('| %s | %s | %s | %s | %s |' % (f, fmt(x['prob_media'], 2), x['quarti_preferita'], x['quarti_ppc_ok'], fmt(x['rms_z_medio'], 2)))
        w('')
        w('| parametro di NS | mediana | q05 | q95 | R2 | stimabile |')
        w('|---|---|---|---|---|---|')
        for n, p in ver['parametri_NS'].items():
            w('| %s | %s | %s | %s | %s | %s |' % (n, fmt(p['mediana']), fmt(p['q05']), fmt(p['q95']), fmt(p['R2'], 2), fmt(p['stimabile'])))
        w('')
    mm = R.get('misure_mirate')
    if mm:
        w('## Le sei misure mirate (media su %d libri; soglia "raggiunta" fra parentesi)' % R['n_libri'])
        w('')
        w('| condizione | giuntura riga (>=0,10) | giuntura a capo (<=0,02) | rho (>=0,37) | raccordo (>=0,03) | ripetizione accanto (0,74-1,05) | O/E a 2-3 | K accanto, scelte >= +0,06 (>=2) | legame k/t sopra la catena (<=0,010) |')
        w('|---|---|---|---|---|---|---|---|---|')
        for cond, s in mm['sintesi'].items():
            m = s['medie']
            w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                cond, fmt(m.get('giuntura_riga')), fmt(m.get('giuntura_capo')), fmt(m.get('rho')), fmt(m.get('raccordo')), fmt(m.get('rip_d1')),
                fmt(m.get('rip_d2_3')), fmt(m.get('K_scelte_sopra_soglia'), 2), fmt(m.get('legame_kt_differenza'))))
        w('')
        w('| condizione | ' + ' | '.join(SM.NOMI_SEI) + ' |')
        w('|---|' + '---|' * len(SM.NOMI_SEI))
        for cond, s in mm['sintesi'].items():
            if 'raggiunte' in s:
                w('| %s | ' % cond + ' | '.join(fmt(s['raggiunte'].get(n)) for n in SM.NOMI_SEI) + ' |')
        w('')
    nu = R.get('famiglia_nu_basso')
    if nu:
        w('## Famiglia NS con nu fissato (stessi libri della posteriore, nu = 0, 0,002, 0,005)')
        w('')
        w('| nu | verifica predittiva (quarti passati) | ripetizione accanto | O/E a 2-3 | misure tenute fuori al vero | etichetta |')
        w('|---|---|---|---|---|---|')
        for et, d in nu['per_nu'].items():
            w('| %s | %s | %s | %s | %s su %s | %s |' % (et, d['quarti_ppc_ok'], fmt(d['rip_d1']), fmt(d['rip_d2_3']), fmt(d['quota_tenute_fuori'], 2),
                                                          d['misure_confrontate'], d['lettura']['etichetta']))
        w('')
    tf = R.get('tenute_fuori')
    if tf:
        w('## Misure tenute fuori (21) sui libri NS: al vero in %s su %s (soglia 75%%): %s' % (fmt(tf['quota_al_vero'], 2), tf['misure_confrontate'], fmt(tf['al_vero'])))
        w('')
        w('Mancate: %s.' % (', '.join(tf['mancate']) or 'nessuna'))
        w('')
    sc = (mm or {}).get('scansioni')
    if sc:
        w('## Scansioni (altri parametri alle mediane della posteriore)')
        w('')
        w('| punto | giuntura riga | giuntura a capo | rho | O/E accanto | O/E a 2-3 |')
        w('|---|---|---|---|---|---|')
        for et, m in sc.items():
            w('| %s | %s | %s | %s | %s | %s |' % (et, fmt(m.get('giuntura_riga')), fmt(m.get('giuntura_capo')), fmt(m.get('rho')), fmt(m.get('rip_d1')), fmt(m.get('rip_d2_3'))))
        w('')
    if R.get('vecchie_ia28'):
        w('## Per confronto: i numeri di ia28 (motore senza gruppi) per le tre famiglie vecchie')
        w('')
        w('; '.join('%s: verifica passata in %s quarti, tenute fuori al vero %s' % (f, x['quarti_ppc_ok'], fmt(x['quota_tenute_fuori'], 2))
                    for f, x in R['vecchie_ia28'].items()) + '.')
        w('')
    open(percorso, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')


def vecchie_ia28(js):
    out = OrderedDict()
    try:
        for f in ('CV', 'NB', 'VT'):
            out[f] = OrderedDict(quarti_ppc_ok=js['vero']['verdetto']['per_famiglia'][f]['quarti_ppc_ok'],
                                 quota_tenute_fuori=js['letture']['L3_tenute_fuori'][f]['quota_al_vero'])
    except Exception:                                                        # noqa: BLE001
        return None
    return out


# ---------------------------------------------------------------- prove del codice (solo impaginazioni inventate)

def prove_ia57():
    """Prove interne di ia57: le sue costanti, la coerenza fra la misura con i gruppi del motore e quella del vero, nessun caricatore del Voynich
    nei moduli nuovi. Solo impaginazioni inventate."""
    import abc_famiglie as F
    import abc_statistiche as S
    SF.registra()
    ris, num = OrderedDict(), OrderedDict()
    ris['otto libri piantati dentro l\'a priori'] = len(PIANTATI) == 8 and all(
        all((lo <= th[k] <= hi) for k, (_, lo, hi) in F.PRIORI['NS'].items()) for th in PIANTATI)
    ris['i primi tre piantati sono quelli di IA51'] = [dict(t) for t in PIANTATI[:3]] == [dict(t) for t in A.PIANTATI]
    ris['nu fissi dentro l\'a priori'] = all(0.0 <= v <= F.PRIORI['NS']['nu'][2] for v in NU_FISSI)
    ris['soglie del positivo 1'] = (SOGLIA_COPERTURA_P1, SOGLIA_QUARTI_P1, SOGLIA_LIBRI_P1) == (0.80, 0.80, 0.75)
    # la misura con i gruppi del motore e' quella del vero (`vettore_quarti`): stesso testo, stessi numeri
    lay, tipo = DG.layout_inventato(48, 3)
    lay_q = F.quarti(lay, 4)
    th = OrderedDict(beta=1.5, pi=0.3, nu=0.003, conc=4.0, p_eco=0.13, q_tema=0.44)
    pag, _ = F.genera('NS', th, lay_q[1], 99)
    SM2._G['tipo'] = tipo
    a = S.vettore(S.statistiche(pag, SM2.gruppi_di(pag), 5))
    b = S.vettore(S.statistiche(pag, {p: tipo.get(p) for p in pag}, 5))
    c = S.vettore(S.statistiche(pag, None, 5))
    ris['gruppi del motore = gruppi del vero (stessi numeri)'] = bool(np.array_equal(a, b))
    num['scarto_massimo_con_senza_gruppi'] = float(np.abs(a - c).max())
    SM2._G['tipo'] = None
    ris['senza gruppi il motore misura come ia28'] = bool(np.array_equal(S.vettore(S.statistiche(pag, SM2.gruppi_di(pag), 5)), c))
    # l'impaginazione completa si ricostruisce dai quarti; il quarto di un libro e' quello che `F.quarti_pagine` da' del libro
    ris['impaginazione completa = quella di partenza'] = SM2.impaginazione_completa(lay_q) == lay
    import ia28_abc_procedimenti as I
    SM2.avvia(lay_q, tipo)
    pag_l, _ = F.genera('NB', mediane_a_priori('NB'), lay, 77)
    ris['quarto di libro = quarto del libro (pagine a giro)'] = all(
        list(SM2.quarto_di_libro('NB', mediane_a_priori('NB'), 77, q)) == list(F.quarti_pagine(pag_l, 4)[q]) for q in range(4))
    # lavoro_tabella: stessi parametri di ia28, statistiche del quarto di un libro misurate come `vettore_quarti` fa per il vero
    _, o_vecchio = I.lavoro_tabella(('prova57', 'NB', 0, 4))
    _, o_nuovo = SM2.lavoro_tabella(('prova57', 'NB', 0, 4))
    ris['lavoro_tabella: stessi parametri di ia28'] = all(x['u'] == y['u'] and x['k'] == y['k'] for x, y in zip(o_vecchio, o_nuovo))
    ris['lavoro_tabella: 4 testi senza errori'] = len(o_nuovo) == 4 and all('errore' not in y for y in o_nuovo)
    r0 = o_nuovo[1]
    th_r = F.campiona('NB', random.Random(F.seme28('th', 'prova57', 'NB', 1, 0)))
    pq = SM2.quarto_di_libro('NB', th_r, F.seme28('x', 'prova57', 'NB', 1, 0), 1)
    ris['lavoro_tabella: le statistiche sono quelle del quarto con i gruppi'] = bool(np.allclose(
        S.vettore(S.statistiche(pq, {p: tipo.get(p) for p in pq}, 1)), r0['s'], atol=1e-5))
    SM2._G['tipo'] = None
    # nessun caricatore del Voynich nei moduli nuovi
    vietati = ('carica_voynich', 'testo_vere', 'contesto_A', 'sintassi_testi', 'ia01_giudice_neurale', 'ia07_voynich_neurale')
    for nome in ('scriba2_diagnosi.py', 'scriba2_motore.py'):
        testo = open(os.path.join(QUI, nome), encoding='utf-8').read()
        ris['%s: nessun caricatore del Voynich' % nome] = not any(x in testo for x in vietati)
    # la diagnosi gira su un'impaginazione inventata e restituisce 29 statistiche per confronto
    dg = DG.diagnosi_caso('NB', mediane_a_priori('NB'), lay, tipo, 2, 1)
    ris['diagnosi: 6 confronti da 29 statistiche'] = len(dg['confronti']) == 6 and all(len(c['z']) == 29 for c in dg['confronti'].values()) and not dg['errori']
    return ris, num


# ---------------------------------------------------------------- main

def main():
    inizio = time.time()
    os.makedirs(USCITA57, exist_ok=True)
    os.makedirs(CACHE57, exist_ok=True)
    print('ia57: SOLO_CONTROLLI=%s FASI57=%s PROCESSI=%d N_TABELLA57=%d CACHE57=%s' % (SOLO_CONTROLLI, FASI57, A.PROCESSI, N_TABELLA, CACHE57), flush=True)
    prove, num_prove = A.SP.prova_codice(n_equiv=60)
    p57, n57 = prove_ia57()
    prove.update(p57)
    num_prove.update(n57)
    for k, x in prove.items():
        if not x:
            print('PROVA FALLITA: %s' % k, flush=True)
    if not all(prove.values()):
        raise SystemExit('FERMO: la prova del codice non e\' superata')
    print('prova del codice superata (%d voci)' % len(prove), flush=True)
    if not any(x in FASI57 for x in 'DSCVMTL'):
        return
    import abc_famiglie as F
    import scriba_motore as SMo
    # nelle prove il vero e' il latino (o un libro simulato); i gruppi si passano al motore appena il vero e' noto
    I = SMo.installa(None, fams_ppc=None)
    v = I.vero()
    if PROVA_REALISTICA:
        vero_di_prova(I)
        v = I.vero()
    I = SM2.installa(None if PROVA_SENZA_GRUPPI else v['tipo'], libro=not PROVA_SENZA_GRUPPI)
    lay_q = v['lay_q']
    R = OrderedDict(solo_controlli=SOLO_CONTROLLI, n_tabella=N_TABELLA, n_libri=N_LIBRI, fasi=FASI57, prova_codice=prove, numeri_prove=num_prove,
                    famiglie=OrderedDict((f, OrderedDict(nome=F.NOMI_FAMIGLIE[f], priori=OrderedDict((k, list(x)) for k, x in F.PRIORI[f].items())))
                                         for f in F.FAMIGLIE),
                    note=['Tutte le simulazioni (tabella, controlli, verifiche predittive) si rifanno e si misurano con i gruppi delle loro pagine, come il vero; '
                          'nessun pezzo di ia28 si riusa.',
                          'I 21 valori veri delle misure tenute fuori sono quelli di ia28 (misure sul testo, non dipendono dalle tabelle).'],
                    quarti=OrderedDict(pagine=[len(x) for x in v['pag_q']], parole=[F.parole_totali(x) for x in lay_q]))
    base = os.path.join(USCITA57, NOME)

    def chiudi(et, motivo, mancate=()):
        R['esito'] = OrderedDict(etichetta=et, motivo=motivo, mancate=list(mancate))
        R['secondi'] = round(time.time() - inizio, 1)
        scrivi_json(base + '.json', R)
        scrivi_md57(R, base + '.md')
        print('scritto %s.json e .md: %s (%.1f min)' % (base, et, (time.time() - inizio) / 60), flush=True)

    # ---- D diagnosi
    if 'D' in FASI57:
        def calcola():
            casi = OrderedDict()
            for nome, fam, th in [('NS piantato 1', 'NS', PIANTATI[0]), ('NS piantato 2', 'NS', PIANTATI[1]), ('NS piantato 3', 'NS', PIANTATI[2])] +                     [(f, f, mediane_a_priori(f)) for f in ('CV', 'NB', 'VT')]:
                t0 = time.time()
                casi[nome] = DG.diagnosi_caso(fam, th, v['layout'], v['tipo'], N_DIAG, A.PROCESSI)
                print('diagnosi %s: %.1f min' % (nome, (time.time() - t0) / 60), flush=True)
            return OrderedDict(n_libri=N_DIAG, casi=casi)
        R['diagnosi'] = con_cache('diagnosi', calcola)
    if not any(x in FASI57 for x in 'SCVMTL'):
        chiudi('solo diagnosi', 'fasi eseguite: %s' % FASI57)
        return
    # ---- S tabella, C controlli e positivo 1
    if 'S' in FASI57:
        I.fase_simulazioni('tab', N_TABELLA, lay_q)
    M = I.motore() if any(x in FASI57 for x in 'CVMTL') else None
    if M:
        R['motore'] = OrderedDict(errore_fuori_sacco_famiglia=M.errore_oob, confusione_fuori_sacco=M.confusione_oob.tolist(),
                                  r2_parametri={f: [float(x) for x in M.r2[i]] for i, f in enumerate(F.FAMIGLIE)}, errori_tabella=M.n_errori_tabella)
    valide = OrderedDict()
    ctrl = None
    if 'C' in FASI57 and M:
        I.fase_simulazioni('ctrl', N_CONTROLLO, lay_q)
        ctrl = I.controlli_positivi(M, lay_q)
        R['controlli_positivi'] = ctrl
        R['negativi'] = OrderedDict()
        ok_neg = True
        for nome, pag in I.testi_negativi().items():
            Sq = I.vettore_quarti(pag, v['tipo'])
            oss = [(('neg', nome, q), Sq[q], q) for q in range(len(lay_q))]
            SM2._G['fams_ppc'] = ('NS',)                                    # come in ia51: per i negativi conta solo che NS non vinca
            an = I.analizza_osservazioni(M, oss, lay_q, A.N_PPC, etichetta='ppc neg')
            SM2._G['fams_ppc'] = None
            e = I.esito_negativo([an[o[0]] for o in oss])
            R['negativi'][nome] = e
            ok_neg = ok_neg and not (e['vince'] == 'NS')
        R['positivo1'] = con_cache('positivo1', lambda: positivo1(I, M, v, lay_q))
        R['equivalenza_NB'] = A.controllo_equivalenza_nb(lay_q, N_EQUIV)
        es = ctrl['esito']['NS']
        valide['codice (prove interne)'] = True
        valide['messaggio esatto (20 estrazioni)'] = bool(prove['il messaggio torna esatto: 20 estrazioni, 100% delle lettere'])
        valide['C1 NS ritrovata fra le 4 famiglie (>= 0,80)'] = bool(es['C1_famiglia'])
        valide['C2 parametri stimabili di NS nell\'intervallo'] = bool(es['C2_parametri'])
        valide['C3 verifica predittiva calibrata per NS'] = bool(es['C3_ppc_calibrata'])
        valide['C4 negativi: NS non vince'] = bool(ok_neg)
        valide['positivo 1: libri NS piantati ritrovati (8 libri, criterio dell\'insieme)'] = bool(R['positivo1']['superato'])
        valide['NS(0,0,0) = NB (29 statistiche)'] = bool(R['equivalenza_NB']['superato'])
        R['controlli'] = OrderedDict(valide=valide, C_ns=es)
        # CANCELLO: senza il positivo 1 il Voynich non si legge
        if not R['positivo1']['superato']:
            chiudi('non leggibile', 'il positivo 1 (libri NS piantati ritrovati) non passa: le statistiche del Voynich non sono state '
                                    'lette; si riportano i numeri della diagnosi e del positivo 1')
            return
    elif 'V' in FASI57:
        chiudi('non leggibile', 'fase V richiesta senza la fase C (il cancello del positivo 1 non e\' stato superato): il Voynich non si legge')
        return
    # ---- V il vero
    ver = quarti_vero = Sq_vero = mix = None
    if 'V' in FASI57 and M:
        Sq_vero = I.vettore_quarti(v['pagine'], v['tipo'])
        oss = [(('vero', q), Sq_vero[q], q) for q in range(len(lay_q))]
        SM2._G['fams_ppc'] = None
        an = I.analizza_osservazioni(M, oss, lay_q, N_PPC, etichetta='ppc vero')
        quarti_vero = [an[o[0]] for o in oss]
        ver = I.verdetto(quarti_vero)
        par = I.parametri_stimati(M, quarti_vero)
        mix = {fam: I.posteriore_misto(quarti_vero, fam) for fam in F.FAMIGLIE}
        with open(os.path.join(cartella('modello'), 'posteriori_vero.pkl'), 'wb') as f:
            pickle.dump(mix, f)
        R['vero'] = OrderedDict(statistiche_quarti=[[float(x) for x in r] for r in Sq_vero], verdetto=ver, parametri=par, parametri_NS=par['NS'],
                                ppc_NS_quarti_ok=ver['per_famiglia']['NS']['quarti_ppc_ok'],
                                piu_vicino_nella_tabella=[[q['post'][f]['dist_piu_vicino'] for f in F.FAMIGLIE] for q in quarti_vero])
        R['verifica_nu_fisso'] = ppc_nu_fisso(I, quarti_vero, Sq_vero, lay_q)
    if any(x in FASI57 for x in 'MTL') and mix is None:
        with open(os.path.join(cartella('modello'), 'posteriori_vero.pkl'), 'rb') as f:
            mix = pickle.load(f)
    lay_full = vere_A = th_libri = th_med = intesa_v = None
    if any(x in FASI57 for x in 'MT'):
        if PROVA_REALISTICA:
            vere_A = v['pagine']
        else:
            import ia07_voynich_neurale as I7                                # come in ia28 e ia51: i libri interi hanno le pagine del contesto dei giudici
            vere_A = I7.contesto_A()['vere']
        lay_full = F.layout_di(vere_A)
        th_libri = [A.th_di(u) for u in A.draws_libri(mix['NS'], N_LIBRI)]
        th_med = SMo.mediana_th(mix['NS'])
        righe_vero, _ = SM.righe_di(vere_A)
        intesa_v = SF.intesa_da_righe(righe_vero)
        R['libri_ns'] = [OrderedDict(th) for th in th_libri]
        R['mediane_ns'] = OrderedDict(th_med)
    # ---- M misure mirate
    if 'M' in FASI57 and th_libri is not None:
        import abc_tenute_fuori as TF
        TF.LIBRI_DIR, TF.MISURE_DIR = cartella('libri'), cartella('misure_fuori')
        os.environ['LIBRI_DIR28'], os.environ['MISURE_DIR28'] = TF.LIBRI_DIR, TF.MISURE_DIR
        lavori = A.elenco_lavori_misure(th_libri, th_med) + lavori_nu(th_libri)
        records = A.esegui_pool_misure(lavori, lay_full, vere_A, intesa_v, 'misure_mirate.jsonl')
        per, sint = A.aggrega_misure(records)
        scans = OrderedDict((et, s['medie']) for et, s in sint.items() if et.startswith('scan_'))
        sintesi = OrderedDict((et, s) for et, s in sint.items() if not et.startswith('scan_'))
        rip_libri = [r['raggiunte']['ripetizione'] for r in records if r['etichetta'] == 'NS' and r.get('raggiunte')]
        R['misure_mirate'] = OrderedDict(sintesi=sintesi, scansioni=scans, per_libro={et: lista for et, lista in per.items() if not et.startswith('scan_')},
                                         NS=sintesi.get('NS'), NSmax=sintesi.get('NSmax'), NS_per_libro_ripetizione=rip_libri,
                                         NS_nu_per_libro_ripetizione={etichetta_nu(val): [r['raggiunte']['ripetizione'] for r in records
                                                                                           if r['etichetta'] == etichetta_nu(val) and r.get('raggiunte')]
                                                                      for val in NU_FISSI})
        cat = sintesi.get('catena', {}).get('raggiunte', {})
        nb0 = sintesi.get('NB0', {}).get('raggiunte', {})
        nsc = sintesi.get('NSc', {}).get('medie', {})
        valide['positivo 2: la catena raggiunge giuntura e rho'] = bool(cat.get('giuntura') and cat.get('rho'))
        valide['positivo 2: il Naibbe vero non raggiunge nessuna delle sei'] = bool(nb0 and not any(nb0.get(n) for n in SM.NOMI_SEI))
        valide['positivo 2: la giuntura a capo si vede se il raccordo continua a capo (> 0,02)'] = bool((nsc.get('giuntura_capo') or 0) > SM.SOGLIE['giuntura_capo'])
    # ---- T tenute fuori
    tf_ns, tf_nu = None, OrderedDict()
    if 'T' in FASI57 and th_libri is not None:
        vero_ia28 = None if SOLO_CONTROLLI else A.vero_da_vecchia(CACHE_VERO_IA28)
        nomi = ['NS_%d' % i for i in range(len(th_libri))]
        tf_ns = tenute_fuori_gruppo(I, nomi, th_libri, lay_full, vere_A, intesa_v, vero_ia28)
        R['tenute_fuori'] = tf_ns
        for val in NU_FISSI:
            n_g = min(N_NU, len(th_libri))
            nomi_g = [nome_libro_nu(val, i) for i in range(n_g)]
            tf_nu[etichetta_nu(val)] = tenute_fuori_gruppo(I, nomi_g, [SM2.variante_nu(th_libri[i], val) for i in range(n_g)], lay_full, vere_A, intesa_v, vero_ia28)
        js = SMo.vecchi_risultati(RISULTATI_IA28) if not SOLO_CONTROLLI else None
        R['vecchie_ia28'] = vecchie_ia28(js) if js else None
    # ---- L letture
    if 'L' in FASI57 and ctrl and ver and R.get('misure_mirate'):
        R['tenute_fuori'] = tf_ns if tf_ns else R.get('tenute_fuori')
        R['controlli']['valide'] = valide
        et, motivo, mancate = A.esito_lettura(R)
        per_nu = OrderedDict()
        for val in NU_FISSI:
            e = etichetta_nu(val)
            if e not in R['misure_mirate']['sintesi']:
                continue
            medie = R['misure_mirate']['sintesi'][e]['medie']
            tfg = tf_nu.get(e)
            ppc_ok = R.get('verifica_nu_fisso', {}).get('nu=%g' % val, {}).get('quarti_ppc_ok', 0)
            lett = lettura_gruppo(R, e, ppc_ok, tfg, R['misure_mirate']['NS_nu_per_libro_ripetizione'][e])
            per_nu[e] = OrderedDict(quarti_ppc_ok=ppc_ok, rip_d1=medie.get('rip_d1'), rip_d2_3=medie.get('rip_d2_3'), misure_confrontate=(tfg or {}).get('misure_confrontate'),
                                    quota_tenute_fuori=(tfg or {}).get('quota_al_vero'), mancate_tenute_fuori=(tfg or {}).get('mancate'),
                                    raggiunte=R['misure_mirate']['sintesi'][e].get('raggiunte'), lettura=lett)
        R['famiglia_nu_basso'] = OrderedDict(per_nu=per_nu, libri_per_nu=min(N_NU, N_LIBRI),
                                             nota='nu fissato sugli stessi libri della posteriore di NS; le altre coordinate restano quelle della posteriore con nu libero')
        chiudi(et, motivo, mancate)
    else:
        print('fasi eseguite: %s (letture non scritte: servono C, V, M ed L)' % FASI57, flush=True)


if __name__ == '__main__':
    main()
