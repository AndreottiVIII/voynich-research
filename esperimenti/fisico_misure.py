# -*- coding: utf-8 -*-
"""IA56: classificazione delle coppie fisiche, ordine ricostruito dal testo (procedimento dell'e154b), stabilita',
test a permutazione (usato solo se le coppie ammesse sono almeno 8) e confronto descrittivo con Layfield e Davis 2026.

Le funzioni lavorano su un dizionario di unita' U nel formato di e150_ordine_scrittura.unita(): {nome: {'righe': [[parola,...],...],
'primo': n, 'mano':..., 'lingua':...}}. Per le prove U e' un libro sintetico (fisico_controlli): niente trascrizione.
"""
import itertools
import math
import os
import random
import statistics
import sys
from collections import Counter, OrderedDict, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import fisico_dati as FD                      # noqa: E402

MINIMO_GRUPPO = 6        # come e154: gruppi di stessa mano e lingua con almeno 6 unita'
SOGLIA_COPPIE = 8        # sotto questa soglia nessun test (proposta di Fable, revisione 12)
SOGLIA_P = 0.01
STABILE = 0.50           # una vicinanza prevista e' "stabile" se compare in almeno meta' delle ricostruzioni su righe ricampionate


# ---------------------------------------------------------------------------------------------------------------------
# classificazione delle coppie
def mappa_fogli(variabili):
    """variabili: {pagina: {'Q':..,'B':..}} (intestazioni della ZL). Restituisce {foglio: (Q, B)}."""
    out = {}
    for pag, v in variabili.items():
        f = FD.folio(pag)
        if f is not None and 'Q' in v and 'B' in v:
            out.setdefault(f, (v['Q'], v['B']))
    return out


def classe_coppia(fa, fb, mappa):
    """'stesso foglio' | 'congiunti' (stesso bifoglio) | 'vicini in rilegatura' (stesso fascicolo, posti di piega contigui) |
    'lontani in rilegatura' | 'senza dati' (un foglio manca nelle intestazioni)."""
    if fa == fb:
        return 'stesso foglio'
    if fa not in mappa or fb not in mappa:
        return 'senza dati'
    (qa, ba), (qb, bb) = mappa[fa], mappa[fb]
    if (qa, ba) == (qb, bb):
        return 'congiunti'
    if qa == qb:
        try:
            if abs(int(ba) - int(bb)) == 1:
                return 'vicini in rilegatura'
        except ValueError:
            pass
    return 'lontani in rilegatura'


def conta_coppie(coppie, mappa):
    """Applica le regole R1-R5. Restituisce (righe, conteggi)."""
    righe = []
    for c in coppie:
        fa, fb = FD.folio(c['a']), FD.folio(c['b'])
        cl = classe_coppia(fa, fb, mappa)
        ammessa_fonte = bool(c['fonte_ok'] and c['univoca'])
        righe.append(dict(id=c['id'], a=c['a'], b=c['b'], classe=cl, fonte_ok=c['fonte_ok'], univoca=c['univoca'],
                          principale=ammessa_fonte and cl == 'lontani in rilegatura',
                          secondaria=ammessa_fonte and cl in ('lontani in rilegatura', 'vicini in rilegatura'),
                          fonti=c['fonti'], traccia=c['traccia']))
    cont = OrderedDict([
        ('coppie_riferite_in_tutto', len(righe)),
        ('non_ammesse_per_fonte_o_ambiguita', sum(1 for r in righe if not (r['fonte_ok'] and r['univoca']))),
        ('ammesse_per_fonte', sum(1 for r in righe if r['fonte_ok'] and r['univoca'])),
        ('di_cui_stesso_bifoglio_o_foglio', sum(1 for r in righe if r['fonte_ok'] and r['univoca'] and r['classe'] in ('congiunti', 'stesso foglio'))),
        ('di_cui_bifogli_diversi_vicini_in_rilegatura', sum(1 for r in righe if r['fonte_ok'] and r['univoca'] and r['classe'] == 'vicini in rilegatura')),
        ('di_cui_bifogli_diversi_lontani_in_rilegatura_PRINCIPALE', sum(1 for r in righe if r['principale'])),
        ('di_cui_senza_dati', sum(1 for r in righe if r['fonte_ok'] and r['univoca'] and r['classe'] == 'senza dati')),
        ('secondaria_bifogli_diversi', sum(1 for r in righe if r['secondaria'])),
    ])
    return righe, cont


def unita_del_foglio(U):
    """{foglio: nome_unita} dai nomi 'f9-f16'."""
    out = {}
    for n in U:
        for x in n.split('-'):
            out[int(x[1:])] = n
    return out


# ---------------------------------------------------------------------------------------------------------------------
# ordine ricostruito dal testo
def coseno(a, b):
    num = sum(a[k] * b[k] for k in a if k in b)
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


def gruppi_di(U, valide=None, minimo=MINIMO_GRUPPO):
    """{(mano, lingua): [unita...]}, gruppi con almeno `minimo` unita', dal piu' grande (come e154)."""
    g = defaultdict(list)
    for n, u in U.items():
        if valide is None or n in valide:
            g[(u['mano'], u['lingua'])].append(n)
    return OrderedDict((k, v) for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])) if len(v) >= minimo)


def ordina_gruppo(U, nomi, normalizza, e150, righe_scelte=None):
    """Ordine ricostruito di un gruppo (avido + 2-opt, e150.ricostruisci) sul vocabolario normalizzato. Restituisce (ordine, S).
    righe_scelte: {nome: [indici di riga]} per il ricampionamento."""
    vett = {}
    for n in nomi:
        rr = U[n]['righe'] if righe_scelte is None else [U[n]['righe'][i] for i in righe_scelte[n]]
        c = Counter()
        for ps in rr:
            for w in ps:
                c[normalizza(w)] += 1
        vett[n] = c
    S = [[coseno(vett[a], vett[b]) for b in nomi] for a in nomi]
    return [nomi[i] for i in e150.ricostruisci(S)], S


def stabilita(U, gruppi, normalizza, e150, n_boot, seme):
    """Per ogni gruppo: quota di ricostruzioni (su righe ricampionate con rimpiazzo, per unita') in cui due unita' sono consecutive.
    Restituisce {gruppo: {frozenset((a,b)): quota}}."""
    rnd = random.Random(seme)
    out = {}
    for k, nomi in gruppi.items():
        cont = Counter()
        for _ in range(n_boot):
            scelte = {n: [rnd.randrange(len(U[n]['righe'])) for _ in range(len(U[n]['righe']))] for n in nomi}
            ordine, _ = ordina_gruppo(U, nomi, normalizza, e150, scelte)
            for a, b in zip(ordine, ordine[1:]):
                cont[frozenset((a, b))] += 1
        out[k] = {c: v / n_boot for c, v in cont.items()}
    return out


def rango_vicini(ordine):
    return {n: i for i, n in enumerate(ordine)}


# ---------------------------------------------------------------------------------------------------------------------
# test a permutazione (solo con almeno SOGLIA_COPPIE coppie confrontabili)
def coppie_di_unita(righe_coppie, unita_di, che='principale'):
    """Dalle coppie di fogli alle coppie di unita' (distinte e senza doppioni). Un foglio senza unita' (meno di 100 parole, o fuori) fa cadere la coppia."""
    viste, out, cadute = set(), [], 0
    for r in righe_coppie:
        if not r[che]:
            continue
        ua, ub = unita_di.get(FD.folio(r['a'])), unita_di.get(FD.folio(r['b']))
        if ua is None or ub is None or ua == ub:
            cadute += 1
            continue
        chiave = frozenset((ua, ub))
        if chiave in viste:
            continue
        viste.add(chiave)
        out.append((ua, ub, r['id']))
    return out, cadute


def statistica(coppie_u, ordini, gruppo_di_unita):
    """Distanza media normalizzata nell'ordine ricostruito: |rango_a - rango_b| / (n_gruppo - 1). Piu' bassa = piu' vicine.
    Le coppie con unita' in gruppi diversi non sono confrontabili (si contano a parte)."""
    d, nonconf = [], 0
    for ua, ub, _ in coppie_u:
        ga, gb = gruppo_di_unita.get(ua), gruppo_di_unita.get(ub)
        if ga is None or ga != gb:
            nonconf += 1
            continue
        r = ordini[ga]
        d.append(abs(r[ua] - r[ub]) / (len(r) - 1))
    return (statistics.mean(d) if d else None), len(d), nonconf


def ordine_nullo(ordine, fasc, rnd):
    """Ordine casuale con gli STESSI vincoli di fascicolo: le posizioni tengono la loro etichetta di fascicolo (la successione dei
    fascicoli lungo l'ordine ricostruito) e le unita' di ogni fascicolo si rimescolano fra le sue posizioni."""
    pos = defaultdict(list)
    for i, n in enumerate(ordine):
        pos[fasc[n]].append(i)
    nuovo = list(ordine)
    for q, ps in pos.items():
        membri = [ordine[i] for i in ps]
        rnd.shuffle(membri)
        for i, m in zip(ps, membri):
            nuovo[i] = m
    return nuovo


def test_vicinanza(coppie_u, ordini_liste, fasc, n_perm, seme):
    """ordini_liste: {gruppo: [unita in ordine]}. Restituisce dict con T osservata, p (una coda: nulli con T <= osservata) e conteggi."""
    gruppo_di_unita = {n: g for g, o in ordini_liste.items() for n in o}
    ranghi = {g: rango_vicini(o) for g, o in ordini_liste.items()}
    t_oss, n_conf, nonconf = statistica(coppie_u, ranghi, gruppo_di_unita)
    if t_oss is None or n_conf < SOGLIA_COPPIE:
        return dict(esito='troppo poche', T=t_oss, p=None, n_confrontabili=n_conf, non_confrontabili=nonconf)
    rnd = random.Random(seme)
    minori = 0
    for _ in range(n_perm):
        nr = {g: rango_vicini(ordine_nullo(o, fasc, rnd)) for g, o in ordini_liste.items()}
        t, _, _ = statistica(coppie_u, nr, gruppo_di_unita)
        minori += t <= t_oss + 1e-12
    p = (minori + 1) / (n_perm + 1)
    return dict(esito='vicine' if p < SOGLIA_P else 'non distinguibili dal caso', T=t_oss, p=p, n_confrontabili=n_conf, non_confrontabili=nonconf)


# ---------------------------------------------------------------------------------------------------------------------
# confronto descrittivo con Layfield e Davis (ordini dal testo, non tracce fisiche)
def rho_assoluto(rango_a, rango_b):
    """Spearman fra due ordinamenti degli stessi elementi, in valore assoluto (il verso non e' determinato)."""
    n = len(rango_a)
    d2 = sum((rango_a[x] - rango_b[x]) ** 2 for x in rango_a)
    return abs(1 - 6 * d2 / (n * (n * n - 1)))


def confronto_ordine(ordine_rif, ordine_nostro):
    """Fra l'ordine di riferimento (elenco di unita') e il nostro ordine proiettato sulle stesse unita'. p esatto: quota delle k! permutazioni
    con |rho| >= osservato. Se un'unita' manca nel nostro ordine: None."""
    if any(n not in set(ordine_nostro) for n in ordine_rif):
        return None
    proiettato = [n for n in ordine_nostro if n in set(ordine_rif)]
    ra = {n: i for i, n in enumerate(ordine_rif)}
    rb = {n: i for i, n in enumerate(proiettato)}
    oss = rho_assoluto(ra, rb)
    k = len(ordine_rif)
    piu = sum(1 for perm in itertools.permutations(range(k)) if rho_assoluto(ra, {n: perm[i] for i, n in enumerate(ordine_rif)}) >= oss - 1e-12)
    return dict(unita=k, rho_assoluto=oss, p_esatto=piu / math.factorial(k))
