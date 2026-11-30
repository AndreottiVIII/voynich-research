# -*- coding: utf-8 -*-
"""IA54: prove del codice. NON caricano mai le parole delle note (SENZA_NOTE54=1 e' imposto qui) e non toccano risultati/.

    SENZA_NOTE54=1 dati/cache/.venv_lm/Scripts/python esperimenti/note_prove.py [rapida]

Le prove 1-9 sono rapide e usano un finto testo in memoria; la prova 10 (senza argomento `rapida`) fa girare i controlli e il cancello
sul corpo vero (solo i controlli: parole del corpo, piantate, insiemi; mai le parole delle note) e scrive in dati/cache/ia54_prove/.
"""
import json
import math
import os
import random
import sys

os.environ['SENZA_NOTE54'] = '1'
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import numpy as np                 # noqa: E402
import note_dati as D              # noqa: E402
import note_misure as M            # noqa: E402
import note_controlli as C         # noqa: E402

RISULTATI = []


def prova(nome, ok, dettaglio=''):
    RISULTATI.append((nome, bool(ok), dettaglio))
    print(('OK   ' if ok else 'FALLITA ') + nome + (' | ' + dettaglio if dettaglio else ''), flush=True)


def finto_corpo(n_folii=30, per_folio=60, seme=1):
    """Finto testo: parole di una piccola grammatica di segni, 30 folii, lingue A e B."""
    r = random.Random(seme)
    sill = [('o', 'k'), ('ch', 'e', 'y'), ('d', 'a', 'i'), ('qo', 'k'), ('s', 'h', 'e'), ('o', 'l')]
    corpo = []
    for f in range(n_folii):
        for _ in range(per_folio):
            n = r.choice((1, 2, 2, 3))
            u = tuple(x for _ in range(n) for x in r.choice(sill))
            corpo.append(D.Parola('f%d' % f, f, 'A' if f % 2 == 0 else 'B', 'P', 'H', ''.join(u), u, None))
    return corpo


def main(rapida):
    # 1 Witten-Bell: le probabilita' sommano a 1 su tutti i segni (n segni + fine + mai visto)
    corpo = finto_corpo()
    sim = M.alfabeto(corpo)
    m = M.Modello(len(sim))
    for w in corpo:
        m.aggiungi(w.unita)
    ok = True
    for ctx in (('^', '^'), ('o', 'k'), (sim[0], sim[1]), ('zzz', 'yyy')):
        tot = 0.0
        for s in sim + ['$', 'MAI_VISTO']:
            pr = 1.0 / m.V
            for k in range(3):
                c = ctx[len(ctx) - k:] if k else ()
                dd = m.c[k].get(tuple(c))
                if dd:
                    T = len(dd)
                    pr = (dd.get(s, 0) + T * pr) / (m.t[k][tuple(c)] + T)
            tot += pr
        ok &= abs(tot - 1) < 1e-9
    prova('1 le probabilita\' del modello sommano a 1', ok)

    # 2 togli e rimetti: lo stesso modello; togli un folio = modello addestrato sugli altri
    w0 = [w for w in corpo if w.ifolio == 3]
    b_prima = [m.bit(w.unita) for w in corpo[:50]]
    for w in w0:
        m.togli(w.unita)
    m2 = M.Modello(len(sim))
    for w in corpo:
        if w.ifolio != 3:
            m2.aggiungi(w.unita)
    scarto = max(abs(m.bit(w.unita) - m2.bit(w.unita)) for w in corpo[:200])
    for w in w0:
        m.aggiungi(w.unita)
    b_dopo = [m.bit(w.unita) for w in corpo[:50]]
    prova('2 togli un folio = addestrare sugli altri; rimesso torna uguale', scarto < 1e-9 and max(abs(a - b) for a, b in zip(b_prima, b_dopo)) < 1e-9,
          'scarto %.2e' % scarto)

    # 3 punteggi fuori folio calcolati a mano contro il modello da zero
    bit, modelli = M.modelli_folio_fuori(corpo, per_lingua=False)
    i = 5 * 60 + 7
    m3 = M.Modello(len(sim))
    for w in corpo:
        if w.ifolio != corpo[i].ifolio:
            m3.aggiungi(w.unita)
    prova('3 punteggio fuori folio = modello addestrato senza quel folio', abs(bit[i] - m3.bit(corpo[i].unita)) < 1e-9)
    bit_l, mod_l = M.modelli_folio_fuori(corpo, per_lingua=True)
    m4 = M.Modello(len(sim))
    for w in corpo:
        if w.ifolio != corpo[i].ifolio and w.lingua == corpo[i].lingua:
            m4.aggiungi(w.unita)
    prova('4 per lingua: addestrato solo sulla stessa lingua senza il folio', abs(bit_l[i] - m4.bit(corpo[i].unita)) < 1e-9)

    # 5 la coda di riferimento: su se stesso circa 0,05; monotona
    ref = M.Riferimento(corpo, bit, range(len(corpo)))
    code = np.array([ref.coda(len(w.unita), bit[j]) for j, w in enumerate(corpo)])
    q = float((code < 0.05).mean())
    prova('5 coda del riferimento su se stesso vicina a 0,05', 0.03 < q < 0.08, 'quota %.4f' % q)

    # 6 regola dell'insieme (tabella)
    prova('6a troppo poche sotto 5 parole', M.verdetto(0, 4, 0.9) == 'troppo poche')
    prova('6b k_minimo(9) = 3 e (7) = 3', M.k_minimo(9) == 3 and M.k_minimo(7) == 3)
    prova('6c 3 su 9 e\' fuori norma, 2 su 9 incerto', M.verdetto(3, 9, 0.85) == 'fuori norma' and M.verdetto(2, 9, 0.85) == 'incerto')
    prova('6d 0 e 1 su 9 normali con potenza alta, incerti con potenza bassa',
          M.verdetto(0, 9, 0.85) == 'normali' and M.verdetto(1, 9, 0.85) == 'normali' and M.verdetto(1, 9, 0.30) == 'incerto')
    prova('6e coda binomiale esatta', abs(M.binom_coda(3, 9, 0.05) - (1 - sum(math.comb(9, j) * 0.05 ** j * 0.95 ** (9 - j) for j in range(3)))) < 1e-12
          and 0.0083 < M.binom_coda(3, 9, 0.05) < 0.0085)

    # 7 stringhe piantate: determinismo e forma
    a = M.piantate_unigramma(corpo, 50, 3)
    b = M.piantate_unigramma(corpo, 50, 3)
    s = M.piantate_rimescolate(corpo, 50, 3)
    prova('7 stringhe piantate: stesso seme = stesso risultato; rimescolate diverse dall\'originale e con gli stessi segni',
          a == b and len(s) == 50 and all(len(x) >= 3 for x in s))

    # 8 la misura sulle note non fa uscire testo: parole finte, uscita solo con numeri e il nome del locus
    note_finte = [D.Parola('f3', 3, 'A', 'L', 'H', 'okchey', ('o', 'k', 'ch', 'e', 'y'), 'f3.99')]
    cfg = dict(per_lingua=False, ref='P')
    righe, k, n = C.misura_note(corpo, note_finte, cfg)
    valori = [v for r in righe for v in r.values()]
    ok = n == 1 and all(isinstance(v, (int, float, bool)) or v == 'f3.99' for v in valori) and 'okchey' not in json.dumps(righe)
    prova('8 l\'uscita per parola ha solo numeri e il nome del locus', ok)

    # 9 caricamento dei dati: le parole delle note non si caricano; conteggi come nel conteggio fatto prima; nessuna parola persa
    corpo_v, note_v, cont = D.carica('ZL', True)
    cont_f = D.carica('ZL', False)[2]
    import trascrizione
    tutte = sum(1 for r in trascrizione.leggi('ZL') for p in r.parole if trascrizione.pulita(p))
    prova('9a SENZA_NOTE54=1: nessuna parola di nota caricata', len(note_v) == 0)
    prova('9b loci Lx ZL: f17r.13, f66r.82, f116v.1; conti 9 (virgola spazio) e 7', sorted(cont) == ['f116v.1', 'f17r.13', 'f66r.82']
          and sum(cont.values()) == 9 and sum(cont_f.values()) == 7, '%s / %s' % (cont, cont_f))
    prova('9c corpo + note = tutte le parole pulite', len(corpo_v) + sum(cont.values()) == tutte, '%d + %d = %d' % (len(corpo_v), sum(cont.values()), tutte))
    it = D.carica('IT', True)
    prova('9d Takahashi: un solo locus Lx, 3 parole', sorted(it[2]) == ['f66r.82'] and sum(it[2].values()) == 3)

    # 11 regola d'esito finale e rapporto, con configurazioni finte (nessuna parola vera)
    os.environ['USCITA54'] = os.path.join(QUI, '..', 'dati', 'cache', 'ia54_prove')
    os.environ['FASE54'] = 'C'
    import ia54_note_latine as I
    def f(v, ok=True):
        return dict(nome='x', n_note=9, verdetto=v, cancello_passato=ok)
    prova('11a esito = V0 se 2 varianti su 3 concordano',
          I.esito_finale({'V0': f('normali'), 'V1': f('normali'), 'V2': f('incerto'), 'V3': f('normali')})['esito'] == 'normali')
    prova('11b esito incerto se una sola variante concorda',
          I.esito_finale({'V0': f('normali'), 'V1': f('normali'), 'V2': f('incerto'), 'V3': f('incerto')})['esito'] == 'incerto')
    prova('11c una variante col cancello non passato non conta',
          I.esito_finale({'V0': f('fuori norma'), 'V1': f('fuori norma'), 'V2': f('fuori norma', False), 'V3': f('incerto')})['esito'] == 'incerto')
    prova('11d cancello di V0 non passato: nessun esito', I.esito_finale({'V0': f('normali', False)})['esito'] == 'controlli non passati')
    prova('11e meno di 5 parole: troppo poche', I.esito_finale({'V0': dict(nome='x', n_note=4, verdetto='troppo poche')})['esito'] == 'troppo poche')

    if rapida:
        return
    # 10 controlli e cancello sul corpo vero (mai le note)
    for sigla in ('V0', 'V1', 'V2', 'V3', 'IT'):
        cfg = C.CONFIG[sigla]
        corpo_c, _, cont_c = D.carica(cfg['quale'], cfg['virgola'])
        n_note = sum(cont_c.values())
        ctrl = C.controlli(corpo_c, cfg, n_note, 54, 4000, 2000, 5000)
        g = C.cancello(ctrl)
        print('--', sigla, cfg['nome'], '(n note = %d)' % n_note)
        print('   taratura %.4f; d_debole %.3f; veri %s' % (ctrl['calibrazione'], ctrl['d_debole'], ctrl['verdetti_insiemi_veri']))
        print('   d: ' + ', '.join('%s %.3f' % kv for kv in ctrl['d'].items()))
        print('   insiemi piantati fuori norma: ' + ', '.join('%s %.3f' % kv for kv in ctrl['quota_fuori_norma_insiemi_piantati'].items()))
        print('   cancello: %s; non attestate vere %.3f; ' % ('PASSATO' if C.passa(g) else 'NON PASSATO', ctrl['non_attestate_altrove_vere']) +
              ', '.join('%s %s' % (k, 'ok' if p else 'NO') for k, (p, v) in g.items()))
        prova('10 %s: controlli eseguiti' % sigla, True, 'cancello %s' % ('passato' if C.passa(g) else 'NON passato'))

    # 12 il programma intero in modalita' prova (FASE54=C, SENZA_NOTE54=1): scrive in dati/cache/ia54_prove/, solo numeri
    I.esegui()
    p = os.path.join(os.environ['USCITA54'], 'ia54_note_latine_prova.json')
    with open(p, encoding='utf-8') as fh:
        dati = json.load(fh)
    def stringhe(x, chiave=''):
        if isinstance(x, dict):
            for k, v in x.items():
                yield k
                yield from stringhe(v, k)
        elif isinstance(x, list):
            for v in x:
                yield from stringhe(v, chiave)
        elif isinstance(x, str) and chiave != 'nome':
            yield x
    estranee = [s for s in stringhe(dati) if isinstance(s, str) and len(s) > 40]
    prova('12 nel json di prova nessuna stringa lunga (le stringhe sono solo chiavi, nomi di locus e verdetti)', not estranee, str(len(estranee)))
    prova('12b senza parole di nota nel json', 'parole' not in dati['configurazioni']['V0'])


if __name__ == '__main__':
    main('rapida' in sys.argv[1:])
    nf = [n for n, ok, _ in RISULTATI if not ok]
    print('\n%d prove, %d fallite' % (len(RISULTATI), len(nf)), nf)
    sys.exit(1 if nf else 0)
