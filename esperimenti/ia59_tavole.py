# -*- coding: utf-8 -*-
"""Esperimento IA59 (ia59): tavole di soli numeri, con l'epatta classica (seguito di IA58, "IA58b" nella revisione di Fable 15).

Domanda di IA58, rimasta aperta sul punto "tavole di soli numeri": esiste un genere di testo umano con senso che non evita di ripetere la
stessa parola accanto come il Voynich (O/E(1) fra 0,77 e 1,20 con almeno 30 attese e profilo piatto da 2 a 6 parole)? IA58 aveva misurato
tavole a colonne di tipo diverso (calendari, letture) e una tavola pasquale con l'epatta calcolata male; qui:
  - la tavola pasquale con l'epatta classica 11 x (numero aureo - 1) mod 30, in tre forme (E1 come IA58, D1 data in una casella, N1 sole colonne
    di numeri);
  - una seconda tavola di soli numeri, di altro genere, ricostruita col calcolo: i moti medi di sole e luna (M1 un anno per riga; M1g un giorno per riga);
  - le tavole vere di Project Gutenberg 29622 ridotte ai soli numeri (F-N, L-N), se bastano i dati (dirlo se no).
Misura, soglie e regola di lettura sono quelle di IA58 (moduli `tavole_*.py`, non modificati). Il Voynich non si misura: i valori di riferimento si
leggono da risultati/ia46_riga_sacco.json.

Mandato: voynich-ia/MANDATO_IA59.md; preregistrazione: preregistrazioni/ia59.md. Moduli nuovi: `tavole2_costruzione.py`, `tavole2_fonti.py`,
prove `tavole2_prove.py`. Niente reti ne' modelli: conti esatti e ricampionamenti.

Fasi (`FASI59`, default C,T,S):
  C  controlli: positivo e negativo per ogni tavola nelle letture A e B (il negativo B e' nuovo: serve quando decide la B), Vulgata e lingua di IA46;
  T  le tavole (lettura A righe finte, B righe vere, varianti di sensibilita');
  I  (facoltativa, solo se IA57 e' finita con il cancello passato) le sei misure mirate di IA57 sulle tavole di IA59 e di IA58, descrittive;
  S  scrittura di risultati/ia59_tavole.json e .md (solo numeri e nomi delle tavole: nessun testo delle fonti).

    nohup bash strumenti/coda.sh ia_AU "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=4:ia59" > /dev/null 2>&1 &

Variabili: PROCESSI (4), SOLO_CONTROLLI (1 = prova del codice: lunghezze di riga inventate, niente confronto con IA46), FASI59, BOOT59 (2000),
BOOT_CTRL59 (1000), SEMI59 (40), CACHE59, USCITA59, RIPRENDI (1 = salta i lavori gia' in cache).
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
import tavole_fonti as TF          # noqa: E402
import tavole_misura as TM         # noqa: E402
import tavole2_costruzione as T2C  # noqa: E402
import tavole2_fonti as T2F        # noqa: E402
import tavole_costruzione as TC    # noqa: E402
import ia58_tavole as I58          # noqa: E402   (riuso: Vulgata, lingua di riferimento, cancello IA57; non modificato)

CODICE = 'ia59'
NOME = CODICE + '_tavole'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI59', 'C,T,S').split(','))
BOOT = int(os.environ.get('BOOT59', 2000))
BOOT_CTRL = int(os.environ.get('BOOT_CTRL59', 1000))
SEMI = int(os.environ.get('SEMI59', 40))
PROCESSI = min(int(os.environ.get('PROCESSI', 4)), 4)
CACHE = os.environ.get('CACHE59', os.path.join(RADICE, 'dati', 'cache', CODICE, 'lavori'))
USCITA = os.environ.get('USCITA59', os.path.join(RADICE, 'risultati'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RIF_IA46 = I58.RIF_IA46
RIF_IA58 = os.path.join(RADICE, 'risultati', 'ia58_tavole.json')
TOLLERANZA_RIPRODUZIONE = I58.TOLLERANZA_RIPRODUZIONE

# nome -> (origine, conta per la regola di lettura)
# Contano le tre tavole "di soli numeri" (una per genere): la tavola pasquale a sole colonne di numeri, i moti medi (un anno per riga) e le feste mobili
# vere ridotte ai numeri. Le altre sono la stessa tavola in altra forma (E1, D1, M1g) o una vista non di soli numeri (L-N): si riportano, non contano.
TAVOLE = OrderedDict([
    ('N1 tavola pasquale, sole colonne di numeri', ('ricostruita col calcolo', True)),
    ('M1 moti medi di sole e luna, un anno per riga', ('ricostruita col calcolo', True)),
    ('F-N feste mobili 1912-1961, soli numeri', ('vera trascritta', True)),
    ('E1 tavola pasquale con l\'epatta classica (come IA58)', ('ricostruita col calcolo', False)),
    ('D1 tavola pasquale, la data in una casella', ('ricostruita col calcolo', False)),
    ('M1g moti medi di sole e luna, un giorno per riga', ('ricostruita col calcolo', False)),
    ('L-N tavola delle letture, soli numeri', ('vera trascritta', False)),
])
SENSIBILITA = tuple(n for n in TAVOLE if TAVOLE[n][0].startswith('ricostruita'))     # anche in numeri romani sottrattivi
# le tavole di IA58, come lo erano (nome -> origine): per rifare l'esito di IA58 con la sola C1 corretta (E1)
IA58_ORIGINI = OrderedDict([
    ('C2 calendario perpetuo a 12 mesi', 'ricostruita col calcolo'), ('V-F feste mobili 1912-1961', 'vera trascritta'),
    ('V-L tavola delle letture', 'vera trascritta'), ('V-K calendario 1912 (numeri e lettere)', 'vera trascritta')])
NOME_E1 = 'E1 tavola pasquale con l\'epatta classica (come IA58)'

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
            if nome.startswith('N1'):
                t = T2C.tavola_pasquale2('N1')
            elif nome.startswith('E1'):
                t = T2C.tavola_pasquale2('E1')
            elif nome.startswith('D1'):
                t = T2C.tavola_pasquale2('D1')
            elif nome.startswith('M1g'):
                t = T2C.moti_medi_giorni()
            elif nome.startswith('M1'):
                t = T2C.moti_medi_anni()
            elif nome.startswith('F-N'):
                t = T2F.feste_mobili_numeri()
            elif nome.startswith('L-N'):
                t = T2F.letture_numeri()
            else:
                raise KeyError(nome)
        finally:
            TC.imposta_sottrattivo(False)
        _MEM[k] = t
    return _MEM[k]


def seme_di(*parti):
    return 590000 + zlib.crc32('|'.join(str(p) for p in parti).encode()) % 100000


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


def _righe_finte_di(flusso):
    rr = SD.righe_finte(flusso[:SD.TETTO_PAROLE], lunghezze())
    return rr, TM.unita_righe(len(rr))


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
            return I58.lav_V()
        if k == 'Lg':
            return I58.lav_Lg(arg[1])
        if k == 'I':
            return lav_I(arg[1])
        if k == 'I8':                      # le tavole di IA58 (la fase I di IA58 non era stata fatta)
            return I58.lav_I(arg[1])
    except Exception:
        import traceback
        return {'tipo': arg[0], 'errore': traceback.format_exc()[-700:], 'arg': [str(a)[:80] for a in arg]}
    raise KeyError(arg)


def chiave_lavoro(arg):
    return json.dumps(arg, ensure_ascii=False, default=str)


def elenco_lavori():
    L = []
    if 'C' in FASI:
        L.append(('V',))
        if not SOLO:
            L.append(('Lg', I58.lingua_di_riferimento()[0]))
        for nome in TAVOLE:
            for s in range(1, SEMI + 1):
                L += [('P', nome, 'A', s), ('N', nome, 'A', s)]
            for s in range(1, SEMI // 2 + 1):
                L += [('P', nome, 'B', s), ('N', nome, 'B', s)]
    if 'T' in FASI:
        for nome in TAVOLE:
            L += [('T', nome, 'A'), ('T', nome, 'B'), ('T', nome, 'A1')]
        for nome in SENSIBILITA:
            L += [('T', nome, 'AS'), ('T', nome, 'BS')]
    if 'I' in FASI:
        if SOLO or I58.ia57_passato():
            for nome in TAVOLE:
                if TAVOLE[nome][1] or nome == NOME_E1:
                    L.append(('I', nome))
            for nome, (orig, conta) in I58.TAVOLE.items():
                if conta or nome.startswith('V-insieme'):
                    L.append(('I8', nome))
        else:
            print('fase I saltata: IA57 non e\' finita con il cancello passato (%s)' % I58.RIF_IA57, flush=True)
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
    peso = {'I': 0, 'I8': 0, 'Lg': 0, 'V': 0, 'T': 1, 'P': 2, 'N': 2}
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
            e['positivo_' + lett] = TM.valuta_pos([r['ris'] for a, r in _per(fatti, 'P', nome, lett)])
            e['negativo_' + lett] = TM.valuta_neg([r['ris'] for a, r in _per(fatti, 'N', nome, lett)])
        per_t[nome] = e
    c['per_tavola'] = per_t
    return c


def stato_tavola(nome, T, C):
    """Etichetta per una tavola: 'come il Voynich', 'non come il Voynich', 'pochi dati', 'letture discordi' o 'controllo non passato'.
    Chiarimento della preregistrazione di IA58 (due frasi discordi): lo stato lo decide la lettura A se misurabile (30 ripetizioni attese);
    se la A e' 'pochi dati' decide la B, se misurabile. Contano SEMPRE i controlli della lettura che decide: positivo e negativo di quella lettura
    (per la B il negativo B e' nuovo rispetto a IA58). La B, se misurabile e coi suoi controlli passati, deve concordare con la A."""
    A = T.get(('A',))
    B = T.get(('B',))
    cp = C['per_tavola'][nome]
    a_ok = A is not None and A['giudizio']['misurabile']
    b_ok = bool(B is not None and B['giudizio']['misurabile'] and cp['positivo_B'].get('passa') and cp['negativo_B'].get('passa'))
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


def esito(stati, origini):
    """Regola di lettura di IA58, senza cambiamenti. stati = {nome: etichetta} delle tavole che contano; origini = {nome: origine}."""
    come = [n for n, s in stati.items() if s == 'come il Voynich']
    misur = [n for n, s in stati.items() if s in ('come il Voynich', 'non come il Voynich', 'letture discordi')]
    vere = [n for n in come if origini[n].startswith('vera')]
    if len(come) >= 2:
        return 'esiste un genere' if vere else 'esiste un genere, ma solo con tavole ricostruite col calcolo (nessuna tavola vera nella fascia)'
    if len(misur) >= 2:
        return 'il tratto separa il Voynich anche dalle tavole' + (' (salvo una: %s)' % come[0] if come else '')
    return 'non decidibile (meno di due tavole misurabili)'


def esito_ia58_corretto(stati_ia59):
    """L'esito di IA58 rifatto con la sola tavola pasquale corretta: C1 diventa E1; C2, V-F, V-L, V-K restano come in IA58 (dal file di IA58)."""
    if not os.path.exists(RIF_IA58) or NOME_E1 not in stati_ia59:
        return None
    d = json.load(open(RIF_IA58, encoding='utf-8'))
    st = OrderedDict([(NOME_E1, stati_ia59[NOME_E1])])
    orig = OrderedDict([(NOME_E1, 'ricostruita col calcolo')])
    for n, o in IA58_ORIGINI.items():
        if n in d['esito']['stati']:
            st[n] = d['esito']['stati'][n]
            orig[n] = o
    return OrderedDict([('stati', st), ('etichetta', esito(st, orig)), ('IA58_originale', d['esito']['etichetta'])])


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
    stati_tutti = OrderedDict((nome, stato_tavola(nome, T, ctrl)) for nome, (T, forma) in tav.items())
    stati = OrderedDict((n, s) for n, s in stati_tutti.items() if TAVOLE[n][1])
    cancello_ok = bool(ctrl.get('vulgata', {}).get('passa')) and (SOLO or (ctrl.get('vulgata', {}).get('riprodotta') and ctrl.get('lingua_di_riferimento', {}).get('riprodotta')))
    return ctrl, tav, stati, stati_tutti, bool(cancello_ok)


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


f2 = I58.f2
cella_md = I58.cella_md


def fase_S(fatti):
    ctrl, tav, stati, stati_tutti, cancello = aggrega(fatti)
    rif = None if SOLO else I58.riferimento_voynich()
    origini = OrderedDict((n, TAVOLE[n][0]) for n in TAVOLE)
    risposta = esito(stati, origini)
    corretto = esito_ia58_corretto(stati_tutti)
    errori = [(k[:90], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    ia57 = [(a[1], r) for a, r in _per(fatti, 'I')] + [(a[1], r) for a, r in _per(fatti, 'I8')]
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('boot', BOOT), ('boot_controlli', BOOT_CTRL), ('semi', SEMI),
                       ('riferimento_voynich_IA46', rif), ('controlli', ctrl), ('cancello', cancello),
                       ('esito', OrderedDict([('etichetta', risposta), ('valido', cancello), ('stati', stati), ('stati_tutte_le_tavole', stati_tutti)])),
                       ('IA58_con_la_tavola_pasquale_corretta', corretto),
                       ('tavole', OrderedDict((n, OrderedDict([('origine', TAVOLE[n][0]), ('conta', TAVOLE[n][1]), ('forma', forma),
                                                               ('letture', OrderedDict((k[0], v) for k, v in T.items()))]))
                                              for n, (T, forma) in tav.items())),
                       ('misure_IA57', OrderedDict((n, OrderedDict(righe=r['righe'], misure=r['misure'], raggiunte=r['raggiunte'])) for n, r in ia57)),
                       ('errori', errori)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(out, tav, ctrl, stati, stati_tutti, rif, risposta, corretto, cancello, ia57)
    print('esito: %s (valido: %s); errori: %d' % (risposta, cancello, len(errori)), flush=True)
    return out


def scrivi_md(out, tav, ctrl, stati, stati_tutti, rif, risposta, corretto, cancello, ia57):
    md = ['# IA59 — Tavole di soli numeri, con l\'epatta classica: esiste un genere di testo umano che non evita di ripetere la parola accanto?', '',
          'Preregistrazione: `preregistrazioni/ia59.md`. Solo numeri e nomi di tavole; nessun testo delle fonti. Le tavole N1, E1, D1, M1, M1g sono '
          '**ricostruite col calcolo, non trascritte**; F-N e L-N sono viste di numeri di tavole **trascritte** (Project Gutenberg n. 29622, 1912).', '',
          'Misura e soglie di IA46 e di IA58 (O/E esatto dentro la riga, parole interne). **Fascia del Voynich:** O/E(1) centrale 0,77–1,20 con almeno 30 ripetizioni attese; '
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
    md += ['', '| tavola | positivo A (caso): medie O/E 1, 2–3, 4–6 · semi ok | negativo A: O/E(1) medio · semi ok | positivo B | negativo B |', '|---|---|---|---|---|']
    for n, e in ctrl['per_tavola'].items():
        pa, na, pb, nb = e['positivo_A'], e['negativo_A'], e['positivo_B'], e['negativo_B']
        md.append('| %s | %s · %s/%s %s | %s · %s/%s %s | %s | %s |' % (
            n, ', '.join(f2(pa['medie_OE'][g]) for g in ('d1', 'd2-3', 'd4-6')) if pa.get('medie_OE') else '–', min(pa.get('semi_d1_contiene_1', 0), pa.get('semi_C_contiene_0', 0)), pa['semi'],
            'passa' if pa['passa'] else 'NON passa', f2(na.get('OE1_medio')), na.get('semi_bene', 0), na['semi'], 'passa' if na['passa'] else 'NON passa',
            ('passa' if pb['passa'] else 'NON passa') if pb['semi'] else 'non misurabile', ('passa' if nb['passa'] else 'NON passa') if nb['semi'] else 'non misurabile'))
    md += ['', '**Cancello:** %s.' % ('aperto' if cancello else 'CHIUSO: gli esiti non valgono'), '',
           '## Le tavole (quante caselle ci sono: se i dati bastano)', '', '| tavola | origine | caselle | distinte | righe con ≥10 caselle | caselle di un segno | attese d1 in lettura A | attese d1 in lettura B | stato |', '|---|---|---|---|---|---|---|---|---|']
    for n, (T, forma) in tav.items():
        if forma:
            ea = (T.get(('A',)) or {}).get('identica', {}).get('d1', {}).get('E')
            eb = (T.get(('B',)) or {}).get('identica', {}).get('d1', {}).get('E')
            md.append('| %s | %s | %d | %d | %d | %s | %s | %s | %s |' % (n, TAVOLE[n][0], forma['caselle'], forma['caselle_distinte'], forma['righe_con_almeno_10_caselle'],
                                                                   f2(forma['quota_caselle_di_un_segno']), '–' if ea is None else '%.0f' % ea, '–' if eb is None else '%.0f' % eb,
                                                                   stati_tutti.get(n, '?') + ('' if TAVOLE[n][1] else ' (non conta)')))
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
    md += ['', '### O/E per distanza (lettura A, identica: coppie per distanza 1…6 nella riga "unità")', '']
    for n, (T, forma) in tav.items():
        r = T.get(('A',))
        if r:
            md.append('- %s: unità %d, coppie %s' % (n, r['unita'], ', '.join(str(c) for c in r['coppie'])))
    md += ['', '## Esito', '', '**%s**%s.' % (risposta, '' if cancello else ' (ma il cancello dei controlli è chiuso: non vale)'), '']
    for n, s in stati.items():
        md.append('- %s: %s' % (n, s))
    if corretto:
        md += ['', '### L\'esito di IA58 rifatto con la sola tavola pasquale corretta (descrittivo)', '',
               'IA58 aveva: **%s**. Con E1 al posto di C1 (le altre tavole come in IA58): **%s**.' % (corretto['IA58_originale'], corretto['etichetta']), '']
        for n, s in corretto['stati'].items():
            md.append('- %s: %s' % (n, s))
    if ia57:
        md += ['', '## Le sei misure mirate di IA57 sulle tavole di IA59 e di IA58 (descrittive)', '']
        for n, r in ia57:
            md.append('- %s (righe finte: %d): raggiunte %s' % (n, r['righe'], json.dumps(r['raggiunte'], default=float)))
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def main():
    t0 = time.time()
    if 'T' in FASI or 'C' in FASI:
        TF.scarica()                           # la fonte delle tavole vere (gia' in cache da IA58; si riscarica solo se manca)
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
