# -*- coding: utf-8 -*-
"""IA46 (ia46): lettura dei dati. Righe del manoscritto (ZL e Takahashi) e testi di confronto (parte B).

Niente testo della trascrizione nei risultati: queste funzioni restituiscono liste di tuple di segni, che restano in memoria.
Le importazioni degli esperimenti vecchi sono pigre (dentro le funzioni): un testo che manca non ferma gli altri.
"""
import os
import pickle
import re
import sys
import zipfile
from collections import OrderedDict, namedtuple

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
sys.path.insert(0, QUI)
import misure          # noqa: E402
import trascrizione    # noqa: E402

D = misure.divisore(misure.GLIFI_EVA)
CACHE = os.path.join(RADICE, 'dati', 'cache')
Linea = namedtuple('Linea', 'pagina par parole mano lingua sezione')
TETTO_PAROLE = 60000          # parole al massimo per testo di confronto (parte B)
BLOCCO = 25                   # righe finte per unita' di ricampionamento (come e3c28)


# --------------------------------------------------------------------------- manoscritto
def intestazioni_zl():
    """{pagina: (quire, bifoglio)} dalle intestazioni di pagina della ZL (come e308.intestazioni)."""
    percorso = os.path.join(trascrizione.CARTELLA, trascrizione.FILE['ZL'])
    out = OrderedDict()
    for linea in open(percorso, encoding='latin-1'):
        m = re.match(r'^<(f\w+)>\s+<!(.*)>', linea)
        if m:
            var = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
            out[m.group(1)] = (var.get('Q'), var.get('B'))
    return out


def unita_bifoglio(pagina, testa):
    q, b = testa.get(pagina, (None, None))
    return ('b', q, b) if q else ('p', pagina)


def linee_trascrizione(quale):
    """Le righe di paragrafo di una trascrizione ('ZL' o 'IT'), una per riga, con le parole come tuple di segni EVA
    (ch, sh, cth... sono un segno solo); le parole con segni illeggibili si tolgono, come in e341.pagine."""
    out, par, ultima = [], -1, None
    for r in trascrizione.testo_corrente(trascrizione.leggi(quale)):
        if not r.parole:
            continue
        ws = [tuple(D(w)) for w in r.parole if trascrizione.pulita(w)]
        ws = [w for w in ws if w]
        if not ws:
            continue
        if r.pagina != ultima or r.inizio_par:
            par += 1
            ultima = r.pagina
        out.append(Linea(r.pagina, par, ws, r.mano, r.lingua, r.sezione))
    return out


def pagine_strutturate(linee):
    """[pagina -> [paragrafo -> [riga -> parole]]] nell'ordine del libro (la forma che vogliono e3a87 ed e3a78)."""
    pagine, per_par = OrderedDict(), OrderedDict()
    for l in linee:
        pagine.setdefault(l.pagina, OrderedDict()).setdefault(l.par, []).append(list(l.parole))
    return [list(pp.values()) for pp in pagine.values()]


def lunghezze_zl():
    return [len(l.parole) for l in linee_trascrizione('ZL')]


# --------------------------------------------------------------------------- righe finte
def righe_finte(parole, lunghezze):
    """Taglia un flusso di parole in righe che hanno, a turno, le lunghezze date (metodo alla pari di e3c28)."""
    out, i, k = [], 0, 0
    while i < len(parole):
        n = lunghezze[k % len(lunghezze)]
        out.append(parole[i:i + n])
        i += n
        k += 1
    return [r for r in out if r]


def unita_blocchi(n_righe):
    return [i // BLOCCO for i in range(n_righe)]


def lunghezze_sintetiche():
    """Lunghezze di riga inventate per le PROVE (nessun dato del manoscritto): da 2 a 17 parole, media circa 9,5."""
    import random
    r = random.Random(4601)
    return [max(2, min(17, int(round(r.gauss(9.5, 3.2))))) for _ in range(4000)]


# --------------------------------------------------------------------------- testi di confronto (parte B)
def _tuple_str(parole):
    return [tuple(w) for w in parole if w]


def _libro_txt(percorso):
    """Libri delle reti (ia07, ia20, ia35): righe '@<f1r.1> parola.parola.parola'."""
    righe = []
    for l in open(percorso, encoding='utf-8'):
        if l.startswith('#') or not l.strip():
            continue
        l = l.strip().lstrip('@')
        l = re.sub(r'^<[^>]*>\s*', '', l)
        ws = [tuple(D(w)) for w in l.split('.') if w]
        ws = [w for w in ws if w]
        if ws:
            righe.append(ws)
    return righe


def _meaningful(nome):
    from e381_parole_intere import parola, GB
    with zipfile.ZipFile(os.path.join(GB, 'meaningful.zip')) as z:
        for n in z.namelist():
            if n.endswith('.txt') and os.path.basename(n) == nome:
                righe = []
                for l in z.read(n).decode('utf-8', errors='ignore').splitlines():
                    ws = [w for w in (parola(p) for p in l.split()) if w]
                    if ws:
                        righe.append(ws)
                return righe
    raise FileNotFoundError(nome)


def elenco_meaningful():
    from e381_parole_intere import GB
    with zipfile.ZipFile(os.path.join(GB, 'meaningful.zip')) as z:
        return sorted(os.path.basename(n) for n in z.namelist()
                      if n.endswith('.txt') and ('/texts/' in n or n.startswith('texts/')))


def _versi_latini(file):
    import lingue
    out = []
    for rel in file:
        righe = open(os.path.join(lingue.LATIN_LIBRARY, rel), encoding='utf-8').read().splitlines()
        for k, l in enumerate(righe):
            s = re.sub(r'\d+', '', l).strip()
            if not s or k == 0 or any(x in s for x in ('Latin Library', 'Classics Page', 'The Latin', 'Christian Latin', 'Medieval Latin')):
                continue
            lettere = [c for c in s if c.isalpha()]
            if lettere and all(c.isupper() for c in lettere):
                continue
            ps = lingue.normalizza(s).split()
            if ps:
                out.append(_tuple_str(ps))
    return out


def _gibberish():
    from e381_parole_intere import parola, GB
    righe = []
    with zipfile.ZipFile(os.path.join(GB, 'gibberish_transcriptions.zip')) as z:
        for nome in sorted(z.namelist()):
            if nome.endswith('.txt'):
                for l in z.read(nome).decode('utf-8', errors='ignore').splitlines():
                    r = [w for w in (parola(p) for p in l.split()) if w]
                    if r:
                        righe.append(r)
    return righe


_REF = {}


def _pagine_ref_per_sigla():
    """I 73 manoscritti tedeschi di ReF (prime 6.000 parole ciascuno, come e3c77); letti una volta per processo."""
    if 'ref' not in _REF:
        import e3c77_ref_finestra_deriva as e3c77
        per = OrderedDict()
        for sigla, rr in e3c77.pagine_ref():
            per.setdefault(sigla, []).extend([[tuple(w) for w in r] for r in rr])
        _REF['ref'] = per
    return _REF['ref']


def _v21(nome):
    libro = pickle.load(open(os.path.join(CACHE, 'ia01_libri', nome + '.pkl'), 'rb'))
    righe = []
    for p, rr in libro.items():
        for ini, ws in rr:
            ws = [tuple(w) for w in ws if w]
            if ws:
                righe.append(ws)
    return righe


def _generatore_e134(chiave):
    import e134_generatori_esterni as e134
    e134.controlla()
    if chiave.startswith('U'):       # U2, U3: si leggono i loro file, senza passare dal manoscritto
        import e71_bordo_riga as e71
        f = {'U2': 'u2_righe.txt', 'U3': 'u3_righe.txt'}[chiave[:2]]
        t = {chiave: e71.righe_file(os.path.join(e134.ESTERNI, f))}
    else:
        t = e134.testi()             # il Naibbe va a capo con le larghezze del manoscritto: qui si legge ZL
    return [[w for w in (tuple(D(x)) for x in ps) if w] for _, ps in t[chiave]]


def _fingerprint(chiave):
    import e3c93_voynich_fingerprint as e3c93
    t = e3c93.testi()
    return [[w for w in (tuple(D(x)) for x in ps) if w] for _, ps in t[chiave]]


def _timm_schinner(seme):
    import e337_posizione as e337
    return [[w for w in (tuple(D(x)) for x in r) if w] for p in e337.pagine_ts(seme) for r in p]


def registro_B(solo_prove=False):
    """Elenco dei testi di confronto: lista di (nome, categoria, tipo di testo, chiave). Non carica niente.
    tipo: 'senso' (testo con senso, letto in ordine), 'scritto' (scribi), 'generato', 'cifrato', 'gibberish', 'controllo'."""
    R = []
    for f in elenco_meaningful():
        if f.startswith('Conlangs'):
            continue
        R.append((f.replace('.txt', ''), 'lingue', 'senso', ('meaningful', f)))
    R.append(('Ovidio, Metamorfosi (versi)', 'versi', 'senso', ('ovidio',)))
    R.append(('Macer floridus (versi)', 'versi', 'senso', ('macer',)))
    for nome in ('Alphita (glossario, XIII sec.)', 'Sinonoma Bartholomei (glossario, XIV sec.)'):
        R.append((nome, 'elenchi', 'senso', ('e30', nome)))
    R.append(('Igino III (catalogo di stelle)', 'elenchi', 'senso', ('igino3',)))
    R.append(('Hydatius, Fasti (liste di anni e consoli)', 'elenchi', 'senso', ('hydatius',)))
    for k in ('litania dei santi', "raccomandazione dell'anima", 'salmi e cantici con ritornello', 'preci del breviario', 'rosario ricostruito', 'tutte le preghiere insieme'):
        R.append(('preghiere: ' + k, 'preghiere', 'senso', ('e25', k)))
    R.append(('Apicio, ricette di cucina', 'ricette', 'senso', ('apicio',)))
    R.append(('gibberish umano (insieme)', 'gibberish', 'gibberish', ('gibberish',)))
    if not solo_prove:
        from e3c65_ripetizioni_scribi import MANOSCRITTI
        for ms in MANOSCRITTI:
            R.append(('nordico: ' + ms, 'scribi', 'scritto', ('menota', ms)))
        R.append(('nordici (6 manoscritti, insieme)', 'scribi', 'scritto', ('menota_insieme',)))
        for sigla in _pagine_ref_per_sigla():
            R.append(('tedesco: ' + sigla, 'scribi', 'scritto', ('ref', sigla)))
        R.append(('tedeschi (73 manoscritti, insieme)', 'scribi', 'scritto', ('ref_insieme',)))
        R.append(('Copiale (cifrato a mano)', 'scribi', 'cifrato', ('copiale',)))
    for lettera in ('a', 'b'):
        for k in range(13, 25):
            R.append(('v21 %s%d' % (lettera, k), 'v21', 'generato', ('v21', '%s%d' % (lettera, k))))
    if not solo_prove:
        R.append(('Naibbe (Greshko 2025), a capo', 'generatori', 'generato', ('e134', 'Naibbe (Greshko 2025), a capo')))
    R.append(('U2 (Whitehatnetizen 2026)', 'generatori', 'generato', ('e134', 'U2 (Whitehatnetizen 2026)')))
    R.append(('U3 (Whitehatnetizen 2026)', 'generatori', 'generato', ('e134', 'U3 (Whitehatnetizen 2026)')))
    for seme in (1, 2, 3):
        R.append(('Timm e Schinner, seme %d' % seme, 'generatori', 'generato', ('ts', seme)))
    if not solo_prove:
        for nome in ('voynich-fingerprint, seme 7', 'voynich-fingerprint, seme 21', 'voynich-fingerprint, seme 44', 'voynich-fingerprint, manuale a mano'):
            R.append((nome, 'generatori', 'generato', ('vf', nome)))
    base7, base20, base35 = (os.path.join(CACHE, 'ia07_libri'), os.path.join(CACHE, 'ia20', 'libri'), os.path.join(CACHE, 'ia35', 'banco'))
    for tipo in ('con', 'senza'):
        for i in range(1, 21):
            R.append(('ia07 libro %s %d' % (tipo, i), 'reti ia07 (%s)' % tipo, 'generato', ('txt', os.path.join(base7, 'ia07_libro_%s_%d.txt' % (tipo, i)))))
    for m in range(1, 6):
        for i in range(1, 11):
            R.append(('ia20 libro M%d %d' % (m, i), 'reti ia20 (M%d)' % m, 'generato', ('txt', os.path.join(base20, 'ia20_libro_M%d_%d.txt' % (m, i)))))
    for mondo in ('vero', 'struttura2'):
        cart = os.path.join(base35, mondo, 'libri')
        if os.path.isdir(cart):
            for f in sorted(os.listdir(cart)):
                if f.endswith('.txt'):
                    gruppo = re.sub(r'_\d+\.txt$', '', f).replace('tar_', '')
                    R.append(('ia35 %s %s' % (mondo, f.replace('.txt', '')), 'reti ia35 (%s, %s)' % (mondo, gruppo), 'generato', ('txt', os.path.join(cart, f))))
    return R


def carica_B(chiave):
    """-> (righe proprie del testo o None, flusso di parole). Il flusso e' una lista di tuple, al massimo TETTO_PAROLE."""
    tipo = chiave[0]
    proprie = None
    if tipo == 'meaningful':
        righe = _meaningful(chiave[1])
        flusso = [w for r in righe for w in r]
    elif tipo == 'ovidio':
        flusso = [w for r in _versi_latini(['ovid/ovid.met%d.txt' % i for i in range(1, 16)]) for w in r]
    elif tipo == 'macer':
        import e99_macer as e99
        import lingue
        flusso = [tuple(w) for c in e99.capitoli() for ps in c for w in ps if w]
    elif tipo == 'e30':
        import e30_elenchi_medievali as e30
        f, sha, da, a = e30.OCR[chiave[1]]
        flusso = _tuple_str(e30.pulisci_ocr(f, sha, da, a)[0])
    elif tipo == 'igino3':
        import e30_elenchi_medievali as e30
        flusso = _tuple_str(e30._igino(3))
    elif tipo == 'hydatius':
        import lingue
        t = open(os.path.join(lingue.LATIN_LIBRARY, 'hydatiusfasti.txt'), encoding='utf-8').read()
        flusso = _tuple_str(lingue.normalizza(t).split())
    elif tipo == 'e25':
        import e25_preghiere as e25
        tt = e25.testi()
        if chiave[1] == 'tutte le preghiere insieme':
            ps = [w for v in tt.values() for w in v]
        else:
            ps = next(v for k, v in tt.items() if k.startswith(chiave[1]))
        flusso = _tuple_str(ps)
    elif tipo == 'apicio':
        import lingue
        flusso = _tuple_str(lingue.genere('Apicio, ricette di cucina'))
    elif tipo == 'gibberish':
        flusso = [w for r in _gibberish() for w in r]
    elif tipo == 'menota':
        import e3c58_altri_scribi as e3c58
        flusso = [tuple(w) for _, _, rr in e3c58.leggi(chiave[1]) for r in rr for w in r]
    elif tipo == 'menota_insieme':
        import e3c58_altri_scribi as e3c58
        from e3c65_ripetizioni_scribi import MANOSCRITTI
        flusso = [tuple(w) for ms in MANOSCRITTI for _, _, rr in e3c58.leggi(ms) for r in rr for w in r]
    elif tipo == 'ref':
        flusso = [w for r in _pagine_ref_per_sigla()[chiave[1]] for w in r]
    elif tipo == 'ref_insieme':
        flusso = [w for rr in _pagine_ref_per_sigla().values() for r in rr for w in r]
    elif tipo == 'copiale':
        import e3c65_ripetizioni_scribi as e3c65
        flusso = [w for r in e3c65.righe_copiale() for w in r]
    elif tipo == 'v21':
        proprie = _v21(chiave[1])
        flusso = [w for r in proprie for w in r]
    elif tipo == 'e134':
        proprie = _generatore_e134(chiave[1])
        flusso = [w for r in proprie for w in r]
    elif tipo == 'ts':
        proprie = _timm_schinner(chiave[1])
        flusso = [w for r in proprie for w in r]
    elif tipo == 'vf':
        proprie = _fingerprint(chiave[1])
        flusso = [w for r in proprie for w in r]
    elif tipo == 'txt':
        proprie = _libro_txt(chiave[1])
        flusso = [w for r in proprie for w in r]
    else:
        raise KeyError(chiave)
    tetto = TETTO_PAROLE * (2 if tipo in ('menota_insieme', 'ref_insieme') else 1)
    flusso = flusso[:tetto]
    if proprie is not None:
        tagliate, n = [], 0
        for r in proprie:
            if n >= tetto:
                break
            tagliate.append(r)
            n += len(r)
        proprie = tagliate
    return proprie, flusso
