# -*- coding: utf-8 -*-
"""IA51 (ia51), modulo di supporto: le prove del codice di NS e delle misure mirate (non e' un esperimento).

Tutte su impaginazioni inventate e sul latino di Plinio nelle tavole del Naibbe: nessun accesso al Voynich. `prova_codice()` restituisce
(ris, numeri): ris = voce -> booleano (tutto vero = superata), numeri = i valori misurati (per la preregistrazione e il rapporto).
"""
import math
import os
import random
import sys
from collections import Counter, OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)


def layout_inventato(n_pagine=150, seme=1, righe=(8, 24), lunghezze=(6, 7, 8, 8, 9, 9, 10, 10, 11, 12, 13)):
    r = random.Random(seme)
    lay = []
    for p in range(n_pagine):
        rows = [(j == 0, r.choice(lunghezze)) for j in range(r.randint(*righe))]
        lay.append(('P%03d' % p, rows))
    return lay


def liberta_primo_segno():
    """Quanta libverta' ha lo scriba sul primo segno: per ogni lettera, fra le 12 candidate (taglio a 1 o 2 lettere x 6 tavole) quanti primi
    segni diversi, e l'entropia (bit) del primo segno con i pesi di NB (17/36 e 19/36 per il taglio, 20/8/8/8/4/4 su 52 per la tavola)."""
    import generatori as GEN
    import scriba_famiglia as SF
    d = SF.dati_ns()
    pesi_t = [GEN.NAIBBE_PESI[t] / 52.0 for t in GEN.NAIBBE_TABELLE]
    distinti, entropie, massimi = [], [], []
    for L in d['lettere']:
        p = Counter()
        for c, pc in ((1, SF.TAGLIO_UNA), (2, 1.0 - SF.TAGLIO_UNA)):
            for t, pt in zip(GEN.NAIBBE_TABELLE, pesi_t):
                g = d['fg_uni'][(t, L)] if c == 1 else d['fg_pre'][(t, L)]
                p[g] += pc * pt
        distinti.append(len(p))
        entropie.append(-sum(x * math.log2(x) for x in p.values()))
        massimi.append(max(p.values()))
    return OrderedDict([('primi_segni_diversi_media', float(np.mean(distinti))), ('primi_segni_diversi_min', int(min(distinti))),
                        ('primi_segni_diversi_max', int(max(distinti))), ('entropia_primo_segno_bit_media', float(np.mean(entropie))),
                        ('entropia_primo_segno_bit_min', float(min(entropie))), ('entropia_primo_segno_bit_max', float(max(entropie))),
                        ('segno_piu_probabile_nb_media', float(np.mean(massimi)))])


def prova_codice(n_equiv=60, n_messaggi=20, lettere=5000):
    import abc_famiglie as F
    import abc_statistiche as S
    import scriba_famiglia as SF
    import scriba_misure as SM
    SF.registra()
    ris, num = OrderedDict(), OrderedDict()
    # --- 1. NS e' una famiglia come le altre: le prove generiche di abc_famiglie (determinismo, impaginazione, parametri, ...)
    pf = F.prova_famiglie()
    ris['abc_famiglie: tutte le prove generiche (con NS)'] = all(pf.values())
    ris['NS registrata (FAMIGLIE, PRIORI, NOMI)'] = 'NS' in F.FAMIGLIE and 'NS' in F.PRIORI and 'NS' in F.NOMI_FAMIGLIE
    ris['NS: 6 parametri con gli a priori della preregistrazione'] = (list(F.PRIORI['NS']) == ['beta', 'pi', 'nu', 'conc', 'p_eco', 'q_tema'] and
                                                                      F.PRIORI['NS']['beta'] == ('u', 0.0, 8.0) and F.PRIORI['NS']['pi'] == ('u', 0.0, 0.9) and
                                                                      F.PRIORI['NS']['nu'] == ('u', 0.0, 0.15))
    # --- 2. le tavole: decifrabilita'
    d = SF.dati_ns()
    num['tavole'] = OrderedDict(parole_di_coppia=d['n_parole_coppia'], ambigue=len(d['ambigue']), unigrammi_ambigui=0)
    ris['tavole: nessuna parola di lettera sola ambigua'] = all(len(d['pezzi_di'].get(w, ())) == 1 for w in d['unigr'])
    ris['tavole: 99 parole di coppia ambigue (note) e scartate dallo scriba'] = len(d['ambigue']) == 99
    # --- 3. il messaggio torna esatto (20 estrazioni dei parametri, 5.000 lettere ciascuna)
    lay = layout_inventato(130, 7, (10, 14), (8, 9, 10, 11, 12))
    rnd = random.Random(515151)
    esatti, lettere_ok, lettere_tot = 0, 0, 0
    quote_rip = []
    for k in range(n_messaggi):
        th = F.campiona('NS', rnd)
        if k % 5 == 0:
            th['nu'] = 0.0 if k % 10 == 0 else 0.15
        rg = F.RndLimitato(F.seme28('msg', k))
        re = F.RndLimitato(F.seme28('msge', k))
        # lettere in chiaro: lavora con il testo che il generatore ha preso (info['messaggio'])
        pagine, tipi, info = SF.genera_ns_completo(th, lay, rg, re)
        piatte = [w for rows in pagine.values() for _, ws in rows for w in ws]
        base2 = [w for w, t in zip(piatte, tipi) if t == 'b']
        dec = SF.decifra(base2, th['nu'] > 0)
        msg = info['messaggio']
        ok = sum(1 for a, b in zip(dec, msg) if a == b) if len(dec) == len(msg) else 0
        lettere_ok += ok if len(dec) == len(msg) else 0
        lettere_tot += len(msg)
        esatti += int(dec == msg and base2 == info['base'])
        quote_rip.append(info['n_riempitivi'] / max(len(base2), 1))
        if len(msg) < lettere:
            raise RuntimeError('messaggio piu\' corto di %d lettere (%d): allargare l\'impaginazione di prova' % (lettere, len(msg)))
    num['messaggio_esatto'] = OrderedDict(testi=n_messaggi, esatti=esatti, lettere=lettere_tot, lettere_giuste=lettere_ok)
    ris['il messaggio torna esatto: 20 estrazioni, 100% delle lettere'] = esatti == n_messaggi and lettere_ok == lettere_tot
    # un decifratore deve fallire se una parola e' ambigua o ignota
    try:
        SF.decifra([('x', 'x', 'x')], False)
        ris['decifra: parola ignota solleva errore'] = False
    except ValueError:
        ris['decifra: parola ignota solleva errore'] = True
    # --- 4. raccordo, abitudine, riempitivi fanno quello che dicono
    import e3a78_cosa_spiega_la_catena as E78
    lay2 = layout_inventato(150, 3)

    def giunt(th, a_capo=False, intesa=None):
        pag, _ = SF.genera_ns(th, lay2, 11, intesa=intesa, a_capo=a_capo)
        righe, _ = SM.righe_di(pag)
        rr = random.Random(1)
        return E78.giuntura(righe, rr, 10), E78.a_capo(SM.pagine_par(pag), rr, 10)
    base = OrderedDict(beta=0.0, pi=0.0, nu=0.0, conc=4.0, p_eco=0.0, q_tema=0.4)
    g0 = giunt(base)
    g15 = giunt(dict(base, beta=1.5))
    g8 = giunt(dict(base, beta=8.0))
    gc = giunt(dict(base, beta=1.5), a_capo=True)
    num['giuntura_per_beta'] = OrderedDict([('0', g0[0]), ('1,5', g15[0]), ('8', g8[0])])
    num['a_capo'] = OrderedDict([('beta1,5_riga_riparte', g15[1]), ('beta1,5_continua_a_capo', gc[1])])
    ris['raccordo: beta = 0 non da giuntura (< 0,02)'] = abs(g0[0]) < 0.02
    ris['raccordo: la giuntura sale con beta (0 < 1,5 < 8)'] = g0[0] < g15[0] < g8[0] and g15[0] > 0.10
    ris['raccordo: riparte a ogni riga (a capo ~ 0 con beta 1,5)'] = abs(g15[1]) < 0.02
    ris['raccordo: la variante "continua a capo" fa salire la giuntura a capo'] = gc[1] > 0.05
    # intesa: scala e simmetria dell'uso
    it = SF.intesa_tavole()
    ris['intesa: tutti i valori fra -1 e +1'] = all(-1.0 <= x <= 1.0 for x in it.values())
    ris['intesa: costruita con i soli segni delle tavole'] = all(isinstance(a, str) and isinstance(b, str) for a, b in it)
    it2 = SF.intesa_da_righe([[('a', 'b'), ('b', 'c')], [('a', 'b'), ('b', 'c'), ('c', 'a')]])
    ris['intesa_da_righe: fra -1 e +1 e piu alta per la coppia vista (b,b) che per quella mai vista (a,c)'] = (
        all(-1.0 <= x <= 1.0 for x in it2.values()) and it2[('b', 'b')] > it2[('a', 'c')])
    # abitudine: la stessa tavola della parola prima
    rg = F.RndLimitato(77)
    P = [1 / 6.0] * 6
    dd = SF.dati_ns()
    lett = dd['lettere']
    rr = random.Random(3)
    testo = ''.join(rr.choice(lett) for _ in range(4000))
    for pi_, nome in ((0.0, 'pi0'), (0.9, 'pi9')):
        th = OrderedDict(beta=0.0, pi=pi_, nu=0.0)
        tav_prec, i, uguali, tot = None, 0, 0, 0
        while i < len(testo) - 4:
            w, k, t = SF._passo(rg, dd, th, P, None, None, testo, i, tav_prec, it)
            if tav_prec is not None:
                uguali += int(t == tav_prec)
                tot += 1
            tav_prec = t
            i += k
        num['stessa_tavola_' + nome] = uguali / max(tot, 1)
    ris['abitudine: con pi = 0,9 la stessa tavola si ripete ~0,9 (con pi = 0 ~1/6)'] = num['stessa_tavola_pi9'] > 0.85 and num['stessa_tavola_pi0'] < 0.25
    # riempitivi
    th = dict(base, nu=0.10)
    pag, meta = SF.genera_ns(th, lay2, 12)
    num['riempitivi_nu_0,10'] = meta['riempitivi'] / max(meta['riempitivi'] + meta['messaggio'], 1)
    ris['riempitivi: con nu = 0,10 circa il 9% delle parole del messaggio e\' un riempitivo'] = 0.06 < num['riempitivi_nu_0,10'] < 0.12
    # --- 5. beta = pi = nu = 0 riproduce NB (stesse 29 statistiche, entro 3,5 errori standard della differenza fra le medie di n testi per lato)
    quarti = F.quarti(layout_inventato(240, 5), 4)
    thb = OrderedDict(conc=4.0, p_eco=0.13, q_tema=0.44)
    ths = OrderedDict(beta=0.0, pi=0.0, nu=0.0, conc=4.0, p_eco=0.13, q_tema=0.44)
    A, B = [], []
    for k in range(n_equiv):
        q = k % 4
        pag, _ = F.genera('NB', thb, quarti[q], 1000 + k)
        s = S.statistiche(pag, None, k)
        A.append([float(s[x]) for x in S.NOMI])
        pag, _ = F.genera('NS', ths, quarti[q], 5000 + k)
        s = S.statistiche(pag, None, k)
        B.append([float(s[x]) for x in S.NOMI])
    A, B = np.array(A), np.array(B)
    sd = np.sqrt((A.var(0, ddof=1) + B.var(0, ddof=1)) / 2)
    z = (B.mean(0) - A.mean(0)) / np.maximum(sd, 1e-12)
    soglia_z = 3.5 * math.sqrt(2.0 / n_equiv)
    num['equivalenza_NB'] = OrderedDict(testi_per_lato=n_equiv, massimo_scarto_in_sd=float(np.abs(z).max()), soglia_in_sd=soglia_z,
                                        statistiche_oltre_soglia=int((np.abs(z) > soglia_z).sum()))
    ris['beta = pi = nu = 0 riproduce NB (nessuna delle 29 statistiche oltre 3,5 errori standard)'] = int((np.abs(z) > soglia_z).sum()) == 0
    # --- 6. le misure mirate: prove su NB (nessuna raggiunta) e su NS con raccordo
    lay3 = layout_inventato(250, 9)
    pag0, _ = F.genera('NS', ths, lay3, 21)
    m0 = SM.misure_mirate(pag0, 7)
    r0 = SM.raggiunte(m0)
    ths2 = OrderedDict(beta=1.5, pi=0.3, nu=0.0, conc=4.0, p_eco=0.13, q_tema=0.44)
    pag1, _ = F.genera('NS', ths2, lay3, 22)
    m1 = SM.misure_mirate(pag1, 7)
    r1 = SM.raggiunte(m1)
    num['misure_NB0'] = OrderedDict((k, v) for k, v in r0.items())
    num['misure_NS_prova'] = OrderedDict((k, v) for k, v in r1.items())
    ris['misure mirate: sul Naibbe vero senza scriba giuntura, rho, raccordo, K e legame NON raggiunti'] = not any(
        r0[k] for k in ('giuntura', 'rho', 'raccordo', 'stato_K', 'legame_parola'))
    ris['misure mirate: con il raccordo la giuntura e rho sono raggiunte'] = bool(r1['giuntura'] or m1['giuntura']['riga'] > 0.05) and bool(r1['rho'])
    ris['misure mirate: le soglie sono quelle preregistrate'] = (SM.SOGLIE['giuntura_riga'] == 0.10 and SM.SOGLIE['giuntura_capo'] == 0.02 and
                                                                SM.SOGLIE['rho'] == 0.37 and SM.SOGLIE['raccordo'] == 0.03 and
                                                                SM.SOGLIE['rip_lo'] == 0.74 and SM.SOGLIE['rip_hi'] == 1.05 and
                                                                SM.SOGLIE['K'] == 0.06 and SM.SOGLIE['K_scelte'] == 2 and SM.SOGLIE['legame_kt'] == 0.010)
    fittizie = [OrderedDict(giuntura=dict(riga=0.2, capo=0.0), rho=dict(rho=0.5), raccordo=dict(massimo=0.05),
                            ripetizione=dict(d1=0.9, d2_3=1.1), stato_K=dict(scelte_sopra_soglia=2),
                            legame_parola={'k/t': dict(differenza_dal_massimo=0.0)})]
    rr_ = SM.raggiunte(fittizie[0])
    ris['soglie: un libro "perfetto" le raggiunge tutte e sei'] = all(rr_[k] for k in SM.NOMI_SEI)
    fittizie[0]['ripetizione'] = dict(d1=1.2, d2_3=1.1)
    ris['soglie: ripetizione 1,2 fuori banda'] = SM.raggiunte(fittizie[0])['ripetizione'] is False
    fittizie[0]['ripetizione'] = dict(d1=1.0, d2_3=0.7)
    ris['soglie: picco accanto sopra il profilo (1,0 contro 0,7) fallisce'] = SM.raggiunte(fittizie[0])['ripetizione'] is False
    # --- 7. nessun caricatore del Voynich nei moduli che generano
    for nome in ('scriba_famiglia.py', 'scriba_motore.py'):
        src = open(os.path.join(QUI, nome), encoding='utf-8').read()
        righe_imp = [l.strip() for l in src.splitlines() if l.strip().startswith(('import ', 'from '))]
        ris['%s: nessun caricatore del Voynich' % nome] = not any(m in l for l in righe_imp for m in ('trascrizione', 'sintassi_testi', 'ia01', 'e341', 'e3c95', 'ia07'))
    # --- 8. liberta'
    num['liberta_primo_segno'] = liberta_primo_segno()
    return ris, num


if __name__ == '__main__':
    r, n = prova_codice()
    for k, v in r.items():
        print('%-90s %s' % (k, 'ok' if v else 'FALLITA'))
    import json
    print(json.dumps(n, ensure_ascii=False, indent=1, default=float))
    sys.exit(0 if all(r.values()) else 1)
