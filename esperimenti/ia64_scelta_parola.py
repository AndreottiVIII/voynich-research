# -*- coding: utf-8 -*-
"""Esperimento IA64 (ia64): la tabella "la scelta fra segni equivalenti dipende dalla parola?", con il v21 misurato per la prima volta.
NON e' una decifrazione. Nel Voynich la scelta fra segni equivalenti (k/t, sh/ch, qo/o, -ey/-dy) non dipende dalla parola (legame k/t -0,008, soglia
<= 0,010); nel Naibbe si' (0,045 semplice, 0,054 da scriba): e' il "no" solido all'ipotesi B (cifrario a tavole). Nessuno ha mai misurato questo legame
sul v21 (il generatore a catena, ipotesi A): qui lo si misura, con la stessa misura di IA51 e IA57 (`scriba_misure.misura_legame_parola`: risparmio in bit
sapendo la parola, meno il massimo di 5 riscritture con la catena di ordine 2 del libro stesso), senza cambiarla.

Mandato: voynich-ia/MANDATO_IA64.md (revisione di Fable 20, proposta unica corta; punto 2 "da fare" di TABELLA_FINALE_2.md).
Preregistrazione: preregistrazioni/ia64.md (con la previsione scritta prima di ogni numero sui libri v21).

Il Voynich NON si legge e NON si misura: la sua riga, quella della catena, del Naibbe semplice e del Naibbe da scriba si COPIANO da
`risultati/ia57_scriba_corretto.json` (nessun ricalcolo); le lingue di IA49 e IA52 da `risultati/ia49_*.json` e `ia52_*.json` (tabella a parte).

Fasi (`FASI64`, predefinito CMDS):
  C  controlli (la corsa si ferma se uno non torna):
       C1 (copiato) la catena e' sotto soglia: k/t <= 0,010 in 3 libri su 3 (e le altre tre scelte descritte)
       C2 (copiato) il Naibbe semplice e' sopra soglia: k/t > 0,010 in 8 libri su 8
       C3 (rifatto) 3 libri NS di ia57 rimisurati con questo codice danno gli stessi numeri del json (scarto massimo <= 1e-6)
       C4 (nuovo, su libri NS: niente Voynich) lo stesso libro riscritto dalla sua catena sta sotto soglia (3 libri su 3)
       C5 forma dei libri da misurare (pagine, parole) e conteggi attesi
  M  misure: le quattro scelte su ogni libro (v21 b chiavi 13-22 = riga principale, v21 a = stesse generazioni con messaggio; chiavi 23-24, ia28 CV/NB/VT, e192, reti ia40: righe a parte)
  D  descrittivo, senza Voynich: nelle tavole del Naibbe, quante parole hanno la gemella con l'altro segno
  S  scrittura di risultati/ia64_scelta_parola.json e .md (solo numeri)

    nohup bash strumenti/coda.sh ia_AZ "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia64" > /dev/null 2>&1 &

Variabili: PROCESSI (4, al massimo 4), SOLO_CONTROLLI (1 = prova del codice: nessun libro v21 ne' delle reti, uscite e cache in dati/cache/ia64_prove),
FASI64, GRUPPI64 (elenco di gruppi separati da virgola, predefinito tutti), CACHE64, USCITA64, RIPRENDI (1 = salta i libri gia' misurati).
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
RADICE = os.path.abspath(os.path.join(QUI, '..'))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import scelta_libri as SL      # noqa: E402

CODICE = 'ia64'
NOME = CODICE + '_scelta_parola'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI64', 'CMDS'))
PROCESSI = max(1, min(int(os.environ.get('PROCESSI', 4)), 4))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
GRUPPI_VAR = os.environ.get('GRUPPI64', '')
CACHE = os.environ.get('CACHE64', os.path.join(RADICE, 'dati', 'cache', 'ia64_prove' if SOLO else 'ia64'))
USCITA = os.environ.get('USCITA64', os.path.join(RADICE, 'dati', 'cache', 'ia64_prove') if SOLO else os.path.join(RADICE, 'risultati'))
CACHE_IA57 = os.path.join(RADICE, 'dati', 'cache', 'ia57')

SOGLIA = 0.010                  # come in IA51 e IA57 (scriba_misure.SOGLIE['legame_kt'])
SCARTO_RIPRODUZIONE = 1e-6      # C3
N_RISCRITTURE_C4 = 3
PRINCIPALI = ('v21a', 'v21b')   # le due righe principali (chiavi 13-22, 10 libri ciascuna)
SCIOLTO_MIN = 0.90              # quota di libri sotto soglia per "sciolto dalla parola"
LEGATO_MAX = 0.10               # quota di libri sotto soglia per "legato alla parola"


def seme_libro(nome):
    return 640000 + zlib.crc32(('ia64|%s' % nome).encode()) % 100000


# ---------------------------------------------------------------- lavoro su un libro (nel processo figlio)

def lavoro_libro(args):
    """args = (gruppo, nome, percorso, tipo, seme). Restituisce un dizionario di soli numeri."""
    gruppo, nome, percorso, tipo, seme = args
    inizio = time.time()
    out = OrderedDict(gruppo=gruppo, nome=nome, seme=seme)
    try:
        import scriba_misure as SM
        libro = SL.carica_libro(percorso, tipo)
        out['forma'] = SL.forma_libro(libro)
        m = SM.misura_legame_parola(libro, seme)
        out['legame'] = OrderedDict((c, OrderedDict((k, m[c][k]) for k in ('libro', 'catena_massimo', 'differenza_dal_massimo', 'occorrenze')))
                                    for c in SL.CLASSI)
    except Exception as e:                                           # noqa: BLE001
        import traceback
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        out['traccia'] = traceback.format_exc()[-1500:]
    out['secondi'] = round(time.time() - inizio, 1)
    return out


def lavoro_controllo_riscrittura(args):
    """C4: un libro NS di ia57 riscritto riga per riga dalla sua catena di ordine 2, poi misurato. args = (indice, seme_riscrittura, seme_misura)."""
    i, seme_r, seme_m = args
    out = OrderedDict(i=i)
    try:
        import random
        import e3a71_catene_ordini as E71
        import e3a78_cosa_spiega_la_catena as E78
        import scriba_misure as SM
        libro = SL.carica_libro(os.path.join(CACHE_IA57, 'libri', 'NS_%d.pkl' % i), 'pkl')
        pp = SM.pagine_par(libro)
        tab = E71.catena([r for pars in pp for par in pars for r in par], E78.ORDINE)
        nuovo = E78.riscrivi(pp, tab, random.Random(seme_r))
        nomi = [p for p in libro if any(ws for _, ws in libro[p])]
        riscritto = OrderedDict()
        for nome, pars in zip(nomi, nuovo):
            rows = []
            for par in pars:
                for j, r in enumerate(par):
                    rows.append((j == 0, [tuple(w) for w in r]))
            riscritto[nome] = rows
        m = SM.misura_legame_parola(riscritto, seme_m)
        out['differenza'] = OrderedDict((c, m[c]['differenza_dal_massimo']) for c in SL.CLASSI)
    except Exception as e:                                           # noqa: BLE001
        import traceback
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        out['traccia'] = traceback.format_exc()[-1500:]
    return out


def lavoro_controllo_ripetuto(args):
    """C3: rimisura un libro NS di ia57 con il seme di ia57. args = (indice, seme)."""
    i, seme = args
    out = OrderedDict(i=i)
    try:
        import scriba_misure as SM
        libro = SL.carica_libro(os.path.join(CACHE_IA57, 'libri', 'NS_%d.pkl' % i), 'pkl')
        m = SM.misura_legame_parola(libro, seme)
        out['differenza'] = OrderedDict((c, m[c]['differenza_dal_massimo']) for c in SL.CLASSI)
    except Exception as e:                                           # noqa: BLE001
        import traceback
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        out['traccia'] = traceback.format_exc()[-1500:]
    return out


def semi_ia57_NS(n):
    """Semi con cui ia57 ha misurato i primi n libri NS (dal registro di cache della corsa; solo numeri)."""
    semi = {}
    p = os.path.join(CACHE_IA57, 'misure_mirate.jsonl')
    for riga in open(p, encoding='utf-8'):
        d = json.loads(riga)
        if d.get('etichetta') == 'NS' and d.get('i') in range(n):
            semi[d['i']] = d['seme']
    return semi


# ---------------------------------------------------------------- aggregati

def sotto(v):
    return v is not None and v <= SOGLIA


def etichetta_gruppo(n_sotto, n, media, n_min=None):
    """Regola scritta prima: 'sciolto dalla parola' se almeno il 90% dei libri e' sotto soglia e la media non la supera; 'legato alla parola' se al
    piu' il 10% e la media la supera; altrimenti 'intermedio'."""
    if n == 0:
        return 'non misurabile'
    q = n_sotto / n
    if q >= SCIOLTO_MIN and media <= SOGLIA:
        return 'sciolto dalla parola'
    if q <= LEGATO_MAX and media > SOGLIA:
        return 'legato alla parola'
    return 'intermedio'


def riassumi(libri):
    """libri: lista di risultati di lavoro_libro (senza errori). -> per scelta: n, sotto, media/minimo/massimo della differenza, media del risparmio grezzo."""
    out = OrderedDict()
    for c in SL.CLASSI:
        # un libro in cui la scelta ha un solo valore (risparmio esattamente 0 sia del libro sia della catena) non ha scelta da misurare: si conta a parte
        valido = [b for b in libri if b['legame'][c]['differenza_dal_massimo'] is not None
                  and not (b['legame'][c]['libro'] == 0.0 and b['legame'][c]['catena_massimo'] == 0.0)]
        degeneri = int(sum(1 for b in libri if b['legame'][c]['libro'] == 0.0 and b['legame'][c]['catena_massimo'] == 0.0))
        d = [b['legame'][c]['differenza_dal_massimo'] for b in valido]
        g = [b['legame'][c]['libro'] for b in valido]
        k = [b['legame'][c]['catena_massimo'] for b in valido]
        ns = int(sum(1 for x in d if x <= SOGLIA))
        out[c] = OrderedDict([('libri', len(d)), ('senza_scelta_da_misurare', degeneri), ('sotto_soglia', ns),
                              ('media', float(np.mean(d)) if d else None), ('minimo', float(min(d)) if d else None), ('massimo', float(max(d)) if d else None),
                              ('risparmio_grezzo_medio', float(np.mean(g)) if g else None), ('massimo_catena_medio', float(np.mean(k)) if k else None),
                              ('etichetta', etichetta_gruppo(ns, len(d), float(np.mean(d))) if d else 'non misurabile')])
    return out


def righe_copiate():
    """Le quattro righe di ia57 (nessun ricalcolo), con lo stesso riassunto."""
    r = SL.righe_ia57()
    out = OrderedDict()
    for etichetta, libri in r.items():
        out[etichetta] = riassumi([{'legame': b} for b in libri])
        out[etichetta]['_libri'] = len(libri)
    return out


# ---------------------------------------------------------------- fase C

def fase_C(pool):
    r = OrderedDict()
    copiate = righe_copiate()
    cat = copiate['catena del libro (riscritture)']
    nb0 = copiate['Naibbe semplice']
    vero = copiate['Voynich']
    r['C1_catena_sotto_soglia'] = OrderedDict([('libri', cat['_libri']), ('kt_sotto_soglia', cat['k/t']['sotto_soglia']),
                                                ('tutte_le_scelte_sotto_soglia', {c: cat[c]['sotto_soglia'] for c in SL.CLASSI}),
                                                ('superato', bool(cat['_libri'] == 3 and cat['k/t']['sotto_soglia'] == 3))])
    r['C2_naibbe_semplice_sopra_soglia'] = OrderedDict([('libri', nb0['_libri']), ('kt_sopra_soglia', nb0['k/t']['libri'] - nb0['k/t']['sotto_soglia']),
                                                         ('tutte_le_scelte_sopra_soglia', {c: nb0[c]['libri'] - nb0[c]['sotto_soglia'] for c in SL.CLASSI}),
                                                         ('superato', bool(nb0['_libri'] == 8 and nb0['k/t']['sotto_soglia'] == 0))])
    r['riferimento_voynich_copiato'] = OrderedDict([(c, vero[c]['media']) for c in SL.CLASSI])
    # C3 e C4: libri NS di ia57 (nessun Voynich)
    semi = semi_ia57_NS(3)
    stor = json.load(open(SL.RIF_IA57, encoding='utf-8'))['misure_mirate']['per_libro']['NS']
    rip = pool.map(lavoro_controllo_ripetuto, [(i, semi[i]) for i in range(3)])
    scarto = 0.0
    errori = [x['errore'] for x in rip if 'errore' in x]
    if not errori:
        for x in rip:
            for c in SL.CLASSI:
                scarto = max(scarto, abs(x['differenza'][c] - stor[x['i']]['legame_parola'][c]['differenza_dal_massimo']))
    r['C3_rimisura_di_libri_ia57'] = OrderedDict([('libri', 3), ('scarto_massimo', scarto), ('errori', errori), ('superato', bool(not errori and scarto <= SCARTO_RIPRODUZIONE))])
    ris = pool.map(lavoro_controllo_riscrittura, [(i, 641000 + i, 642000 + i) for i in range(N_RISCRITTURE_C4)])
    errori = [x['errore'] for x in ris if 'errore' in x]
    kt = [x['differenza']['k/t'] for x in ris if 'differenza' in x]
    r['C4_ns_riscritto_dalla_catena'] = OrderedDict([('libri', N_RISCRITTURE_C4), ('differenze_kt', kt), ('differenze_tutte', [x.get('differenza') for x in ris]),
                                                     ('errori', errori),
                                                     ('superato', bool(not errori and len(kt) == N_RISCRITTURE_C4 and all(sotto(v) for v in kt)))])
    return r


# ---------------------------------------------------------------- fase M

def gruppi_scelti():
    if GRUPPI_VAR:
        return [g for g in GRUPPI_VAR.split(',') if g]
    if SOLO:
        return ['CV', 'NB28', 'VT', 'e192']        # prove: nessun libro v21, nessuna rete
    return None


def fase_M(pool, controlli_ok):
    os.makedirs(CACHE, exist_ok=True)
    p_cache = os.path.join(CACHE, 'lavori.jsonl')
    fatti = OrderedDict()
    if RIPRENDI and os.path.exists(p_cache):
        for riga in open(p_cache, encoding='utf-8'):
            d = json.loads(riga)
            if 'errore' not in d:
                fatti[(d['gruppo'], d['nome'])] = d
    elenco = SL.elenco_libri(gruppi_scelti())
    da_fare = [(g, n, p, t, seme_libro(n)) for g, n, p, t in elenco if (g, n) not in fatti]
    print('M: %d libri da misurare (%d gia\' in cache), %d processi' % (len(da_fare), len(fatti), PROCESSI), flush=True)
    with open(p_cache, 'a', encoding='utf-8') as f:
        for k, d in enumerate(pool.imap_unordered(lavoro_libro, da_fare), 1):
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
            f.flush()
            if 'errore' not in d:
                fatti[(d['gruppo'], d['nome'])] = d
            else:
                print('errore su %s: %s' % (d['nome'], d['errore']), flush=True)
            if k % 10 == 0:
                print('  %d/%d' % (k, len(da_fare)), flush=True)
    per_gruppo = OrderedDict()
    for g, n, p, t in elenco:
        d = fatti.get((g, n))
        if d is not None:
            per_gruppo.setdefault(g, []).append(d)
    return per_gruppo


# ---------------------------------------------------------------- lettura

def leggi(per_gruppo):
    """Esito per regola scritta prima: i 10 libri v21 senza messaggio (b, chiavi 13-22; k/t, soglia 0,010). I libri a (con messaggio) sono le STESSE 10
    generazioni con il messaggio dentro (stesse pagine, stesse parole salvo il messaggio): non sono 10 libri indipendenti in piu', si riportano e si
    dichiara se concordano."""
    if not all(g in per_gruppo for g in PRINCIPALI):
        return OrderedDict([('esito', 'non misurato (righe v21 assenti)'), ('motivo', 'prova del codice o libri mancanti')])
    sa, sb = riassumi(per_gruppo['v21a'])['k/t'], riassumi(per_gruppo['v21b'])['k/t']
    st = sb
    esito = st['etichetta']
    concordi = bool(sa['etichetta'] == sb['etichetta'])
    if esito == 'sciolto dalla parola':
        frase = ('il v21 non lega la scelta alla parola, come il Voynich: l\'ipotesi A (generatore a catena) NON ha il buco dell\'ipotesi B su questa riga')
    elif esito == 'legato alla parola':
        frase = ('il v21 lega la scelta alla parola, come il Naibbe: l\'ipotesi A ha lo stesso buco dell\'ipotesi B su questa riga')
    else:
        frase = 'il v21 sta fra il Voynich e il Naibbe su questa riga: non decide'
    return OrderedDict([('esito', esito), ('frase', frase), ('libri', st['libri']), ('sotto_soglia', st['sotto_soglia']), ('media_kt', st['media']),
                        ('a_chiavi_13_22', sa['etichetta']), ('b_chiavi_13_22', sb['etichetta']), ('a_e_b_concordi', concordi)])


# ---------------------------------------------------------------- scrittura

def f4(x):
    return 'n.d.' if x is None else ('%+.4f' % x)


def scrivi_risultati(controlli, per_gruppo, copiate, tavole, lingue, esito, secondi):
    os.makedirs(USCITA, exist_ok=True)
    riassunti = OrderedDict((g, riassumi(libri)) for g, libri in per_gruppo.items())
    forme = OrderedDict((g, OrderedDict([('libri', len(libri)), ('parole_medie', float(np.mean([b['forma']['parole'] for b in libri]))),
                                         ('pagine_medie', float(np.mean([b['forma']['pagine'] for b in libri])))])) for g, libri in per_gruppo.items())
    out = OrderedDict([('esperimento', NOME), ('solo_controlli', SOLO), ('soglia', SOGLIA), ('secondi', secondi), ('controlli', controlli),
                       ('esito', esito), ('righe_misurate', riassunti), ('forma_dei_libri', forme),
                       ('per_libro', OrderedDict((g, [OrderedDict([('nome', b['nome']), ('seme', b['seme']), ('forma', b['forma']),
                                                                   ('differenza', OrderedDict((c, b['legame'][c]['differenza_dal_massimo']) for c in SL.CLASSI))])
                                                      for b in libri]) for g, libri in per_gruppo.items())),
                       ('righe_copiate_ia57', copiate), ('tavole_naibbe', tavole), ('lingue_A3_copiate', lingue)])
    json.dump(out, open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = ['# IA64 (ia64) — la scelta fra segni equivalenti dipende dalla parola? (con il v21)', '',
          'Preregistrazione: `preregistrazioni/ia64.md`. Misura di IA51 e IA57 (risparmio in bit sapendo la parola, meno il massimo di 5 riscritture con la '
          'catena del libro), soglia %.3f. Solo numeri.' % SOGLIA, '', '## Controlli', '']
    for k, v in controlli.items():
        if isinstance(v, dict) and 'superato' in v:
            md.append('- %s: %s' % (k, 'superato' if v['superato'] else 'NON SUPERATO'))
    md += ['', '## Esito (v21, k/t)', '', '- **%s**' % esito.get('esito')]
    if esito.get('frase'):
        md.append('- %s (%d libri su %d sotto soglia, media %s; a: %s, b: %s)' % (
            esito['frase'], esito['sotto_soglia'], esito['libri'], f4(esito['media_kt']), esito['a_chiavi_13_22'], esito['b_chiavi_13_22']))
    md += ['', '## Libri misurati: differenza dal massimo delle riscritture (k/t)', '',
           '| riga | libri | k/t sotto soglia | k/t media (min, max) | qo/o media | sh/ch media | -ey/-dy media | etichetta k/t |', '|---|---|---|---|---|---|---|---|']
    for g, rs in riassunti.items():
        k = rs['k/t']
        md.append('| %s | %d (+%d senza scelta) | %d | %s (%s, %s) | %s | %s | %s | %s |' % (g, k['libri'], k['senza_scelta_da_misurare'], k['sotto_soglia'], f4(k['media']), f4(k['minimo']), f4(k['massimo']),
                                                                      f4(rs['qo/o']['media']), f4(rs['sh/ch']['media']), f4(rs['-ey/-dy']['media']), k['etichetta']))
    md += ['', '## Righe copiate da ia57 (senza ricalcolo)', '',
           '| riga | libri | k/t sotto soglia | k/t media (min, max) | qo/o media | sh/ch media | -ey/-dy media |', '|---|---|---|---|---|---|---|']
    for e, rs in copiate.items():
        k = rs['k/t']
        md.append('| %s | %d | %d | %s (%s, %s) | %s | %s | %s |' % (e, rs['_libri'], k['sotto_soglia'], f4(k['media']), f4(k['minimo']), f4(k['massimo']),
                                                                    f4(rs['qo/o']['media']), f4(rs['sh/ch']['media']), f4(rs['-ey/-dy']['media'])))
    md += ['', 'Nota: nel Voynich la qo/o sta sopra soglia da sola (vedi tabella): la lettura principale e\' sulla k/t, come in IA51 e IA57.', '']
    if tavole:
        md += ['## Nelle tavole del Naibbe (descrittivo, senza Voynich)', '',
               '| scelta | parole con la scelta | con gemella | gemella scambiabile | senza gemella |', '|---|---|---|---|---|']
        for c in SL.CLASSI:
            t = tavole[c]
            md.append('| %s | %d | %d | %d | %d |' % (c, t['parole_con_scelta'], t['con_gemella'], t['gemella_scambiabile'], t['senza_gemella']))
    md += ['', '## Lingue (A3 di IA49 e IA52, copiate; misura diversa nei dettagli: tabella a parte)', '', '| origine | testo | alternanza | occorrenze | A3 |', '|---|---|---|---|---|']
    for o, t, a, n, val, a3 in lingue:
        md.append('| %s | %s | %s | %s | %s |' % (o, t, a, n, f4(a3) if val else f4(a3) + ' (non valutabile)'))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')


def main():
    inizio = time.time()
    print('ia64: fasi %s, processi %d%s' % (''.join(sorted(FASI)), PROCESSI, ', SOLO_CONTROLLI (prova)' if SOLO else ''), flush=True)
    pool = get_context('spawn').Pool(PROCESSI)
    try:
        controlli = OrderedDict()
        if 'C' in FASI:
            controlli = fase_C(pool)
            for k, v in controlli.items():
                if isinstance(v, dict) and 'superato' in v:
                    print('  %s: %s' % (k, 'superato' if v['superato'] else 'NON SUPERATO'), flush=True)
            ok = all(v['superato'] for v in controlli.values() if isinstance(v, dict) and 'superato' in v)
            if not ok:
                os.makedirs(USCITA, exist_ok=True)
                json.dump(OrderedDict([('esperimento', NOME), ('esito', 'controllo non superato: la corsa si ferma'), ('controlli', controlli)]),
                          open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                print('CONTROLLO NON SUPERATO: la corsa si ferma (nessuna misura sui libri).', flush=True)
                return 1
        per_gruppo = fase_M(pool, True) if 'M' in FASI else OrderedDict()
    finally:
        pool.close()
        pool.join()
    tavole = None
    if 'D' in FASI:
        import scelta_tavole as ST
        tavole = ST.conta_gemelle()
    copiate = righe_copiate()
    lingue = SL.righe_lingue()
    esito = leggi(per_gruppo)
    if 'S' in FASI:
        scrivi_risultati(controlli, per_gruppo, copiate, tavole, lingue, esito, round(time.time() - inizio, 1))
    print('ia64: esito %s (%.0f secondi)' % (esito.get('esito'), time.time() - inizio), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
