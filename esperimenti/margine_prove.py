# -*- coding: utf-8 -*-
"""IA48: prove del codice (unita'), SOLO su testi finti: la lettura del manoscritto e' bloccata a livello di programma.

    PYTHONHASHSEED=0 dati/cache/.venv_lm/Scripts/python esperimenti/margine_prove.py
"""
import os, sys, traceback
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import trascrizione


def _vietato(*a, **k):
    raise RuntimeError('prove: il manoscritto non si legge')


trascrizione.leggi = _vietato   # nessuna prova puo' toccare le trascrizioni

import margine_dati as MD, margine_arco as MA, margine_k as MK, margine_mondi as MM       # noqa: E402
import e84_sequenza_inizi as e84                                                          # noqa: E402
import ia48_margine_arco as IA                                                            # noqa: E402


def riga(pag, num, ws, ini=False, sez='H', lin='A', mano='1'):
    return trascrizione.Riga(pag, num, 'P0', sez, lin, mano, '1', ini, False, ws, ' '.join(ws))


def par(pag, righe, sez='H', lin='A', mano='1'):
    """Paragrafo a mano: righe = lista di liste di stringhe."""
    return [riga(pag, i + 1, ws, i == 0, sez, lin, mano) for i, ws in enumerate(righe)]


def prova_classi():
    c = MD.classe_famiglia
    cl = lambda w: MD.CLASSI[c(MD.parola(w))] if c(MD.parola(w)) >= 0 else None
    assert cl('qokeedy') == 'qo' and cl('okeey') == 'o' and cl('yteedy') == 'y'
    assert cl('daiin') == 'D' and cl('rar') == 'D' and cl('sal') == 'D'
    assert cl('chedy') == 'B' and cl('shol') == 'B' and cl('ckhy') == 'B' and cl('cthy') == 'B' and cl('cphy') == 'B'
    assert cl('kedy') == 'G' and cl('tedy') == 'G' and cl('pchedy') == 'G' and cl('fchy') == 'G'
    assert cl('aiin') == 'a' and cl('lkaiin') == 'l' and cl('ey') == 'altro' and cl('naiin') == 'altro'
    assert MD.parola('ke?dy') == MD.SPORCA and c(MD.SPORCA) == -1 and c(None) == -1
    assert MD.parola('chol') == ('ch', 'o', 'l') and MD.parola('qokeedy')[:3] == ('q', 'o', 'k')


def prova_corpus():
    righe = par('f1r', [['pchedy', 'a'], ['qokeey', 'b'], ['okedy', 'c'], ['chol', 'd'], ['dar', 'e']]) + par('f1r', [['kol'], ['qot', 'x'], ['', ]][:2])
    righe += [riga('f1r', 99, [], False)]                      # riga vuota: si salta
    righe += par('f2r', [['pa'], ['ok'], ['ol']], sez='B', lin='B', mano='2')
    cs = MD.corpus(righe)
    assert [len(p.righe) for p in cs] == [5, 2, 3], [len(p.righe) for p in cs]
    assert cs[0].sezione == 'H' and cs[2].lingua == 'B' and cs[2].mano == '2'
    meta = {'f1r': ('T', 'A', '9')}
    ci = MD.corpus(righe, meta)
    assert ci[0].sezione == 'T' and ci[0].mano == '9' and ci[2].sezione == '?' and ci[2].mano == '?'
    # parola sporca all'inizio: classe -1 ma la riga resta
    cx = MD.corpus(par('f3r', [['pa'], ['q?x', 'a'], ['chol'], ['kol'], ['dal']]))
    u = MA.unita(cx)
    assert list(u.cls) == [-1, MD.INDICE['B'], MD.INDICE['G'], MD.INDICE['D']]
    assert list(zip(u.ia, u.ib)) == [(1, 2), (2, 3)], list(zip(u.ia, u.ib))


def prova_celle():
    righe = []
    for k, n in enumerate((3, 4, 6, 5)):   # il primo paragrafo (3 righe) non entra nell'unita'
        righe += par('f%dr' % (k + 1), [['pa'] + ['x'] * 2] + [['chol', 'a'] for _ in range(n - 1)], sez=('H', 'H', 'S', 'H')[k])
    u = MA.unita(MD.corpus(righe))
    # paragrafi da 4, 6, 5 righe -> righe 2.. : 3 + 5 + 4 = 12
    assert u.n == 12 and set(u.par) == {1, 2, 3}
    # paragrafo di 4 righe: j = 2,3,4 -> (d,e) = (2,2) (3,1) (4,0)
    assert [(a, b) for a, b in zip(u.d[:3], u.e[:3])] == [(2, 2), (3, 1), (4, 0)]
    # paragrafo di 6: j = 2..6 -> d 2,3,4,4,4 ; e 2,2,2,1,0
    assert list(u.d[3:8]) == [2, 3, 4, 4, 4] and list(u.e[3:8]) == [2, 2, 2, 1, 0]
    # (d, e) = (4, 1) nel paragrafo 2 (sezione S, riga 5) e nel 3 (sezione H, riga 4): stessa cella larga, celle diverse per la sezione
    a, b = (u.par == 2) & (u.j == 5), (u.par == 3) & (u.j == 4)
    assert u.larga[a][0] == u.larga[b][0] and u.cella[a][0] != u.cella[b][0]
    c = MA.conteggi_celle(u)
    assert c['righe_valide'] == 12 and c['paragrafi'] == 3 and c['coppie'] == 9


def prova_stat_come_e84():
    rng = np.random.default_rng(3)
    K = 9
    a = rng.integers(0, K, 700)
    b = np.where(rng.random(700) < 0.3, (a + 1) % K, rng.integers(0, K, 700))
    cc = list(zip(a.tolist(), b.tolist()))
    v = e84.statistiche(cc)
    mi, bow, st = MA.stat(np.concatenate([a, b]), np.arange(700), np.arange(700, 1400), K)
    assert abs(mi - v['fuori']) < 1e-9 and abs(bow - v['bowker']) < 1e-9 and abs(st - v['stessa']) < 1e-12, (mi, v)


def prova_permuta():
    rng = np.random.default_rng(1)
    cls = rng.integers(-1, 5, 400)
    gruppo = rng.integers(0, 12, 400)
    prep = MA.prepara_perm(cls, gruppo)
    for _ in range(5):
        n = MA.permuta(cls, prep, rng)
        assert (n[cls < 0] == -1).all()
        for g in range(12):
            m = (gruppo == g) & (cls >= 0)
            assert sorted(cls[m]) == sorted(n[m])
    # davvero rimescola (non e' l'identita')
    assert (MA.permuta(cls, prep, rng) != cls).any()


def prova_modello_a():
    pars = MM.corpus_finto(7)
    u = MA.unita(pars)
    m = MA.adatta(u)
    assert abs(m.S_attesa - m.S_vista) < 1e-6          # la stima di a riproduce le coppie uguali viste
    rng = np.random.default_rng(2)
    quote = []
    for a_vera in (0.0, 0.5, 1.0):
        col = MA.genera(u, m, 40, rng, a=a_vera)
        quote.append(np.mean([(c[u.ia] == c[u.ib]).mean() for c in col]))
    atteso0 = float((m.P[u.cella[u.ia]] * m.P[u.cella[u.ib]]).sum(1).mean())    # senza ripesca: la classe sopra e' ~ la distribuzione della sua cella
    assert abs(quote[0] - atteso0) < 0.01 and quote[0] > quote[1] > quote[2], (quote, atteso0)
    # la catena e' a senso unico: z dell'asimmetria alta con il nullo arco, e quasi nulla senza catena
    c0 = MA.genera(u, m, 1, rng)[0]
    c1 = MA.genera(u, m, 1, rng, gamma=0.2)[0]
    z0 = MA.misura_colonna(u, c0, 300, rng, casi=('arco',))['arco']['z_asimmetria']
    z1 = MA.misura_colonna(u, c1, 300, rng, casi=('arco',))['arco']['z_asimmetria']
    assert abs(z0) < 4 and z1 > 8, (z0, z1)


def prova_arco_senza_catena_e_con():
    """Un testo con arco ed evitamento ma senza catena: con il nullo vecchio l'asimmetria sale, con il nullo arco no; con la catena resta."""
    ra = MA.misura(MA.unita(MM.corpus_finto(11, forza=2.5)), 300, np.random.default_rng(1))
    rc = MA.misura(MA.unita(MM.corpus_finto(11, catena=0.15)), 300, np.random.default_rng(1))
    assert ra['vecchio']['asimmetria']['z'] > 10 and abs(ra['arco']['asimmetria']['z']) < 3, ra['arco']['asimmetria']
    assert rc['arco']['asimmetria']['z'] > 8, rc['arco']['asimmetria']


def prova_quote():
    righe = []
    for k in range(40):      # paragrafi da 5 righe: la 2a comincia con o, la 3a e la 4a con qo, l'ultima con ch
        righe += par('f%dr' % k, [['pa'], ['okol', 'x'], ['qokol', 'x'], ['qokol', 'x'], ['chol', 'x']] if False else [['pa'], ['okol', 'x'], ['qokol', 'x'], ['qokol', 'x'], ['chol', 'x'], ['chol', 'x']][:5])
    u = MA.unita(MD.corpus(righe))
    q = MA.quote_per_cella(u, np.random.default_rng(0), boot=200)
    g = q['gruppi']
    assert g['seconda riga']['o']['valore'] == 1.0 and g['ultima (dalla 3a)']['ch']['valore'] == 1.0
    assert g['penultima (dalla 3a)']['qo']['valore'] == 1.0 and g['prima ancora (dalla 3a)']['qo']['valore'] == 1.0
    assert q['differenze']['ultima (dalla 3a) - prima ancora, quota qo']['valore'] == -1.0


def prova_gettoni():
    rr = []
    # due paragrafi da 4 righe; prime parole: qo+gallows, o+gallows, qo+gallows, qo+gallows
    ps = [['pa', 'x'], ['qokeey', 'ol', 'qotol', 'ar'], ['okeey', 'qokar', 'aiin', 'ol'], ['qoteey', 'okal', 'chol', 'oky']]
    rr += par('f1r', ps + [['qopcheedy', 'ar']] , mano='1')
    rr += par('f2r', [['pa', 'x']] + ps[1:], mano='2')
    g = MK.gettoni(MD.corpus(rr))
    conti = g.coppie['conti']
    # ci sono: tokens con qo/o + gallows. Prime parole: righe 2,3,4 (+5) del primo paragrafo (tutte qo/o+gall) -> coppie (2,3), (3,4), (4,5)
    # (stessa parola coperta e' esclusa: qokeey/okeey hanno la stessa parola coperta -> escluse)
    grezze = conti[MK.GRUPPI[0]]['coppie_grezze']
    assert grezze >= 5, conti
    assert conti[MK.GRUPPI[0]]['coppie_efficaci'] < grezze
    # tutti i gettoni hanno valore 0/1 e parola coperta che comincia per Q
    assert set(g.v) <= {0, 1} and all(t[7][0] == 'Q' for t in g.tok)
    # un paragrafo di 3 righe non da' coppie
    g3 = MK.gettoni(MD.corpus(par('f9r', ps[:3])))
    assert len(g3.coppie['a']) == 0


def prova_k_segno():
    pars = MM.corpus_finto(5, n_pagine=300)
    g = MK.gettoni(pars)
    p0 = MK.attesa(g)
    rng = np.random.default_rng(4)
    r0 = MK.misura(MK.mondo(g, rng, p0), rng, 30, 400)
    ra = MK.misura(MK.mondo(g, rng, p0, 0.4, 'alterna'), rng, 30, 400)
    rp = MK.misura(MK.mondo(g, rng, p0, 0.4, 'ripete'), rng, 30, 400)
    k = lambda r: r[MK.GRUPPI[0]]['K_corretto']
    assert abs(k(r0)) < 0.15 and k(ra) < -0.15 and k(rp) > 0.15, (k(r0), k(ra), k(rp))
    assert ra['esito'].startswith('alterna') and not r0['esito'].startswith('alterna') and not rp['esito'].startswith('alterna')
    # dentro la riga lo stato breve non e' stato piantato: K vicino a zero in tutti e tre i mondi
    assert abs(r0[MK.GRUPPI[4]]['K_corretto']) < 0.2


def prova_esiti():
    def rB(kp, icp, ks, ics, ki, np_=150, ns=50):
        r = OrderedDict()
        r[MK.GRUPPI[0]] = dict(K_corretto=kp, IC95=icp, coppie_efficaci=np_)
        r[MK.GRUPPI[1]] = dict(K_corretto=ks, IC95=ics, coppie_efficaci=ns)
        r[MK.GRUPPI[2]] = dict(K_corretto=ki, IC95=[ki - 0.1, ki + 0.1], coppie_efficaci=100)
        return r
    assert MK.esito(rB(-0.2, [-0.35, -0.05], 0.0, [-0.2, 0.2], 0.05)) == 'alterna sul margine'
    assert MK.esito(rB(-0.2, [-0.35, -0.05], -0.1, [-0.2, 0.1], 0.05)) == 'alterna sul margine'     # seconde parole non chiaramente sotto
    assert MK.esito(rB(-0.2, [-0.35, -0.05], -0.2, [-0.3, -0.1], 0.05)).startswith('incerto')        # alternano anche le seconde
    assert MK.esito(rB(-0.2, [-0.35, 0.05], 0.0, [-0.2, 0.2], 0.05)).startswith('come il resto')
    assert MK.esito(rB(0.1, [0.0, 0.2], 0.0, [-0.2, 0.2], 0.4)).startswith('incerto')
    assert MK.esito(rB(-0.2, [-0.35, -0.05], 0.0, [-0.2, 0.2], 0.05, np_=60)).startswith('poche coppie')
    assert 'poco potente' in MK.esito(rB(-0.2, [-0.35, -0.05], 0.0, [-0.2, 0.2], 0.05, ns=10))

    def rA(zv_s, zv_a, za_s, za_a):
        f = lambda s, a: dict(struttura=dict(z=s), asimmetria=dict(z=a))
        return dict(famiglie=dict(vecchio=f(zv_s, zv_a), arco=f(za_s, za_a)))
    es = lambda r1, r2, soglia=3.0: IA.esito_A(OrderedDict([('ZL', r1), ('IT', r2)]), soglia)[0]
    assert es(rA(12, 11, 1, 0.5), rA(10, 9, -2, 1.5)) == "era l'arco"
    assert es(rA(12, 11, 9, 8), rA(10, 9, 7, 6)) == 'sequenza vera'
    assert es(rA(12, 11, 1, 0.5), rA(10, 9, 7, 6)) == 'incerto'
    assert es(rA(12, 11, 1, 3.5), rA(10, 9, 1, 0.1)) == 'incerto'          # asimmetria fra 3 e 4: ne' arco ne' sequenza
    assert es(rA(12, 11, 3.5, 0.5), rA(10, 9, 1, 0.1)) == 'incerto'        # struttura sopra 3
    assert es(rA(12, 11, 3.5, 0.5), rA(10, 9, 1, 0.1), soglia=4.0) == "era l'arco"
    assert es(rA(1, 2, 0, 0), rA(1, 2, 0, 0)).startswith('metro non ritrovato')


def prova_determinismo():
    pars = MM.corpus_finto(3)
    u = MA.unita(pars)
    r1 = MA.misura(u, 100, np.random.default_rng(5))
    r2 = MA.misura(MA.unita(MM.corpus_finto(3)), 100, np.random.default_rng(5))
    assert r1 == r2
    g = MK.gettoni(pars)
    b1 = MK.misura(g, np.random.default_rng(6), 10, 100)
    b2 = MK.misura(MK.gettoni(MM.corpus_finto(3)), np.random.default_rng(6), 10, 100)
    assert b1 == b2


def prova_fasi_finte():
    """Le fasi del programma principale su un mondo piccolo (processo unico), fino al cancello."""
    import margine_controlli as MC
    MC.FINTI, MC.FINTI_NEG, MC.SEMI_POS, MC.MONDI_B, MC.DOSI, MC.DOSI_B, MC.MONDI_B_DOSE = 24, 6, 4, 4, (0.12,), (0.25,), 2
    MC.PERM_ARCO, MC.PERM_VECCHIO_FINTI, MC.PERM_VECCHIO_CTRL, MC.PERM_B, MC.BOOT_B = 100, 50, 50, 10, 50
    pars = MM.corpus_finto(9, n_pagine=250)
    c = MC.esegui(pars, 1)
    assert set(c['cancello']) == {'A_negativo', 'A_positivo', 'B_positivo', 'B_negativo'}
    assert c['A']['negativo']['colonne'] == 6 and c['A']['positivo']['colonne'] == 4 and 'dosi' in c['B']
    q = IA.quota_spiegata({'famiglie': {'vecchio': {'struttura': {'z': 10.0}, 'asimmetria': {'z': 8.0}}, 'arco': {'struttura': {'z': 2.0}, 'asimmetria': {'z': 1.0}}}},
                          dict(z_struttura_media=5.0, z_asimmetria_media=6.0))
    assert abs(q['struttura']['quota_spiegata_dal_modello'] - 0.5) < 1e-9 and abs(q['asimmetria']['quota_che_sparisce_con_arco'] - 0.875) < 1e-9


def main():
    prove = [(n[6:], f) for n, f in sorted(globals().items()) if n.startswith('prova_') and callable(f)]
    falliti = 0
    for nome, f in prove:
        try:
            f()
            print('ok   ', nome, flush=True)
        except Exception:
            falliti += 1
            print('FALLITA', nome, flush=True)
            traceback.print_exc()
    print('%d prove, %d fallite' % (len(prove), falliti))
    sys.exit(1 if falliti else 0)


if __name__ == '__main__':
    main()
