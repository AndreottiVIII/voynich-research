# -*- coding: utf-8 -*-
"""Prove del codice di IA63 (non decidono nulla): pulizia, regola di lettura, controlli su elenchi inventati, prova della colonna su righe inventate.

    PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python.exe esperimenti/elenchi_prove.py

Nessun dato del manoscritto (le lunghezze di riga sono inventate) e nessuna misura di O/E sugli elenchi veri: le prove usano testi inventati.
"""
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
os.environ['SOLO_CONTROLLI'] = '1'
import elenchi_testi as ET        # noqa: E402
import elenchi_fonti as EF        # noqa: E402
import tavole_misura as TM        # noqa: E402
import colonna_misura as CM       # noqa: E402
import colonna_testi as CT        # noqa: E402
import sacco_dati as SD           # noqa: E402
import ia63_elenchi as IA         # noqa: E402

N_OK = 0
N_TOT = 0


def prova(nome, ok, dettaglio=''):
    global N_OK, N_TOT
    N_TOT += 1
    N_OK += bool(ok)
    print('%s %s %s' % ('OK ' if ok else 'NO ', nome, dettaglio), flush=True)


def elenco_inventato(n_righe=1200, seme=1):
    """Un 'elenco' inventato: righe corte di parole a caso da un vocabolario Zipf (nessun testo vero)."""
    rng = np.random.default_rng(seme)
    voc = [''.join(rng.choice(list('abcdefghilmnoprstuv'), size=int(rng.integers(3, 8)))) for _ in range(900)]
    p = 1.0 / np.arange(1, 901) ** 1.05
    p /= p.sum()
    return [[tuple(voc[i]) for i in rng.choice(900, size=int(rng.integers(2, 12)), p=p)] for _ in range(n_righe)]


def prova_pulizia():
    grezze = ['The list of the names which', 'Eadmundus  prior 12', '', 'Wil-', 'lelmus et Johannes', 'a b cc', 'Latin Library', 'und der Mann', 'x']
    r = ET.pulisci_righe(grezze, ('en', 'de'))
    parole = [[''.join(w) for w in x] for x in r]
    prova('pulizia: tolte le righe inglesi e tedesche, cifre e parole di una lettera', parole == [['eadmundus', 'prior'], ['willelmus', 'et', 'johannes'], ['cc'], ['latin', 'library']], str(parole))
    prova('pulizia: la riga inglese e quella tedesca spariscono', ['the', 'list'] not in parole and ['und', 'der'] not in parole)
    prova('pulizia: parola spezzata a fine riga ricongiunta', ['willelmus', 'et', 'johannes'] in parole)
    prova('pulizia: «Latin Library» tolta solo con il filtro dedicato', ['latin', 'library'] not in [[''.join(w) for w in x] for x in ET.pulisci_righe(grezze, ('latinlibrary',))])
    prova('pulizia: parole di una lettera e cifre tolte', all(len(w) > 1 for x in r for w in x) and ['eadmundus', 'prior'] in parole)


def prova_fonti():
    imp = EF.leggi_impronte()
    prova('fonti: impronte registrate per le cinque fonti scaricate', set(imp) >= set(EF.FONTI), str(sorted(imp)))
    prova('fonti: i file in cache hanno l\'impronta registrata', all(EF.impronta(open(EF.percorso(n), 'rb').read()) == imp[n] for n in EF.FONTI))
    for n, sp in list(ET.TESTI.items()) + list(ET.VARIANTI.items()):
        f = ET.forma(n)
        prova('testo %s: parole %d, righe %d, distinte %d' % (n[:22], f['parole'], f['righe_stampate'], f['parole_distinte']), f['parole'] > 5000 and f['righe_stampate'] > 500)
    f = ET.forma(list(ET.TESTI)[0])
    prova('N1 piu\' piccolo di C1 (come previsto dalla preregistrazione, ~7.000 parole)', 5000 < f['parole'] < 9000)
    prova('lettura B: non per N1, si per C1 A1 G1 U1', [ET.ha_lettura_B(n) for n in ET.TESTI] == [False, True, True, True, True])


def prova_regola():
    s = lambda *x: dict(zip(['a', 'b', 'c', 'd', 'e'], x))   # noqa: E731
    C, N, P, D = 'come il Voynich', 'non come il Voynich', 'pochi dati', 'letture discordi'
    prova('regola: due nella fascia -> esiste un genere', IA.esito(s(C, C, N, N, P)).startswith('esiste un genere'))
    prova('regola: una sola nella fascia, due misurabili -> separa, salvo uno', 'salvo uno' in IA.esito(s(C, N, P, P, P)) and IA.esito(s(C, N, P, P, P)).startswith('il tratto separa'))
    prova('regola: nessuna nella fascia -> separa', IA.esito(s(N, N, N, P, P)) == 'il tratto separa il Voynich anche dagli elenchi')
    prova('regola: meno di due misurabili -> non decidibile', IA.esito(s(C, P, P, P, 'controllo non passato')).startswith('non decidibile'))
    prova('regola: letture discordi contano come misurabili', IA.esito(s(D, N, P, P, P)).startswith('il tratto separa'))


def prova_controlli_inventati():
    """Un elenco inventato (parole indipendenti): la misura lo legge come un sacco; con l'accanto evitato come testo che evita."""
    rr = elenco_inventato()
    lung = SD.lunghezze_sintetiche()
    A = TM.misura_A(rr, lung, 400, 7)
    d1 = A['identica']['d1']
    prova('elenco inventato (sacco): O/E(1) vicino a 1 (%.2f) con %.0f attese' % (d1['v'], d1['E']), A['giudizio']['misurabile'] and 0.8 <= d1['v'] <= 1.25)
    fl = TM.testo_a_caso(rr, 3, senza_ripetere=True)
    rr2 = SD.righe_finte(fl, lung)
    N = TM._misura_righe(rr2, TM.unita_righe(len(rr2)), 400, 9, len(fl), una_modifica=False)
    prova('elenco inventato con l\'accanto evitato: O/E(1) basso (%.2f)' % N['identica']['d1']['v'], N['identica']['d1']['v'] <= 0.6)
    ps = [TM._misura_righe(*IA._righe_finte_di(TM.testo_a_caso(rr, 100 + s)), 1000, 500 + s, 1, una_modifica=False) for s in range(20)]
    v = TM.valuta_pos(ps)
    prova('positivo A su elenco inventato (20 semi, 1.000 ricampionamenti): passa', v['passa'], str({g: round(m, 2) for g, m in v['medie_OE'].items()}))


def prova_lavori_e_colonna():
    nome = list(ET.TESTI)[2]                     # A1: un lavoro intero con la funzione di IA63 (testo vero, ma solo per vedere che il lavoro gira: nessun numero si riporta)
    r = IA.esegui_lavoro(('T', nome, 'A'))
    prova('lavoro T gira (A1, lettura A)', 'errore' not in r and r['ris'] is not None)
    r = IA.esegui_lavoro(('K', nome, 'i'))
    prova('lavoro K forma i gira', 'errore' not in r and r['coppie'] > 20, 'coppie %s' % r.get('coppie'))
    r = IA.esegui_lavoro(('K', nome, 'ii'))
    prova('lavoro K forma ii gira', 'errore' not in r, 'coppie %s' % r.get('coppie'))
    r = IA.esegui_lavoro(('KN', nome, 1))
    prova('lavoro KN (negativo della colonna) gira', 'errore' not in r and len(r['zr']) == 8)
    r = IA.esegui_lavoro(('P', nome, 'A', 1))
    prova('lavoro P gira', 'errore' not in r and r['ris'] is not None)
    r = IA.esegui_lavoro(('N', nome, 'A', 1))
    prova('lavoro N gira', 'errore' not in r and r['ris'] is not None)
    rr = elenco_inventato(600, 5)
    par = [[list(x) for x in rr[i:i + 25]] for i in range(0, len(rr), 25)]
    m = CM.misura(par)
    prova('colonna su righe inventate indipendenti: nessuna casella segnalata', not m['segnalate'], str(m['etichetta']))
    elenco = elenco_inventato(300, 6)
    for i, r in enumerate(elenco):                # un elenco con una colonna: la seconda parola e' sempre la stessa
        if len(r) >= 5:
            r[1] = tuple('xx')
    par = [[list(x) for x in elenco[i:i + 25]] for i in range(0, len(elenco), 25)]
    m = CM.misura(par)
    prova('colonna su righe con la seconda parola fissa: la casella si accende', any('colonna 2' in s for s in m['segnalate']), str(m['segnalate'][:2]))


def prova_lavori_elenco():
    lav = IA.elenco_lavori()
    chiavi = [IA.chiave_lavoro(a) for a in lav]
    prova('elenco lavori: nessun doppione', len(set(chiavi)) == len(chiavi), '%d lavori' % len(lav))
    tipi = {a[0] for a in lav}
    prova('elenco lavori: V, Lg, E46, T, K, KN, P, N presenti', tipi >= {'V', 'Lg', 'E46', 'T', 'K', 'KN', 'P', 'N'}, str(sorted(tipi)))


def main():
    prova_fonti()
    prova_pulizia()
    prova_regola()
    prova_controlli_inventati()
    prova_lavori_elenco()
    prova_lavori_e_colonna()
    print('\n%d prove su %d' % (N_OK, N_TOT), flush=True)
    return 0 if N_OK == N_TOT else 1


if __name__ == '__main__':
    sys.exit(main())
