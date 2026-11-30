# -*- coding: utf-8 -*-
"""Esperimento IA60 (ia60): in che ordine furono scritte le quattro pagine di un bifoglio?

Proposta di Fable (voynich-ia/REVIEW_FABLE_14.md e REVIEW_FABLE_15.md, sezione 3), seguito di ia56. Per ogni bifoglio completo, la somiglianza di
vocabolario fra le sue quattro pagine a due a due; tre ipotesi, tre disegni: in fila (pagina 1-2-3-4, la somiglianza cala con la distanza),
un lato del foglio alla volta (si somigliano le due pagine interne e le due esterne), gia' annidato nel fascicolo (si somigliano solo le due
facce dello stesso foglio). Contrasti A, B, C, F (bifoglio_misure.py), test a permutazione dei quattro posti dentro ogni bifoglio, quattro test
con correzione di Bonferroni. Insieme principale: bifogli con almeno 2 fogli in mezzo ai due fogli (al centro del fascicolo "in fila" e
"annidato" danno lo stesso disegno: i bifogli centrali e quasi centrali stanno a parte, solo descrittivi).

CANCELLO (prima di guardare le sei coppie del Voynich): libri di prova con la deriva del vocabolario piantata lungo ciascuno dei tre ordini, alla
forza che nel Voynich da' la stessa somiglianza media dentro il bifoglio meno quella fra bifogli dello stesso fascicolo (una sola misura, che non
guarda l'ordine delle pagine); il metodo deve riconoscere l'ordine giusto in almeno il 90% dei libri, e dare falsi allarmi al piu' nel 5% dei libri
con le pagine rimescolate nel fascicolo e dei libri senza deriva. Se il cancello non passa la corsa si ferma: i contrasti del Voynich non vengono
nemmeno calcolati.

Preregistrazione: preregistrazioni/ia60.md. Moduli: bifoglio_dati (unico che legge il Voynich), bifoglio_misure, bifoglio_controlli. Prove:
bifoglio_prove.py. NON e' una decifrazione. Niente reti, niente modelli. Uscita: risultati/ia60_bifoglio.{md,json}: solo numeri, mai parole.

    nohup bash strumenti/coda.sh ia_AW "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=3:ia60" > /dev/null 2>&1 &

Variabili: USCITA60 (cartella di uscita), N_PERM60 (permutazioni del test, 10000), N_CTRL60 (libri per cella dei controlli, 100),
N_PERM_CTRL60 (permutazioni nei controlli, 1000), R60 (estrazioni di parole per pagina, 30), N_LIV60 (libri per cella dei livelli fissi
informativi, 30; 0 = nessuno), FASE60 (conteggio = solo la forma del libro; tutto), SENZA_VOYNICH60 (1 = libri di prova con la forma standard,
per le prove del codice; ORDINE_PROVA60 e DELTA_PROVA60 scelgono il libro di prova), PROCESSI (parallelismo, non cambia i risultati).
"""
import json
import os
import sys
import time
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import numpy as np                    # noqa: E402
import bifoglio_misure as BM          # noqa: E402
import bifoglio_controlli as BC       # noqa: E402

NOME = 'ia60_bifoglio'
USCITA = os.environ.get('USCITA60', os.path.join(RADICE, 'risultati'))
N_PERM = int(os.environ.get('N_PERM60', 10000))
N_CTRL = int(os.environ.get('N_CTRL60', 100))
N_PERM_CTRL = int(os.environ.get('N_PERM_CTRL60', 1000))
R = int(os.environ.get('R60', 30))
N_LIV = int(os.environ.get('N_LIV60', 30))
FASE = os.environ.get('FASE60', 'tutto')
SENZA_VOYNICH = os.environ.get('SENZA_VOYNICH60') == '1'
PROCESSI = int(os.environ.get('PROCESSI', 1))
SEME = 60
LIVELLI = (0.10, 0.20, 0.40)


def fai_mappa(processi):
    """Restituisce (mappa, chiudi). Con processi > 1 le prove girano in un gruppo di processi; i risultati non dipendono dal parallelismo
    (ogni prova ha il suo seme)."""
    if processi <= 1:
        return (lambda f, a: [f(x) for x in a]), (lambda: None)
    import multiprocessing as mp
    pool = mp.get_context('spawn').Pool(processi)
    return (lambda f, a: pool.map(f, a, chunksize=2)), (lambda: (pool.close(), pool.join()))


def pesi_di_partenza(libro, n0, normalizza):
    """Logaritmi delle frequenze dei tipi di parola (normalizzati) nelle pagine dei bifogli ammessi: solo numeri."""
    from collections import Counter
    c = Counter()
    for b in BM.ammessi(libro, n0):
        for p in b['pagine']:
            c.update(normalizza(w) for w in p)
    tot = float(sum(c.values()))
    return np.log(np.array(sorted(c.values(), reverse=True), dtype=float) / tot)


def descrizione_forma(libro):
    return OrderedDict((str(n0), BM.conteggio(libro, n0)) for n0 in BM.SCALA_N0)


def corsa(libro, forma, normalizza, lw0_fisso, t0, mappa):
    ris = OrderedDict()
    ris['forma_per_soglia'] = descrizione_forma(libro)
    n0 = BM.scegli_n0(libro)
    ris['n0'] = n0
    if n0 is None:
        ris['esito'] = 'troppo pochi: nessuna soglia della scala ha almeno %d bifogli principali' % BM.MIN_PRINCIPALI
        return ris
    lw0 = lw0_fisso if lw0_fisso is not None else pesi_di_partenza(libro, n0, normalizza)
    ris['tipi_di_parola'] = int(len(lw0))
    if FASE == 'conteggio':
        ris['esito'] = 'solo conteggio'
        return ris
    prep = BM.prepara(libro, n0, normalizza, SEME, R)
    g, dentro, fuori = BM.statistica_G(prep)
    ris['misura_di_taratura'] = OrderedDict([('G', g), ('dentro_il_bifoglio', dentro), ('fra_bifogli_dello_stesso_fascicolo', fuori)])
    # --- taratura della forza della deriva, un valore per ordine ---
    deltas, note = OrderedDict(), OrderedDict()
    for o in BC.ORDINI:
        d, nota = BC.calibra(forma, o, g, n0, R, SEME * 7 + BC.ORDINI.index(o), mappa, lw0)
        deltas[o], note[o] = d, nota
        print('taratura %s: passo %.4f (%s)' % (o, d, nota), flush=True)
    ris['taratura'] = OrderedDict((o, OrderedDict([('delta', deltas[o]), ('nota', note[o])])) for o in BC.ORDINI)
    # --- controlli e cancello ---
    ctrl, ok = BC.controlli(forma, n0, deltas, N_CTRL, N_PERM_CTRL, R, mappa, SEME, lw0, LIVELLI, N_LIV,
                            avanzamento=lambda o: print('controlli %s fatti (%.0f s)' % (o, time.time() - t0), flush=True))
    ris['controlli'] = ctrl
    ris['cancello_passato'] = ok
    print('cancello %s' % ('passato' if ok else 'NON passato'), flush=True)
    if not ok:
        ris['esito'] = 'cancello non passato: i contrasti del Voynich non sono stati calcolati'
        return ris
    # --- il Voynich: i contrasti, solo ora ---
    r = BM.test(prep, N_PERM, SEME + 3)
    ris['test'] = r
    ris['esito'] = r['esito']
    ris['profondita_vs_A_spearman_DESCRITTIVO'] = BM.profondita(prep)
    return ris


def md(ris, t0):
    out = ['# IA60 — in che ordine furono scritte le quattro pagine di un bifoglio', '',
           'Preregistrazione: `preregistrazioni/ia60.md`. Solo numeri; nessuna parola. **Non è una decifrazione.**', '']
    out += ['## 1. Forma del libro', '', '| parole per pagina | bifogli completi | ammessi | principali (≥ 2 fogli in mezzo) | centrali | quasi centrali |', '|---|---|---|---|---|---|']
    for k, v in ris['forma_per_soglia'].items():
        out.append('| %s | %d | %d | %d | %d | %d |' % (k, v['bifogli'], v['ammessi'], v['principali'], v['centrali'], v['intermedi']))
    out += ['', 'Soglia scelta (la prima con almeno %d principali): **%s** parole per pagina.' % (BM.MIN_PRINCIPALI, ris['n0'])]
    if 'taratura' in ris:
        t = ris['misura_di_taratura']
        out += ['', '## 2. Taratura della forza della deriva', '',
                'Somiglianza media dentro il bifoglio %.4f, fra bifogli dello stesso fascicolo %.4f, differenza G = %.4f (una misura che non guarda l\'ordine delle pagine).' % (
                    t['dentro_il_bifoglio'], t['fra_bifogli_dello_stesso_fascicolo'], t['G']), '',
                '| ordine | passo della deriva | nota |', '|---|---|---|']
        for o, v in ris['taratura'].items():
            out.append('| %s | %.4f | %s |' % (BC.NOMI_ORDINE[o], v['delta'], v['nota']))
    if 'controlli' in ris:
        c = ris['controlli']
        out += ['', '## 3. Controlli sui libri di prova (cancello)', '', '%d libri per cella, %d permutazioni. Un verdetto «giusto» è l\'ordine piantato; un «falso allarme» è un verdetto diverso da «nessun ordine distinguibile».' % (N_CTRL, N_PERM_CTRL), '',
                '| ordine piantato | passo | riconosciuto | falsi allarmi con le pagine rimescolate nel fascicolo | verdetti sui libri piantati |', '|---|---|---|---|---|']
        for o in BC.ORDINI:
            v = c[o]
            out.append('| %s | %.4f | %.2f | %.2f | %s |' % (BC.NOMI_ORDINE[o], v['delta'], v['quota_riconosciuti'], v['quota_falsi_con_pagine_rimescolate'],
                                                             '; '.join('%s %.2f' % kv for kv in v['verdetti_positivi'].items())))
        out += ['', 'Libri senza deriva: falsi allarmi %.2f (%s).' % (c['senza_deriva']['quota_falsi'], '; '.join('%s %.2f' % kv for kv in c['senza_deriva']['verdetti'].items())),
                'Falsi allarmi in tutto: %d su %d libri senza ordine (%.3f).' % (c['falsi_allarmi_in_tutto']['falsi'], c['falsi_allarmi_in_tutto']['libri_senza_ordine'], c['falsi_allarmi_in_tutto']['quota'])]
        if 'livelli_fissi' in c:
            out += ['', 'Livelli fissi di deriva (informativi, non entrano nel cancello; %d libri per cella):' % N_LIV, '', '| ordine e passo | G media dei libri di prova | riconosciuto | verdetti |', '|---|---|---|---|']
            for k, v in c['livelli_fissi'].items():
                out.append('| %s | %.3f | %.2f | %s |' % (k, v['G_media'], v['quota_riconosciuti'], '; '.join('%s %.2f' % kv for kv in v['verdetti'].items())))
        out += ['', 'Soglie: riconosciuto ≥ %.2f (per ordine); falsi allarmi ≤ %.2f (sul totale dei libri senza ordine). Cancello: **%s**.' % (BC.G_POSITIVO, BC.G_NEGATIVO, 'passato' if ris['cancello_passato'] else 'NON passato')]
    if 'test' in ris:
        r = ris['test']
        st = r['statistiche']
        out += ['', '## 4. Il Voynich', '', 'Verdetto: **%s**.' % r['esito'], '']
        if 'p' in r:
            out += ['| contrasto | media | z | p (una coda) |', '|---|---|---|---|']
            pr = st['principali']
            for k, kp in (('A', 'A_piu'), ('B', 'B_piu'), ('C', 'C_piu'), ('F', 'F_piu')):
                out.append('| %s | %+.4f | %+.2f | %.4f |' % (k, pr[k], r['z'][k], r['p'][kp]))
            out += ['', 'Soglia per test: %.4f (0,02 / 4). %d permutazioni.' % (BM.ALFA_TEST, r['n_perm']), '']
        out += ['| insieme | bifogli | s12 | s13 | s14 | s23 | s24 | s34 | A | B | C | F |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
        for nome in ('principali', 'intermedi', 'centrali'):
            v = st.get(nome)
            if v:
                s = v['sei']
                out.append('| %s | %d | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %+.4f | %+.4f | %+.4f | %+.4f |' % (
                    nome, v['n'], s['s12'], s['s13'], s['s14'], s['s23'], s['s24'], s['s34'], v['A'], v['B'], v['C'], v['F']))
        sp = ris.get('profondita_vs_A_spearman_DESCRITTIVO')
        out += ['', 'Correlazione di rango fra la profondità del bifoglio e A (descrittivo): %s.' % ('%.2f' % sp if sp is not None else 'non calcolabile')]
    out += ['', 'Esito: **%s**.' % ris['esito'], 'Tempo: %.0f s.' % (time.time() - t0)]
    return out


def esegui():
    t0 = time.time()
    os.makedirs(USCITA, exist_ok=True)
    mappa, chiudi = fai_mappa(PROCESSI)
    try:
        if SENZA_VOYNICH:
            forma = BC.forma_standard(SEME)
            libro = BC.libro_prova(forma, os.environ.get('ORDINE_PROVA60', 'fila'), float(os.environ.get('DELTA_PROVA60', 0.2)), SEME)
            ris = corsa(libro, forma, BC._id, None, t0, mappa)
        else:
            import bifoglio_dati as BD
            from e154b_ordine_normalizzato import normalizza
            libro, forma = BD.libro_vero()
            ris = corsa(libro, forma, normalizza, None, t0, mappa)
    finally:
        chiudi()
    out = OrderedDict([('esperimento', NOME), ('fase', FASE), ('senza_voynich', SENZA_VOYNICH),
                       ('soglie', OrderedDict(d_min=BM.D_MIN, alfa_famiglia=BM.ALFA_FAMIGLIA, alfa_test=BM.ALFA_TEST, min_principali=BM.MIN_PRINCIPALI,
                                              scala_n0=list(BM.SCALA_N0), riconosciuto=BC.G_POSITIVO, falsi_allarmi=BC.G_NEGATIVO))])
    out.update(ris)
    out['tempo_s'] = time.time() - t0
    with open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8') as fo:
        json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda x: float(x) if isinstance(x, (np.floating, np.integer)) else str(x))
    with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8') as fo:
        fo.write('\n'.join(md(ris, t0)) + '\n')
    print('fatto in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    esegui()
