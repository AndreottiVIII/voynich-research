# -*- coding: utf-8 -*-
"""Esperimento IA51 (ia51): il Naibbe "da scriba". NON e' una decifrazione: si vede se un cifrario verboso a tavole (Naibbe), in cui chi scrive
sceglie fra le parole equivalenti quella che "attacca" alla parola appena scritta, arriva insieme a giuntura, ripetizioni, stato delle scelte
e legame fra scelta e parola.

Mandato: voynich-ia/RILETTURA_FABLE/MANDATO_R6.md (proposta n. 6 della rilettura di Fable, QUADRO 5.8, 5.1 e ipotesi B di 7), con
l'aggiornamento del coordinatore dopo IA46 (ripetizione accanto con la misura di IA46: soglia 0,74-1,05 e profilo). Preregistrazione:
`preregistrazioni/ia51.md`. AGGIUNGE UNA FAMIGLIA (NS) a ia28 con lo stesso motore e gli stessi controlli; non modifica `abc_*`, `ia28_*`, `tetto_*`.

Moduli: `scriba_famiglia.py` (NS: il generatore, l'intesa, il decifratore), `scriba_motore.py` (il collegamento al motore di ia28 e i lavori
delle misure mirate), `scriba_misure.py` (le sei misure mirate e due descrittive), `scriba_prove.py` (le prove del codice). Il vero si legge
in UN solo punto (`ia28.vero()`, come in ia28) e per le misure mirate sul vero (condizioni 'vero', 'catena', intesa dell'oracolo).

Fasi (variabile FASI51, lettere; predefinito PSCVMTL; la fase P gira sempre per prima):
  P prove del codice                   (messaggio che torna esatto, beta = pi = nu = 0 uguale a NB, soglie, misure)
  S simulazioni di NS per la tabella   N_TABELLA51 testi (quarti di libro); le tabelle di CV, NB e VT si leggono dalla cache di ia28
  C motore a 4 famiglie e controlli    C1-C3 (ia28), C4 negativi, positivo 1 (NS ritrova se' stessa), NS(0,0,0) = NB
  V il vero                            4 quarti, scelta fra le 4 famiglie, verifica predittiva di NS, parametri di NS
  M misure mirate                      8 libri interi da NS (posteriore), beta massimo, oracolo NS-V, a capo, NB senza scriba, il vero, la
                                       catena, scansioni di nu e di beta
  T misure tenute fuori                le 21 misure di ia28 sugli 8 libri NS (X, R, S, D)
  L letture                            risultati/ia51_scriba_naibbe.json e .md (solo numeri)

    nohup bash strumenti/coda.sh ia51 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=8:ia51" > /dev/null 2>&1 &
    SOLO_CONTROLLI=1 (prova sul latino, uscite in dati/cache/ia51_prove): vedi la preregistrazione.

Variabili d'ambiente nuove (da aggiungere a VARIABILI di esegui.py, non toccato): FASI51, N_TABELLA51, N_CONTROLLO51, N_PPC51, N_PPC_CTRL51,
N_LIBRI51, NT51, COMPONENTI51, CACHE51, USCITA51, N_EQUIV51, N_CATENA51, N_NSC51, N_SCAN51, CACHE_VECCHIA51, VECCHI51. Gia' presenti: PROCESSI,
RIPRENDI, SOLO_CONTROLLI. I valori predefiniti sono quelli preregistrati.
"""
import json
import math
import os
import pickle
import random
import sys
import time
from collections import OrderedDict
from multiprocessing import get_context

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(QUI, '..'))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

NOME = 'ia51_scriba_naibbe'
SOLO_CONTROLLI = os.environ.get('SOLO_CONTROLLI') == '1'


def _int(nome, d):
    return int(os.environ.get(nome, d))


RISULTATI = os.path.join(REPO, 'risultati')
USCITA = os.environ.get('USCITA51', RISULTATI)
CACHE51 = os.environ.get('CACHE51', os.path.join(REPO, 'dati', 'cache', 'ia51_prove' if SOLO_CONTROLLI else 'ia51'))
FASI51 = os.environ.get('FASI51', 'PSCVMTL')
PROCESSI = _int('PROCESSI', 1)
RIPRENDI = os.environ.get('RIPRENDI', '1') == '1'
N_TABELLA = _int('N_TABELLA51', 20000)
N_CONTROLLO = _int('N_CONTROLLO51', 100)
N_PPC = _int('N_PPC51', 200)
N_PPC_CTRL = _int('N_PPC_CTRL51', 20)
N_LIBRI = _int('N_LIBRI51', 8)
NT = _int('NT51', 300)
COMPONENTI = os.environ.get('COMPONENTI51', 'XRSD')
N_EQUIV = _int('N_EQUIV51', 200)
N_CATENA = _int('N_CATENA51', 3)
N_NSC = _int('N_NSC51', 4)
N_SCAN = _int('N_SCAN51', 4)
CACHE_VECCHIA = os.environ.get('CACHE_VECCHIA51', '' if SOLO_CONTROLLI else os.path.join(REPO, 'dati', 'cache', 'ia28'))
VECCHI = os.environ.get('VECCHI51', '' if SOLO_CONTROLLI else os.path.join(REPO, 'risultati', 'ia28_abc_procedimenti.json'))

# le variabili di ia28 si leggono quando il modulo si importa: si fissano qui, prima
os.environ['CACHE28'] = CACHE51
os.environ['N_TABELLA28'] = str(N_TABELLA)
os.environ['N_CONTROLLO28'] = str(N_CONTROLLO)
os.environ['N_PPC28'] = str(N_PPC)
os.environ['N_PPC_CTRL28'] = str(N_PPC_CTRL)
os.environ['N_LIBRI28'] = str(N_LIBRI)
os.environ['NT28'] = str(NT)
os.environ['COMPONENTI28'] = COMPONENTI
os.environ.setdefault('PROCESSI', str(PROCESSI))

import scriba_motore as SMo  # noqa: E402
import scriba_famiglia as SF  # noqa: E402
import scriba_misure as SM  # noqa: E402
import scriba_prove as SP  # noqa: E402

SOGLIA_PPC = 0.05
QUARTI_MIN = 3
SOGLIA_TENUTE_FUORI = 0.75
ECO_NB = OrderedDict(conc=4.0, p_eco=0.13, q_tema=0.44)       # mediane di NB in ia28 (L2), usate nel controllo di equivalenza
NU_SCAN = [0.0, 0.002, 0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.25, 0.40]
BETA_SCAN = [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]
# tre libri NS "piantati" (parametri noti) per il controllo positivo 1
PIANTATI = [OrderedDict(beta=1.5, pi=0.30, nu=0.003, conc=4.0, p_eco=0.13, q_tema=0.44),
            OrderedDict(beta=3.0, pi=0.60, nu=0.010, conc=2.0, p_eco=0.25, q_tema=0.70),
            OrderedDict(beta=0.6, pi=0.10, nu=0.000, conc=10.0, p_eco=0.08, q_tema=0.20)]


def scrivi_json(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)


def cartella(nome):
    d = os.path.join(CACHE51, nome)
    os.makedirs(d, exist_ok=True)
    return d


def fmt(x, d=3):
    if x is None:
        return '-'
    if isinstance(x, bool):
        return 'si' if x else 'no'
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    return ('%.' + str(d) + 'f') % x


# ---------------------------------------------------------------- libri e misure mirate

def draws_libri(mix_ns, n):
    return SMo.posteriore_libri(mix_ns, n)


def th_di(u):
    import abc_famiglie as F
    return OrderedDict(F.da_unita('NS', [float(x) for x in u]))


def seme_libro(i):
    import abc_famiglie as F
    return F.seme28('ia51', 'libro', i)


def elenco_lavori_misure(th_libri, th_med):
    """(etichetta, cond, indice, th, seme, rapida, nome del libro da salvare)."""
    L = []
    for i, th in enumerate(th_libri):
        L.append(('NS', 'NS', i, th, seme_libro(i), False, 'NS_%d' % i))
        L.append(('NSmax', 'NSmax', i, th, seme_libro(i), False, None))
        L.append(('NSVmax', 'NSVmax', i, th, seme_libro(i), False, None))
        L.append(('NB0', 'NB0', i, th, seme_libro(i), False, None))
        if i < N_NSC:
            L.append(('NSc', 'NSc', i, th, seme_libro(i), False, None))
    L.append(('vero', 'vero', 0, None, seme_libro(900), False, None))
    for j in range(N_CATENA):
        L.append(('catena', 'catena', j, None, seme_libro(910 + j), False, None))
    for val in NU_SCAN:
        for j in range(N_SCAN):
            L.append(('scan_nu=%g' % val, 'NS', j, OrderedDict(th_med, nu=val), seme_libro(920 + j), True, None))
    for val in BETA_SCAN:
        for j in range(N_SCAN):
            L.append(('scan_beta=%g' % val, 'NS', j, OrderedDict(th_med, beta=val), seme_libro(930 + j), True, None))
    return L


def chiave_lavoro(a):
    return '%s|%d|%d' % (a[0], a[2], a[4])


def esegui_pool_misure(lavori, lay_full, vere, intesa_v, nome_cache):
    percorso = os.path.join(CACHE51, nome_cache)
    fatti = {}
    if RIPRENDI and os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            if riga.strip():
                r = json.loads(riga)
                if 'errore' not in r:
                    fatti[chiave_lavoro((r['etichetta'], r['cond'], r['i'], None, r['seme']))] = r
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    print('misure mirate: %d lavori, %d da fare' % (len(lavori), len(da_fare)), flush=True)
    if da_fare:
        inizio = time.time()
        os.makedirs(os.path.dirname(percorso), exist_ok=True)
        with get_context('spawn').Pool(min(max(PROCESSI, 1), len(da_fare)), initializer=SMo.avvia_misure,
                                       initargs=(lay_full, vere, intesa_v)) as pool:
            for k, r in enumerate(pool.imap_unordered(SMo.lavoro_libro, da_fare), 1):
                with open(percorso, 'a', encoding='utf-8', newline='\n') as f:
                    f.write(json.dumps(r, ensure_ascii=False, default=float) + '\n')
                if 'errore' in r:
                    print('ERRORE %s: %s\n%s' % (r['etichetta'], r['errore'], r.get('traccia', '')), flush=True)
                else:
                    fatti[chiave_lavoro((r['etichetta'], r['cond'], r['i'], None, r['seme']))] = r
                if k % 5 == 0 or k == len(da_fare):
                    print('[misure mirate %d/%d, %.1f min]' % (k, len(da_fare), (time.time() - inizio) / 60), flush=True)
    return [fatti[chiave_lavoro(a)] for a in lavori if chiave_lavoro(a) in fatti]


def aggrega_misure(records):
    """etichetta -> lista di 'misure' dei libri; e le sintesi (medie e sei misure raggiunte)."""
    per = OrderedDict()
    for r in records:
        per.setdefault(r['etichetta'], []).append(r['misure'])
    sint = OrderedDict()
    for et, lista in per.items():
        full = [m for m in lista if 'raccordo' in m]
        sint[et] = OrderedDict(libri=len(lista))
        if full:
            sint[et].update(SM.raggiunte_media(full))
        else:
            sint[et]['medie'] = OrderedDict(
                giuntura_riga=SM.media_libri(lista, ('giuntura', 'riga'))[0], giuntura_capo=SM.media_libri(lista, ('giuntura', 'capo'))[0],
                rho=SM.media_libri(lista, ('rho', 'rho'))[0], rip_d1=SM.media_libri(lista, ('ripetizione', 'd1'))[0],
                rip_d2_3=SM.media_libri(lista, ('ripetizione', 'd2_3'))[0])
    return per, sint


# ---------------------------------------------------------------- controlli aggiuntivi di ia51

def controllo_equivalenza_nb(lay_q, n):
    """NS con beta = pi = nu = 0 e NB con gli stessi parametri d'eco: le 29 statistiche, n testi per lato (quarti a giro)."""
    import abc_famiglie as F
    import abc_statistiche as S
    A, B = [], []
    ths = OrderedDict(beta=0.0, pi=0.0, nu=0.0, **ECO_NB)
    for k in range(n):
        q = k % len(lay_q)
        pag, _ = F.genera('NB', ECO_NB, lay_q[q], F.seme28('equiv', 'NB', k))
        s = S.statistiche(pag, None, k)
        A.append([float(s[x]) for x in S.NOMI])
        pag, _ = F.genera('NS', ths, lay_q[q], F.seme28('equiv', 'NS', k))
        s = S.statistiche(pag, None, k)
        B.append([float(s[x]) for x in S.NOMI])
    A, B = np.array(A), np.array(B)
    sd = np.sqrt((A.var(0, ddof=1) + B.var(0, ddof=1)) / 2)
    z = (B.mean(0) - A.mean(0)) / np.maximum(sd, 1e-12)
    soglia = 3.5 * math.sqrt(2.0 / n)
    return OrderedDict(testi_per_lato=n, soglia_in_sd=soglia, massimo_scarto_in_sd=float(np.abs(z).max()),
                       scarti_in_sd=OrderedDict((nm, float(x)) for nm, x in zip(S.NOMI, z)),
                       oltre_soglia=[nm for nm, x in zip(S.NOMI, z) if abs(x) > soglia],
                       superato=bool(int((np.abs(z) > soglia).sum()) == 0))


def controllo_positivo_ns(I, M, v, lay_q):
    """Positivo 1: libri NS con parametri noti passati come 'vero': i parametri stimabili dentro l'intervallo al 90% e la verifica predittiva
    passata in almeno 3 quarti su 4, per ognuno dei tre libri."""
    import abc_famiglie as F
    fi = list(F.FAMIGLIE).index('NS')
    stim = M.stimabili(fi)
    nomi = F.nomi_parametri('NS')
    out = []
    for j, th in enumerate(PIANTATI):
        pag, _ = F.genera('NS', th, v['layout'], F.seme28('piantato', j))
        Sq = I.vettore_quarti(pag, v['tipo'])
        oss = [(('piantato', j, q), Sq[q], q) for q in range(len(lay_q))]
        an = I.analizza_osservazioni(M, oss, lay_q, N_PPC, etichetta='ppc piantato %d' % j)
        quarti = [an[o[0]] for o in oss]
        mix = np.vstack([q['post']['NS']['camp'] for q in quarti])
        riass = M.riassunto(mix)
        u_vero = F.a_unita('NS', th)
        dentro = OrderedDict()
        for k, nome in enumerate(nomi):
            if stim[k]:
                dentro[nome] = OrderedDict(vero=th[nome], mediana_unita=riass[k][0], q05=riass[k][1], q95=riass[k][2], dentro=bool(riass[k][1] <= u_vero[k] <= riass[k][2]))
        pp = [q['post']['NS'].get('ppc') for q in quarti]
        ok_ppc = int(sum(1 for x in pp if x is not None and x['p'] >= SOGLIA_PPC))
        quota = float(np.mean([x['dentro'] for x in dentro.values()])) if dentro else 0.0
        out.append(OrderedDict(parametri=th, stimabili=dentro, quota_dentro=quota, quarti_ppc_ok=ok_ppc,
                               prob_NS_per_quarto=[float(q['scelta']['prob'][fi]) for q in quarti],
                               passato=bool(quota >= 0.80 and ok_ppc >= min(QUARTI_MIN, len(quarti)))))
    return OrderedDict(libri=out, superato=bool(all(x['passato'] for x in out)))


# ---------------------------------------------------------------- misure tenute fuori (21) sui libri NS

def vero_da_vecchia(cache_vecchia):
    """I valori veri delle 21 misure, dal lavoro di ia28 (stessi libri, stesse funzioni): corse_fuori.jsonl."""
    perc = os.path.join(cache_vecchia, 'corse_fuori.jsonl')
    if not cache_vecchia or not os.path.exists(perc):
        return None
    import ia28_abc_procedimenti as I
    vero, D = {}, []
    for riga in open(perc, encoding='utf-8'):
        if not riga.strip():
            continue
        r = json.loads(riga)
        if 'errore' in r:
            continue
        if r.get('tipo') in ('X', 'S', 'R') and r.get('nome') == 'vere':
            vero.update({k: x for k, x in r.items() if isinstance(x, (int, float)) and k not in ('secondi',)})
        elif r.get('tipo') == 'D' and 'vere' in r.get('D', {}):
            D.append(r['D']['vere'])
    if D:
        vero['D'] = I._D_da_pieghe(D)
    return {k: x for k, x in vero.items() if k in I.MISURE_FUORI}


def assicura_libri_ns(I, th_libri, lay_full, vere, intesa_v):
    import abc_tenute_fuori as TF
    TF.LIBRI_DIR = cartella('libri')
    TF.MISURE_DIR = cartella('misure_fuori')
    os.environ['LIBRI_DIR28'], os.environ['MISURE_DIR28'] = TF.LIBRI_DIR, TF.MISURE_DIR
    for i, th in enumerate(th_libri):
        n = 'NS_%d' % i
        if not os.path.exists(TF.percorso_libro(n)):
            TF.salva_libro(n, SMo.libro_condizione('NS', th, seme_libro(i), lay_full, vere, intesa_v, i))
    return TF


def fase_tenute_fuori_ns(I, th_libri, lay_full, vere, intesa_v):
    TF = assicura_libri_ns(I, th_libri, lay_full, vere, intesa_v)
    nomi = ['NS_%d' % i for i in range(len(th_libri))]
    vero = vero_da_vecchia(CACHE_VECCHIA) if not SOLO_CONTROLLI else None
    nativi = nomi + ([] if vero else ['vere'])
    lavori = []
    if 'X' in COMPONENTI:
        lavori += [('X', n) for n in nativi]
    if 'R' in COMPONENTI:
        lavori += [('R', n, t, 1) for n in nativi for t in ('R', 'K')]
    if 'S' in COMPONENTI:
        lavori += [('S', n) for n in nativi]
    if 'D' in COMPONENTI:
        lavori += [('D', f, nomi) for f in range(I.PIEGHE_K)]
    percorso = os.path.join(CACHE51, 'corse_fuori.jsonl')
    fatte = {}
    if RIPRENDI and os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            if riga.strip():
                r = json.loads(riga)
                if 'errore' not in r:
                    fatte[r['lavoro']] = r

    def ident(a):
        import zlib
        return '|'.join(str(x) if not isinstance(x, (list, tuple)) else '#%08x' % (zlib.crc32('|'.join(x).encode('utf-8')) & 0xffffffff) for x in a)
    da_fare = [a for a in lavori if ident(a) not in fatte]
    print('misure tenute fuori: %d lavori, %d da fare' % (len(lavori), len(da_fare)), flush=True)
    if da_fare:
        inizio = time.time()
        with get_context('spawn').Pool(min(max(PROCESSI, 1), len(da_fare)), initializer=TF.avvia_processo) as pool:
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
    for r in fatte.values():
        t, n = r['tipo'], r.get('nome')
        if t in ('X', 'S', 'R'):
            per_libro.setdefault(n, {}).update({k: x for k, x in r.items() if k not in ('lavoro', 'tipo', 'nome', 'secondi', 'traccia')})
        elif t == 'D':
            for k, a in r['D'].items():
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
                       al_vero=(None if quota is None or tot < 8 else bool(quota >= SOGLIA_TENUTE_FUORI)), per_misura=dettaglio,
                       vero_da_ia28=bool(not SOLO_CONTROLLI),
                       lavori_con_errore=[r['lavoro'] for r in fatte.values() if 'errore' in r], componenti=COMPONENTI)


# ---------------------------------------------------------------- lettura

def esito_lettura(R):
    """Applica la regola di lettura preregistrata. Restituisce (etichetta, motivo, elenco misure mancate)."""
    c = R['controlli']
    mm = R['misure_mirate']['NS']
    mx = R['misure_mirate']['NSmax']
    ns = mm['raggiunte']
    mancate = [n for n in SM.NOMI_SEI if ns.get(n) is not True]
    controlli_ok = all(c['valide'].values())
    ppc_ok = R['vero']['ppc_NS_quarti_ok'] >= QUARTI_MIN
    tf = R['tenute_fuori']
    quota_ok = bool(tf and tf['al_vero'])
    if not controlli_ok:
        return 'non leggibile', 'controlli non superati: %s' % ', '.join(k for k, v in c['valide'].items() if not v), mancate
    if not mancate and ppc_ok and quota_ok:
        return 'compatibile', 'verifica di ia28 passata, misure tenute fuori al vero, sei misure raggiunte', mancate
    if mx['raggiunte'].get('giuntura') is False:
        return 'cade sulla giuntura', 'giuntura sotto 0,10 anche con beta al massimo (si riporta anche NS-V)', mancate
    if ns.get('giuntura') is not True:
        return 'nessuna etichetta', 'la giuntura non e\' raggiunta alla posteriore (ma e\' raggiungibile con beta al massimo)', mancate
    rip = R['misure_mirate']['NS_per_libro_ripetizione']
    if rip and all(x is False for x in rip):
        return 'cade sulle ripetizioni', 'giuntura raggiunta, ripetizione fuori soglia in tutti i libri della posteriore', mancate
    if ns.get('ripetizione') is True and ns.get('legame_parola') is False:
        return 'cade sul legame con la parola', 'giuntura e ripetizioni raggiunte, scelta legata alla parola sopra soglia', mancate
    return 'nessuna etichetta', 'elenco delle misure mancate (e della verifica)', mancate


def scrivi_md(R, percorso):
    L = []
    w = L.append
    w('# IA51 (ia51): il Naibbe "da scriba" (solo numeri)')
    w('')
    w('Famiglia NS aggiunta ai tre procedimenti di ia28 (CV, NB, VT); stesse 29 statistiche sui quarti del libro, stesso motore, stesse verifiche. '
      'Non e\' una decifrazione. Modalita: %s. Tabella: %d testi NS (le altre famiglie: la tabella di ia28).' % (
          'prova sul latino' if R['solo_controlli'] else 'testo vero', R['n_tabella']))
    w('')
    w('## Esito: **%s**' % R['esito']['etichetta'])
    w('')
    w(R['esito']['motivo'] + '.')
    if R['esito']['mancate']:
        w('')
        w('Misure mirate non raggiunte alla posteriore: %s.' % ', '.join(R['esito']['mancate']))
    w('')
    w('## Controlli')
    w('')
    w('| controllo | esito |')
    w('|---|---|')
    for k, v in R['controlli']['valide'].items():
        w('| %s | %s |' % (k, 'superato' if v else 'NON superato'))
    w('')
    w('## Le sei misure mirate (media su %d libri; soglia "raggiunta" fra parentesi)' % R['n_libri'])
    w('')
    w('| condizione | giuntura riga (>=0,10) | giuntura a capo (<=0,02) | rho (>=0,37) | raccordo (>=0,03) | ripetizione accanto (0,74-1,05) | O/E a 2-3 | K accanto, scelte >= +0,06 (>=2) | legame k/t sopra la catena (<=0,010) |')
    w('|---|---|---|---|---|---|---|---|---|')
    for cond, s in R['misure_mirate']['sintesi'].items():
        m = s['medie']
        w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            cond, fmt(m.get('giuntura_riga')), fmt(m.get('giuntura_capo')), fmt(m.get('rho')), fmt(m.get('raccordo')), fmt(m.get('rip_d1')),
            fmt(m.get('rip_d2_3')), fmt(m.get('K_scelte_sopra_soglia'), 2), fmt(m.get('legame_kt_differenza'))))
    w('')
    w('Misure "raggiunte" (sulla media dei libri):')
    w('')
    w('| condizione | ' + ' | '.join(SM.NOMI_SEI) + ' |')
    w('|---|' + '---|' * len(SM.NOMI_SEI))
    for cond, s in R['misure_mirate']['sintesi'].items():
        if 'raggiunte' in s:
            w('| %s | ' % cond + ' | '.join(fmt(s['raggiunte'].get(n)) for n in SM.NOMI_SEI) + ' |')
    w('')
    w('## Verifica di ia28 e scelta fra le famiglie')
    w('')
    ver = R['vero']
    w('Esito: %s. NS: verifica predittiva passata in %d quarti su 4.' % (ver['verdetto']['esito'], ver['ppc_NS_quarti_ok']))
    w('')
    w('| famiglia | prob. media | quarti preferita | quarti con verifica passata | rms z medio |')
    w('|---|---|---|---|---|')
    for f, x in ver['verdetto']['per_famiglia'].items():
        w('| %s | %s | %s | %s | %s |' % (f, fmt(x['prob_media'], 2), x['quarti_preferita'], x['quarti_ppc_ok'], fmt(x['rms_z_medio'], 2)))
    w('')
    w('## Parametri di NS (mediana e intervallo al 90%)')
    w('')
    w('| parametro | mediana | q05 | q95 | R2 | stimabile |')
    w('|---|---|---|---|---|---|')
    for n, p in ver['parametri_NS'].items():
        w('| %s | %s | %s | %s | %s | %s |' % (n, fmt(p['mediana']), fmt(p['q05']), fmt(p['q95']), fmt(p['R2'], 2), fmt(p['stimabile'])))
    w('')
    tf = R['tenute_fuori']
    if tf:
        w('## Misure tenute fuori (21): NS al vero in %s su %s (soglia 75%%): %s' % (fmt(tf['quota_al_vero'], 2), tf['misure_confrontate'], fmt(tf['al_vero'])))
        w('')
        w('Mancate: %s.' % (', '.join(tf['mancate']) or 'nessuna'))
        if R.get('vecchie_tenute_fuori'):
            w('')
            w('Le tre famiglie di ia28 (quota al vero): ' + '; '.join('%s %s' % (k, fmt(x['quota_al_vero'], 2)) for k, x in R['vecchie_tenute_fuori'].items()) + '.')
        w('')
    sc = R['misure_mirate'].get('scansioni')
    if sc:
        w('## Scansioni (altri parametri alle mediane della posteriore)')
        w('')
        w('| punto | giuntura riga | giuntura a capo | rho | O/E accanto | O/E a 2-3 |')
        w('|---|---|---|---|---|---|')
        for et, m in sc.items():
            w('| %s | %s | %s | %s | %s | %s |' % (et, fmt(m.get('giuntura_riga')), fmt(m.get('giuntura_capo')), fmt(m.get('rho')), fmt(m.get('rip_d1')), fmt(m.get('rip_d2_3'))))
        w('')
    open(percorso, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')


def main():
    inizio = time.time()
    os.makedirs(USCITA, exist_ok=True)
    os.makedirs(CACHE51, exist_ok=True)
    print('ia51: SOLO_CONTROLLI=%s FASI51=%s PROCESSI=%d N_TABELLA51=%d CACHE51=%s' % (SOLO_CONTROLLI, FASI51, PROCESSI, N_TABELLA, CACHE51), flush=True)
    prove, num_prove = SP.prova_codice(n_equiv=60)
    for k, x in prove.items():
        if not x:
            print('PROVA FALLITA: %s' % k, flush=True)
    if not all(prove.values()):
        raise SystemExit('FERMO: la prova del codice non e\' superata')
    print('prova del codice superata (%d voci)' % len(prove), flush=True)
    if not any(x in FASI51 for x in 'SCVMTL'):
        return
    js = SMo.vecchi_risultati(VECCHI) if not SOLO_CONTROLLI else None
    I = SMo.installa(CACHE_VECCHIA if (CACHE_VECCHIA and os.path.isdir(CACHE_VECCHIA)) else None, fams_ppc=('NS',))
    import abc_famiglie as F
    R = OrderedDict(solo_controlli=SOLO_CONTROLLI, n_tabella=N_TABELLA, n_libri=N_LIBRI, fasi=FASI51, prova_codice=prove, numeri_prove=num_prove,
                    famiglie=OrderedDict((f, OrderedDict(nome=F.NOMI_FAMIGLIE[f], priori=OrderedDict((k, list(x)) for k, x in F.PRIORI[f].items())))
                                         for f in F.FAMIGLIE),
                    ppc_vecchie_da_ia28=bool(js),
                    note=['La verifica predittiva (e C3) si calcola solo per NS; per CV, NB e VT si riportano i numeri di ia28 (stessi quarti, stessa tabella, stessi semi): '
                          'le loro caselle C3 qui sotto restano vuote o false per questo motivo, non per un difetto.',
                          'Le simulazioni di tabella e di controllo di CV, NB e VT sono quelle di ia28 (cache di sola lettura); il motore e la scelta fra famiglie sono rifatti con quattro famiglie.',
                          'Le misure tenute fuori sono le 21 di ia28 (11 classiche, 5 di rete, copia netta, Λ, rho, G9, D); niente giudici.'])
    v = I.vero()
    lay_q = v['lay_q']
    lay_full = vere_A = None
    if any(x in FASI51 for x in 'MT'):
        import ia07_voynich_neurale as I7                      # come in ia28: i libri interi hanno le pagine del contesto dei giudici
        vere_A = I7.contesto_A()['vere']
        lay_full = F.layout_di(vere_A)
    R['quarti'] = dict(pagine=[len(x) for x in v['pag_q']], parole=[F.parole_totali(x) for x in lay_q])
    if 'S' in FASI51:
        I.fase_simulazioni('tab', N_TABELLA, lay_q)
    M = I.motore() if any(x in FASI51 for x in 'CVMTL') else None
    if M:
        R['motore'] = OrderedDict(errore_fuori_sacco_famiglia=M.errore_oob, confusione_fuori_sacco=M.confusione_oob.tolist(),
                                  r2_parametri={f: [float(x) for x in M.r2[i]] for i, f in enumerate(F.FAMIGLIE)}, errori_tabella=M.n_errori_tabella)
    ctrl = None
    valide = OrderedDict()
    if 'C' in FASI51 and M:
        I.fase_simulazioni('ctrl', N_CONTROLLO, lay_q)
        ctrl = I.controlli_positivi(M, lay_q)
        es = ctrl['esito']['NS']
        R['controlli_positivi'] = ctrl
        negativi = I.testi_negativi()
        R['negativi'] = OrderedDict()
        ok_neg = True
        for nome, pag in negativi.items():
            Sq = I.vettore_quarti(pag, v['tipo'])
            oss = [(('neg', nome, q), Sq[q], q) for q in range(len(lay_q))]
            an = I.analizza_osservazioni(M, oss, lay_q, N_PPC, etichetta='ppc neg')
            quarti = [an[o[0]] for o in oss]
            e = I.esito_negativo(quarti)
            R['negativi'][nome] = e
            ok_neg = ok_neg and not (e['vince'] == 'NS')
        R['positivo1_ns_ritrova_se_stessa'] = controllo_positivo_ns(I, M, v, lay_q)
        R['equivalenza_NB'] = controllo_equivalenza_nb(lay_q, N_EQUIV)
        valide['codice (prove interne)'] = True
        valide['messaggio esatto (20 estrazioni)'] = bool(prove['il messaggio torna esatto: 20 estrazioni, 100% delle lettere'])
        valide['C1 NS ritrovata fra le 4 famiglie (>= 0,80)'] = bool(es['C1_famiglia'])
        valide['C2 parametri stimabili di NS nell\'intervallo'] = bool(es['C2_parametri'])
        valide['C3 verifica predittiva calibrata per NS'] = bool(es['C3_ppc_calibrata'])
        valide['C4 negativi: NS non vince'] = bool(ok_neg)
        valide['positivo 1: libri NS piantati ritrovati'] = bool(R['positivo1_ns_ritrova_se_stessa']['superato'])
        valide['NS(0,0,0) = NB (29 statistiche)'] = bool(R['equivalenza_NB']['superato'])
    ver = par = None
    quarti_vero = None
    mix = None
    if 'V' in FASI51 and M:
        Sq = I.vettore_quarti(v['pagine'], v['tipo'])
        oss = [(('vero', q), Sq[q], q) for q in range(len(lay_q))]
        an = I.analizza_osservazioni(M, oss, lay_q, N_PPC, etichetta='ppc vero')
        quarti_vero = [an[o[0]] for o in oss]
        if js:
            SMo.inietta_ppc_vecchie(quarti_vero, js)
        ver = I.verdetto(quarti_vero)
        if js:
            SMo.mancate_vecchie(ver, js)
        par = I.parametri_stimati(M, quarti_vero)
        mix = {fam: I.posteriore_misto(quarti_vero, fam) for fam in F.FAMIGLIE}
        with open(os.path.join(cartella('modello'), 'posteriori_vero.pkl'), 'wb') as f:
            pickle.dump(mix, f)
        R['vero'] = OrderedDict(statistiche_quarti=[[float(x) for x in r] for r in Sq], verdetto=ver, parametri=par, parametri_NS=par['NS'],
                                ppc_NS_quarti_ok=ver['per_famiglia']['NS']['quarti_ppc_ok'],
                                piu_vicino_nella_tabella=[[q['post'][f]['dist_piu_vicino'] for f in F.FAMIGLIE] for q in quarti_vero])
    if any(x in FASI51 for x in 'MTL') and mix is None:
        with open(os.path.join(cartella('modello'), 'posteriori_vero.pkl'), 'rb') as f:
            mix = pickle.load(f)
    th_libri = th_med = intesa_v = None
    if mix is not None and any(x in FASI51 for x in 'MT'):
        th_libri = [th_di(u) for u in draws_libri(mix['NS'], N_LIBRI)]
        th_med = SMo.mediana_th(mix['NS'])
        righe_vero, _ = SM.righe_di(vere_A)
        intesa_v = SF.intesa_da_righe(righe_vero)
        R['libri_ns'] = [OrderedDict(th) for th in th_libri]
        R['mediane_ns'] = OrderedDict(th_med)
    if 'M' in FASI51 and th_libri is not None:
        import abc_tenute_fuori as TF
        TF.LIBRI_DIR, TF.MISURE_DIR = cartella('libri'), cartella('misure_fuori')
        os.environ['LIBRI_DIR28'], os.environ['MISURE_DIR28'] = TF.LIBRI_DIR, TF.MISURE_DIR
        lavori = elenco_lavori_misure(th_libri, th_med)
        records = esegui_pool_misure(lavori, lay_full, vere_A, intesa_v, 'misure_mirate.jsonl')
        per, sint = aggrega_misure(records)
        scans = OrderedDict((et, s['medie']) for et, s in sint.items() if et.startswith('scan_'))
        sintesi = OrderedDict((et, s) for et, s in sint.items() if not et.startswith('scan_'))
        rip_libri = [r['raggiunte']['ripetizione'] for r in records if r['etichetta'] == 'NS' and r.get('raggiunte')]
        R['misure_mirate'] = OrderedDict(sintesi=sintesi, scansioni=scans, per_libro={et: lista for et, lista in per.items() if not et.startswith('scan_')},
                                         NS=sintesi.get('NS'), NSmax=sintesi.get('NSmax'), NS_per_libro_ripetizione=rip_libri)
        if ctrl is not None:
            # positivo 2: sul vero riscritto dalla catena giuntura e rho "raggiunte"; sul Naibbe vero (beta = pi = nu = 0) nessuna delle sei
            cat = sintesi.get('catena', {}).get('raggiunte', {})
            nb0 = sintesi.get('NB0', {}).get('raggiunte', {})
            nsc = sintesi.get('NSc', {}).get('medie', {})
            valide['positivo 2: la catena raggiunge giuntura e rho'] = bool(cat.get('giuntura') and cat.get('rho'))
            valide['positivo 2: il Naibbe vero non raggiunge nessuna delle sei'] = bool(nb0 and not any(nb0.get(n) for n in SM.NOMI_SEI))
            valide['positivo 2: la giuntura a capo si vede se il raccordo continua a capo (> 0,02)'] = bool((nsc.get('giuntura_capo') or 0) > SM.SOGLIE['giuntura_capo'])
    tf = None
    if 'T' in FASI51 and th_libri is not None:
        tf = fase_tenute_fuori_ns(I, th_libri, lay_full, vere_A, intesa_v)
        R['tenute_fuori'] = tf
        if js:
            R['vecchie_tenute_fuori'] = OrderedDict((c, OrderedDict(quota_al_vero=x['quota_al_vero'], misure_confrontate=x['misure_confrontate'], mancate=x['mancate']))
                                                    for c, x in js['letture']['L3_tenute_fuori'].items() if c in ('CV', 'NB', 'VT'))
    if 'L' in FASI51 and ctrl and ver and R.get('misure_mirate'):
        R['controlli'] = OrderedDict(valide=valide, C_ns=ctrl['esito']['NS'])
        R['tenute_fuori'] = tf if tf else R.get('tenute_fuori')
        et, motivo, mancate = esito_lettura(R)
        R['esito'] = OrderedDict(etichetta=et, motivo=motivo, mancate=mancate)
        R['secondi'] = round(time.time() - inizio, 1)
        base = os.path.join(USCITA, NOME)
        scrivi_json(base + '.json', R)
        scrivi_md(R, base + '.md')
        print('scritto %s.json e .md: %s (%.1f min)' % (base, et, (time.time() - inizio) / 60), flush=True)
    else:
        print('fasi eseguite: %s (letture non scritte: servono C, V, M ed L)' % FASI51, flush=True)


if __name__ == '__main__':
    main()
