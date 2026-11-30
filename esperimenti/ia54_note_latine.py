# -*- coding: utf-8 -*-
"""Esperimento IA54 (ia54): le parole voynichesi accanto o dentro le note in alfabeto latino sono parole "normali" del Voynich?

Domanda: le parole in scrittura voynichese dei loci `Lx` (f17r.13, f66r.82, f116v.1: la scrittura estranea in alfabeto latino sta in quelle
pagine; le sue lettere non sono nella trascrizione come parole) hanno la forma, la frequenza e il contesto del resto del testo, oppure
sono fuori norma? Si misura SOLO la tipicita' (forma = catena di segni con modello a tre segni, lasciando fuori il folio della parola;
attestazione altrove nel testo; sezione). Nessuna lettura delle note. NON e' una decifrazione. Il dato decisivo (inchiostro e mano delle
note e dei mesi) lo puo' dare solo chi ha accesso al manoscritto: limite dichiarato nella preregistrazione.

Preregistrazione: preregistrazioni/ia54.md. Moduli: note_dati, note_misure, note_controlli. Prove del codice: note_prove.py
(SENZA_NOTE54=1: le parole delle note non si caricano mai).

Fasi (un solo comando le fa tutte): controlli e cancello per ogni configurazione, poi la misura sulle note, poi `risultati/ia54_note_latine.{md,json}`
(solo numeri: mai segni, parole o testo).

    nohup bash strumenti/coda.sh ia54 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=1:ia54" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): USCITA54 (cartella di uscita), N_CAL54 (parole vere per la taratura, 4000), N_PIANT54 (stringhe per
famiglia piantata, 2000), N_SET54 (insiemi simulati, 5000), FASE54 (C = solo controlli, tutto), SENZA_NOTE54 (1 = le parole delle note non si
caricano: solo per le prove del codice).
"""
import json
import os
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import note_dati as D           # noqa: E402
import note_misure as M         # noqa: E402
import note_controlli as C      # noqa: E402

NOME = 'ia54_note_latine'
USCITA = os.environ.get('USCITA54', os.path.join(RADICE, 'risultati'))
N_CAL = int(os.environ.get('N_CAL54', 4000))
N_PIANT = int(os.environ.get('N_PIANT54', 2000))
N_SET = int(os.environ.get('N_SET54', 5000))
FASE = os.environ.get('FASE54', 'tutto')
SEME = 54


def esegui():
    t0 = time.time()
    os.makedirs(USCITA, exist_ok=True)
    out = dict(esperimento=NOME, senza_note=D.SENZA_NOTE, soglie=dict(
        coda=M.SOGLIA_CODA, insieme_fuori=M.S_FUORI, min_parole=M.MIN_PAROLE, cancello_calibrazione=C.G_CALIB, cancello_veri_fuori=C.G_NEG_FUORI,
        cancello_veri_normali=C.G_NEG_NORMALI, cancello_piantate=C.G_POS_QUOTA), conteggi={}, configurazioni={})
    cache = {}
    for sigla, cfg in C.CONFIG.items():
        chiave = (cfg['quale'], cfg['virgola'])
        if chiave not in cache:
            cache[chiave] = D.carica(cfg['quale'], cfg['virgola'])
        corpo, note, conteggi = cache[chiave]
        n_note = sum(conteggi.values())
        out['conteggi'][sigla] = dict(per_locus=conteggi, parole=n_note, parole_corpo=len(corpo))
        r = dict(nome=cfg['nome'], n_note=n_note)
        if n_note < M.MIN_PAROLE and sigla != 'IT':
            r['verdetto'] = 'troppo poche'
            out['configurazioni'][sigla] = r
            continue
        n_ctrl = max(n_note, 1)
        ctrl = C.controlli(corpo, cfg, n_ctrl, SEME, N_CAL, N_PIANT, N_SET)
        g = C.cancello(ctrl)
        r['controlli'] = ctrl
        r['cancello'] = {k: dict(passata=bool(p), valore=float(v)) for k, (p, v) in g.items()}
        r['cancello_passato'] = bool(C.passa(g))
        if FASE != 'C' and not D.SENZA_NOTE:
            righe, k, n = C.misura_note(corpo, note, cfg)
            r['parole'] = righe
            r['k_fuori_norma'] = k
            r['n'] = n
            r['coda_binomiale_k'] = M.binom_coda(k, n, M.SOGLIA_CODA) if n else None
            r['verdetto'] = M.verdetto(k, n, ctrl['d_debole'])
            non_att = sum(1 for x in righe if x['occorrenze_altrove'] == 0)
            r['non_attestate_altrove'] = non_att
            r['coda_binomiale_non_attestate'] = M.binom_coda(non_att, n, ctrl['non_attestate_altrove_vere']) if n else None
        out['configurazioni'][sigla] = r
        print('%s: %.1f s' % (sigla, time.time() - t0), flush=True)
    if FASE != 'C' and not D.SENZA_NOTE:
        out['esito'] = esito_finale(out['configurazioni'])
    out['secondi'] = round(time.time() - t0, 1)
    percorso = os.path.join(USCITA, NOME + ('_prova' if D.SENZA_NOTE or FASE == 'C' else ''))
    with open(percorso + '.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    with open(percorso + '.md', 'w', encoding='utf-8', newline='\n') as f:
        f.write(rapporto(out))
    print('scritto', percorso)


def esito_finale(cfgs):
    """Regola d'insieme (preregistrazione): V0 deve avere il cancello passato e almeno 5 parole; l'esito e' il verdetto di V0 se almeno 2 delle 3
    varianti V1, V2, V3 (con il cancello passato) danno lo stesso verdetto, altrimenti 'incerto'. IT e' solo descrittiva."""
    v0 = cfgs.get('V0', {})
    if v0.get('verdetto') == 'troppo poche':
        return dict(esito='troppo poche', motivo='meno di %d parole pulite' % M.MIN_PAROLE)
    if not v0.get('cancello_passato'):
        return dict(esito='controlli non passati', motivo='il cancello di V0 non e\' passato: nessun esito vale')
    uguali = [s for s in ('V1', 'V2', 'V3') if cfgs.get(s, {}).get('cancello_passato') and cfgs[s].get('verdetto') == v0['verdetto']]
    esito = v0['verdetto'] if len(uguali) >= 2 else 'incerto'
    return dict(esito=esito, verdetto_V0=v0['verdetto'], varianti_concordi=uguali,
                verdetti_varianti={s: cfgs.get(s, {}).get('verdetto') for s in ('V1', 'V2', 'V3')})


def rapporto(out):
    L = ['# IA54: le parole voynichesi accanto alle note in alfabeto latino', '',
         'Solo numeri. Nessuna parola, segno o testo della trascrizione. Non e\' una decifrazione.', '']
    if out['senza_note'] or 'esito' not in out:
        L += ['**Prova del codice (senza le parole delle note).**', '']
    L += ['## Conteggi (parole pulite dei loci Lx)', '']
    for s, c in out['conteggi'].items():
        L.append('- %s: %d parole (%s); corpo: %d parole' % (s, c['parole'], ', '.join('%s=%d' % kv for kv in c['per_locus'].items()), c['parole_corpo']))
    L.append('')
    if 'esito' in out:
        L += ['## Esito', '', '`%s`' % json.dumps(out['esito'], ensure_ascii=False), '']
    for s, r in out['configurazioni'].items():
        L += ['## %s: %s' % (s, r['nome']), '']
        if 'controlli' not in r:
            L += ['verdetto: %s' % r.get('verdetto'), '']
            continue
        c = r['controlli']
        L.append('Controlli (n. parole degli insiemi = %d): taratura sulle parole vere %.4f; quota di stringhe piantate fuori norma (d):' %
                 (c['n_note'], c['calibrazione']))
        for k, v in c['d'].items():
            L.append('- %s: %.3f; insiemi di %d: "fuori norma" nel %.3f' % (k, v, c['n_note'], c['quota_fuori_norma_insiemi_piantati'][k]))
        L.append('- insiemi di parole vere, verdetti: %s' % json.dumps(c['verdetti_insiemi_veri'], ensure_ascii=False))
        L.append('- parole vere non attestate in altri folii: %.3f' % c['non_attestate_altrove_vere'])
        L.append('- cancello: %s' % ('PASSATO' if r['cancello_passato'] else 'NON PASSATO'))
        for k, v in r['cancello'].items():
            L.append('  - %s: %s (%.4f)' % (k, 'ok' if v['passata'] else 'NO', v['valore']))
        if 'parole' in r:
            L += ['', 'Parole delle note (solo numeri): n = %d, fuori norma k = %d, coda binomiale %.5f, non attestate altrove %d (coda %.5f). Verdetto: **%s**.' %
                  (r['n'], r['k_fuori_norma'], r['coda_binomiale_k'], r['non_attestate_altrove'], r['coda_binomiale_non_attestate'], r['verdetto']), '',
                  '| locus | segni | bit | coda | fuori norma | altrove | sezioni |', '|---|---|---|---|---|---|---|']
            for x in r['parole']:
                L.append('| %s | %d | %.2f | %.4f | %s | %d | %d |' % (x['locus'], x['n_segni'], x['bit'], x['coda'], 'si' if x['fuori_norma'] else 'no',
                                                                    x['occorrenze_altrove'], x['n_sezioni_altrove']))
        L.append('')
    L.append('Tempo: %.1f s.' % out['secondi'])
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    esegui()
