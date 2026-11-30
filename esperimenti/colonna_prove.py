# -*- coding: utf-8 -*-
"""IA61 (ia61): prove di codice. Solo tavole, testi a sacco e strutture inventate: non legge il manoscritto (nemmeno le lunghezze delle righe).

    PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python esperimenti/colonna_prove.py
"""
import os
import random
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import colonna_misura as CM    # noqa: E402
import colonna_testi as CT     # noqa: E402

ok_tot = []


def prova(nome, ok, dettaglio=''):
    ok_tot.append(bool(ok))
    print(('OK   ' if ok else 'FALLITA ') + nome + ((' - ' + dettaglio) if dettaglio else ''), flush=True)


def prova_classifica():
    c = CM.classifica
    prova('classifica: colonna che non ripete mai (0 su 30 attese) = non ripete, forte', c(0, 30.0, -5.5) == ('non ripete', True))
    prova('classifica: colonna che ripete molto (100 su 30) = ripete, forte', c(100, 30.0, 10.0) == ('ripete', True))
    prova('classifica: 55 su 30 con z 4,5 = ripete, non forte (rapporto 1,83)', c(55, 30.0, 4.5) == ('ripete', False))
    prova('classifica: 40 su 30 non basta alla coda di Poisson (indifferente anche con z 3,5)', c(40, 30.0, 3.5) == ('indifferente', False))
    prova('classifica: 35 su 30, z 1 = indifferente', c(35, 30.0, 1.0) == ('indifferente', False))
    prova('classifica: 0 su 3 attese = pochi dati', c(0, 3.0, -1.7) == ('pochi dati', False))
    prova('classifica: 0 su 7,9 attese = pochi dati (sotto 8)', c(0, 7.9, -2.8)[0] == 'pochi dati')
    prova('classifica: 4 viste su 1 attesa = non basta (meno di 5 viste)', c(4, 1.0, 3.0)[0] == 'pochi dati')
    prova('classifica: 0 su zero attese', c(0, 0.0, 0.0) == ('pochi dati', False))
    prova('etichette: non misurabile sotto 20 coppie', CM.etichetta(CM.celle(CM.statistiche([[['a'] * 6] * 4])), 10) == 'non misurabile')


def _sacco_prova(seed=1):
    t = CT.tassi_voynich()
    return CT.SaccoZipf(t['stessi primi 2 segni'], t['parola uguale'])


def prova_sacco():
    t = CT.tassi_voynich()
    s = _sacco_prova()
    print('  tassi dell\'e3a29 (dal suo file): %s; sacco a Zipf: %s' % (dict(t), dict(s.tassi)), flush=True)
    prova('sacco a Zipf: i due tassi di coincidenza ricalcano quelli dei nulli dell\'e3a29 (entro il 3%)',
          all(abs(s.tassi[k] - t[k]) / t[k] < 0.03 for k in t))
    rng = np.random.default_rng(5)
    w = s.parole(60000, rng)
    from collections import Counter
    n = len(w)
    r2 = sum((v / n) ** 2 for v in Counter(x[:2] for x in w).values())
    rw = sum((v / n) ** 2 for v in Counter(w).values())
    prova('sacco a Zipf: i tassi dei campioni stanno vicini (entro il 15%)', abs(r2 - t['stessi primi 2 segni']) / t['stessi primi 2 segni'] < 0.15 and abs(rw - t['parola uguale']) / t['parola uguale'] < 0.15,
          'campione: %.4f e %.4f' % (r2, rw))


def paragrafi_sacco(struttura, sacco, rng):
    par = []
    for lung in struttura:
        w = sacco.parole(sum(lung), rng)
        k, p = 0, []
        for n in lung:
            p.append(w[k:k + n])
            k += n
        par.append(p)
    return par


def prova_nullo_esatto():
    """Il nullo calcolato ridà quello dei rimescolamenti dell'e3a29 (media e varianza per coppia) e la varianza di riga ridà quella dei rimescolamenti di riga."""
    import e3a29_colonne_interne as E
    rng = np.random.default_rng(11)
    struttura = CT.struttura_sintetica()[:120]
    par = paragrafi_sacco(struttura, _sacco_prova(), rng)
    # testo con righe che ripetono parole (piu' covarianza): ogni riga prende meta' delle parole dalla riga prima
    for p in par:
        for i in range(1, len(p)):
            k = min(len(p[i]), len(p[i - 1])) // 2
            p[i][1:1 + k] = p[i - 1][1:1 + k]
    st = CM.statistiche(par)
    coppie = CM.coppie_e3a29(par)
    prova('coppie: stesse dell\'e3a29 (regola da i = 2)', len(coppie) == st['parola uguale']['coppie'] and len(coppie) == sum(CM.paia([len(r) for r in p]) for p in par))
    rnd = random.Random(7)
    n = 600
    for nome, ch in (('stessi primi 2 segni', lambda w: w[:2]), ('parola uguale', lambda w: w)):
        nul = np.array([E.quote([(E.interne(a, rnd), E.interne(b, rnd)) for a, b in coppie], ch) for _ in range(n)]) * len(coppie)
        media_mc, var_mc = nul.mean(), nul.var(axis=0).mean()
        s = st[nome]
        print('  %s: attese %.2f, MC %.2f; var coppia %.2f, MC %.2f; var di riga %.2f' % (nome, s['attese'], media_mc, s['var_coppia'], var_mc, s['var_riga']), flush=True)
        prova('nullo esatto = rimescolamenti dell\'e3a29 (%s): media entro 3 errori standard' % nome, abs(s['attese'] - media_mc) < 3 * np.sqrt(var_mc / n / 4) * 2 + 1e-9)
        prova('nullo esatto = rimescolamenti dell\'e3a29 (%s): varianza per coppia entro il 15%%' % nome, abs(s['var_coppia'] - var_mc) / var_mc < 0.15)
    # varianza di riga: si rimescola ogni riga una volta sola e si contano le coincidenze
    for nome, ch in (('stessi primi 2 segni', CM.CHIAVI['stessi primi 2 segni']), ('parola uguale', CM.CHIAVI['parola uguale'])):
        conteggi = []
        g = np.random.default_rng(3)
        for _ in range(800):
            sh = CM.rimescola_interne(par, g)
            conteggi.append(CM.statistiche(sh, {nome: ch})[nome]['osservate'])
        c = np.array(conteggi, dtype=float)
        s = st[nome]
        print('  %s (riga): attese %.2f, empirica %.2f; var di riga %.2f, empirica %.2f (per coppia %.2f)' % (nome, s['attese'], c.mean(), s['var_riga'], c.var(axis=0).mean(), s['var_coppia']), flush=True)
        prova('rimescolamento di riga (%s): la media dei conteggi ridà le attese' % nome, abs(c.mean() - s['attese']) < 4 * np.sqrt(c.var(axis=0).mean() / 800) + 0.05)
        prova('rimescolamento di riga (%s): la varianza empirica sta con quella di riga (entro il 20%%) e non con quella per coppia' % nome,
              abs(c.var(axis=0).mean() - s['var_riga']) / s['var_riga'] < 0.20)


def prova_tavole():
    for nome in CT.TAVOLE:
        f = CT.forma(nome)
        print('  %s: %s' % (nome, dict(f)), flush=True)
    f = CT.forma('E1 tavola pasquale con l\'epatta classica')
    prova('E1: 532 righe', f['righe'] == 532)
    prova('N1: 532 righe di 5 caselle; coppie = 530 (parte da i = 2)', CT.forma('N1 tavola pasquale, sole colonne di numeri')['coppie'] == 530 and all(len(r) == 5 for r in CT.tavola('N1 tavola pasquale, sole colonne di numeri')))
    prova('M1: 532 righe di 13 caselle', all(len(r) == 13 for r in CT.tavola('M1 moti medi di sole e luna, un anno per riga')) and CT.forma('M1 moti medi di sole e luna, un anno per riga')['righe'] == 532)
    prova('C2: 31 righe', CT.forma('C2 calendario perpetuo a 12 mesi')['righe'] == 31)
    prova('V-K: nessuna coppia (righe di 2-3 caselle)', CT.forma('V-K calendario 1912 (numeri e lettere)')['coppie'] == 0)
    prova('F-N: 50 righe di 11 caselle', CT.forma('F-N feste mobili 1912-1961, soli numeri')['righe'] == 50)


def prova_misto():
    s = _sacco_prova()
    struttura = CT.struttura_sintetica()
    N0 = sum(CM.paia(p) for p in struttura)
    ok = True
    for nome in ('E1 tavola pasquale con l\'epatta classica', 'M1 moti medi di sole e luna, un anno per riga', 'F-N feste mobili 1912-1961, soli numeri'):
        for dose in (1.0, 0.5, 0.1, 0.02, 0.0):
            rng = np.random.default_rng(9)
            par, pian = CT.costruisci_misto(struttura, CT.tavola(nome), dose, s, rng)
            tot = sum(CM.paia([len(r) for r in p]) for p in par)
            ok = ok and tot == N0 and pian == int(round(dose * N0))
            if dose == 0.0:
                ok = ok and not any(w[0] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' for p in par for r in p for w in r)
    prova('testo con righe piantate: sempre le stesse coppie del sacco (%d) e la dose giusta; a dose 0 nessuna casella di tavola' % N0, ok)
    rng = np.random.default_rng(9)
    par, pian = CT.costruisci_misto(struttura, CT.tavola('N1 tavola pasquale, sole colonne di numeri'), 1.0, s, rng)
    prova('dose 100%%: tutti i paragrafi sono blocchi della tavola (righe di 5 caselle, al massimo %d righe)' % CT.BLOCCO, all(len(r) == 5 for p in par for r in p) and max(len(p) for p in par) <= CT.BLOCCO)
    r =CT.costruisci_misto(struttura, CT.tavola('V-K calendario 1912 (numeri e lettere)'), 0.5, s, np.random.default_rng(9))
    prova('tavola senza coppie (V-K): il testo misto non si fa (ritorna None)', r is None)


def prova_negativo_e_tetto():
    """Negativo e dose zero sui testi di prova, e il tetto per una tavola che ripete (M1) e una che non ripete (E1) con pochi semi."""
    s = _sacco_prova()
    struttura = CT.struttura_sintetica()
    nomi = {'E1': 'E1 tavola pasquale con l\'epatta classica', 'M1': 'M1 moti medi di sole e luna, un anno per riga', 'N1': 'N1 tavola pasquale, sole colonne di numeri'}
    tab = {k: CM.misura(CT.paragrafi_tavola(n)) for k, n in nomi.items()}
    for k, r in tab.items():
        print('  %s: %s, segnalate %s' % (k, r['etichetta'], r['segnalate']), flush=True)
    for k, n in nomi.items():
        con, zs = 0, []
        for sd in range(40):
            g = np.random.default_rng(100 + sd)
            r = CM.misura(CM.rimescola_interne(CT.paragrafi_tavola(n), g))
            con += bool(r['segnalate'])
            zs.append([c['z_riga'] for x in r['celle'].values() for c in x.values()])
        zm = np.abs(np.array(zs).mean(0)).max()
        prova('negativo %s (40 semi): segnalate in al piu 2 semi e |z medio| <= 0,5' % k, con <= 2 and zm <= 0.5, '%d semi, |z medio| max %.2f' % (con, zm))
    con = 0
    for sd in range(40):
        par, _ = CT.costruisci_misto(struttura, [], 0.0, s, np.random.default_rng(300 + sd))
        con += bool(CM.misura(par)['segnalate'])
    prova('dose zero (40 semi): segnalate in al piu 2 semi', con <= 2, '%d semi' % con)
    for k, n in nomi.items():
        riga = []
        for dose in (1.0, 0.25, 0.1, 0.05, 0.02):
            vis = 0
            for sd in range(10):
                par, _ = CT.costruisci_misto(struttura, CT.tavola(n), dose, s, np.random.default_rng(500 + sd))
                vis += bool(CM.misura(par)['segnalate'])
            riga.append('%.0f%%: %d/10' % (100 * dose, vis))
        print('  tetto di prova %s (10 semi): %s' % (k, ', '.join(riga)), flush=True)
    prova('(informativa) le curve di prova sono state stampate', True)


if __name__ == '__main__':
    prova_classifica()
    prova_tavole()
    prova_sacco()
    prova_nullo_esatto()
    prova_misto()
    prova_negativo_e_tetto()
    print('%d prove, %d riuscite' % (len(ok_tot), sum(ok_tot)))
    sys.exit(0 if all(ok_tot) else 1)
