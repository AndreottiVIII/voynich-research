# -*- coding: utf-8 -*-
"""Esperimento IA55 (ia55): i segni del Voynich che somigliano ad abbreviazioni latine stanno anche nella POSIZIONE che l'abbreviazione latina
avrebbe nella parola? (strada 5 senza IA di Fable, voynich-ia/PROPOSTE_NON_IA_FABLE.md.) Niente reti, niente modelli: conti e permutazioni.

La lista delle coppie (segno del Voynich - segno latino - classe attesa: inizio o fine di parola) e' in `abbrev_controlli.COPPIE`, fissata
nella preregistrazione `preregistrazioni/ia55.md` PRIMA di misurare le posizioni nel Voynich. Il confronto e' con la "regola generale" del
testo: segni qualunque di frequenza simile, con la stessa classe attesa. Non e' una decifrazione.

Fasi (un solo comando le fa tutte):
  C  controlli su testi non Voynich (manoscritti Menota con i segni marcati; latino con segni piantati; mondo finto a posizioni forti);
  G  cancello: se un controllo non passa, gli esiti sul Voynich non valgono;
  M  misure sul Voynich (ZL e Takahashi);
  S  `risultati/ia55_abbreviazioni_posizione.{md,json}`: solo numeri (mai testo della trascrizione, dei manoscritti o delle lingue).

    nohup bash strumenti/coda.sh ia55 "PY=dati/cache/.venv_lm/Scripts/python" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): CACHE55, USCITA55, FASE55 (C, G, M, S o tutto), N_NULLA55 (estrazioni del nullo, 20000),
N_NULLA_CTRL55 (estrazioni nei controlli, 4000), N_SEMI55 (semi dei controlli piantati, 10), N_FETTE55 (fette per testo nei falsi positivi,
3), N_PROVE55 (prove per fetta, 100), PAROLE55 (parole per fetta, 40000), SEME55 (55), SENZA_VOYNICH55 (1 = il manoscritto non si legge:
solo per le prove del codice). RIPRENDI=1 riprende i controlli gia' fatti.
"""
import json
import os
import sys
import time

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import abbrev_dati as AD            # noqa: E402
import abbrev_misure as AM          # noqa: E402
import abbrev_controlli as AC       # noqa: E402

NOME = 'ia55_abbreviazioni_posizione'
CACHE = os.environ.get('CACHE55', os.path.join(RADICE, 'dati', 'cache', 'ia55'))
USCITA = os.environ.get('USCITA55', os.path.join(RADICE, 'risultati'))
FASE = os.environ.get('FASE55', 'tutto')
N_NULLA = int(os.environ.get('N_NULLA55', '20000'))
N_NULLA_CTRL = int(os.environ.get('N_NULLA_CTRL55', '4000'))
N_SEMI = int(os.environ.get('N_SEMI55', '10'))
N_FETTE = int(os.environ.get('N_FETTE55', '3'))
N_PROVE = int(os.environ.get('N_PROVE55', '100'))
PAROLE = int(os.environ.get('PAROLE55', '40000'))
SEME = int(os.environ.get('SEME55', '55'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RHOS = (1.0, 0.5, 0.25, 0.1)
QS = (0.02, 0.05, 0.10)
TESTI_PIANTATI = ('Plinio', 'Vulgata')
TESTI_FALSI = ('Plinio', 'Vulgata', 'Diodati', 'swahili NT')


def _j(x):
    if isinstance(x, dict):
        return {str(k): _j(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_j(v) for v in x]
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


# ------------------------------------------------------------------------------------------------------ C e G
def fase_C():
    percorso = os.path.join(CACHE, 'controlli.json')
    if RIPRENDI and os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            return json.load(f)
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    tara = AC.taratura()
    print('taratura Menota:', json.dumps(_j(tara)), flush=True)
    rnd = np.random.default_rng([SEME, 1])
    k1 = AC.ctrl_K1_menota(tara, rnd, N_NULLA_CTRL)
    print('K1 Menota insieme: p %s gruppi %s (%.0f s)' % (k1['insieme']['p'], k1['insieme']['gruppi'], time.time() - t0), flush=True)
    testi_p = {n: AD.lingua(n) for n in TESTI_PIANTATI}
    k2 = AC.ctrl_K2_piantato(testi_p, N_SEMI, PAROLE, RHOS, N_NULLA_CTRL, SEME)
    print('K2 piantato:', {r: AC._tasso(v) for r, v in k2['rilevati'].items()}, 'K2b', AC._tasso(k2['K2b_falsi']), 'K2c', AC._tasso(k2['K2c_falsi']),
          '(%.0f s)' % (time.time() - t0), flush=True)
    testi_f = {n: AD.lingua(n) for n in TESTI_FALSI}
    k3a = AC.ctrl_K3a_falsi(testi_f, N_FETTE, N_PROVE, PAROLE, N_NULLA_CTRL, SEME)
    print('K3a falsi:', {n: v['falsi'] for n, v in k3a.items()}, '(%.0f s)' % (time.time() - t0), flush=True)
    k3b = AC.ctrl_K3b_mondo(N_SEMI, PAROLE, QS, N_PROVE, N_NULLA_CTRL, SEME)
    print('K3b mondo:', k3b['falsi'], k3b['rilevati'], '(%.0f s)' % (time.time() - t0), flush=True)
    res = _j({'taratura': tara, 'K1': k1, 'K2': k2, 'K3a': k3a, 'K3b': k3b,
              'parametri': {'N_NULLA_CTRL': N_NULLA_CTRL, 'N_SEMI': N_SEMI, 'N_FETTE': N_FETTE, 'N_PROVE': N_PROVE, 'PAROLE': PAROLE, 'SEME': SEME}})
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


def fase_G(res):
    g = AC.cancello(res['K1'], res['K2'], res['K3a'], res['K3b'])
    print('cancello:', json.dumps(g, ensure_ascii=False, indent=1), flush=True)
    return g


# ------------------------------------------------------------------------------------------------------ M
def esito_testo(r, min_gruppi=3):
    if r['p'] is None or r.get('gruppi', 0) < min_gruppi:
        return 'non valutabile'
    if r['p'] < AC.ALFA:
        return 'si'
    if r['p'] >= 0.05:
        return 'no'
    return 'incerto'


def esito_decisivo(princ, senza_9):
    """Il segno 9 (y, -us in fine) e' la coppia nota da sempre e la sua posizione e' gia' risaputa: da solo non decide. Si' = la famiglia
    principale ha p < 0,01 E, tolto il 9, la famiglia che resta (almeno 2 segni valutabili) ha p < 0,05. Principale si' ma senza il 9 no:
    'solo il 9'. Altrimenti si segue la famiglia principale (no se p >= 0,05, altrimenti incerto)."""
    ep = esito_testo(princ)
    if ep != 'si':
        return ep
    if senza_9['p'] is not None and senza_9.get('gruppi', 0) >= 2 and senza_9['p'] < 0.05:
        return 'si'
    return 'solo il 9'


def fase_M(res_c):
    parole = AD.voynich_parole()
    tara = res_c['taratura']
    out = {}
    for q, ws in parole.items():
        rnd = np.random.default_rng([SEME, 6, sum(map(ord, q))])
        pr = AM.Profilo(ws)
        voci_t = AC.voci_famiglia(tara, True)
        voci_l = AC.voci_famiglia(tara, False)
        princ = AM.prova(pr, voci_t, rnd, N_NULLA, AC.MIN_OCC)
        larga = AM.prova(pr, voci_l, rnd, N_NULLA, AC.MIN_OCC)
        solo_a = AM.prova(pr, [v for v in voci_t if v[1] == 'y'], rnd, N_NULLA, AC.MIN_OCC)
        solo_p1 = AM.prova(pr, [v for v in voci_t if v[0] == 'P1'], rnd, N_NULLA, AC.MIN_OCC)
        senza_y = AM.senza_gruppo(pr, voci_t, 'y', rnd, N_NULLA, AC.MIN_OCC)
        ps = {i: v['p_voce'] for i, v in larga['voci'].items() if v.get('valutabile')}
        h = AM.holm(ps) if ps else {}
        for i, v in larga['voci'].items():
            if i in h:
                v['holm_0_05'] = h[i]
        tabella = {s: {'occorrenze': int(pr.n[s]), 'ini': pr.quota(s, 'ini'), 'med': pr.quota(s, 'med'), 'fin': pr.quota(s, 'fin'),
                       'd_ini': pr.d(s, 'ini'), 'd_fin': pr.d(s, 'fin')} for s in pr.segni if pr.n[s] >= AC.MIN_OCC}
        out[q] = {'parole_2plus': pr.parole, 'principale': princ, 'larga': larga, 'solo_9': solo_a, 'solo_P1': solo_p1, 'senza_9': senza_y,
                  'esito_principale': esito_testo(princ), 'esito_senza_9': esito_testo(senza_y, 2),
                  'esito_decisivo': esito_decisivo(princ, senza_y), 'tabella_segni': tabella}
        print(q, 'principale p=%s T=%s esito %s; senza y p=%s; decisivo %s; larga p=%s' % (princ['p'], princ['T'], out[q]['esito_principale'], senza_y['p'], out[q]['esito_decisivo'], larga['p']), flush=True)
    return out


def esito_insieme(res_m):
    es = [x['esito_decisivo'] for x in res_m.values()]
    if all(e == 'si' for e in es):
        return 'sì: in entrambe le trascrizioni, anche senza il segno 9, i segni stanno dove direbbe il latino più della regola generale', ''
    if all(e in ('si', 'solo il 9') for e in es) and any(e == 'solo il 9' for e in es):
        return ('solo il segno 9: la famiglia regge solo grazie al 9 (coppia nota da sempre, posizione già risaputa); '
                'gli altri segni non stanno dove direbbe il latino oltre la regola generale'), ''
    if all(e == 'no' for e in es):
        return 'no: la somiglianza è solo di forma, la posizione non segue il latino più della regola generale', ''
    return 'incerto', ''


# ------------------------------------------------------------------------------------------------------ S
def fmt(x, nd=3):
    return '–' if x is None else ('%.' + str(nd) + 'f') % x


def fase_S(res_c, g, res_m):
    if res_m:
        tot, qual = esito_insieme(res_m)
    else:
        tot, qual = ('Voynich non misurato: il cancello non ammette' if not g['passa'] else 'Voynich non misurato (prova del codice)'), ''
    out = _j({'esperimento': 'ia55', 'cancello': g, 'controlli': res_c, 'voynich': res_m, 'esito_insieme': tot, 'qualifica': qual,
              'parametri': {'N_NULLA': N_NULLA, 'ALFA': AC.ALFA, 'MIN_OCC': AC.MIN_OCC, 'SEME': SEME},
              'coppie': [list(c[:4]) for c in AC.COPPIE]})
    os.makedirs(USCITA, exist_ok=True)
    with open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    L = ['# IA55: i segni che somigliano ad abbreviazioni latine, nella posizione che il latino direbbe?', '',
         'Solo numeri. Non è una decifrazione. Quota = parte delle occorrenze del segno nella classe (ini/med/fin) in parole di 2+ segni; '
         'd = quota osservata meno quota attesa se il segno stesse a caso nella parola. p = rispetto a segni qualunque di frequenza simile (nullo A).', '',
         '## Taratura sui manoscritti veri (Menota)', '', '| gruppo | classe attesa | segni | quota | attesa a caso | tarata |', '|---|---|---|---|---|---|']
    for gname, t in res_c['taratura'].items():
        L.append('| %s | %s | %d | %s | %s | %s |' % (gname, t['classe'], t['segni'], fmt(t['quota']), fmt(t['attesa']), 'sì' if t['tarata'] else 'no'))
    L += ['', '## Cancello', '', '| controllo | passa |', '|---|---|']
    for k, v in g['voci'].items():
        L.append('| %s | %s |' % (k, 'sì' if v else '**NO**'))
    L += ['', '**Il cancello %s.**' % ('ammette' if g['passa'] else 'NON ammette: gli esiti sul Voynich non valgono')]
    L += ['', '## Controlli', '']
    k1, k2, k3a, k3b = res_c['K1'], res_c['K2'], res_c['K3a'], res_c['K3b']
    L.append('- K1 manoscritti Menota insieme: T %s, p %s, %s gruppi valutabili; per manoscritto (descrittivo) p: %s.' % (fmt(k1['insieme']['T']), fmt(k1['insieme']['p'], 4), k1['insieme']['gruppi'], ', '.join('%s' % fmt(v['p'], 3) for v in k1['manoscritti'].values())))
    L.append('- K2 segni piantati nel latino, rilevati: ' + ', '.join('rho %s: %s' % (r, fmt(AC._tasso(v), 2)) for r, v in k2['rilevati'].items())
             + '; classi opposte (falsi) %s; segni sbagliati (falsi) %s.' % (fmt(AC._tasso(k2['K2b_falsi']), 3), fmt(AC._tasso(k2['K2c_falsi']), 3)))
    L.append('- K3a falsi positivi senza segni piantati: ' + ', '.join('%s %s' % (n, fmt(v['falsi'], 3)) for n, v in k3a.items()) + '.')
    L.append('- K3b mondo a posizioni forti: falsi %s; rilevati ' % fmt(k3b['falsi'], 3) + ', '.join('q %s: %s' % (q, fmt(v, 2)) for q, v in k3b['rilevati'].items()) + '.')
    if res_m:
        L += ['', '## Voynich', '']
        for q, x in res_m.items():
            L += ['### %s (%d parole di 2+ segni)' % (q, x['parole_2plus']), '',
                  '| voce | segno | classe | occorrenze | quota | attesa a caso | d | p voce | Holm 0,05 |', '|---|---|---|---|---|---|---|---|---|']
            for i, v in x['larga']['voci'].items():
                if v['valutabile']:
                    L.append('| %s | %s | %s | %d | %s | %s | %s | %s | %s |' % (i, v['segno'], v['classe'], v['occorrenze'], fmt(v['quota']), fmt(v['attesa']),
                                                                         fmt(v['d']), fmt(v.get('p_voce'), 4), 'sì' if v.get('holm_0_05') else 'no'))
                else:
                    L.append('| %s | %s | %s | %d | n.v. | | | | |' % (i, v['segno'], v['classe'], v['occorrenze']))
            pr, la, sa, sy = x['principale'], x['larga'], x['solo_9'], x['senza_9']
            L += ['', '- Famiglia principale (coppie tarate): T %s, p %s (nullo: media %s, dev. %s), p_B %s, gruppi %s → **%s**.' % (
                fmt(pr['T']), fmt(pr['p'], 4), fmt(pr.get('nullo_media')), fmt(pr.get('nullo_dev')), fmt(pr.get('p_B'), 4), pr.get('gruppi'), x['esito_principale'])]
            L.append('- Famiglia larga (tutte e 6 le coppie): T %s, p %s.' % (fmt(la['T']), fmt(la['p'], 4)))
            sp = x['solo_P1']
            L.append('- **A parte, il segno 9 (y):** solo -us in fine (P1): T %s, p %s; le due coppie del 9 (P1 e P2): T %s, p %s.' % (fmt(sp['T']), fmt(sp['p'], 4), fmt(sa['T']), fmt(sa['p'], 4)))
            L.append('- **Senza il segno 9** (P1 e P2 tolte): T %s, p %s, gruppi %s → %s. **Esito del testo (9 non decide da solo): %s.**' % (fmt(sy['T']), fmt(sy['p'], 4), sy.get('gruppi'), x['esito_senza_9'], x['esito_decisivo']))
            L.append('')
        L += ['**Esito d\'insieme (regola scritta prima):** %s%s.' % (tot, (' (' + qual + ')') if qual else '')]
    else:
        L += ['', '**%s.**' % tot]
    with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('scritti %s.md e .json in %s' % (NOME, USCITA), flush=True)


def main():
    if AD.SENZA_VOYNICH:
        print('SENZA_VOYNICH55=1: i controlli girano, il manoscritto no', flush=True)
    t0 = time.time()
    res_c = fase_C()
    g = fase_G(res_c)
    res_m = None
    if FASE in ('M', 'S', 'tutto') and not AD.SENZA_VOYNICH:
        if g['passa']:
            res_m = fase_M(res_c)
        else:
            print('il cancello non ammette: il Voynich non si tocca', flush=True)
    if FASE in ('S', 'tutto'):
        fase_S(res_c, g, res_m)
    print('ia55 finito in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
