# -*- coding: utf-8 -*-
"""Esperimento IA48 (ia48): margine sinistro e arco del paragrafo. La "sequenza" fra inizi di riga (e84) regge?

Mandato R3 della rilettura di Fable del 30/11/2026 (voynich-ia/RILETTURA_FABLE/MANDATO_R3.md), preregistrazione
preregistrazioni/ia48.md. Niente reti ne' modelli: conteggi e permutazioni. Non e' una decifrazione.

Parte A  gli inizi di righe consecutive hanno passaggi preferiti e asimmetrici (e84) anche se le classi d'inizio si permutano solo
         fra righe con la stessa cella (sezione x lingua x distanza dall'inizio x distanza dalla fine del paragrafo)?
Parte B  la scelta qo-/o- sul margine alterna fra righe consecutive, a differenza di seconde parole e parole interne?

Fasi (un solo comando le fa tutte, in quest'ordine):
  C  controlli costruiti sul testo (colonne finte "arco + evitamento", con e senza catena; scelte qo/o finte), in processi separati;
  G  il cancello: il Voynich si legge solo per le parti i cui controlli passano;
  V  il Voynich (ZL, Takahashi come replica): conteggi, parte A, parte B;
  S  `risultati/ia48_margine_arco.md` e `.json`: solo numeri (mai parole ne' righe della trascrizione).

    nohup bash strumenti/coda.sh ia48 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia48" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): CACHE48 (cartella dei lavori), USCITA48 (dove scrivere i risultati), PERM48
(permutazioni per caso nullo, 1000), PERM_B48 (rimescolamenti del K corretto, 200), BOOT48 (ricampionamenti delle pagine, 2000),
FASE48 (C, V, S o tutto), SENZA_VOYNICH48 (1 = rifiuta di leggere il manoscritto: per le prove di codice), TESTO48 (vuoto =
manoscritto; 'prova' = mondo finto con arco ed evitamento; 'prova_arco' = lo stesso con l'arco piu' forte; 'prova_catena' = mondo finto con anche la catena), RIPRENDI (1 = riusa i
controlli gia' fatti nella cartella dei lavori).
"""
import json
import os
import sys
import time
from collections import OrderedDict

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
import margine_dati as MD          # noqa: E402
import margine_arco as MA          # noqa: E402
import margine_k as MK             # noqa: E402
import margine_mondi as MM         # noqa: E402
import margine_controlli as MC     # noqa: E402

NOME = 'ia48_margine_arco'
TESTO = os.environ.get('TESTO48', '')
CACHE = os.environ.get('CACHE48', os.path.join(RADICE, 'dati', 'cache', 'ia48' + ('_' + TESTO if TESTO else '')))
USCITA = os.environ.get('USCITA48', os.path.join(RADICE, 'risultati'))
PERM = int(os.environ.get('PERM48', 1000))
PERM_B = int(os.environ.get('PERM_B48', 200))
BOOT = int(os.environ.get('BOOT48', 2000))
FASE = os.environ.get('FASE48', 'tutto')
SENZA_VOYNICH = os.environ.get('SENZA_VOYNICH48') == '1'
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 8)
RIPRENDI = os.environ.get('RIPRENDI') == '1'
TRASCRIZIONI = ('ZL', 'IT')


def _converti(o):
    if hasattr(o, 'item'):
        return o.item()
    return str(o)


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=_converti)
        f.write('\n')


def corpora():
    """{'ZL': paragrafi, 'IT': paragrafi}: il manoscritto, oppure (prove) mondi finti."""
    if TESTO:
        catena = 0.15 if TESTO == 'prova_catena' else 0.0
        forza = 2.5 if TESTO == 'prova_arco' else 1.0
        return OrderedDict([('ZL', MM.corpus_finto(101, catena=catena, forza=forza)), ('IT', MM.corpus_finto(102, catena=catena, forza=forza))])
    if SENZA_VOYNICH:
        sys.exit('SENZA_VOYNICH48=1: il manoscritto non si legge (usare TESTO48=prova per i mondi finti)')
    return OrderedDict((q, MD.leggi(q)) for q in TRASCRIZIONI)


# ------------------------------------------------------------------------------------------------------ fase C e cancello
def fase_C(pars):
    percorso = os.path.join(CACHE, 'controlli.json')
    if RIPRENDI and os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            return json.load(f, object_pairs_hook=OrderedDict)
    t = time.time()
    ris = MC.esegui(pars, PROCESSI)
    ris['secondi'] = round(time.time() - t, 1)
    _scrivi(percorso, ris)
    return ris


def stampa_controlli(c):
    A = c['A']
    print('controlli A: a=%.3f (S vista %.3f, dal modello %.3f)' % (A['modello']['a'], A['modello']['S_vista'], A['modello']['S_attesa_dal_modello']), flush=True)
    n, p = A['negativo'], A['positivo']
    print('  negativo: asimmetria |z|<3 in %d/%d (media z %.2f); struttura |z|<3 in %d/%d (media %.2f, p95 %.2f); caso vecchio: asimmetria z>4 in %d/%d' % (
        n['asimmetria_arco_sotto_3'], n['colonne'], n['z_asimmetria_arco_media'], n['struttura_arco_sotto_3'], n['colonne'], n['z_struttura_arco_media'],
        n['z_struttura_arco_p95'], n['asimmetria_vecchio_sopra_4'], n['colonne']), flush=True)
    print('  positivo (gamma %.2f): asimmetria z>=5 in %d/%d (media z %.2f; con il caso vecchio %.2f)' % (
        A['modello']['gamma_positivo'], p['asimmetria_arco_almeno_5'], p['colonne'], p['z_asimmetria_arco_media'], p['z_asimmetria_vecchio_media']), flush=True)
    for d, x in A['dosi'].items():
        print('  dose %s: z>=5 in %d/10, z medio %.2f (caso vecchio %.2f)' % (d, x['almeno_5'], x['z_arco_medio'], x['z_vecchio_medio']), flush=True)
    print('  celle:', json.dumps(c['celle']), flush=True)
    if isinstance(c['B'], str):
        print('controlli B:', c['B'], flush=True)
    else:
        for nome, x in c['B'].items():
            if nome == 'dosi':
                for d, y in x.items():
                    print('controlli B, dose %s: alterna_margine in %d/%d, K prime medio %.3f' % (d, y['alterna_margine'], y['mondi'], y['K_prime_medio']), flush=True)
                continue
            print('controlli B, mondo %s: alterna_margine in %d/%d, K prime medio %.3f, K seconde medio %.3f, esiti %s' % (
                nome, x['alterna_margine'], x['mondi'], x['K_prime_medio'], x['K_seconde_medio'], dict(x['esiti'])), flush=True)
    print('cancello:', dict(c['cancello']), flush=True)


# ------------------------------------------------------------------------------------------------------ esito A
def esito_A(ris, soglia_struttura):
    """Regola scritta prima. ris: {trascrizione: risultato di A}."""
    dett = OrderedDict()
    for q, r in ris.items():
        v, a = r['famiglie']['vecchio'], r['famiglie']['arco']
        dett[q] = OrderedDict([
            ('metro_ritrovato', bool(v['struttura']['z'] >= 4 or v['asimmetria']['z'] >= 4)),
            ('era_arco', bool(abs(a['asimmetria']['z']) < 3 and abs(a['struttura']['z']) < soglia_struttura)),
            ('sequenza', bool(a['asimmetria']['z'] >= 4))])
    if not all(d['metro_ritrovato'] for d in dett.values()):
        es = 'metro non ritrovato (con il caso vecchio nessuna delle due statistiche arriva a z 4): nessuna lettura'
    elif all(d['era_arco'] for d in dett.values()):
        es = 'era l\'arco'
    elif all(d['sequenza'] for d in dett.values()):
        es = 'sequenza vera'
    else:
        es = 'incerto'
    return es, dett


def quota_spiegata(r_zl, finti):
    """Quota dello z 'vecchio' riprodotta dal modello a due pezzi (media dei finti / valore del testo) e quota che sparisce con il
    caso arco."""
    v, a = r_zl['famiglie']['vecchio'], r_zl['famiglie']['arco']
    out = OrderedDict()
    for k, kf in (('struttura', 'z_struttura_media'), ('asimmetria', 'z_asimmetria_media')):
        zv = v[k]['z']
        out[k] = OrderedDict([('z_vecchio_testo', zv), ('z_vecchio_finti_medio', finti[kf]),
                              ('quota_spiegata_dal_modello', finti[kf] / zv if zv > 0 else None),
                              ('z_arco_testo', a[k]['z']), ('quota_che_sparisce_con_arco', 1 - a[k]['z'] / zv if zv > 0 else None)])
    return out


# ------------------------------------------------------------------------------------------------------ fase V
def parte_A(pars, rng):
    u = MA.unita(pars, 'famiglie')
    us = MA.unita(pars, 'segno')
    out = OrderedDict([('celle', MA.conteggi_celle(u))])
    out['famiglie'] = MA.misura(u, PERM, rng)
    out['primo_segno_e84'] = MA.misura(us, PERM, rng, casi=('vecchio', 'arco'))
    out['quote'] = MA.quote_per_cella(u, rng, boot=BOOT)
    return out


def fase_V(corp, ctrl):
    cancello = ctrl['cancello']
    ris = OrderedDict()
    ris['cancello'] = cancello
    leggiA = bool(cancello['A_negativo'] and cancello['A_positivo'])
    # B: se i controlli non sono stati fatti per poche coppie, si misura comunque (solo il valore, con l'intervallo)
    leggiB = cancello['B_positivo'] is None or bool(cancello['B_positivo'] and cancello['B_negativo'])
    ris['leggiA'], ris['leggiB'] = leggiA, leggiB
    if leggiA:
        A = OrderedDict()
        for q, pars in corp.items():
            A[q] = parte_A(pars, np.random.default_rng([48, 10, TRASCRIZIONI.index(q)]))
            f = A[q]['famiglie']
            print('A %s: righe valide %d, coppie %d | caso vecchio: struttura z %.1f, asimmetria z %.1f | caso arco: struttura z %.1f, asimmetria z %.1f | S vecchio %.2f, S arco %.2f' % (
                q, A[q]['celle']['righe_valide'], f['coppie'], f['vecchio']['struttura']['z'], f['vecchio']['asimmetria']['z'], f['arco']['struttura']['z'],
                f['arco']['asimmetria']['z'], f['vecchio']['S'], f['arco']['S']), flush=True)
        ris['A'] = A
        for q in TRASCRIZIONI:   # la prima cosa da guardare: il calo di qo- in fondo al paragrafo vale per la prima parola?
            d = A[q]['quote']['differenze']
            print('A %s, prima parola, qo-: ultima - prima ancora %+.3f (IC %.3f %.3f), penultima - prima ancora %+.3f (IC %.3f %.3f)' % (
                q, d['ultima (dalla 3a) - prima ancora, quota qo']['valore'], *d['ultima (dalla 3a) - prima ancora, quota qo']['IC95'],
                d['penultima (dalla 3a) - prima ancora, quota qo']['valore'], *d['penultima (dalla 3a) - prima ancora, quota qo']['IC95']), flush=True)
        es, dett = esito_A(OrderedDict((q, A[q]) for q in TRASCRIZIONI), ctrl['soglia_struttura'])
        ris['esito_A'] = es
        ris['esito_A_dettaglio'] = dett
        ris['spiegazione_modello'] = quota_spiegata(A['ZL'], ctrl['z_vecchio_dei_finti'])
        print('ESITO A:', es, dict(dett), flush=True)
    else:
        ris['esito_A'] = 'controlli non passati: la parte A non si legge'
        print(ris['esito_A'], flush=True)
    B = OrderedDict()
    if leggiB:
        for q, pars in corp.items():
            g = MK.gettoni(pars)
            B[q] = OrderedDict([('gettoni', len(g.tok)), ('pagine', g.n_p)])
            B[q].update(MK.misura(g, np.random.default_rng([48, 11, TRASCRIZIONI.index(q)]), PERM_B, BOOT))
            print('B %s: %s | prime parole: K %.3f (IC %.3f %.3f), %d coppie | seconde: K %.3f, %d coppie | interne: K %.3f' % (
                q, B[q]['esito'], B[q][MK.GRUPPI[0]]['K_corretto'], B[q][MK.GRUPPI[0]]['IC95'][0], B[q][MK.GRUPPI[0]]['IC95'][1],
                B[q][MK.GRUPPI[0]]['coppie_efficaci'], B[q][MK.GRUPPI[1]]['K_corretto'], B[q][MK.GRUPPI[1]]['coppie_efficaci'],
                B[q][MK.GRUPPI[2]]['K_corretto']), flush=True)
        a, b = B['ZL']['esito'], B['IT']['esito']
        ris['esito_B'] = a if a.split(' (')[0] == b.split(' (')[0] else 'ZL: %s; IT: %s' % (a, b)
    else:
        ris['esito_B'] = 'controlli non passati: la parte B non si legge'
    ris['B'] = B
    print('ESITO B:', ris['esito_B'], flush=True)
    return ris


# ------------------------------------------------------------------------------------------------------ fase S
def tabella_md(ctrl, ris):
    o = ['# ia48 — Margine sinistro e arco del paragrafo', '',
         'Solo numeri e conteggi: nessuna parola né riga della trascrizione. Preregistrazione: `preregistrazioni/ia48.md`. %s' % (
             'Corsa su mondo finto (%s), NON sul manoscritto.' % TESTO if TESTO else ''), '']
    A = ctrl['A']
    n, p = A['negativo'], A['positivo']
    o += ['## Controlli', '',
          '- Modello "arco + evitamento": a = %.3f; quota di coppie con la stessa classe %.3f (dal modello %.3f).' % (A['modello']['a'], A['modello']['S_vista'], A['modello']['S_attesa_dal_modello']),
          '- Negativo (%d colonne senza catena): con il caso arco l\'asimmetria ha |z| < 3 in %d (z medio %.2f); la struttura in %d (z medio %.2f, 95° percentile %.2f). Con il caso vecchio l\'asimmetria supera z 4 in %d colonne (media %.2f).' % (
              n['colonne'], n['asimmetria_arco_sotto_3'], n['z_asimmetria_arco_media'], n['struttura_arco_sotto_3'], n['z_struttura_arco_media'], n['z_struttura_arco_p95'],
              n['asimmetria_vecchio_sopra_4'], n['z_asimmetria_vecchio_media']),
          '- Positivo (catena %.2f, %d colonne): con il caso arco l\'asimmetria ha z ≥ 5 in %d (z medio %.2f; con il caso vecchio %.2f).' % (
              A['modello']['gamma_positivo'], p['colonne'], p['asimmetria_arco_almeno_5'], p['z_asimmetria_arco_media'], p['z_asimmetria_vecchio_media'])]
    o += ['', '| forza della catena | z ≥ 5 su 10 | z medio, caso arco | z medio, caso vecchio |', '|---|---|---|---|']
    for d, x in A['dosi'].items():
        o.append('| %s | %d | %.2f | %.2f |' % (d, x['almeno_5'], x['z_arco_medio'], x['z_vecchio_medio']))
    o += ['', 'Celle dell\'arco (testo): %s' % json.dumps(ctrl['celle']), '', 'Cancello: %s' % json.dumps(ctrl['cancello']), '']
    if isinstance(ctrl['B'], str):
        o += ['Controlli B: %s' % ctrl['B'], '']
    else:
        o += ['| mondo B | mondi | alterna sul margine | K prime medio | K seconde medio |', '|---|---|---|---|---|']
        for nome, x in ctrl['B'].items():
            if nome != 'dosi':
                o.append('| %s | %d | %d | %.3f | %.3f |' % (nome, x['mondi'], x['alterna_margine'], x['K_prime_medio'], x['K_seconde_medio']))
        for d, x in ctrl['B']['dosi'].items():
            o.append('| alterna, forza %s | %d | %d | %.3f | |' % (d, x['mondi'], x['alterna_margine'], x['K_prime_medio']))
        o.append('')
    if ris is None:
        return o
    o += ['## Parte A', '', 'Esito: **%s**.' % ris['esito_A'], '']
    for q, r in ris.get('A', {}).items():
        c = r['celle']
        o += ['### %s' % q, '', 'Righe valide %d su %d, %d paragrafi, %d celle, %d coppie; quota di righe in celle con meno di 10 righe %.3f.' % (
            c['righe_valide'], c['righe_unita'], c['paragrafi'], c['celle'], c['coppie'], c['quota_righe_in_celle_sotto_10']), '',
            '| classi | caso | struttura (z) | asimmetria (z) | S = uguali / attese (z) |', '|---|---|---|---|---|']
        for schema, nome in (('famiglie', 'famiglie e96'), ('primo_segno_e84', 'primo segno (e84)')):
            for caso in ('vecchio', 'arco', 'largo'):
                if caso in r[schema]:
                    x = r[schema][caso]
                    o.append('| %s | %s | %.1f | %.1f | %.2f (%.1f) |' % (nome, caso, x['struttura']['z'], x['asimmetria']['z'], x['S'], x['z_stessa']))
        o.append('')
        o += ['Quote d\'inizio riga per cella (famiglie e96; intervallo 95% ricampionando le pagine):', '',
              '| cella | righe | qo- | ch- | o- | d r s |', '|---|---|---|---|---|---|']
        for nome, x in list(r['quote']['celle'].items()) + list(r['quote']['gruppi'].items()):
            o.append('| %s | %d | %s |' % (nome, x['righe'], ' | '.join('%.3f (%.3f–%.3f)' % (x[m]['valore'], x[m]['IC95'][0], x[m]['IC95'][1]) for m in ('qo', 'ch', 'o', 'd r s'))))
        o += ['', '| differenza | valore (IC 95%) |', '|---|---|']
        for nome, x in r['quote']['differenze'].items():
            o.append('| %s | %.3f (%.3f–%.3f) |' % (nome, x['valore'], x['IC95'][0], x['IC95'][1]))
        o.append('')
    if 'spiegazione_modello' in ris:
        o += ['### Quanto dello z "vecchio" spiega il modello a due pezzi (ZL)', '', '| statistica | z vecchio (testo) | z vecchio (finti, media) | quota spiegata | z arco (testo) | quota che sparisce con il caso arco |', '|---|---|---|---|---|---|']
        for k, x in ris['spiegazione_modello'].items():
            q1, q2 = x['quota_spiegata_dal_modello'], x['quota_che_sparisce_con_arco']
            o.append('| %s | %.1f | %.1f | %s | %.1f | %s |' % (k, x['z_vecchio_testo'], x['z_vecchio_finti_medio'], '%.2f' % q1 if q1 is not None else '–', x['z_arco_testo'], '%.2f' % q2 if q2 is not None else '–'))
        o.append('')
    o += ['## Parte B', '', 'Esito: **%s**.' % ris['esito_B'], '']
    if ris['B']:
        o += ['| trascrizione | gruppo | coppie efficaci | K corretto | IC 95% |', '|---|---|---|---|---|']
        for q, r in ris['B'].items():
            for gnome in MK.GRUPPI:
                x = r[gnome]
                o.append('| %s | %s | %d | %+.3f | %+.3f – %+.3f |' % (q, gnome, x['coppie_efficaci'], x['K_corretto'], x['IC95'][0], x['IC95'][1]))
            o.append('| %s | esito | | %s | |' % (q, r['esito']))
    return o


def main():
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    corp = corpora()
    ris = None
    if FASE in ('tutto', 'C', 'V', 'S'):
        ctrl = fase_C(corp['ZL'])
        stampa_controlli(ctrl)
        print('fase C: %.1f s' % (time.time() - t0), flush=True)
    if FASE in ('tutto', 'V', 'S'):
        ris = fase_V(corp, ctrl)
        print('fase V: %.1f s' % (time.time() - t0), flush=True)
    if FASE in ('tutto', 'S'):
        _scrivi(os.path.join(USCITA, NOME + '.json'), OrderedDict([('controlli', ctrl), ('risultati', ris)]))
        with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(tabella_md(ctrl, ris)) + '\n')
    print('fatto in %.1f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
