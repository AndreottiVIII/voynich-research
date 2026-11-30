# -*- coding: utf-8 -*-
"""IA56: prove del codice. NON leggono mai la trascrizione del Voynich (SENZA_VOYNICH56=1 e' imposto qui): solo libri sintetici e
tabelle finte in memoria; non toccano risultati/.

    SENZA_VOYNICH56=1 dati/cache/.venv_lm/Scripts/python esperimenti/fisico_prove.py [rapida]

Le prove 1-12 sono rapide; senza l'argomento `rapida` la prova 13 fa girare i controlli completi (libri sintetici) e scrive in
dati/cache/ia56_prove/ (fuori da risultati/).
"""
import json
import math
import os
import random
import sys
import time

os.environ['SENZA_VOYNICH56'] = '1'
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import fisico_dati as FD            # noqa: E402
import fisico_misure as FM          # noqa: E402
import fisico_controlli as FC       # noqa: E402
import e150_ordine_scrittura as e150  # noqa: E402  (solo il modulo: non si chiama unita(), che legge la trascrizione)
import ia56_ordine_fisico as IA     # noqa: E402

RISULTATI = []


def prova(nome, ok, dettaglio=''):
    RISULTATI.append((nome, bool(ok), dettaglio))
    print(('OK   ' if ok else 'FALLITA ') + nome + (' | ' + dettaglio if dettaglio else ''), flush=True)


def a_nomi_folio(U, fasc):
    """Libro sintetico -> nomi 'fA-fB' come nel Voynich + mappa {foglio: (Q, B)} + fascicoli: serve a provare la pipeline intera."""
    U2, mappa, fasc2 = {}, {}, {}
    for k, (n, u) in enumerate(U.items()):
        a, b = 2 * k + 1, 2 * k + 2
        nuovo = 'f%d-f%d' % (a, b)
        U2[nuovo] = u
        mappa[a] = mappa[b] = (str(fasc[n]), str(k))
        fasc2[nuovo] = str(fasc[n])
    return U2, mappa, fasc2


def main(rapida):
    t0 = time.time()
    # 1 nomi dei fogli
    prova('folio e lato', FD.folio('f78v') == 78 and FD.folio('f67r1') == 67 and FD.lato('f67r1') == 'r' and FD.folio('xx') is None)
    # 2 classi di coppia
    mappa = {1: ('A', '1'), 2: ('A', '1'), 3: ('A', '2'), 4: ('A', '4'), 5: ('B', '1'), 9: ('A', 'x')}
    cl = [FM.classe_coppia(1, 2, mappa), FM.classe_coppia(1, 3, mappa), FM.classe_coppia(1, 4, mappa), FM.classe_coppia(1, 5, mappa),
          FM.classe_coppia(1, 99, mappa), FM.classe_coppia(2, 2, mappa), FM.classe_coppia(1, 9, mappa)]
    prova('classe_coppia', cl == ['congiunti', 'vicini in rilegatura', 'lontani in rilegatura', 'lontani in rilegatura', 'senza dati', 'stesso foglio', 'lontani in rilegatura'], str(cl))
    # 3 conteggi con coppie finte (le regole R1, R3, R4, R5)
    finte = [dict(id='a', a='f1v', b='f2r', traccia='', fonti=[], fonte_ok=True, univoca=True),          # congiunti
             dict(id='b', a='f1v', b='f3r', traccia='', fonti=[], fonte_ok=True, univoca=True),          # vicini in rilegatura
             dict(id='c', a='f1v', b='f4r', traccia='', fonti=[], fonte_ok=True, univoca=True),          # lontani: principale
             dict(id='d', a='f1v', b='f5r', traccia='', fonti=[], fonte_ok=False, univoca=True),         # lettore: non ammessa
             dict(id='e', a='f1v', b='f5r', traccia='', fonti=[], fonte_ok=True, univoca=False)]         # ambigua: non ammessa
    righe, cont = FM.conta_coppie(finte, mappa)
    prova('conta_coppie: regole R1-R5', cont['coppie_riferite_in_tutto'] == 5 and cont['ammesse_per_fonte'] == 3 and cont['non_ammesse_per_fonte_o_ambiguita'] == 2
          and cont['di_cui_stesso_bifoglio_o_foglio'] == 1 and cont['di_cui_bifogli_diversi_vicini_in_rilegatura'] == 1
          and cont['di_cui_bifogli_diversi_lontani_in_rilegatura_PRINCIPALE'] == 1 and cont['secondaria_bifogli_diversi'] == 2, str(dict(cont)))
    # 4 il vero elenco di coppie: solo regole, nessun testo; ogni coppia ha fonti conosciute
    ok = all(all(f in FD.FONTI for f in c['fonti']) for c in FD.COPPIE) and len({c['id'] for c in FD.COPPIE}) == len(FD.COPPIE)
    prova('FD.COPPIE: fonti note, id unici', ok, '%d coppie, %d fonti' % (len(FD.COPPIE), len(FD.FONTI)))
    # 5 la ricostruzione ritrova l'ordine in un libro con deriva forte e non in uno senza deriva
    U, ordine_vero, fasc = FC.libro(24, 0.60, 30, 8, 300, 4, 5)
    nomi = FM.gruppi_di(U)[('1', 'A')]
    o, S = FM.ordina_gruppo(U, nomi, lambda w: w, e150)
    r_forte = FC.ritrovati(o, ordine_vero)
    U0, ov0, f0 = FC.libro(24, 0.0, 30, 8, 300, 4, 5)
    o0, _ = FM.ordina_gruppo(U0, FM.gruppi_di(U0)[('1', 'A')], lambda w: w, e150)
    r_zero = FC.ritrovati(o0, ov0)
    prova('ricostruzione: deriva forte ritrova i vicini, senza deriva no', r_forte >= 0.7 and r_zero <= 0.4, 'forte %.2f, senza %.2f' % (r_forte, r_zero))
    # 6 il verso non conta e la rete dei vicini e' simmetrica: ordine rovesciato -> stesse coppie consecutive e stessa statistica
    nome_a, nome_b = ordine_vero[3], ordine_vero[4]
    g = ('1', 'A')
    t1, _, _ = FM.statistica([(nome_a, nome_b, 'x')], {g: FM.rango_vicini(o)}, {n: g for n in o})
    t2, _, _ = FM.statistica([(nome_a, nome_b, 'x')], {g: FM.rango_vicini(list(reversed(o)))}, {n: g for n in o})
    prova('statistica: il verso non conta', abs(t1 - t2) < 1e-12, '%.4f' % t1)
    # 7 ordine nullo: stessa successione di fascicoli, stesse unita'
    rnd = random.Random(1)
    nul = FM.ordine_nullo(o, fasc, rnd)
    prova('ordine_nullo: stessi fascicoli nelle stesse posizioni, stesse unita\'', [fasc[x] for x in nul] == [fasc[x] for x in o] and sorted(nul) == sorted(o) and nul != o)
    # 8 meno di 8 coppie: nessun test
    cp7 = [(ordine_vero[i], ordine_vero[i + 1], 'k%d' % i) for i in range(0, 14, 2)]
    r7 = FM.test_vicinanza(cp7, {g: o}, fasc, 200, 1)
    prova('7 coppie: «troppo poche», p assente', r7['esito'] == 'troppo poche' and r7['p'] is None, str(r7['esito']))
    # 9 confronto con un ordine di riferimento: identico (e rovesciato) -> |rho| 1 e p = 2/k!
    seq = ['u00', 'u01', 'u02', 'u03', 'u04']
    c1 = FM.confronto_ordine(seq, seq + ['u09'])
    c2 = FM.confronto_ordine(seq, ['u09'] + list(reversed(seq)))
    c3 = FM.confronto_ordine(seq, ['u00', 'u01'])
    prova('confronto_ordine: identico e rovesciato, p = 2/5!, unita\' mancanti = None', abs(c1['rho_assoluto'] - 1) < 1e-12 and abs(c1['p_esatto'] - 2 / 120) < 1e-12
          and abs(c2['rho_assoluto'] - 1) < 1e-12 and c3 is None, '%s %s' % (c1, c3))
    # 10 coppie di unita': doppioni, stessa unita' e fogli senza unita' non contano
    U2, mappa2, fasc2 = a_nomi_folio(U, fasc)
    unita_di = FM.unita_del_foglio(U2)
    rc = [dict(id='a', a='f1v', b='f9r', principale=True), dict(id='b', a='f9v', b='f1r', principale=True),
          dict(id='c', a='f1v', b='f2r', principale=True), dict(id='d', a='f1v', b='f9999r', principale=True), dict(id='e', a='f1v', b='f3r', principale=False)]
    cu, cad = FM.coppie_di_unita(rc, unita_di, 'principale')
    prova('coppie_di_unita: senza doppioni, stessa unita\' e fogli ignoti cadono', len(cu) == 1 and cad == 2, '%d coppie, %d cadute' % (len(cu), cad))
    # 11 pipeline intera su libro sintetico con nomi 'fA-fB': 10 coppie vere -> «vicine»; 10 lontane -> non rilevate
    inv = {n: k for k, n in enumerate(U)}
    nome_f = {n: 'f%d-f%d' % (2 * k + 1, 2 * k + 2) for n, k in inv.items()}
    rnd = random.Random(3)
    cpv = FC.coppie_fisiche(ordine_vero, fasc, 10, True, rnd)
    cpl = FC.coppie_fisiche(ordine_vero, fasc, 10, False, rnd)
    mk = lambda cp: [dict(id='s%d' % i, a='f%dv' % (2 * inv[a] + 1), b='f%dr' % (2 * inv[b] + 1), traccia='', fonti=[], fonte_ok=True, univoca=True) for i, (a, b) in enumerate(cp)]
    rv = IA.analizza(U2, mappa2, mk(cpv), lambda w: w, e150, 20, 500, None, 56, True)
    rl = IA.analizza(U2, mappa2, mk(cpl), lambda w: w, e150, 20, 500, None, 56, True)
    prova('pipeline: coppie vicine -> «vicine»', rv['test']['esito'] == 'vicine', '%s p=%s' % (rv['test']['esito'], rv['test'].get('p')))
    prova('pipeline: coppie lontane -> non «vicine»', rl['test']['esito'] != 'vicine', '%s p=%s' % (rl['test']['esito'], rl['test'].get('p')))
    prova('pipeline: la lista delle vicinanze ha n-1 coppie e le chiavi attese', len(rv['vicinanze_previste']) == 23 and rv['riassunto_vicinanze']['coppie_previste'] == 23
          and all(0.0 <= t['stabilita'] <= 1.0 for t in rv['vicinanze_previste']), str(dict(rv['riassunto_vicinanze'])))
    # 12 meno di 8 coppie nella pipeline: nessun test, ma la lista c'e'
    r3 = IA.analizza(U2, mappa2, mk(cpv[:3]), lambda w: w, e150, 10, 100, None, 56, True)
    prova('pipeline con 3 coppie: «troppo poche» e lista presente', r3['test']['esito'] == 'troppo poche' and len(r3['vicinanze_previste']) == 23)
    # 12b l'uscita md non contiene parole del testo sintetico
    testo = '\n'.join(IA.md(rv, None, True, None, t0))
    prova('md: nessuna parola del testo (le parole sintetiche sono w<numero>)', ' w1 ' not in testo and 'w12' not in testo)
    print('prove rapide in %.0f s' % (time.time() - t0), flush=True)
    if not rapida:
        cache = os.path.join(QUI, '..', 'dati', 'cache', 'ia56_prove')
        os.makedirs(cache, exist_ok=True)
        t1 = time.time()
        ctrl, gate, rif = FC.controlli(e150, int(os.environ.get('N_CTRL_PROVA', 100)), int(os.environ.get('N_PERM_CTRL_PROVA', 1000)))
        json.dump(dict(controlli=ctrl, cancello_passato=gate, livello_riferimento=rif, secondi=time.time() - t1), open(os.path.join(cache, 'ia56_controlli_prova.json'), 'w'), indent=1)
        for k, v in ctrl.items():
            print('  controllo', k, dict(v), flush=True)
        prova('controlli completi: cancello passato', gate, 'riferimento %s, %.0f s' % (rif, time.time() - t1))
    ok = sum(1 for _, o, _ in RISULTATI if o)
    print('%d prove su %d' % (ok, len(RISULTATI)))
    sys.exit(0 if ok == len(RISULTATI) else 1)


if __name__ == '__main__':
    main(len(sys.argv) > 1 and sys.argv[1] == 'rapida')
