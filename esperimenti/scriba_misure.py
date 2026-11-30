# -*- coding: utf-8 -*-
"""IA51 (ia51), modulo di supporto: le sei misure mirate e due descrittive, tutte con il codice esistente (non e' un esperimento).

Un libro e' il dizionario di ia01: pagina -> [(inizio_paragrafo, [parola come tupla di segni])]. Le misure importano, senza cambiarle, le
funzioni dei vecchi esperimenti; qui c'e' solo l'adattamento dei formati e le soglie preregistrate.

  1 giuntura         e3a78.giuntura (nella riga) e e3a78.a_capo (a capo): informazione mutua ultimo-primo segno meno il nullo, in bit
  2 rho              e3a49.rho: Spearman fra PMI dentro le parole e PMI fra parole
  3 raccordo         e3b58 (prova): effetto diviso entropia della scelta, per le quattro scelte (qo/o, k/t, sh/ch, -ey/-dy); si tiene la piu' legata
  4 ripetizione      sacco_misura (IA46): O/E esatto della parola identica accanto, parole interne (tolta una per lato), righe con 8 interne
                     piu' il profilo (O/E accanto e a 2-3 parole)
  5 stato K accanto  e3c33.raccogli/somme come in e3c57 (righe di almeno 6 parole, distanze 1-3), K(1) corretto con il nullo P (conserva la
                     posizione), per ognuna delle quattro scelte
  6 legame parola    e3b49.misura: risparmio in bit sapendo la parola, k/t (e le altre scelte), contro il massimo di 5 riscritture del libro
                     con la catena di ordine 2 del libro stesso (e3a71, e3a78.riscrivi)
Descrittive: quota di varianti a un segno fra le parole uniche (IA47, forme_misure.errori_di) e asimmetria fra inizi di riga (IA48, z).

Soglie "raggiunta" (preregistrate, `SOGLIE`): giuntura nella riga >= 0,10 e a capo <= 0,02; rho >= 0,37; raccordo >= 0,03; ripetizione accanto
fra 0,74 e 1,05 e O/E accanto non sopra O/E a 2-3 parole (tolleranza 0,05); K accanto >= +0,06 in almeno 2 scelte su 4; legame con la
parola: k/t non piu' di +0,010 sopra il massimo delle 5 riscritture.
"""
import os
import random
import sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)

SOGLIE = OrderedDict([('giuntura_riga', 0.10), ('giuntura_capo', 0.02), ('rho', 0.37), ('raccordo', 0.03), ('rip_lo', 0.74), ('rip_hi', 1.05),
                      ('rip_profilo_tol', 0.05), ('K', 0.06), ('K_scelte', 2), ('legame_kt', 0.010)])
PERM_GIUNTURA = 20
PERM_RACCORDO = 200
PERM_K = 20
BOOT_RIP = 100
RISCRITTURE = 5
NOMI_SEI = ('giuntura', 'rho', 'raccordo', 'ripetizione', 'stato_K', 'legame_parola')


# ---------------------------------------------------------------- formati

def righe_di(pagine):
    """Tutte le righe (liste di parole) di un libro, e la pagina di ognuna."""
    righe, unita = [], []
    for p, rows in pagine.items():
        for _, ws in rows:
            if ws:
                righe.append([tuple(w) for w in ws])
                unita.append(p)
    return righe, unita


def pagine_par(pagine):
    """[pagina][paragrafo][riga] (formato di e3a78 e e3b49); un nuovo paragrafo a ogni riga con inizio_paragrafo."""
    out = []
    for p, rows in pagine.items():
        pars = []
        for ini, ws in rows:
            if not ws:
                continue
            if ini or not pars:
                pars.append([])
            pars[-1].append([tuple(w) for w in ws])
        if pars:
            out.append(pars)
    return out


# ---------------------------------------------------------------- le misure

def misura_giuntura(pagine, seme):
    import e3a78_cosa_spiega_la_catena as E78
    rnd = random.Random(seme)
    righe, _ = righe_di(pagine)
    riga = E78.giuntura(righe, rnd, PERM_GIUNTURA)
    capo = E78.a_capo(pagine_par(pagine), rnd, PERM_GIUNTURA)
    return OrderedDict([('riga', float(riga)), ('capo', float(capo))])


def misura_rho(pagine):
    import e3a49_dentro_fra as E49
    righe, _ = righe_di(pagine)
    r, n = E49.rho(righe)
    return OrderedDict([('rho', None if r is None else float(r)), ('celle', int(n))])


def misura_raccordo(pagine, seme):
    import e3b58_raccordo_scriba as E58
    import e3b62_memoria_nullo_largo as E62
    E58.PERM = PERM_RACCORDO
    rng = np.random.default_rng(seme)
    unita = []
    for p, rows in pagine.items():
        rr = [[tuple(w) for w in ws] for _, ws in rows if ws]
        if rr:
            unita.append(rr)
    out = OrderedDict()
    for nome, f in E62.CV.items():
        try:
            val, ctx, grp, nc = E58.eventi(unita, f)
            if len(val) < 50:
                out[nome] = None
                continue
            x = E58.prova(val, ctx, grp, nc, rng)
            out[nome] = OrderedDict([('effetto_su_entropia', x['effetto_su_entropia']), ('occorrenze', x['occorrenze']), ('z', x['z'])])
        except Exception as e:                                     # noqa: BLE001
            out[nome] = None
    vals = [v['effetto_su_entropia'] for v in out.values() if v and v['effetto_su_entropia'] is not None]
    out['massimo'] = max(vals) if vals else None
    return out


def misura_ripetizione(pagine, seme):
    import sacco_misura as SC
    righe, unita = righe_di(pagine)
    ris, _ = SC.misura_righe(righe, unita, 1, BOOT_RIP, seme)
    i = ris.get('identica')
    if not i:
        return OrderedDict([('d1', None), ('d2_3', None), ('d4_6', None), ('C', None), ('righe', ris.get('righe'))])
    g = lambda k: i[k]['v']
    return OrderedDict([('d1', g('d1')), ('d2_3', g('d2-3')), ('d4_6', g('d4-6')), ('C', g('C')), ('righe', ris.get('righe')),
                        ('attese_d1', i['d1']['E']), ('osservate_d1', i['d1']['O'])])


def misura_stato_K(pagine, seme):
    import e3c33_riga_o_memoria as E33
    import e3c57_finestra_posizione as E57
    import e3b62_memoria_nullo_largo as E62
    vecchi = (E33.MIN_PAROLE, E33.DMAX)
    E33.MIN_PAROLE, E33.DMAX = 6, 3
    try:
        rng = np.random.default_rng(seme)
        pm = []
        for p, rows in pagine.items():
            rr = [[tuple(w) for w in ws] for _, ws in rows if ws]
            if rr:
                pm.append(('A', rr))
        n_p = len(pm)
        out = OrderedDict()
        for nome, f in E62.CV.items():
            tok = E33.raccogli(pm, {nome: f})
            if len(tok) < 200:
                out[nome] = None
                continue
            oss = E33.somme(tok, n_p).sum(0)
            acc = np.zeros_like(oss)
            for _ in range(PERM_K):
                ch = E57.chiavi(tok, rng)['P']
                acc += E33.somme(E57.rimescola(tok, rng, ch), n_p).sum(0)
            acc /= PERM_K
            with np.errstate(divide='ignore', invalid='ignore'):
                ko, kn = oss[..., 0] / oss[..., 1], acc[..., 0] / acc[..., 1]
            out[nome] = OrderedDict([('K1_osservato', float(ko[0])), ('K1_nullo_P', float(kn[0])), ('K1_corretto', float(ko[0] - kn[0])),
                                     ('parole', len(tok))])
        vals = [v['K1_corretto'] for v in out.values() if v]
        out['scelte_sopra_soglia'] = int(sum(1 for v in vals if v >= SOGLIE['K']))
        return out
    finally:
        E33.MIN_PAROLE, E33.DMAX = vecchi


def misura_legame_parola(pagine, seme):
    """k/t (e le altre scelte): risparmio in bit del libro e massimo di 5 riscritture con la catena di ordine 2 del libro."""
    import e3a71_catene_ordini as E71
    import e3a78_cosa_spiega_la_catena as E78
    import e3b49_scelte_parola as E49b
    pp = pagine_par(pagine)
    vero = E49b.misura(pp)
    rnd = random.Random(seme)
    tab = E71.catena([r for pars in pp for par in pars for r in par], E78.ORDINE)
    ch = [E49b.misura(E78.riscrivi(pp, tab, rnd)) for _ in range(RISCRITTURE)]
    out = OrderedDict()
    for c in E49b.CLASSI:
        v = vero[c][0]
        cs = [x[c][0] for x in ch if x[c][0] is not None]
        out[c] = OrderedDict([('libro', v), ('catena_massimo', max(cs) if cs else None), ('catena_media', float(np.mean(cs)) if cs else None),
                              ('differenza_dal_massimo', (v - max(cs)) if (v is not None and cs) else None), ('occorrenze', vero[c][1])])
    return out


def varianti_uniche(pagine):
    """Quota di varianti a un segno (errori nel senso di e296) fra le parole uniche del libro (IA47)."""
    import forme_misure as FM
    from collections import Counter
    righe, _ = righe_di(pagine)
    freq = Counter(w for r in righe for w in r)
    H = [w for w, n in freq.items() if n == 1]
    if not H:
        return None
    return float(len(FM.errori_di(H, freq)) / len(H))


def asimmetria_inizi(pagine, seme, perms=200):
    """z dell'asimmetria fra inizi di righe consecutive con il caso 'vecchio' (IA48)."""
    import margine_arco as MA
    from collections import namedtuple
    Par = namedtuple('Par', ['pagina', 'sezione', 'lingua', 'mano', 'righe'])
    pars = []
    for p, rows in pagine.items():
        cur = None
        for ini, ws in rows:
            if not ws:
                continue
            if ini or cur is None:
                cur = Par(p, '?', '?', '?', [])
                pars.append(cur)
            cur.righe.append([tuple(w) for w in ws])
    u = MA.unita(pars, 'famiglie')
    if len(u.ia) < 50:
        return None
    r = MA.misura(u, perms, np.random.default_rng(seme), casi=('vecchio',))
    return float(r['vecchio']['asimmetria']['z'])


def misure_mirate(pagine, seme, rapida=False):
    """Le sei misure (e le descrittive) di un libro. `rapida`: solo giuntura, rho e ripetizione (per le scansioni)."""
    out = OrderedDict()
    out['giuntura'] = misura_giuntura(pagine, seme)
    out['rho'] = misura_rho(pagine)
    out['ripetizione'] = misura_ripetizione(pagine, seme)
    if not rapida:
        out['raccordo'] = misura_raccordo(pagine, seme)
        out['stato_K'] = misura_stato_K(pagine, seme)
        out['legame_parola'] = misura_legame_parola(pagine, seme)
        try:
            out['varianti_uniche'] = varianti_uniche(pagine)
        except Exception as e:                                     # noqa: BLE001
            out['varianti_uniche'] = None
        try:
            out['asimmetria_inizi_z'] = asimmetria_inizi(pagine, seme)
        except Exception as e:                                     # noqa: BLE001
            out['asimmetria_inizi_z'] = None
    return out


# ---------------------------------------------------------------- soglie

def raggiunte(m):
    """Per un libro (dizionario di `misure_mirate`): per ognuna delle sei, True/False/None (non calcolabile)."""
    S = SOGLIE
    r = OrderedDict()
    g = m.get('giuntura')
    r['giuntura'] = None if not g else bool(g['riga'] >= S['giuntura_riga'] and g['capo'] <= S['giuntura_capo'])
    ro = m.get('rho')
    r['rho'] = None if not ro or ro['rho'] is None else bool(ro['rho'] >= S['rho'])
    ra = m.get('raccordo')
    r['raccordo'] = None if not ra or ra.get('massimo') is None else bool(ra['massimo'] >= S['raccordo'])
    ri = m.get('ripetizione')
    if not ri or ri['d1'] is None:
        r['ripetizione'] = None
    else:
        banda = S['rip_lo'] <= ri['d1'] <= S['rip_hi']
        profilo = ri['d2_3'] is None or ri['d1'] <= ri['d2_3'] + S['rip_profilo_tol']
        r['ripetizione'] = bool(banda and profilo)
        r['ripetizione_banda'] = bool(banda)
        r['ripetizione_profilo'] = bool(profilo)
    k = m.get('stato_K')
    r['stato_K'] = None if not k else bool(k['scelte_sopra_soglia'] >= S['K_scelte'])
    lp = m.get('legame_parola')
    if not lp or lp.get('k/t') is None or lp['k/t']['differenza_dal_massimo'] is None:
        r['legame_parola'] = None
    else:
        r['legame_parola'] = bool(lp['k/t']['differenza_dal_massimo'] <= S['legame_kt'])
    return r


def media_libri(lista, percorso):
    """Media su piu' libri di un valore annidato (percorso = tupla di chiavi); ignora i None."""
    xs = []
    for m in lista:
        x = m
        for k in percorso:
            x = x.get(k) if isinstance(x, dict) else None
            if x is None:
                break
        if x is not None:
            xs.append(float(x))
    return (float(np.mean(xs)) if xs else None), len(xs)


def raggiunte_media(lista):
    """Le sei misure "raggiunte" sulla MEDIA dei libri (regola di lettura: media su 8 libri), e quanti libri per misura la raggiungono."""
    S = SOGLIE
    medie = OrderedDict()
    medie['giuntura_riga'] = media_libri(lista, ('giuntura', 'riga'))[0]
    medie['giuntura_capo'] = media_libri(lista, ('giuntura', 'capo'))[0]
    medie['rho'] = media_libri(lista, ('rho', 'rho'))[0]
    medie['raccordo'] = media_libri(lista, ('raccordo', 'massimo'))[0]
    medie['rip_d1'] = media_libri(lista, ('ripetizione', 'd1'))[0]
    medie['rip_d2_3'] = media_libri(lista, ('ripetizione', 'd2_3'))[0]
    medie['K_scelte_sopra_soglia'] = media_libri(lista, ('stato_K', 'scelte_sopra_soglia'))[0]
    medie['legame_kt_differenza'] = media_libri(lista, ('legame_parola', 'k/t', 'differenza_dal_massimo'))[0]
    medie['varianti_uniche'] = media_libri(lista, ('varianti_uniche',))[0]
    medie['asimmetria_inizi_z'] = media_libri(lista, ('asimmetria_inizi_z',))[0]
    r = OrderedDict()
    r['giuntura'] = None if medie['giuntura_riga'] is None else bool(medie['giuntura_riga'] >= S['giuntura_riga'] and medie['giuntura_capo'] <= S['giuntura_capo'])
    r['rho'] = None if medie['rho'] is None else bool(medie['rho'] >= S['rho'])
    r['raccordo'] = None if medie['raccordo'] is None else bool(medie['raccordo'] >= S['raccordo'])
    if medie['rip_d1'] is None:
        r['ripetizione'] = None
    else:
        banda = S['rip_lo'] <= medie['rip_d1'] <= S['rip_hi']
        profilo = medie['rip_d2_3'] is None or medie['rip_d1'] <= medie['rip_d2_3'] + S['rip_profilo_tol']
        r['ripetizione'] = bool(banda and profilo)
        r['ripetizione_banda'] = bool(banda)
        r['ripetizione_profilo'] = bool(profilo)
    # stato: sulla media dei libri delle singole K corrette per scelta
    ks = []
    for nome in ('qo/o', 'k/t', 'sh/ch', '-ey/-dy'):
        ks.append((nome, media_libri(lista, ('stato_K', nome, 'K1_corretto'))[0]))
    medie['K1_corretto_per_scelta'] = OrderedDict(ks)
    valide = [v for _, v in ks if v is not None]
    r['stato_K'] = None if not valide else bool(sum(1 for v in valide if v >= S['K']) >= S['K_scelte'])
    r['legame_parola'] = None if medie['legame_kt_differenza'] is None else bool(medie['legame_kt_differenza'] <= S['legame_kt'])
    # per libro: quanti raggiungono ogni misura
    per_libro = [raggiunte(m) for m in lista]
    conta = OrderedDict()
    for n in NOMI_SEI:
        v = [x.get(n) for x in per_libro if x.get(n) is not None]
        conta[n] = (int(sum(v)), len(v))
    return OrderedDict([('medie', medie), ('raggiunte', r), ('libri_che_raggiungono', conta)])
