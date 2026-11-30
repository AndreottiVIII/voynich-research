# -*- coding: utf-8 -*-
"""Esperimento IA58 (ia58): esiste un genere di testo umano con senso che non evita di ripetere la stessa parola accanto, come il Voynich?
Candidato: le tavole di numeri e gli elenchi senza ordine sintattico (calendari, tavole pasquali).

Mandato: voynich-ia/MANDATO_IA58.md (revisione di Fable 14, sezione 3, ipotesi D di TABELLA_FINALE_2.md), preregistrazioni/ia58.md.
Niente reti ne' modelli: conti esatti e ricampionamenti. Non si misura il Voynich: i suoi valori di riferimento si leggono da
risultati/ia46_riga_sacco.json (la misura di IA46, senza toccarla). Il codice di misura e' quello di IA46 (`sacco_*.py`).

Fasi (`FASI58`, default C,T,S):
  C  controlli: positivo (testo a caso con le caselle della tavola: O/E a 1 per costruzione), negativo (le stesse caselle ma con l'accanto
     evitato), Vulgata (positivo 2 di IA46) e una lingua di IA46 che deve restare dov'era (la piu' alta delle lingue misurabili);
  T  le tavole: due ricostruite col calcolo (tavola pasquale di 532 anni, calendario perpetuo a 12 mesi) e le tavole vere trascritte
     (Project Gutenberg n. 29622: calendario, feste mobili, tavola delle letture), lettura A (righe finte) e B (righe vere), piu' le
     varianti di sensibilita';
  I  (facoltativa, solo se IA57 e' finita con il cancello passato) le sei misure mirate di IA57 sulle stesse tavole, descrittive;
  S  scrittura di risultati/ia58_tavole.json e .md (solo numeri e nomi delle tavole: nessun testo delle fonti).

    nohup bash strumenti/coda.sh ia_AS "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia58" > /dev/null 2>&1 &

Variabili: PROCESSI (4), SOLO_CONTROLLI (1 = prova del codice: lunghezze di riga inventate al posto di quelle del manoscritto, niente confronto
con IA46), FASI58, BOOT58 (2000), BOOT_CTRL58 (1000), SEMI58 (40), CACHE58, USCITA58, RIPRENDI (1 = salta i lavori gia' in cache).
"""
import json
import os
import sys
import time
import zlib
from collections import OrderedDict
from multiprocessing import get_context

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'analisi'))
import sacco_dati as SD            # noqa: E402
import tavole_costruzione as TC    # noqa: E402
import tavole_fonti as TF          # noqa: E402
import tavole_misura as TM         # noqa: E402

CODICE = 'ia58'
NOME = CODICE + '_tavole'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI58', 'C,T,S').split(','))
BOOT = int(os.environ.get('BOOT58', 2000))
BOOT_CTRL = int(os.environ.get('BOOT_CTRL58', 1000))
SEMI = int(os.environ.get('SEMI58', 40))
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 4)
CACHE = os.environ.get('CACHE58', os.path.join(RADICE, 'dati', 'cache', CODICE, 'lavori'))
USCITA = os.environ.get('USCITA58', os.path.join(RADICE, 'risultati'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RIF_IA46 = os.path.join(RADICE, 'risultati', 'ia46_riga_sacco.json')
RIF_IA57 = os.path.join(RADICE, 'risultati', 'ia57_scriba_corretto.json')
TOLLERANZA_RIPRODUZIONE = 0.005      # una lingua di IA46 rifatta deve dare lo stesso O/E(1) (stessi semi): scarto massimo

# nome -> (origine, conta per la regola di lettura)
TAVOLE = OrderedDict([
    ('C1 tavola pasquale di 532 anni', ('ricostruita col calcolo', True)),
    ('C2 calendario perpetuo a 12 mesi', ('ricostruita col calcolo', True)),
    ('V-F feste mobili 1912-1961', ('vera trascritta', True)),
    ('V-L tavola delle letture', ('vera trascritta', True)),
    ('V-K calendario 1912 (numeri e lettere)', ('vera trascritta', True)),
    ('V-K calendario 1912 (con le parole dei santi)', ('vera trascritta', False)),
    ('V-insieme (K numeri, F, L)', ('vera trascritta', False)),
])
SENSIBILITA = ('C1 tavola pasquale di 532 anni', 'C2 calendario perpetuo a 12 mesi')      # anche in numeri romani sottrattivi

_MEM = {}


# --------------------------------------------------------------------------- dati in memoria
def lunghezze():
    if 'lung' not in _MEM:
        _MEM['lung'] = SD.lunghezze_sintetiche() if SOLO else SD.lunghezze_zl()
    return _MEM['lung']


def tavola(nome, sottrattivo=False):
    k = (nome, sottrattivo)
    if k not in _MEM:
        TC.imposta_sottrattivo(sottrattivo)
        try:
            if nome.startswith('C1'):
                t = TC.tavola_pasquale()
            elif nome.startswith('C2'):
                t = TC.calendario_perpetuo()
            elif nome.startswith('V-F'):
                t = TF.feste_mobili()
            elif nome.startswith('V-L'):
                t = TF.letture()
            elif nome.startswith('V-K') and 'numeri' in nome:
                t = TF.calendario(con_testo=False)
            elif nome.startswith('V-K'):
                t = TF.calendario(con_testo=True)
            elif nome.startswith('V-insieme'):
                t = TF.calendario(con_testo=False) + TF.feste_mobili() + TF.letture()
            else:
                raise KeyError(nome)
        finally:
            TC.imposta_sottrattivo(False)
        _MEM[k] = t
    return _MEM[k]


def seme_di(*parti):
    return 580000 + zlib.crc32('|'.join(str(p) for p in parti).encode()) % 100000


# --------------------------------------------------------------------------- lavori
def lav_T(nome, lettura):
    """lettura: 'A' righe finte, 'B' righe vere, 'A1' righe finte con le caselle di un segno che contano, 'AS' e 'BS' tavola costruita in romani sottrattivi."""
    sott = lettura.endswith('S')
    t = tavola(nome, sott)
    base = lettura[0]
    if lettura == 'A1':
        t = TM.con_un_segno_in_piu(t)
    una_mod = lettura != 'A1'
    if base == 'A':
        r = TM.misura_A(t, lunghezze(), BOOT, seme_di(nome, lettura), una_modifica=una_mod)
    else:
        r = TM.misura_B(t, BOOT, seme_di(nome, lettura), una_modifica=una_mod)
    righe_tab = [len(x) for x in t]
    forma = OrderedDict([('righe_tavola', len(t)), ('caselle', int(sum(righe_tab))), ('caselle_distinte', len({w for x in t for w in x})),
                         ('righe_con_almeno_10_caselle', int(sum(1 for n in righe_tab if n >= 10))),
                         ('quota_caselle_di_un_segno', float(np.mean([len(w) == 1 for x in t for w in x])))])
    return {'tipo': 'T', 'nome': nome, 'lettura': lettura, 'ris': r, 'forma': forma}


def lav_P(nome, lettura, seme, negativo):
    t = tavola(nome)
    flusso = TM.testo_a_caso(t, seme_di('ctrl', nome, seme, negativo), senza_ripetere=negativo)
    if lettura == 'A':
        r = TM._misura_righe(*_righe_finte_di(flusso), BOOT_CTRL, seme_di('c', nome, seme), len(flusso), una_modifica=False)
    else:
        righe, k = [], 0
        for x in t:                      # le stesse lunghezze di riga della tavola
            righe.append(flusso[k:k + len(x)])
            k += len(x)
        righe = [r for r in righe if len(r) >= 10]
        if len(righe) < TM.MIN_RIGHE_VERE:
            r = None
        else:
            r = TM._misura_righe(righe, TM.unita_righe(len(righe)), BOOT_CTRL, seme_di('c', nome, seme), sum(len(x) for x in righe), una_modifica=False)
    return {'tipo': 'N' if negativo else 'P', 'nome': nome, 'lettura': lettura, 'seme': seme, 'ris': r}


def _righe_finte_di(flusso):
    rr = SD.righe_finte(flusso[:SD.TETTO_PAROLE], lunghezze())
    return rr, TM.unita_righe(len(rr))


def lav_V():
    import ia46_riga_sacco as I46
    r = I46.lav_pos2()
    d1 = r['ris']['identica']['d1']
    return {'tipo': 'V', 'OE1': d1['v'], 'lo': d1['lo'], 'hi': d1['hi'], 'E': d1['E'], 'passa': bool(r['passa'])}


def lingua_di_riferimento():
    """La lingua misurabile di IA46 con O/E(1) piu' alto (quella che 'resta dov'era' piu' vicino al Voynich)."""
    d = json.load(open(RIF_IA46, encoding='utf-8'))
    best = None
    for nome, x in d['parte_B']['testi'].items():
        if x['categoria'] == 'lingue' and x['classe'] != 'pochi dati':
            v = x['ris']['identica']['d1']['v']
            if best is None or v > best[1]:
                best = (nome, v, x['ris']['identica']['d1'])
    return best


def lav_Lg(nome):
    import ia46_riga_sacco as I46
    r = I46.lav_B(nome, 'lingue', 'senso', ('meaningful', nome + '.txt'))
    if 'ris' not in r:
        return {'tipo': 'Lg', 'nome': nome, 'errore': r.get('mancante')}
    d1 = r['ris']['identica']['d1']
    return {'tipo': 'Lg', 'nome': nome, 'OE1': d1['v'], 'lo': d1['lo'], 'hi': d1['hi'], 'E': d1['E'], 'classe': r['classe']}


def lav_I(nome):
    """Le sei misure mirate di IA57 (scriba_misure) su una tavola, in un libro finto: righe finte, 25 righe per pagina."""
    import scriba_misure as SMI
    t = tavola(nome)
    flusso = [w for r in t for w in r][:20000]
    rr = SD.righe_finte(flusso, lunghezze())
    pagine = OrderedDict()
    for i, r in enumerate(rr):
        pagine.setdefault('p%d' % (i // 25), []).append((i % 25 == 0, r))
    m = SMI.misure_mirate(pagine, seme_di('I', nome))
    return {'tipo': 'I', 'nome': nome, 'righe': len(rr), 'misure': m, 'raggiunte': SMI.raggiunte(m)}


def esegui_lavoro(arg):
    try:
        k = arg[0]
        if k == 'T':
            return lav_T(arg[1], arg[2])
        if k == 'P':
            return lav_P(arg[1], arg[2], arg[3], False)
        if k == 'N':
            return lav_P(arg[1], arg[2], arg[3], True)
        if k == 'V':
            return lav_V()
        if k == 'Lg':
            return lav_Lg(arg[1])
        if k == 'I':
            return lav_I(arg[1])
    except Exception:
        import traceback
        return {'tipo': arg[0], 'errore': traceback.format_exc()[-700:], 'arg': [str(a)[:80] for a in arg]}
    raise KeyError(arg)


def chiave_lavoro(arg):
    return json.dumps(arg, ensure_ascii=False, default=str)


def ia57_passato():
    """IA57 e' finita con il cancello (positivo 1) passato?"""
    if not os.path.exists(RIF_IA57):
        return False
    try:
        d = json.load(open(RIF_IA57, encoding='utf-8'))
        return bool(d.get('positivo1', {}).get('superato')) and d.get('esito', {}).get('etichetta') not in (None, 'non leggibile', 'solo diagnosi')
    except Exception:
        return False


def elenco_lavori():
    L = []
    if 'C' in FASI:
        L.append(('V',))
        if not SOLO:
            L.append(('Lg', lingua_di_riferimento()[0]))
        for nome in TAVOLE:
            for s in range(1, SEMI + 1):
                L += [('P', nome, 'A', s), ('N', nome, 'A', s)]
            for s in range(1, SEMI // 2 + 1):
                L.append(('P', nome, 'B', s))
    if 'T' in FASI:
        for nome in TAVOLE:
            L += [('T', nome, 'A'), ('T', nome, 'B'), ('T', nome, 'A1')]
        for nome in SENSIBILITA:
            L += [('T', nome, 'AS'), ('T', nome, 'BS')]
    if 'I' in FASI:
        if SOLO or ia57_passato():
            for nome in TAVOLE:
                if TAVOLE[nome][1] or nome.startswith('V-insieme'):
                    L.append(('I', nome))
        else:
            print('fase I saltata: IA57 non e\' finita con il cancello passato (%s)' % RIF_IA57, flush=True)
    return L


def esegui_tutti(lavori):
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, 'lavori.jsonl')
    fatti = {}
    if RIPRENDI and os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            d = json.loads(riga)
            if 'errore' not in d['ris']:
                fatti[d['chiave']] = d['ris']
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    print('lavori: %d (%d gia fatti), %d processi, boot %d/%d%s' % (len(lavori), len(lavori) - len(da_fare), PROCESSI, BOOT, BOOT_CTRL, ', SOLO_CONTROLLI' if SOLO else ''), flush=True)
    peso = {'I': 0, 'Lg': 0, 'V': 0, 'T': 1, 'P': 2, 'N': 2}
    da_fare.sort(key=lambda a: peso[a[0]])
    t0 = time.time()
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, (a, r) in enumerate(zip(da_fare, pool.imap(esegui_lavoro, da_fare, chunksize=1)), 1):
            f.write(json.dumps({'chiave': chiave_lavoro(a), 'ris': r}, ensure_ascii=False, default=float) + '\n')
            f.flush()
            fatti[chiave_lavoro(a)] = r
            if 'errore' in r:
                print('ERRORE in %s: %s' % (a[:3], r['errore'][-300:]), flush=True)
            if i % 25 == 0 or i == len(da_fare):
                print('  %d/%d lavori, %.0f s' % (i, len(da_fare), time.time() - t0), flush=True)
    return fatti


# --------------------------------------------------------------------------- esiti
def _per(fatti, tipo, nome=None, lettura=None):
    out = []
    for k, r in fatti.items():
        a = json.loads(k)
        if a[0] == tipo and (nome is None or a[1] == nome) and (lettura is None or a[2] == lettura) and 'errore' not in r:
            out.append((a, r))
    return out


def riferimento_voynich():
    """Valori di IA46 sul Voynich (solo numeri, dal file di risultati di IA46)."""
    if not os.path.exists(RIF_IA46):
        return None
    d = json.load(open(RIF_IA46, encoding='utf-8'))
    out = OrderedDict()
    for n, x in d['manoscritto']['dettaglio'].items():
        i = x['identica']
        out[n] = OrderedDict((g, OrderedDict((k, i[g][k]) for k in ('v', 'lo', 'hi'))) for g in ('d1', 'd2-3', 'd4-6'))
        out[n]['C'] = OrderedDict((k, i['C'][k]) for k in ('v', 'lo', 'hi'))
        out[n]['righe'] = x['righe']
    return OrderedDict([('celle', out), ('esito_IA46', d['manoscritto']['esito']),
                        ('lingue_O_E1_max', max(v for v in d['parte_B']['riassunto']['lingue_mediana_OE1'].values()))])


def controlli(fatti):
    c = OrderedDict()
    v = _per(fatti, 'V')
    if v:
        r = v[0][1]
        c['vulgata'] = OrderedDict(OE1=r['OE1'], lo=r['lo'], hi=r['hi'], E=r['E'], passa=r['passa'])
        if not SOLO and os.path.exists(RIF_IA46):
            ia = json.load(open(RIF_IA46, encoding='utf-8'))['controlli']['positivo2']
            c['vulgata']['IA46_OE1'] = ia['OE1']
            c['vulgata']['scarto_da_IA46'] = abs(r['OE1'] - ia['OE1'])
            c['vulgata']['riprodotta'] = bool(abs(r['OE1'] - ia['OE1']) <= TOLLERANZA_RIPRODUZIONE)
    lg = _per(fatti, 'Lg')
    if lg and 'OE1' in lg[0][1]:
        r = lg[0][1]
        ref = json.load(open(RIF_IA46, encoding='utf-8'))['parte_B']['testi'][r['nome']]['ris']['identica']['d1']
        c['lingua_di_riferimento'] = OrderedDict(nome=r['nome'], OE1=r['OE1'], lo=r['lo'], hi=r['hi'], IA46_OE1=ref['v'], scarto=abs(r['OE1'] - ref['v']),
                                                 riprodotta=bool(abs(r['OE1'] - ref['v']) <= TOLLERANZA_RIPRODUZIONE))
    per_t = OrderedDict()
    for nome in TAVOLE:
        e = OrderedDict()
        for lett in ('A', 'B'):
            p = TM.valuta_pos([r['ris'] for a, r in _per(fatti, 'P', nome, lett)])
            e['positivo_' + lett] = p
        e['negativo_A'] = TM.valuta_neg([r['ris'] for a, r in _per(fatti, 'N', nome, 'A')])
        per_t[nome] = e
    c['per_tavola'] = per_t
    return c


def stato_tavola(nome, T, C):
    """Etichetta per una tavola: 'come il Voynich', 'non come il Voynich', 'pochi dati', 'letture discordi' o 'controllo non passato'.
    Decide la lettura A; se la A e' 'pochi dati' ma la B e' misurabile (e il suo controllo passa), decide la B."""
    A = T.get(('A',))
    B = T.get(('B',))
    cp = C['per_tavola'][nome]
    a_ok = A is not None and A['giudizio']['misurabile']
    b_ok = B is not None and B['giudizio']['misurabile'] and bool(cp['positivo_B'].get('passa'))
    if not a_ok:
        if b_ok:
            return 'come il Voynich' if B['giudizio']['come_voynich'] else 'non come il Voynich'
        return 'pochi dati'
    if not (cp['positivo_A']['passa'] and cp['negativo_A']['passa']):
        return 'controllo non passato'
    a = A['giudizio']['come_voynich']
    if b_ok and a != B['giudizio']['come_voynich']:
        return 'letture discordi'
    return 'come il Voynich' if a else 'non come il Voynich'


def esito(stati):
    """Regola di lettura (preregistrazioni/ia58.md): stati = {nome: etichetta} delle tavole che contano."""
    come = [n for n, s in stati.items() if s == 'come il Voynich']
    misur = [n for n, s in stati.items() if s in ('come il Voynich', 'non come il Voynich', 'letture discordi')]
    vere = [n for n in come if TAVOLE[n][0].startswith('vera')]
    if len(come) >= 2:
        return 'esiste un genere' if vere else 'esiste un genere, ma solo con tavole ricostruite col calcolo (nessuna tavola vera nella fascia)'
    if len(misur) >= 2:
        return 'il tratto separa il Voynich anche dalle tavole' + (' (salvo una: %s)' % come[0] if come else '')
    return 'non decidibile (meno di due tavole misurabili)'


def aggrega(fatti):
    ctrl = controlli(fatti)
    tav = OrderedDict()
    for nome in TAVOLE:
        T = OrderedDict()
        forma = None
        for a, r in _per(fatti, 'T', nome):
            T[(a[2],)] = r['ris']
            forma = forma or r['forma']
        tav[nome] = (T, forma)
    stati = OrderedDict()
    for nome, (T, forma) in tav.items():
        if TAVOLE[nome][1]:
            stati[nome] = stato_tavola(nome, T, ctrl)
    cancello_ok = bool(ctrl.get('vulgata', {}).get('passa')) and (SOLO or (ctrl.get('vulgata', {}).get('riprodotta') and ctrl.get('lingua_di_riferimento', {}).get('riprodotta')))
    return ctrl, tav, stati, bool(cancello_ok)


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


def f2(x, n=2):
    return '–' if x is None else ('%.' + str(n) + 'f') % x


def cella_md(g):
    return '%s (%s–%s)' % (f2(g['v']), f2(g['lo']), f2(g['hi']))


def fase_S(fatti):
    ctrl, tav, stati, cancello = aggrega(fatti)
    rif = None if SOLO else riferimento_voynich()
    risposta = esito(stati)
    errori = [(k[:90], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    ia57 = [(a[1], r) for a, r in _per(fatti, 'I')]
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('boot', BOOT), ('boot_controlli', BOOT_CTRL), ('semi', SEMI),
                       ('riferimento_voynich_IA46', rif), ('controlli', ctrl), ('cancello', cancello),
                       ('esito', OrderedDict([('etichetta', risposta), ('valido', cancello), ('stati', stati)])),
                       ('tavole', OrderedDict((n, OrderedDict([('origine', TAVOLE[n][0]), ('conta', TAVOLE[n][1]), ('forma', forma),
                                                               ('letture', OrderedDict((k[0], v) for k, v in T.items()))]))
                                              for n, (T, forma) in tav.items())),
                       ('misure_IA57', OrderedDict((n, OrderedDict(righe=r['righe'], misure=r['misure'], raggiunte=r['raggiunte'])) for n, r in ia57)),
                       ('errori', errori)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(out, tav, ctrl, stati, rif, risposta, cancello, ia57)
    print('esito: %s (valido: %s); errori: %d' % (risposta, cancello, len(errori)), flush=True)
    return out


def scrivi_md(out, tav, ctrl, stati, rif, risposta, cancello, ia57):
    md = ['# IA58 — Tavole di numeri ed elenchi senza ordine: esiste un genere di testo umano che non evita di ripetere la parola accanto?', '',
          'Preregistrazione: `preregistrazioni/ia58.md`. Solo numeri e nomi di tavole; nessun testo delle fonti. Le due tavole C1 e C2 sono '
          '**ricostruite col calcolo, non trascritte**; le tavole V sono **trascritte** (Project Gutenberg n. 29622, 1912).', '',
          'Misura e soglie di IA46 (O/E esatto dentro la riga, parole interne). **Fascia del Voynich:** O/E(1) centrale 0,77–1,20 con almeno 30 ripetizioni attese; '
          '**profilo piatto 2–6:** O/E(2–3) e O/E(4–6) in 0,85–1,20 e O/E(2–3) − O/E(4–6) con intervallo che contiene 0.', '']
    if rif:
        md += ['## Il Voynich (valori di IA46, non rimisurati)', '', '| cella | O/E(1) | O/E(2–3) | O/E(4–6) | C |', '|---|---|---|---|---|']
        for n, x in rif['celle'].items():
            md.append('| %s | %s | %s | %s | %s |' % (n, cella_md(x['d1']), cella_md(x['d2-3']), cella_md(x['d4-6']), cella_md(x['C'])))
        md += ['', 'Esito di IA46: %s. Lingua con senso più alta: O/E(1) %s.' % (rif['esito_IA46'], f2(rif['lingue_O_E1_max'])), '']
    md += ['## Controlli', '']
    v = ctrl.get('vulgata')
    if v:
        md.append('- **Vulgata (positivo 2 di IA46):** O/E(1) %s (%s–%s), attesi %.0f → %s%s.' % (
            f2(v['OE1']), f2(v['lo']), f2(v['hi']), v['E'], 'passa' if v['passa'] else 'NON passa',
            '' if 'IA46_OE1' not in v else '; in IA46 era %s, scarto %.4f (%s)' % (f2(v['IA46_OE1']), v['scarto_da_IA46'], 'riprodotta' if v['riprodotta'] else 'NON riprodotta')))
    lg = ctrl.get('lingua_di_riferimento')
    if lg:
        md.append('- **Lingua di IA46 con O/E(1) più alto (deve restare dov\'era):** %s: O/E(1) %s (%s–%s); in IA46 %s, scarto %.4f (%s).' % (
            lg['nome'], f2(lg['OE1']), f2(lg['lo']), f2(lg['hi']), f2(lg['IA46_OE1']), lg['scarto'], 'riprodotta' if lg['riprodotta'] else 'NON riprodotta'))
    md += ['', '| tavola | positivo A (caso): medie O/E 1, 2–3, 4–6 · semi ok | negativo A (evitamento): O/E(1) medio · semi ok | positivo B |', '|---|---|---|---|']
    for n, e in ctrl['per_tavola'].items():
        pa, na, pb = e['positivo_A'], e['negativo_A'], e['positivo_B']
        md.append('| %s | %s · %s/%s %s | %s · %s/%s %s | %s |' % (
            n, ', '.join(f2(pa['medie_OE'][g]) for g in ('d1', 'd2-3', 'd4-6')) if pa.get('medie_OE') else '–', min(pa.get('semi_d1_contiene_1', 0), pa.get('semi_C_contiene_0', 0)), pa['semi'],
            'passa' if pa['passa'] else 'NON passa', f2(na.get('OE1_medio')), na.get('semi_bene', 0), na['semi'], 'passa' if na['passa'] else 'NON passa',
            ('passa' if pb['passa'] else 'NON passa') if pb['semi'] else 'non misurabile'))
    md += ['', '**Cancello:** %s.' % ('aperto' if cancello else 'CHIUSO: gli esiti non valgono'), '',
           '## Le tavole', '', '| tavola | origine | caselle | distinte | righe con ≥10 caselle | caselle di un segno | stato |', '|---|---|---|---|---|---|---|']
    for n, (T, forma) in tav.items():
        if forma:
            md.append('| %s | %s | %d | %d | %d | %s | %s |' % (n, TAVOLE[n][0], forma['caselle'], forma['caselle_distinte'], forma['righe_con_almeno_10_caselle'],
                                                          f2(forma['quota_caselle_di_un_segno']), stati.get(n, '(descrittiva, non conta)')))
    for lett, titolo in (('A', 'Lettura A — righe finte (come la parte B di IA46)'), ('B', 'Lettura B — righe vere della tavola (solo righe con almeno 10 caselle)'),
                         ('A1', 'Sensibilità: le caselle di un segno contano (solo identica)'), ('AS', 'Sensibilità: numeri romani sottrattivi (IV, IX), lettura A'),
                         ('BS', 'Sensibilità: numeri romani sottrattivi, lettura B')):
        md += ['', '### ' + titolo, '', '| tavola | righe | attese d1 | O/E(1) | O/E(2–3) | O/E(4–6) | C | O/E(2–3) − O/E(4–6) | fascia | piatto | come il Voynich |', '|---|---|---|---|---|---|---|---|---|---|---|']
        for n, (T, forma) in tav.items():
            r = T.get((lett,))
            if r is None:
                continue
            i, g = r['identica'], r['giudizio']
            md.append('| %s | %d | %.0f | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                n, r['righe'], i['d1']['E'] or 0, cella_md(i['d1']), cella_md(i['d2-3']), cella_md(i['d4-6']), cella_md(i['C']), cella_md(r['C23']),
                '–' if g['fascia'] is None else ('sì' if g['fascia'] else 'no'), '–' if g['piatto'] is None else ('sì' if g['piatto'] else 'no'),
                'pochi dati' if not g['misurabile'] else ('SÌ' if g['come_voynich'] else 'no')))
    md += ['', '### O/E per ogni distanza 1…6 (lettura A, identica; coppie per distanza nella riga "unità")', '']
    for n, (T, forma) in tav.items():
        r = T.get(('A',))
        if r:
            md.append('- %s: unità %d, coppie %s' % (n, r['unita'], ', '.join(str(c) for c in r['coppie'])))
    md += ['', '## Esito', '', '**%s**%s.' % (risposta, '' if cancello else ' (ma il cancello dei controlli è chiuso: non vale)'), '']
    for n, s in stati.items():
        md.append('- %s: %s' % (n, s))
    if ia57:
        md += ['', '## Le sei misure mirate di IA57 sulle stesse tavole (descrittive)', '']
        for n, r in ia57:
            md.append('- %s (righe finte: %d): raggiunte %s' % (n, r['righe'], json.dumps(r['raggiunte'], default=float)))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def main():
    t0 = time.time()
    if not SOLO or 'T' in FASI or 'C' in FASI:
        TF.scarica()                           # la fonte delle tavole vere (una volta, con ripresa)
    lavori = elenco_lavori()
    fatti = esegui_tutti(lavori) if lavori else {}
    if 'S' in FASI:
        percorso = os.path.join(CACHE, 'lavori.jsonl')
        tutto = {}
        if os.path.exists(percorso):
            for riga in open(percorso, encoding='utf-8'):
                d = json.loads(riga)
                tutto[d['chiave']] = d['ris']
        fase_S(tutto)
    print('fine, %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
