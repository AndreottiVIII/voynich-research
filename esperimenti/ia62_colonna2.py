# -*- coding: utf-8 -*-
"""Esperimento IA62 (ia62): la casella "colonna 2": forma di posizione o legame fra righe vicine?

Nel Voynich una sola casella della prova della colonna (IA61) esce oltre il caso: "stessi primi 2 segni, colonna 2", rapporto 1,25 fra righe di fila (e3a29).
Se la seconda parola della riga ha forme sue in tutto il libro (e337), l'eccesso c'e' anche fra righe lontane: e' una *forma di posizione*. Se c'e' un blocco di tavola
o un legame fra righe di fila, l'eccesso c'e' solo fra righe vicine: e' *vicinanza*.

Misura: quella di IA61 (nullo esatto: parole interne rimescolate dentro le due righe), con tre generi di coppie (fila, stessa pagina in paragrafi diversi, pagine diverse della
stessa sezione), quattro colonne, due chiavi; decide "stessi primi 2 segni, colonna 2". In piu': il Voynich letto con la regola usata per le tavole in IA61 (misura nuova).
Mandato: voynich-ia/MANDATO_IA62.md; preregistrazione: preregistrazioni/ia62.md. Moduli: `colonna2_misura.py` (misura, varianza esatta, intervalli), `colonna2_dati.py`
(strutture, sacchi e testi dei controlli); prove `colonna2_prove.py`. Riusati senza modificarli: `colonna_misura.py`, `colonna_testi.py`, `sacco_dati.py`. Niente reti ne' modelli.

Fasi (`FASI62`, default C,V,S):
  C  controlli (cancello) nel sacco con la struttura (pagine, sezioni, paragrafi, lunghezze) del manoscritto: negativo, posizione, vicinanza (F-N e E1), piu' due controlli
     descrittivi (misto, negativo con lessico di pagina);
  V  il manoscritto: SOLO se il cancello e' aperto (se e' chiuso il Voynich non si guarda);
  S  scrittura di risultati/ia62_colonna2.json e .md (solo numeri: nessun testo del manoscritto).

    nohup bash strumenti/coda.sh ia_AX "PY=dati/cache/.venv_lm/Scripts/python,PROCESSI=3:ia62" > /dev/null 2>&1 &

Variabili: PROCESSI (3), SOLO_CONTROLLI (1 = prova del codice: struttura inventata, niente manoscritto), FASI62, SEMI62 (200), BOOT62 (2000), BOOT_V62 (4000), LIV62 (0,98), SEME0_62 (0: numero dei semi gia' usati, per una seconda serie indipendente),
CACHE62, USCITA62, RIPRENDI (1 = salta i lavori gia' in cache).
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
import colonna_misura as CM      # noqa: E402
import colonna_testi as CT       # noqa: E402
import colonna2_dati as CD       # noqa: E402
import colonna2_misura as C2     # noqa: E402

CODICE = 'ia62'
NOME = CODICE + '_colonna2'
SOLO = os.environ.get('SOLO_CONTROLLI') == '1'
FASI = set(os.environ.get('FASI62', 'C,V,S').split(','))
SEMI = int(os.environ.get('SEMI62', 200))
SEME0 = int(os.environ.get('SEME0_62', 0))
BOOT = int(os.environ.get('BOOT62', 2000))
BOOT_V = int(os.environ.get('BOOT_V62', 4000))
LIV = os.environ.get('LIV62', '0.98')
PROCESSI = min(int(os.environ.get('PROCESSI', 3)), 4)
CACHE = os.environ.get('CACHE62', os.path.join(RADICE, 'dati', 'cache', CODICE, 'lavori'))
USCITA = os.environ.get('USCITA62', os.path.join(RADICE, 'risultati'))
RIPRENDI = os.environ.get('RIPRENDI') == '1'
RIF_E3A29 = CT.RIF_E3A29
DOSE_TAVOLA = 0.05                     # quota di coppie di fila di righe di tavola nel controllo "vicinanza" (IA61: circa 1,25)
RAPPORTO_POSIZIONE = 1.25              # taratura del controllo "posizione"
RICONOSCIUTO = 0.9                     # quota minima di semi in cui un controllo e' riconosciuto
Z_MEDIO_MAX = 0.5                      # negativo: la media dei z di ogni casella sta entro questo valore da zero
TARATURA = (1.15, 1.35)                # i controlli positivi devono dare, in media, un rapporto di fila in questo intervallo
TOLL_RAPPORTO = 0.02                   # riproduzione dell'e3a29
ATTESO = OrderedDict([('N', 'nessun eccesso'), ('P', 'posizione'), ('VF', 'vicinanza'), ('VE', 'vicinanza')])
DESCRITTIVI = ('M', 'NP')
NOMI_CONTROLLI = OrderedDict([('N', 'negativo (sacco semplice)'), ('P', 'posizione (seconda parola con distribuzione sua, tarata 1,25)'),
                              ('VF', 'vicinanza (5% di coppie di tavola F-N a blocchi)'), ('VE', 'vicinanza (5% di coppie di tavola E1 a blocchi)'),
                              ('M', 'misto (posizione 1,12 e 2,5% di F-N), descrittivo'), ('NP', 'negativo con lessico di pagina, descrittivo')])

_MEM = {}


def seme_di(*parti):
    return 620000 + zlib.crc32('|'.join(str(p) for p in parti).encode()) % 100000


def struttura():
    if 'str' not in _MEM:
        _MEM['str'] = CD.struttura_sintetica_pagine() if SOLO else CD.struttura_voynich_pagine()
    return _MEM['str']


def posizione(bersaglio):
    k = ('pos', bersaglio)
    if k not in _MEM:
        zp = CT.sacco('zipf')
        lam = CD.lam_per_rapporto(zp, CD.lunghezze_coppie(struttura()), bersaglio)
        _MEM[k] = (lam, CD.SaccoPosizione(zp, lam))
    return _MEM[k]


# --------------------------------------------------------------------------- lavori
def compatto(r):
    """Dai risultati di `misura`: le otto caselle per genere (osservate, attese, rapporto, z) e la casella decisiva con gli intervalli."""
    celle = OrderedDict()
    for kn, x in r['celle'].items():
        for cn, g in x.items():
            for gen, v in g.items():
                celle['%s | %s | %s' % (kn, cn, gen)] = [v['osservate'], v['attese'], v['rapporto'], v['z_esatto']]
    return OrderedDict([('coppie', r['coppie']), ('righe', r['righe']), ('pagine', r['pagine']), ('paragrafi', r['paragrafi']), ('sezioni', r['sezioni']), ('celle', celle), ('intervalli', r['intervalli']), ('etichette', r.get('etichette')), ('etichette_letterali', r.get('etichette_letterali'))])


def lav_controllo(tipo, seme):
    rng = np.random.default_rng(seme_di(tipo, seme))
    S, zp = struttura(), CT.sacco('zipf')
    extra = OrderedDict()
    if tipo == 'N':
        testo = CD.testo_sacco(S, zp, rng)
    elif tipo == 'P':
        lam, pos = posizione(RAPPORTO_POSIZIONE)
        testo = CD.testo_sacco(S, zp, rng, pos)
        extra['lam'] = lam
    elif tipo in ('VF', 'VE'):
        testo, pian = CD.testo_vicinanza(S, CT.tavola(CD.TAV_FN if tipo == 'VF' else CD.TAV_E1), DOSE_TAVOLA, zp, rng)
        extra['coppie_di_tavola'] = pian
        extra['quota_di_tavola'] = pian / CD.coppie_di_fila(S)
    elif tipo == 'M':
        lam, pos = posizione(1.12)
        testo, pian = CD.testo_vicinanza(S, CT.tavola(CD.TAV_FN), DOSE_TAVOLA / 2, zp, rng, pos)
        extra['coppie_di_tavola'] = pian
        extra['quota_di_tavola'] = pian / CD.coppie_di_fila(S)
    elif tipo == 'NP':
        testo = CD.testo_pagine(S, zp, rng)
    else:
        raise KeyError(tipo)
    r = C2.misura(C2.Testo(testo), B=BOOT, seme=seme_di('boot', tipo, seme))
    out = compatto(r)
    out.update({'tipo': tipo, 'seme': seme})
    out.update(extra)
    return out


def lav_V():
    """Il manoscritto (solo dopo il cancello): tre generi, tutte le caselle, riproduzione dell'e3a29, regola di IA61, sezione per sezione."""
    paragrafi = CD.testo_voynich()
    testo = C2.Testo(paragrafi)
    r = C2.misura(testo, B=BOOT_V, seme=seme_di('boot', 'V'), tutte=True)
    ref = json.load(open(RIF_E3A29, encoding='utf-8'))
    N_ref = ref['coppie_di_righe']
    confronto, ok = OrderedDict(), (r['coppie']['fila'] == N_ref)
    for kn, x in ref['misure'].items():
        for cn, v in x.items():
            c = r['celle'][kn][cn]['fila']
            o_ref = round(v['osservata'] * N_ref)
            d = OrderedDict([('osservate_uguali', bool(abs(c['osservate'] - o_ref) < 1e-9)), ('osservate', c['osservate']), ('osservate_e3a29', o_ref),
                             ('rapporto', c['rapporto']), ('rapporto_e3a29', v['rapporto']), ('scarto_rapporto', abs(c['rapporto'] - v['rapporto']))])
            d['ok'] = bool(d['osservate_uguali'] and d['scarto_rapporto'] <= TOLL_RAPPORTO)
            ok = ok and d['ok']
            confronto['%s | %s' % (kn, cn)] = d
    # la misura di IA61 (regola per le tavole) sul manoscritto: l'etichetta sarebbe "colonne deboli"?
    ia61 = CM.misura([rows for _, _, rows in paragrafi])
    cella = ia61['celle']['stessi primi 2 segni']['colonna 2']
    # sezione per sezione (descrittivo): fila e lontane per la casella decisiva
    per_sezione = OrderedDict()
    for sez in sorted({s for _, s, _ in paragrafi}):
        sott = [p for p in paragrafi if p[1] == sez]
        try:
            t = C2.Testo(sott)
            if t.R < 20 or t.N['fila'] < 10:
                per_sezione[sez] = OrderedDict([('righe', t.R), ('coppie', t.N), ('nota', 'troppo poco')])
                continue
            rs = C2.misura(t, B=1000, seme=seme_di('boot', 'V', sez), con_varianza=False)
            d = rs['intervalli']['stessi primi 2 segni | colonna 2']
            c = rs['celle']['stessi primi 2 segni']['colonna 2']
            per_sezione[sez] = OrderedDict([('righe', t.R), ('coppie', t.N), ('rapporti', OrderedDict((g, c[g]['rapporto']) for g in C2.GENERI)),
                                            ('ic95', OrderedDict((g, d['rapporto'][g]['0.95']) for g in C2.GENERI)), ('etichette', rs['etichette'])])
        except Exception as e:     # una sezione troppo piccola non ferma il resto
            per_sezione[sez] = OrderedDict([('errore', str(e)[:200])])
    out = compatto(r)
    out.update({'tipo': 'V', 'riproduzione_e3a29': OrderedDict([('coppie', r['coppie']['fila']), ('coppie_e3a29', N_ref), ('riprodotta', bool(ok)), ('confronto', confronto)]),
                'regola_ia61': OrderedDict([('etichetta', ia61['etichetta']), ('segnalate', ia61['segnalate']),
                                            ('colonna2_prefisso', OrderedDict((k, cella[k]) for k in ('osservate', 'attese', 'rapporto', 'z_coppia', 'z_riga', 'esito', 'forte')))]),
                'per_sezione': per_sezione})
    return out


def esegui_lavoro(arg):
    try:
        if arg[0] == 'V':
            return lav_V()
        return lav_controllo(arg[0], arg[1])
    except Exception:
        import traceback
        return {'tipo': arg[0], 'errore': traceback.format_exc()[-900:], 'arg': [str(a)[:80] for a in arg]}


def chiave_lavoro(arg):
    return json.dumps(list(arg), ensure_ascii=False, default=str)


def elenco_controlli():
    return [(t, s) for s in range(SEME0 + 1, SEME0 + SEMI + 1) for t in list(ATTESO) + list(DESCRITTIVI)]


def _carica():
    percorso = os.path.join(CACHE, 'lavori.jsonl')
    fatti = {}
    if os.path.exists(percorso):
        for riga in open(percorso, encoding='utf-8'):
            d = json.loads(riga)
            fatti[d['chiave']] = d['ris']
    return fatti


def esegui_tutti(lavori):
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, 'lavori.jsonl')
    fatti = {k: r for k, r in _carica().items() if RIPRENDI and 'errore' not in r}
    da_fare = [a for a in lavori if chiave_lavoro(a) not in fatti]
    print('lavori: %d (%d gia fatti), %d processi%s' % (len(lavori), len(lavori) - len(da_fare), PROCESSI, ', SOLO_CONTROLLI' if SOLO else ''), flush=True)
    t0 = time.time()
    with open(percorso, 'a', encoding='utf-8', newline='\n') as f, get_context('spawn').Pool(PROCESSI) as pool:
        for i, (a, r) in enumerate(zip(da_fare, pool.imap(esegui_lavoro, da_fare, chunksize=1)), 1):
            f.write(json.dumps({'chiave': chiave_lavoro(a), 'ris': r}, ensure_ascii=False, default=float) + '\n')
            f.flush()
            fatti[chiave_lavoro(a)] = r
            if 'errore' in r:
                print('ERRORE in %s: %s' % (a[:2], r['errore'][-300:]), flush=True)
            if i % 20 == 0 or i == len(da_fare):
                print('  %d/%d lavori, %.0f s' % (i, len(da_fare), time.time() - t0), flush=True)
    return fatti


# --------------------------------------------------------------------------- esiti
def _per(fatti, tipo):
    out = []
    for k, r in fatti.items():
        if json.loads(k)[0] == tipo and 'errore' not in r:
            out.append(r)
    return out


def riassunto_controllo(rs, liv=LIV):
    """Per un tipo di controllo: quote di etichette, rapporti medi, dispersione fra semi, errore standard medio del bootstrap, z medio di ogni casella."""
    n = len(rs)
    if not n:
        return OrderedDict([('semi', 0)])
    chiave = 'stessi primi 2 segni | colonna 2'
    et = [r['etichette'][liv] for r in rs]
    quote = OrderedDict((e, et.count(e) / n) for e in ('nessun eccesso', 'posizione', 'vicinanza', 'misto'))
    rap = {g: np.array([r['celle']['stessi primi 2 segni | colonna 2 | %s' % g][2] for r in rs], dtype=float) for g in C2.GENERI}
    diff = rap['fila'] - rap['lontane']
    se = {g: float(np.mean([r['intervalli'][chiave]['se_rapporto'][g] for r in rs])) for g in C2.GENERI}
    se_diff = float(np.mean([r['intervalli'][chiave]['fila_meno_lontane']['se'] for r in rs]))
    zs = OrderedDict()
    for k in rs[0]['celle']:
        v = [r['celle'][k][3] for r in rs if r['celle'][k][3] is not None]
        zs[k] = float(np.mean(v)) if v else None
    z_sd = OrderedDict((k, float(np.std([r['celle'][k][3] for r in rs if r['celle'][k][3] is not None], ddof=1))) for k in rs[0]['celle'] if len(rs) > 1)
    letterali = OrderedDict((l, OrderedDict((e, [r['etichette_letterali'][l] for r in rs].count(e) / n) for e in ('nessun eccesso', 'posizione', 'vicinanza', 'misto'))) for l in ('0.9', '0.95', '0.98'))
    per_livello = OrderedDict((l, OrderedDict((e, [r['etichette'][l] for r in rs].count(e) / n) for e in ('nessun eccesso', 'posizione', 'vicinanza', 'misto'))) for l in ('0.9', '0.95', '0.98'))
    cop = OrderedDict((g, float(np.mean([r['intervalli'][chiave]['rapporto'][g][liv][0] <= 1.0 <= r['intervalli'][chiave]['rapporto'][g][liv][1] for r in rs]))) for g in C2.GENERI)
    return OrderedDict([('semi', n), ('quote', quote), ('quote_per_livello', per_livello), ('quote_regola_letterale_per_livello', letterali), ('rapporto_medio', OrderedDict((g, float(rap[g].mean())) for g in C2.GENERI)),
                        ('rapporto_sd_fra_semi', OrderedDict((g, float(rap[g].std(ddof=1))) for g in C2.GENERI)), ('differenza_fila_meno_lontane_media', float(diff.mean())),
                        ('differenza_sd_fra_semi', float(diff.std(ddof=1))), ('se_bootstrap_medio', OrderedDict(list(se.items()) + [('fila_meno_lontane', se_diff)])),
                        ('quota_intervallo_contiene_1', cop), ('z_medio_per_casella', zs), ('z_sd_per_casella', z_sd),
                        ('coppie_medie', OrderedDict((g, float(np.mean([r['coppie'][g] for r in rs]))) for g in C2.GENERI)),
                        ('quota_di_tavola_media', float(np.mean([r['quota_di_tavola'] for r in rs])) if 'quota_di_tavola' in rs[0] else None)])


def gate(fatti):
    rs = OrderedDict((t, riassunto_controllo(_per(fatti, t))) for t in list(ATTESO) + list(DESCRITTIVI))
    cond = OrderedDict()
    for t, atteso in ATTESO.items():
        x = rs[t]
        if not x['semi']:
            cond[t] = OrderedDict([('atteso', atteso), ('passa', False), ('nota', 'nessun seme')])
            continue
        q = x['quote'][atteso]
        c = OrderedDict([('atteso', atteso), ('semi', x['semi']), ('quota_riconosciuta', q), ('riconosciuto', bool(q >= RICONOSCIUTO))])
        if t == 'N':
            zm = max(abs(v) for v in x['z_medio_per_casella'].values() if v is not None)
            c['z_medio_massimo'] = zm
            c['z_ok'] = bool(zm <= Z_MEDIO_MAX)
            c['passa'] = bool(c['riconosciuto'] and c['z_ok'])
        else:
            rm = x['rapporto_medio']['fila']
            c['rapporto_fila_medio'] = rm
            c['tarato'] = bool(TARATURA[0] <= rm <= TARATURA[1])
            c['passa'] = bool(c['riconosciuto'] and c['tarato'])
        cond[t] = c
    aperto = all(c['passa'] for c in cond.values())
    return OrderedDict([('aperto', bool(aperto)), ('condizioni', cond), ('riassunti', rs)])


def _scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=float)
        f.write('\n')


def f2(x, nd=2):
    return '–' if x is None else ('%.' + str(nd) + 'f') % x


def scrivi_md(out):
    g = out['cancello']
    md = ['# IA62 — La casella «colonna 2»: forma di posizione o legame fra righe vicine?', '',
          'Preregistrazione: `preregistrazioni/ia62.md`. Solo numeri; nessun testo del manoscritto. Misura di IA61 (nullo esatto: parole interne rimescolate dentro le due righe) con tre generi '
          'di coppie: **fila** (righe di fila, la misura di IA61), **pagina** (stessa pagina, paragrafi diversi, intermedio), **lontane** (pagine diverse della stessa sezione, decide). '
          'Intervalli: bootstrap sulle pagine, livello %s%%.' % int(round(100 * float(out['livello']))), '',
          '## Cancello (controlli nel sacco con la struttura del manoscritto)', '',
          '| controllo | semi | atteso | quota riconosciuta | rapporto di fila medio | passa |', '|---|---|---|---|---|---|']
    for t, c in g['condizioni'].items():
        md.append('| %s | %s | %s | %s | %s | %s |' % (NOMI_CONTROLLI[t], c.get('semi', '–'), c['atteso'], f2(c.get('quota_riconosciuta')), f2(c.get('rapporto_fila_medio')), 'sì' if c['passa'] else 'NO'))
    md += ['', '**Cancello: %s.**' % ('aperto' if g['aperto'] else 'CHIUSO: il manoscritto non si guarda'), '',
           '### Potenza: che cosa vede la regola, per controllo e per livello dell\'intervallo (quota di semi con ciascuna etichetta)', '',
           '| controllo | livello | nessun eccesso | posizione | vicinanza | misto |', '|---|---|---|---|---|---|']
    for t, x in g['riassunti'].items():
        if not x['semi']:
            continue
        for l, q in x['quote_per_livello'].items():
            md.append('| %s | %s | %s | %s | %s | %s |' % (t, l, f2(q['nessun eccesso']), f2(q['posizione']), f2(q['vicinanza']), f2(q['misto'])))
    md += ['', '### Rapporti medi, dispersione fra semi ed errore standard del bootstrap (casella decisiva)', '',
           '| controllo | fila | pagina | lontane | sd fra semi: fila | lontane | fila − lontane | se bootstrap: fila | lontane | fila − lontane | coppie: fila / pagina / lontane |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for t, x in g['riassunti'].items():
        if not x['semi']:
            continue
        r, s, b, cp = x['rapporto_medio'], x['rapporto_sd_fra_semi'], x['se_bootstrap_medio'], x['coppie_medie']
        md.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %.0f / %.0f / %.0f |' % (t, f2(r['fila']), f2(r['pagina']), f2(r['lontane']), f2(s['fila']), f2(s['lontane']),
                                                                                          f2(x['differenza_sd_fra_semi']), f2(b['fila']), f2(b['lontane']), f2(b['fila_meno_lontane']), cp['fila'], cp['pagina'], cp['lontane']))
    V = out.get('voynich')
    md += ['', '## Il manoscritto', '']
    if V is None:
        md += ['Non guardato: il cancello è chiuso (o la fase V non è stata chiesta).', '']
    else:
        rp = V['riproduzione_e3a29']
        md += ['Righe che entrano: %d, pagine %d, paragrafi %d, sezioni %d. Coppie: fila %d (e3a29: %d), pagina %.0f, lontane %.0f. **%s** il rapporto di fila dell\'e3a29.' % (
            V['righe'], V['pagine'], V['paragrafi'], V['sezioni'], V['coppie']['fila'], rp['coppie_e3a29'], V['coppie']['pagina'], V['coppie']['lontane'],
            'Riprodotto' if rp['riprodotta'] else 'NON riprodotto'), '',
               '| chiave · colonna | genere | osservate | attese | rapporto | z esatto | intervallo %s%% |' % int(round(100 * float(out['livello']))), '|---|---|---|---|---|---|---|']
        for k, c in V['celle'].items():
            kn, cn, gen = k.split(' | ')
            ic = V['intervalli'].get('%s | %s' % (kn, cn), {}).get('rapporto', {}).get(gen, {}).get(out['livello'])
            md.append('| %s · %s | %s | %.0f | %.1f | %s | %s | %s |' % (kn, cn, gen, c[0], c[1], f2(c[2]), f2(c[3], 1), ('%s – %s' % (f2(ic[0]), f2(ic[1]))) if ic else '–'))
        d = V['intervalli']['stessi primi 2 segni | colonna 2']
        md += ['', '### La casella decisiva («stessi primi 2 segni», colonna 2)', '',
               '| quantità | valore | intervallo |', '|---|---|---|']
        for g_ in C2.GENERI:
            md.append('| rapporto, %s | %s | %s – %s |' % (g_, f2(V['celle']['stessi primi 2 segni | colonna 2 | %s' % g_][2]), f2(d['rapporto'][g_][out['livello']][0]), f2(d['rapporto'][g_][out['livello']][1])))
        for nome in ('fila_meno_lontane', 'fila_meno_pagina', 'pagina_meno_lontane'):
            md.append('| differenza %s | %s | %s – %s |' % (nome.replace('_', ' '), f2(d[nome]['valore']), f2(d[nome]['ic'][out['livello']][0]), f2(d[nome]['ic'][out['livello']][1])))
        md += ['', '**Etichetta (regola preregistrata, livello %s): %s.** Altri livelli: %s. Con la regola letterale del mandato (vicinanza = differenza fila - lontane diversa da 0): %s (altri livelli: %s).' % (
            out['livello'], V['etichette'][out['livello']], '; '.join('%s → %s' % (l, e) for l, e in V['etichette'].items()), V['etichette_letterali'][out['livello']],
            '; '.join('%s → %s' % (l, e) for l, e in V['etichette_letterali'].items())), '']
        r61 = V['regola_ia61']
        md += ['### Il manoscritto con la regola di IA61 (misura nuova, quella usata per le tavole)', '',
               'Etichetta: **%s**. Caselle segnalate: %s. Casella «stessi primi 2 segni, colonna 2»: osservate %d, attese %.1f, rapporto %s, z per coppia %s, z di riga %s, esito %s.' % (
                   r61['etichetta'], '; '.join(s.replace('|', ' · ') for s in r61['segnalate']) or 'nessuna', r61['colonna2_prefisso']['osservate'], r61['colonna2_prefisso']['attese'],
                   f2(r61['colonna2_prefisso']['rapporto']), f2(r61['colonna2_prefisso']['z_coppia'], 1), f2(r61['colonna2_prefisso']['z_riga'], 1), r61['colonna2_prefisso']['esito']), '',
               '### Sezione per sezione (descrittivo; intervalli 95%)', '', '| sezione | righe | rapporto fila | lontane | etichetta (95%) |', '|---|---|---|---|---|']
        for s, x in V['per_sezione'].items():
            if 'rapporti' in x:
                md.append('| %s | %d | %s (%s – %s) | %s (%s – %s) | %s |' % (s, x['righe'], f2(x['rapporti']['fila']), f2(x['ic95']['fila'][0]), f2(x['ic95']['fila'][1]),
                                                                               f2(x['rapporti']['lontane']), f2(x['ic95']['lontane'][0]), f2(x['ic95']['lontane'][1]), x['etichette']['0.95']))
            else:
                md.append('| %s | %s | – | – | %s |' % (s, x.get('righe', '–'), x.get('nota', x.get('errore', '–'))))
        md.append('')
    md += ['## Limiti', '',
           '- La casella decisiva è una sola; le altre sette si riportano ma non decidono.',
           '- I controlli sono sacchi di parole indipendenti con la struttura del manoscritto: non hanno l\'ordine, le mani, le lingue A/B né il lessico di pagina del manoscritto '
           '(il controllo con lessico di pagina è descrittivo).',
           '- "Misto" non dice quanta parte sia posizione e quanta vicinanza: dice solo che né l\'una né l\'altra regola scritta prima è soddisfatta.',
           '- Non è una decifrazione.', '']
    open(os.path.join(USCITA, NOME + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def fase_S(fatti):
    g = gate(fatti)
    errori = [(k[:90], r['errore'][-200:]) for k, r in fatti.items() if 'errore' in r]
    Vs = _per(fatti, 'V')
    V = Vs[0] if Vs else None
    out = OrderedDict([('esperimento', CODICE), ('solo_controlli', SOLO), ('livello', LIV), ('semi', SEMI), ('boot', BOOT), ('boot_voynich', BOOT_V), ('dose_tavola', DOSE_TAVOLA),
                       ('rapporto_posizione', RAPPORTO_POSIZIONE), ('soglie', OrderedDict([('riconosciuto', RICONOSCIUTO), ('z_medio_max', Z_MEDIO_MAX), ('taratura', TARATURA)])),
                       ('cancello', g), ('voynich', V), ('errori', errori)])
    _scrivi(os.path.join(USCITA, NOME + '.json'), out)
    scrivi_md(out)
    print('cancello: %s; manoscritto: %s; errori: %d' % ('aperto' if g['aperto'] else 'chiuso', (V['etichette'][LIV] if V else 'non guardato'), len(errori)), flush=True)
    return out


def main():
    t0 = time.time()
    fatti = {}
    if 'C' in FASI:
        fatti = esegui_tutti(elenco_controlli())
    else:
        fatti = _carica()
    g = gate(fatti) if fatti else None
    if 'V' in FASI and not SOLO and g and g['aperto']:
        chiave = chiave_lavoro(('V',))
        if not (RIPRENDI and chiave in fatti and 'errore' not in fatti[chiave]):
            r = esegui_lavoro(('V',))
            with open(os.path.join(CACHE, 'lavori.jsonl'), 'a', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps({'chiave': chiave, 'ris': r}, ensure_ascii=False, default=float) + '\n')
            fatti[chiave] = r
            if 'errore' in r:
                print('ERRORE nel manoscritto: %s' % r['errore'][-300:], flush=True)
    elif 'V' in FASI and not SOLO:
        print('cancello chiuso: il manoscritto non si guarda', flush=True)
    if 'S' in FASI:
        fase_S(fatti)
    print('fine, %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
