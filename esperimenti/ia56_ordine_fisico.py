# -*- coding: utf-8 -*-
"""Esperimento IA56 (ia56): l'ordine fisico dei fogli. Strada 3 di voynich-ia/PROPOSTE_NON_IA_FABLE.md (scelta di Davide, 30/11/2026).

1. CONTA le coppie di fogli che, secondo osservazioni fisiche pubblicate (macchie, colore o disegni che passano da una pagina all'altra,
   tracce di legatura), un tempo stavano vicini (fisico_dati.py: ogni coppia con le sue fonti). Applica le regole R1-R5 della preregistrazione.
2. Se le coppie ammesse (bifogli diversi, lontani nella rilegatura attuale) sono almeno 8: le confronta con l'ordine dei bifogli ricostruito
   dal testo (procedimento dell'e154b) con un test a permutazione (ordini casuali con gli stessi vincoli di fascicolo), solo se i controlli
   su libri sintetici passano il cancello.
3. Se sono meno di 8 (caso previsto): nessun test; consegna la LISTA DELLE VICINANZE PREVISTE dall'ordine e154b (quali bifogli il testo dice
   che stavano accanto, con stabilita' su righe ricampionate e se sono gia' vicini nella rilegatura), pronta per chi ha accesso al
   manoscritto, e un confronto descrittivo con le poche coppie fisiche. Nessun conto vale come prova.

Preregistrazione: preregistrazioni/ia56.md. Moduli: fisico_dati, fisico_misure, fisico_controlli. Prove: fisico_prove.py.
NON e' una decifrazione. Niente reti, niente modelli. Uscita: risultati/ia56_ordine_fisico.{md,json}: solo nomi di fogli e numeri, mai testo.

    nohup bash strumenti/coda.sh ia56 "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=1:ia56" > /dev/null 2>&1 &

Variabili (valori senza virgole e senza due punti): USCITA56 (cartella di uscita), N_BOOT56 (ricostruzioni su righe ricampionate, 200),
N_PERM56 (permutazioni del test, 10000), N_CTRL56 (libri sintetici per cella dei controlli, 100), N_PERM_CTRL56 (permutazioni nei controlli,
1000), FASE56 (conteggio = solo il conteggio delle coppie, dalle intestazioni; controlli = solo i controlli sintetici; tutto), SENZA_VOYNICH56
(1 = non legge la trascrizione: solo per le prove del codice).
"""
import functools
import json
import os
import sys
import time
from collections import OrderedDict

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import fisico_dati as FD            # noqa: E402
import fisico_misure as FM          # noqa: E402
import fisico_controlli as FC       # noqa: E402

NOME = 'ia56_ordine_fisico'
USCITA = os.environ.get('USCITA56', os.path.join(RADICE, 'risultati'))
N_BOOT = int(os.environ.get('N_BOOT56', 200))
N_PERM = int(os.environ.get('N_PERM56', 10000))
N_CTRL = int(os.environ.get('N_CTRL56', 100))
N_PERM_CTRL = int(os.environ.get('N_PERM_CTRL56', 1000))
FASE = os.environ.get('FASE56', 'tutto')
SENZA_VOYNICH = os.environ.get('SENZA_VOYNICH56') == '1'
SEME = 56


def fascicolo_di_unita(U, mappa):
    out = {}
    for n in U:
        f = int(n.split('-')[0][1:])
        out[n] = mappa[f][0] if f in mappa else '?'
    return out


def analizza(U, mappa, coppie, normalizza, e150, n_boot, n_perm, valide=None, seme=SEME, gate=True):
    """Tutta l'analisi sul testo e sulle coppie (U e mappa possono essere veri o sintetici). Restituisce un dict."""
    normalizza = functools.lru_cache(maxsize=None)(normalizza)      # le stesse parole tornano migliaia di volte nei ricampionamenti
    righe_coppie, cont = FM.conta_coppie(coppie, mappa)
    ris = OrderedDict([('conteggi_coppie', cont), ('coppie', righe_coppie)])
    gruppi = FM.gruppi_di(U, valide)
    ris['gruppi'] = OrderedDict(('mano %s, lingua %s' % k, len(v)) for k, v in gruppi.items())
    ordini, sim = OrderedDict(), {}
    for k, nomi in gruppi.items():
        ordine, S = FM.ordina_gruppo(U, nomi, normalizza, e150)
        ordini[k] = ordine
        for i, a in enumerate(nomi):
            for j, b in enumerate(nomi):
                sim[(a, b)] = S[i][j]
    stab = FM.stabilita(U, gruppi, normalizza, e150, n_boot, seme * 10)
    fasc = fascicolo_di_unita(U, mappa)
    # --- la lista delle vicinanze previste ---
    tab = []
    for k, ordine in ordini.items():
        n = len(ordine)
        for i, (a, b) in enumerate(zip(ordine, ordine[1:])):
            cl = FM.classe_coppia(int(a.split('-')[0][1:]), int(b.split('-')[0][1:]), mappa)
            st = stab[k].get(frozenset((a, b)), 0.0)
            gia_vicini = cl in ('vicini in rilegatura', 'congiunti')
            tab.append(OrderedDict([('gruppo', 'mano %s, lingua %s' % k), ('posto', i + 1), ('unita_a', a), ('unita_b', b),
                                    ('sezione_a', U[a]['sezione']), ('sezione_b', U[b]['sezione']),
                                    ('fascicolo_a', fasc[a]), ('fascicolo_b', fasc[b]),
                                    ('somiglianza', sim[(a, b)]), ('stabilita', st), ('attesa_per_caso', 2.0 / n),
                                    ('vicini_in_rilegatura', gia_vicini),
                                    ('stabile', st >= FM.STABILE),
                                    ('da_controllare_per_prima', st >= FM.STABILE and not gia_vicini)]))
    ris['vicinanze_previste'] = tab
    ris['riassunto_vicinanze'] = OrderedDict([
        ('coppie_previste', len(tab)),
        ('stabili', sum(1 for r in tab if r['stabile'])),
        ('gia_vicine_in_rilegatura', sum(1 for r in tab if r['vicini_in_rilegatura'])),
        ('da_controllare_per_prime', sum(1 for r in tab if r['da_controllare_per_prima'])),
    ])
    # --- le coppie fisiche confrontate con l'ordine (descrittivo) ---
    unita_di = FM.unita_del_foglio(U)
    ranghi = {k: FM.rango_vicini(o) for k, o in ordini.items()}
    gruppo_di = {n: k for k, o in ordini.items() for n in o}
    desc = []
    for che in ('principale', 'secondaria'):
        cu, cadute = FM.coppie_di_unita(righe_coppie, unita_di, che)
        for ua, ub, cid in cu:
            ga, gb = gruppo_di.get(ua), gruppo_di.get(ub)
            if ga is not None and ga == gb:
                dist = abs(ranghi[ga][ua] - ranghi[ga][ub])
                st = stab[ga].get(frozenset((ua, ub)), 0.0)
                desc.append(OrderedDict([('insieme', che), ('coppia', cid), ('unita_a', ua), ('unita_b', ub), ('gruppo', 'mano %s, lingua %s' % ga),
                                         ('distanza_nell_ordine', dist), ('posti_del_gruppo', len(ranghi[ga])), ('consecutive', dist == 1),
                                         ('stabilita_se_consecutive', st)]))
            else:
                desc.append(OrderedDict([('insieme', che), ('coppia', cid), ('unita_a', ua), ('unita_b', ub), ('gruppo', None),
                                         ('distanza_nell_ordine', None), ('nota', 'unita\' in gruppi diversi o fuori dai gruppi: non confrontabile')]))
        ris['coppie_cadute_' + che] = cadute
    ris['coppie_fisiche_nell_ordine_DESCRITTIVO'] = desc
    # --- il test, solo con almeno 8 coppie confrontabili e cancello passato ---
    cu, _ = FM.coppie_di_unita(righe_coppie, unita_di, 'principale')
    if not gate:
        ris['test'] = OrderedDict([('esito', 'non eseguito: cancello dei controlli non passato')])
    else:
        ris['test'] = FM.test_vicinanza(cu, ordini, fasc, n_perm, seme + 3)
        if ris['test']['esito'] == 'troppo poche':
            ris['test']['nota'] = 'meno di %d coppie confrontabili: nessun test; resta la lista delle vicinanze previste' % FM.SOGLIA_COPPIE
    # --- Layfield e Davis 2026 (ordini dal testo, solo descrittivo) ---
    ld = OrderedDict()
    for nome, seq in FD.ORDINI_LD26.items():
        confr = None
        for k, o in ordini.items():
            if all(n in o for n in seq):
                confr = FM.confronto_ordine(seq, o)
                break
        ld[nome] = confr if confr is not None else 'unita\' non tutte in un gruppo'
    ris['confronto_layfield_davis_DESCRITTIVO'] = ld
    ris['ordini'] = OrderedDict(('mano %s, lingua %s' % k, o) for k, o in ordini.items())
    return ris


def confronta_con_tabella_pubblicata(ordini):
    """Il nostro ordine e' lo stesso gia' pubblicato in risultati/ricostruzione_bifogli.json?"""
    p = os.path.join(RADICE, 'risultati', 'ricostruzione_bifogli.json')
    if not os.path.exists(p):
        return None
    pub = json.load(open(p, encoding='utf-8'))
    return OrderedDict((k, [r['unita'] for r in pub.get(k, [])] == o) for k, o in ordini.items())


def md(ris, ctrl, gate, rif, t0):
    c = ris['conteggi_coppie']
    out = ['# IA56 — L\'ordine fisico dei fogli', '',
           'Preregistrazione: `preregistrazioni/ia56.md`. Solo nomi di fogli e numeri; nessun testo. **Non è una decifrazione.**', '',
           '## 1. Quante coppie fisiche pubblicate', '', '| voce | numero |', '|---|---|']
    nomi = OrderedDict([
        ('coppie_riferite_in_tutto', 'coppie riferite in tutto (con le non ammesse)'),
        ('non_ammesse_per_fonte_o_ambiguita', 'non ammesse (commento di lettore o coppia non univoca)'),
        ('ammesse_per_fonte', 'ammesse per fonte'),
        ('di_cui_stesso_bifoglio_o_foglio', '— dello stesso bifoglio (non provano nulla sull\'ordine fra bifogli)'),
        ('di_cui_bifogli_diversi_vicini_in_rilegatura', '— di bifogli diversi, già vicini nella rilegatura attuale'),
        ('di_cui_bifogli_diversi_lontani_in_rilegatura_PRINCIPALE', '— **di bifogli diversi, lontani nella rilegatura (insieme principale)**'),
        ('di_cui_senza_dati', '— senza dati di fascicolo'),
        ('secondaria_bifogli_diversi', 'insieme secondario (bifogli diversi, vicini o lontani)')])
    for k, v in nomi.items():
        out.append('| %s | %d |' % (v, c[k]))
    out += ['', 'Soglia per un test: %d coppie dell\'insieme principale. ' % FM.SOGLIA_COPPIE +
            ('**Raggiunta.**' if c['di_cui_bifogli_diversi_lontani_in_rilegatura_PRINCIPALE'] >= FM.SOGLIA_COPPIE else '**Non raggiunta: troppo poche per un test.**'), '',
            '| id | pagine | classe | ammessa | insieme principale | traccia | fonti |', '|---|---|---|---|---|---|---|']
    for r in ris['coppie']:
        out.append('| %s | %s | %s | %s | %s | %s | %s |' % (r['id'], '%s / %s' % (r['a'], r['b']), r['classe'],
                                                            'sì' if r['fonte_ok'] and r['univoca'] else 'no', 'sì' if r['principale'] else 'no',
                                                            r['traccia'], ', '.join(r['fonti'])))
    out += ['', '### Fonti', '', '| sigla | titolo | stato | nota |', '|---|---|---|---|']
    for k, f in FD.FONTI.items():
        out.append('| %s | %s %s | %s | %s |' % (k, f['titolo'], '<%s>' % f['url'] if f['url'] else '', f['stato'], f['nota']))
    out += ['', 'Promemoria (non contano): ' + ' ; '.join(FD.PROMEMORIA) + '.']
    if 'vicinanze_previste' in ris:
        r = ris['riassunto_vicinanze']
        out += ['', '## 2. Le vicinanze previste dall\'ordine ricostruito dal testo (procedimento e154b)', '',
                'Gruppi di stessa mano e lingua: ' + ', '.join('%s (%d unità)' % kv for kv in ris['gruppi'].items()) + '.',
                'Coppie previste **%d**; stabili (comparse in almeno metà delle %d ricostruzioni su righe ricampionate) **%d**; già vicine nella rilegatura **%d**; '
                '**da controllare per prime** (stabili e non vicine nella rilegatura) **%d**.' % (r['coppie_previste'], N_BOOT, r['stabili'], r['gia_vicine_in_rilegatura'], r['da_controllare_per_prime']), '',
                'Il verso dell\'ordine non è determinato: contano le coppie, non la direzione. Una coppia prevista dice: «il testo dei due bifogli deriva in modo continuo, '
                'come se fossero stati scritti uno dopo l\'altro»; chi ha il manoscritto può cercare macchie, colore passato o disegni continui fra una pagina qualunque di un '
                'bifoglio e una qualunque dell\'altro.']
        if ris.get('uguale_alla_tabella_pubblicata') is not None:
            out += ['', 'Ordine uguale a quello già pubblicato in `risultati/ricostruzione_bifogli.md`: ' + ', '.join('%s: %s' % (k, 'sì' if v else 'no') for k, v in ris['uguale_alla_tabella_pubblicata'].items()) + '.']
        out += ['', '| gruppo | # | unità A | unità B | sez. | fasc. | somiglianza | stabilità | per caso | già vicine in rilegatura | da controllare per prime |',
                '|---|---|---|---|---|---|---|---|---|---|---|']
        for t in ris['vicinanze_previste']:
            out.append('| %s | %d | %s | %s | %s-%s | %s-%s | %.3f | %.2f | %.2f | %s | %s |' % (
                t['gruppo'], t['posto'], t['unita_a'], t['unita_b'], t['sezione_a'] or '–', t['sezione_b'] or '–', t['fascicolo_a'], t['fascicolo_b'],
                t['somiglianza'], t['stabilita'], t['attesa_per_caso'], 'sì' if t['vicini_in_rilegatura'] else 'no', 'sì' if t['da_controllare_per_prima'] else 'no'))
        out += ['', '## 3. Le coppie fisiche nell\'ordine (descrittivo: non è un test)', '',
                '| insieme | coppia | unità | gruppo | distanza nell\'ordine | consecutive | stabilità se consecutive |', '|---|---|---|---|---|---|---|']
        for d in ris['coppie_fisiche_nell_ordine_DESCRITTIVO']:
            if d['gruppo'] is None:
                out.append('| %s | %s | %s, %s | non confrontabile | – | – | – |' % (d['insieme'], d['coppia'], d['unita_a'], d['unita_b']))
            else:
                out.append('| %s | %s | %s, %s | %s | %d (su %d posti) | %s | %.2f |' % (d['insieme'], d['coppia'], d['unita_a'], d['unita_b'], d['gruppo'],
                                                                                        d['distanza_nell_ordine'], d['posti_del_gruppo'], 'sì' if d['consecutive'] else 'no', d['stabilita_se_consecutive']))
        out += ['', '## 4. Confronto con Layfield e Davis 2026 (due ordini ricavati dal testo; descrittivo)', '',
                'Gli ordini di Layfield e Davis vengono dai loro punteggi LSA sul testo: non sono tracce fisiche. Qui sono visti solo nel riassunto della pagina e vanno riletti '
                'sulle tabelle prima di citarli. |rho| = correlazione di rango in valore assoluto; p esatto sulle k! permutazioni.', '',
                '| ordine | unità | |rho| | p esatto |', '|---|---|---|---|']
        for k, v in ris['confronto_layfield_davis_DESCRITTIVO'].items():
            out.append('| %s | %s | %s | %s |' % (k, v['unita'] if isinstance(v, dict) else '–', '%.3f' % v['rho_assoluto'] if isinstance(v, dict) else v,
                                                  '%.4f' % v['p_esatto'] if isinstance(v, dict) else '–'))
        t = ris['test']
        out += ['', '## 5. Il test a permutazione', '', 'Esito: **%s**. %s' % (t['esito'], t.get('nota', '')), '']
        if t.get('p') is not None:
            out.append('T osservata %.4f, p %.4f, coppie confrontabili %d, non confrontabili %d.' % (t['T'], t['p'], t['n_confrontabili'], t['non_confrontabili']))
    if ctrl is not None:
        out += ['', '## 6. Controlli su libri sintetici (nessun testo del Voynich)', '',
                'Libri di 24 unità; vocabolario che deriva lungo l\'ordine vero; rilegatura indipendente. %d libri per cella, %d permutazioni.' % (N_CTRL, N_PERM_CTRL), '',
                '| livello di deriva | passo | vicine rilevate (p < 0,01) | lontane rilevate (falsi positivi) | veri vicini ritrovati dalla ricostruzione |', '|---|---|---|---|---|']
        for k, v in ctrl.items():
            if k == 'senza deriva':
                out.append('| %s | %.2f | – (falsi positivi con coppie «vicine»: %.3f) | – | %.3f |' % (k, v['deriva'], v['falsi_positivi_vicine'], v['veri_vicini_ritrovati_media']))
            else:
                out.append('| %s | %.2f | %.3f | %.3f | %.3f |' % (k, v['deriva'], v['rilevato_vicine'], v['falsi_positivi_lontane'], v['veri_vicini_ritrovati_media']))
        out += ['', 'Livello di riferimento (il più debole in cui la ricostruzione ritrova almeno %.0f%% dei veri vicini): **%s**. Cancello: **%s**.' % (100 * FC.G_RITROVATI, rif or 'nessuno', 'passato' if gate else 'NON passato')]
    out += ['', 'Tempo: %.0f s.' % (time.time() - t0)]
    return out


def esegui():
    t0 = time.time()
    os.makedirs(USCITA, exist_ok=True)
    import e150_ordine_scrittura as e150    # noqa: E402
    ris, ctrl, gate, rif = None, None, True, None
    if FASE in ('tutto', 'controlli'):
        ctrl, gate, rif = FC.controlli(e150, N_CTRL, N_PERM_CTRL, seme=SEME, avanzamento=lambda n, i: print('controllo %s %d' % (n, i), flush=True) if i % 10 == 0 else None)
        print('controlli: cancello %s, riferimento %s' % ('passato' if gate else 'NON passato', rif), flush=True)
    if FASE in ('tutto', 'conteggio') and not SENZA_VOYNICH:
        import e148_bifogli as e148
        import e154_ordine_verifica as e154
        import e154b_ordine_normalizzato as e154b
        mappa = FM.mappa_fogli(e148.variabili_pagine())     # solo le intestazioni di pagina: nessuna parola
        if FASE == 'conteggio':
            righe, cont = FM.conta_coppie(FD.COPPIE, mappa)
            ris = OrderedDict([('conteggi_coppie', cont), ('coppie', righe)])
        else:
            U = e150.unita()
            _, imp = e154.caratteristiche(U)
            valide = {n for n in U if imp.get(n) is not None}
            ris = analizza(U, mappa, FD.COPPIE, e154b.normalizza, e150, N_BOOT, N_PERM, valide, SEME, gate)
            ris['uguale_alla_tabella_pubblicata'] = confronta_con_tabella_pubblicata(ris['ordini'])
    out = OrderedDict([('esperimento', NOME), ('fase', FASE), ('soglie', OrderedDict(coppie=FM.SOGLIA_COPPIE, p=FM.SOGLIA_P, stabile=FM.STABILE,
                                                                                    cancello_positivo=FC.G_POSITIVO, cancello_negativo=FC.G_NEGATIVO,
                                                                                    cancello_ritrovati=FC.G_RITROVATI))])
    if ris is not None:
        out.update(ris)
    if ctrl is not None:
        out['controlli'] = ctrl
        out['cancello_passato'] = gate
        out['livello_riferimento'] = rif
    out['tempo_s'] = time.time() - t0
    with open(os.path.join(USCITA, NOME + '.json'), 'w', encoding='utf-8') as fo:
        json.dump(out, fo, ensure_ascii=False, indent=1)
    if ris is not None:
        testo = md(ris, ctrl, gate, rif, t0)
        with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8') as fo:
            fo.write('\n'.join(testo) + '\n')
    elif ctrl is not None:
        with open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8') as fo:
            fo.write('\n'.join(['# IA56 — solo controlli', ''] + ['%s: %s' % kv for kv in ctrl.items()]) + '\n')
    print('fatto in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    esegui()
