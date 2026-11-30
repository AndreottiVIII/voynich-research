# -*- coding: utf-8 -*-
"""Esperimento IA66 (ia66): copiare le parole da una lista crea il legame scelta-parola? NON e' una decifrazione.

IA64: il v21 lega la scelta fra segni equivalenti (k/t) alla parola (+0,020), il Voynich no (-0,008), le reti no. Ipotesi (letta nel codice, non misurata): il v21 pesca
intere le parole gia' viste da una lista (`voynichizzatore/sacco.py`). Qui: si prende un libro "sciolto" (gli 8 libri tar_t100 di IA40, e 3 riscritture dalla catena di libri
NS di IA57), lo si ricopia pescando le parole note (viste almeno due volte) intere dalla lista delle altre pagine (`lista_copia.copia_a_lista`), a dosi 0, 50, 100%, e si
rimisura il legame con la misura di IA64, identica (`scriba_misure.misura_legame_parola`, soglia 0,010). Controllo positivo: tre libri Naibbe semplice, copiati allo stesso modo.

Mandato: voynich-ia/MANDATO_IA66.md (revisione di Fable 22, sezioni 1-2). Preregistrazione: preregistrazioni/ia66.md (con la previsione scritta prima di ogni numero).
Il Voynich NON si legge e NON si misura. Nei risultati solo numeri.

Fasi (`FASI66`, predefinito CMS):
  C  controlli (la corsa si ferma se uno non torna):
       C1 dose 0 degli 8 libri di rete = numeri di IA64 (scarto <= 1e-6)
       C2 dose 0 dei 3 libri riscritti = C4 di IA64 (scarto <= 1e-6)
       C3 forma delle copie (impaginazione, parole uniche, quota cambiata a dose 50 e 100, stessa copia due volte uguale) su tutti i libri
       C4 controllo positivo: tre libri Naibbe semplice sopra soglia a dose 0 e a dose 100 (3 su 3)
  M  misure delle copie a dose 50 e 100 sui libri di rete e sulle riscritture (3 copie ciascuna)
  S  scrittura di risultati/ia66_lista_parole.json e .md (solo numeri)

    nohup bash strumenti/coda.sh NOME "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia66" > /dev/null 2>&1 &

Variabili: PROCESSI (4, al massimo 4), SOLO_CONTROLLI (1 = prova del codice: sui libri di rete e sulle riscritture si misura solo la dose 0, le copie a dose 50 e 100 si
creano e si controllano nella forma ma NON si misurano; uscite e cache in dati/cache/ia66_prove), FASI66, REPLICHE66 (copie per dose, predefinito 3), CACHE66, USCITA66,
RIPRENDI (1 = salta i libri gia' misurati).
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
import lista_copia as LC       # noqa: E402

CODICE = 'ia66'
NOME = CODICE + '_lista_parole'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI66', 'CMS'))
PROCESSI = max(1, min(int(os.environ.get('PROCESSI', 4)), 4))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
REPLICHE = max(1, int(os.environ.get('REPLICHE66', 3)))
CACHE = os.environ.get('CACHE66', os.path.join(RADICE, 'dati', 'cache', 'ia66_prove' if SOLO else 'ia66'))
USCITA = os.environ.get('USCITA66', os.path.join(RADICE, 'dati', 'cache', 'ia66_prove') if SOLO else os.path.join(RADICE, 'risultati'))
CACHE_IA57 = os.path.join(RADICE, 'dati', 'cache', 'ia57')
RIF_IA64 = os.path.join(RADICE, 'risultati', 'ia64_scelta_parola.json')

SOGLIA = 0.010                 # come in IA51, IA57 e IA64
SCARTO_RIPRODUZIONE = 1e-6
N_RETI = 8
N_RISCRITTI = 3
N_NB0 = 3
DOSI = (0, 50, 100)
SALITA_CREA = 0.010            # regola scritta prima
SALITA_NON = 0.005
LIBRI_CREA = 7                 # su 8 libri di rete
TOLLERANZA_CAMBIATI = 0.03     # a dose 50: quota dei posti noti cambiati = 0,5 +- 0,03 (con il riuso di parole identiche la quota cambiata puo' scendere un po': si riporta)
GRUPPI = ('reti', 'riscritti', 'nb0')


def seme_misura_rete(nome):
    return 640000 + zlib.crc32(('ia64|%s' % nome).encode()) % 100000      # quello di IA64, per la riproduzione a dose 0


# ---------------------------------------------------------------- libri di partenza

def elenco_lavori():
    """Un lavoro per libro: (gruppo, nome, indice, percorso, seme di misura)."""
    out = []
    for g, n, p, t in SL.elenco_libri(['reti:tar_t100']):
        if n.startswith('tar_t100_') and len(out) < N_RETI:
            out.append(('reti', n, len(out), p, seme_misura_rete(n)))
    for i in range(N_RISCRITTI):
        out.append(('riscritti', 'NS_%d_riscritto' % i, i, os.path.join(CACHE_IA57, 'libri', 'NS_%d.pkl' % i), 642000 + i))
    for i in range(1, N_NB0 + 1):
        out.append(('nb0', 'NB0_%d' % i, i, None, 667000 + i))
    return out


def libro_di_partenza(gruppo, nome, i, percorso):
    if gruppo == 'reti':
        return SL.carica_libro(percorso, 'txt')
    if gruppo == 'riscritti':           # come C4 di IA64: il libro NS riscritto riga per riga dalla sua catena di ordine 2
        import random
        import e3a71_catene_ordini as E71
        import e3a78_cosa_spiega_la_catena as E78
        import scriba_misure as SM
        libro = SL.carica_libro(percorso, 'pkl')
        pp = SM.pagine_par(libro)
        tab = E71.catena([r for pars in pp for par in pars for r in par], E78.ORDINE)
        nuovo = E78.riscrivi(pp, tab, random.Random(641000 + i))
        nomi = [p for p in libro if any(ws for _, ws in libro[p])]
        out = OrderedDict()
        for nm, pars in zip(nomi, nuovo):
            rows = []
            for par in pars:
                for j, r in enumerate(par):
                    rows.append((j == 0, [tuple(w) for w in r]))
            out[nm] = rows
        return out
    return LC.libro_naibbe_semplice(i)


def misura(libro, seme):
    import scriba_misure as SM
    m = SM.misura_legame_parola(libro, seme)
    return OrderedDict((c, OrderedDict((k, m[c][k]) for k in ('libro', 'catena_massimo', 'differenza_dal_massimo', 'occorrenze'))) for c in SL.CLASSI)


# ---------------------------------------------------------------- lavoro su un libro (nel processo figlio)

def lavoro(args):
    """args = (fase, gruppo, nome, i, percorso, seme_misura). fase 'C': dose 0 misurata (tutti), forma delle copie a 50 e 100 (tutti), misure a 50 e 100 solo per nb0.
    fase 'M': misure a 50 e 100 (reti e riscritti)."""
    fase, gruppo, nome, i, percorso, seme_m = args
    inizio = time.time()
    out = OrderedDict(fase=fase, gruppo=gruppo, nome=nome, i=i, seme_misura=seme_m)
    try:
        libro = libro_di_partenza(gruppo, nome, i, percorso)
        out['forma'] = SL.forma_libro(libro)
        misurare_dosi = (fase == 'M') or (gruppo == 'nb0')
        if fase == 'C':
            out['dose0'] = misura(libro, seme_m)
            forme = OrderedDict()
            for d in (50, 100):
                c1, dg = LC.copia_a_lista(libro, d / 100.0, LC.seme_copia(nome, d, 1))
                c2, _ = LC.copia_a_lista(libro, d / 100.0, LC.seme_copia(nome, d, 1))
                dg['stessa_copia_due_volte_uguale'] = bool(c1 == c2)
                forme['dose%d' % d] = dg
            out['forme'] = forme
        if misurare_dosi and not (SOLO and gruppo != 'nb0'):
            for d in (50, 100):
                reps = []
                for r in range(1, REPLICHE + 1):
                    c, dg = LC.copia_a_lista(libro, d / 100.0, LC.seme_copia(nome, d, r))
                    m = misura(c, seme_m)
                    m['quota_cambiati'] = dg['quota_cambiati']
                    reps.append(m)
                out['dose%d' % d] = reps
    except Exception as e:                                           # noqa: BLE001
        import traceback
        out['errore'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        out['traccia'] = traceback.format_exc()[-1500:]
    out['secondi'] = round(time.time() - inizio, 1)
    return out


# ---------------------------------------------------------------- aggregati

def kt(m):
    return m['k/t']['differenza_dal_massimo']


def valori_libro(d, classe):
    """Per un libro: dose 0 (il libro com'e'), dose 50 e dose 100 (media delle copie), e lo scarto massimo fra le copie."""
    out = OrderedDict()
    out['dose0'] = d['dose0'][classe]['differenza_dal_massimo'] if 'dose0' in d else None
    for dd in (50, 100):
        reps = d.get('dose%d' % dd)
        if reps:
            v = [r[classe]['differenza_dal_massimo'] for r in reps if r[classe]['differenza_dal_massimo'] is not None]
            out['dose%d' % dd] = float(np.mean(v)) if v else None
            out['dose%d_min' % dd] = float(min(v)) if v else None
            out['dose%d_max' % dd] = float(max(v)) if v else None
        else:
            out['dose%d' % dd] = None
    return out


def riassumi_gruppo(libri, classe):
    """libri: risultati (senza errori) di un gruppo, uniti fra fase C e M. -> medie per dose, libri sopra soglia per dose."""
    out = OrderedDict()
    for dose in ('dose0', 'dose50', 'dose100'):
        v = [valori_libro(d, classe)[dose] for d in libri]
        v = [x for x in v if x is not None]
        out[dose] = OrderedDict([('libri', len(v)), ('media', float(np.mean(v)) if v else None), ('minimo', float(min(v)) if v else None),
                                 ('massimo', float(max(v)) if v else None), ('sopra_soglia', int(sum(1 for x in v if x > SOGLIA)))])
    return out


def esito_regola(riassunto_kt, n_libri):
    """Regola scritta prima. Sulla k/t: 'crea' se la media a dose 100 sale di almeno 0,010 sulla dose 0 e almeno 7 libri su 8 (3 su 3 per le riscritture) sono sopra soglia;
    'non lo crea' se sale meno di 0,005; altrimenti 'in parte'."""
    r0, r100 = riassunto_kt['dose0'], riassunto_kt['dose100']
    if r0['media'] is None or r100['media'] is None:
        return OrderedDict([('esito', 'non misurato')])
    salita = r100['media'] - r0['media']
    minimo = LIBRI_CREA if n_libri >= 8 else n_libri
    if salita >= SALITA_CREA and r100['sopra_soglia'] >= minimo:
        e = 'la lista crea il legame'
    elif salita < SALITA_NON:
        e = 'la lista non crea il legame'
    else:
        e = 'in parte'
    return OrderedDict([('esito', e), ('salita', float(salita)), ('media_dose0', r0['media']), ('media_dose100', r100['media']),
                        ('libri_sopra_soglia_dose100', r100['sopra_soglia']), ('libri_sopra_soglia_richiesti', minimo), ('libri', n_libri)])


# ---------------------------------------------------------------- fase C

def scarto(a, b):
    if a is None or b is None:
        return 0.0 if a is b else float('inf')
    return abs(a - b)


def controlli(per_gruppo):
    """per_gruppo: gruppo -> lista di risultati della fase C (con 'dose0', 'forme'; nb0 anche 'dose50', 'dose100')."""
    r = OrderedDict()
    ia64 = json.load(open(RIF_IA64, encoding='utf-8'))
    # C1: dose 0 delle reti = IA64
    riferimento = {b['nome']: b['differenza'] for b in ia64['per_libro']['reti:tar_t100']}
    scarto1, errori1 = 0.0, []
    for d in per_gruppo.get('reti', []):
        if d['nome'] not in riferimento:
            errori1.append('libro non in IA64: %s' % d['nome'])
            continue
        for c in SL.CLASSI:
            scarto1 = max(scarto1, scarto(d['dose0'][c]['differenza_dal_massimo'], riferimento[d['nome']][c]))
    r['C1_dose0_reti_uguale_a_ia64'] = OrderedDict([('libri', len(per_gruppo.get('reti', []))), ('scarto_massimo', scarto1), ('errori', errori1),
                                                    ('superato', bool(len(per_gruppo.get('reti', [])) == N_RETI and not errori1 and scarto1 <= SCARTO_RIPRODUZIONE))])
    # C2: dose 0 dei riscritti = C4 di IA64
    rif2 = ia64['controlli']['C4_ns_riscritto_dalla_catena']['differenze_tutte']
    scarto2 = 0.0
    ris = sorted(per_gruppo.get('riscritti', []), key=lambda d: d['i'])
    for d in ris:
        for c in SL.CLASSI:
            scarto2 = max(scarto2, scarto(d['dose0'][c]['differenza_dal_massimo'], rif2[d['i']][c]))
    r['C2_dose0_riscritti_uguale_a_ia64'] = OrderedDict([('libri', len(ris)), ('scarto_massimo', scarto2),
                                                         ('superato', bool(len(ris) == N_RISCRITTI and scarto2 <= SCARTO_RIPRODUZIONE))])
    # C3: forma delle copie
    problemi, quote = [], OrderedDict()
    for g, lista in per_gruppo.items():
        for d in lista:
            for dd, dg in d['forme'].items():
                if not (dg['impaginazione_uguale'] and dg['uniche_invariate'] and dg['stessa_copia_due_volte_uguale']):
                    problemi.append('%s %s %s' % (g, d['nome'], dd))
                q = dg['quota_cambiati']
                quote.setdefault(dd, []).append(q)
                if dd == 'dose100' and not (q is not None and q > 0.90):
                    problemi.append('quota cambiati troppo bassa a dose 100: %s %s %s' % (g, d['nome'], q))
                if dd == 'dose50' and not (q is not None and 0.5 * 0.90 - TOLLERANZA_CAMBIATI <= q <= 0.5 + TOLLERANZA_CAMBIATI):
                    problemi.append('quota cambiati fuori attesa a dose 50: %s %s %s' % (g, d['nome'], q))
    r['C3_forma_delle_copie'] = OrderedDict([('quota_cambiati_per_dose', OrderedDict((k, OrderedDict([('minimo', float(min(v))), ('massimo', float(max(v)))])) for k, v in quote.items())),
                                             ('problemi', problemi), ('superato', bool(not problemi and quote))])
    # C4: Naibbe semplice sopra soglia a dose 0 e a dose 100
    nb = per_gruppo.get('nb0', [])
    v0 = [d['dose0']['k/t']['differenza_dal_massimo'] for d in nb]
    v100 = [float(np.mean([m['k/t']['differenza_dal_massimo'] for m in d['dose100']])) for d in nb if d.get('dose100')]
    r['C4_naibbe_semplice_sopra_soglia'] = OrderedDict([('libri', len(nb)), ('kt_dose0', v0), ('kt_dose100', v100),
                                                        ('superato', bool(len(nb) == N_NB0 and all(x > SOGLIA for x in v0) and len(v100) == N_NB0 and all(x > SOGLIA for x in v100)))])
    return r


# ---------------------------------------------------------------- scrittura

def f4(x):
    return 'n.d.' if x is None else ('%+.4f' % x)


def scrivi_risultati(ctrl, uniti, riassunti, esiti, secondi):
    os.makedirs(USCITA, exist_ok=True)
    per_libro = OrderedDict()
    for g, lista in uniti.items():
        per_libro[g] = [OrderedDict([('nome', d['nome']), ('seme_misura', d['seme_misura']), ('forma', d['forma']),
                                     ('valori', OrderedDict((c, valori_libro(d, c)) for c in SL.CLASSI)),
                                     ('quota_cambiati', OrderedDict((k, v['quota_cambiati']) for k, v in d['forme'].items()))]) for d in lista]
    out = OrderedDict([('esperimento', NOME), ('solo_controlli', SOLO), ('soglia', SOGLIA), ('repliche', REPLICHE), ('secondi', secondi), ('controlli', ctrl), ('esito', esiti),
                       ('righe', riassunti), ('per_libro', per_libro)])
    json.dump(out, open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = ['# IA66 (ia66) — copiare le parole da una lista crea il legame scelta-parola?', '',
          'Preregistrazione: `preregistrazioni/ia66.md`. Misura di IA51-IA64 (risparmio in bit sapendo la parola meno il massimo di 5 riscritture con la catena del libro), '
          'soglia %.3f. Dosi 0, 50, 100%% delle parole note ripescate intere da una lista; %d copie per dose 50 e 100. Solo numeri.' % (SOGLIA, REPLICHE), '', '## Controlli', '']
    for k, v in ctrl.items():
        if isinstance(v, dict) and 'superato' in v:
            md.append('- %s: %s' % (k, 'superato' if v['superato'] else 'NON SUPERATO'))
    md += ['', '## Esito (regola scritta prima)', '']
    for g, e in esiti.items():
        md.append('- **%s** (%s): %s' % (e['esito'], g, '' if 'salita' not in e else 'salita %s (da %s a %s), %d libri su %d sopra soglia a dose 100 (richiesti %d)' % (
            f4(e['salita']), f4(e['media_dose0']), f4(e['media_dose100']), e['libri_sopra_soglia_dose100'], e['libri'], e['libri_sopra_soglia_richiesti'])))
    md += ['', '## Medie per scelta e dose (differenza dal massimo delle riscritture)', '',
           '| gruppo | scelta | dose 0 | dose 50 | dose 100 | sopra soglia a dose 0 / 50 / 100 |', '|---|---|---|---|---|---|']
    for g, rs in riassunti.items():
        for c in SL.CLASSI:
            x = rs[c]
            md.append('| %s | %s | %s | %s | %s | %s / %s / %s |' % (g, c, f4(x['dose0']['media']), f4(x['dose50']['media']), f4(x['dose100']['media']),
                                                                     x['dose0']['sopra_soglia'], x['dose50']['sopra_soglia'], x['dose100']['sopra_soglia']))
    md += ['', '## Per libro, k/t (dose 0 | dose 50 media (min, max delle copie) | dose 100 media (min, max))', '', '| gruppo | libro | dose 0 | dose 50 | dose 100 |', '|---|---|---|---|---|']
    for g, lista in per_libro.items():
        for b in lista:
            v = b['valori']['k/t']
            md.append('| %s | %s | %s | %s (%s, %s) | %s (%s, %s) |' % (g, b['nome'], f4(v['dose0']), f4(v['dose50']), f4(v.get('dose50_min')), f4(v.get('dose50_max')),
                                                                       f4(v['dose100']), f4(v.get('dose100_min')), f4(v.get('dose100_max'))))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')


# ---------------------------------------------------------------- corsa

def esegui_lavori(pool, lavori, cache_nome):
    os.makedirs(CACHE, exist_ok=True)
    p_cache = os.path.join(CACHE, cache_nome)
    fatti = OrderedDict()
    if RIPRENDI and os.path.exists(p_cache):
        for riga in open(p_cache, encoding='utf-8'):
            d = json.loads(riga)
            if 'errore' not in d:
                fatti[d['nome']] = d
    da_fare = [a for a in lavori if a[2] not in fatti]
    print('%s: %d libri da fare (%d gia\' in cache), %d processi' % (cache_nome, len(da_fare), len(fatti), PROCESSI), flush=True)
    with open(p_cache, 'a', encoding='utf-8') as f:
        for k, d in enumerate(pool.imap_unordered(lavoro, da_fare), 1):
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
            f.flush()
            if 'errore' not in d:
                fatti[d['nome']] = d
            else:
                print('errore su %s: %s' % (d['nome'], d['errore']), flush=True)
            print('  %d/%d (%s, %.0f s)' % (k, len(da_fare), d['nome'], d['secondi']), flush=True)
    return fatti


def main():
    inizio = time.time()
    print('ia66: fasi %s, processi %d, repliche %d%s' % (''.join(sorted(FASI)), PROCESSI, REPLICHE, ', SOLO_CONTROLLI (prova)' if SOLO else ''), flush=True)
    elenco = elenco_lavori()
    pool = get_context('spawn').Pool(PROCESSI)
    try:
        fatti_c = esegui_lavori(pool, [('C', g, n, i, p, s) for g, n, i, p, s in elenco], 'lavori_C.jsonl') if 'C' in FASI else OrderedDict()
        per_gruppo = OrderedDict((g, [fatti_c[n] for gg, n, i, p, s in elenco if gg == g and n in fatti_c]) for g in GRUPPI)
        ctrl = controlli(per_gruppo)
        for k, v in ctrl.items():
            print('  %s: %s' % (k, 'superato' if v['superato'] else 'NON SUPERATO'), flush=True)
        if not all(v['superato'] for v in ctrl.values()):
            os.makedirs(USCITA, exist_ok=True)
            json.dump(OrderedDict([('esperimento', NOME), ('esito', 'controllo non superato: la corsa si ferma'), ('controlli', ctrl)]),
                      open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('CONTROLLO NON SUPERATO: la corsa si ferma (nessuna misura delle copie a dose 50 e 100 sui libri di rete).', flush=True)
            return 1
        fatti_m = OrderedDict()
        if 'M' in FASI and not SOLO:
            fatti_m = esegui_lavori(pool, [('M', g, n, i, p, s) for g, n, i, p, s in elenco if g != 'nb0'], 'lavori_M.jsonl')
    finally:
        pool.close()
        pool.join()
    uniti = OrderedDict()
    for g in GRUPPI:
        lista = []
        for d in per_gruppo[g]:
            u = dict(d)
            if d['nome'] in fatti_m:
                u['dose50'], u['dose100'] = fatti_m[d['nome']]['dose50'], fatti_m[d['nome']]['dose100']
            lista.append(u)
        uniti[g] = lista
    riassunti = OrderedDict((g, OrderedDict((c, riassumi_gruppo(lista, c)) for c in SL.CLASSI)) for g, lista in uniti.items())
    esiti = OrderedDict((g, esito_regola(riassunti[g]['k/t'], len(uniti[g]))) for g in ('reti', 'riscritti', 'nb0'))
    if 'S' in FASI:
        scrivi_risultati(ctrl, uniti, riassunti, esiti, round(time.time() - inizio, 1))
    print('ia66: esito reti %s (%.0f secondi)' % (esiti['reti']['esito'], time.time() - inizio), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
