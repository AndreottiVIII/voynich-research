# -*- coding: utf-8 -*-
"""IA53, passo zero: quante correzioni dello scriba sono disponibili, in forma utilizzabile, nelle trascrizioni locali.

Conta solo i segnali che le trascrizioni (ZL, IT, GC) portano dentro le righe di testo come commento `<!...>` e li divide in classi:
  corr    `<!corr?>`: parola segnata come "forse corretta" (non dice che cosa e' cambiato, ne' dove)
  cancel  `<!erased?>`: parola segnata come "forse cancellata"
  sovra   un segno scritto sopra un altro, entrambi nominati ("X on top of Y"): unico caso con prima e dopo noti
  sopra   segno scritto sopra la riga, nominato ("s above e", "s above last a"): aggiunta, non sostituzione
  forma   altri commenti sulla forma di un segno (piccolo, rialzato, staccato, barra/segno sopra una lettera)
Scritto prima della corsa, con le soglie di ia53.md. Niente testo della trascrizione su file ne' a schermo: solo numeri e nomi di pagina.
Scrive `dati/cache/ia53/conta.json` (cartella protetta, non in risultati/).

Uso: python esperimenti/correz_conta.py        (variabile CACHE53 = cartella di scrittura)
Il conteggio dei segnali e' un passo zero come colonne_conta.py di IA45; la parte "potenza" calcola, dai conti sul testo, quanti
successi servirebbero per p < 0,01 con il numero di casi trovato: se non bastano nemmeno tutti, il test e' impossibile.
"""
import json
import os
import re
import sys
from collections import Counter
from math import comb

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import trascrizione  # noqa: E402

RADICE = os.path.join(QUI, '..')
CACHE = os.environ.get('CACHE53', os.path.join(RADICE, 'dati', 'cache', 'ia53'))

COMMENTO = re.compile(r'<!([^>]*)>')
CLASSI = (
    ('corr', re.compile(r'^corr\?$')),
    ('cancel', re.compile(r'^erased\?$')),
    ('sovra', re.compile(r'^[a-z] on top of [a-z]$', re.I)),
    ('sopra', re.compile(r'^[a-z] above\b', re.I)),
    ('forma', re.compile(r'(^small\b|^raised$|^subscript$|^separated\b|\bbar over\b|\bmark above\b)', re.I)),
)
# segni delle coppie "libere" di IA49/IA52 (qo/o, k/t, sh/ch, -dy/-ey, l/r), in forma EVA
# pagine con correzioni elencate da Zandbergen (voynich.nu/writing.html), come le riporta PROPOSTE_NON_IA_FABLE.md (letta, non riverificata)
PAGINE_ZANDBERGEN = ('f16r', 'f20v', 'f24v', 'f39r', 'f42r', 'f50v', 'f79r', 'f80r', 'f83r', 'f102v2', 'f112r')
SEGNI_COPPIE = ('qo', 'k', 't', 'sh', 'ch', 'dy', 'ey', 'l', 'r')


def classe(testo):
    for nome, rx in CLASSI:
        if rx.search(testo):
            return nome
    return None


def parola_prima(corpo, pos):
    """La parola (EVA pulita) che finisce dove inizia il commento."""
    prima = corpo[:pos]
    prima = re.sub(r'<![^>]*>', '', prima)
    m = re.search(r'([^.,\s]+)$', prima)
    if not m:
        return None
    ps, _, _ = trascrizione.pulisci(m.group(1))
    return ps[0] if ps else None


def contiene_coppia(parola):
    return any(s in parola for s in SEGNI_COPPIE)


def conta_trascrizione(quale):
    righe = trascrizione.leggi(quale)
    ris = dict(classi=Counter(), pagine=set(), per_tipo=Counter(), parole=[], n_paragrafo=0, n_parole_paragrafo=0)
    for r in righe:
        if r.tipo[0] == 'P':
            ris['n_paragrafo'] += 1
            ris['n_parole_paragrafo'] += len(r.parole)
        for m in COMMENTO.finditer(r.grezza):
            c = classe(m.group(1).strip())
            if c is None:
                continue
            ris['classi'][c] += 1
            ris['pagine'].add(r.pagina)
            ris['per_tipo'][(c, r.tipo[0])] += 1
            if c in ('corr', 'cancel', 'sovra', 'sopra') and r.tipo[0] == 'P':
                p = parola_prima(r.grezza, m.start())
                if p is not None:
                    ris['parole'].append((c, p))
    return ris, righe


def quota_base(righe):
    """Quota di parole pulite del testo in paragrafi che contengono almeno un segno delle coppie libere."""
    tot = ok = 0
    for r in righe:
        if r.tipo[0] != 'P':
            continue
        for p in r.parole:
            if trascrizione.pulita(p):
                tot += 1
                ok += contiene_coppia(p)
    return ok / tot if tot else float('nan'), tot


def minimo_successi(n, b, alfa=0.01):
    """Minimo di successi su n per cui P(X >= k | binomiale(n, b)) < alfa; None se nemmeno n su n basta."""
    for k in range(n + 1):
        coda = sum(comb(n, j) * b ** j * (1 - b) ** (n - j) for j in range(k, n + 1))
        if coda < alfa:
            return k
    return None


def main():
    os.makedirs(CACHE, exist_ok=True)
    fuori = {}
    for quale in ('ZL', 'IT', 'GC'):
        ris, righe = conta_trascrizione(quale)
        c = ris['classi']
        print('=== trascrizione', quale)
        print('righe di paragrafo %d, parole %d' % (ris['n_paragrafo'], ris['n_parole_paragrafo']))
        print('segnali: corr %d, cancel %d, sovra %d, sopra %d, forma %d | pagine con almeno un segnale %d'
              % (c['corr'], c['cancel'], c['sovra'], c['sopra'], c['forma'], len(ris['pagine'])))
        print('di cui in righe di paragrafo (P): corr %d, cancel %d, sovra %d, sopra %d, forma %d'
              % tuple(ris['per_tipo'][(k, 'P')] for k in ('corr', 'cancel', 'sovra', 'sopra', 'forma')))
        info = dict(classi=dict(c), pagine=sorted(ris['pagine']),
                    n_paragrafo=ris['n_paragrafo'], n_parole_paragrafo=ris['n_parole_paragrafo'],
                    per_tipo={'%s_%s' % k: v for k, v in ris['per_tipo'].items()})
        if quale == 'ZL':
            comuni = [p for p in PAGINE_ZANDBERGEN if p in ris['pagine']]
            print('pagine della lista di Zandbergen (11) che hanno almeno un segnale in ZL: %d' % len(comuni))
            info['zandbergen_in_zl'] = comuni
            b, tot = quota_base(righe)
            segnati = [p for (cl, p) in ris['parole'] if cl in ('corr', 'cancel')]
            con = sum(contiene_coppia(p) for p in segnati)
            n = len(segnati)
            nominati = ris['classi']['sopra'] + ris['classi']['sovra']
            print('parole segnate corr/cancel in paragrafo: %d; con almeno un segno di coppia libera: %d' % (n, con))
            print('quota base delle parole con almeno un segno di coppia libera: %.3f (su %d parole pulite)' % (b, tot))
            k = minimo_successi(n, b)
            print('successi minimi per p < 0,01 (binomiale unilaterale) su %d casi: %s' % (n, k if k is not None else 'nessuno (impossibile anche con tutti)'))
            print('segnali con segno nominato: %d; di cui con prima e dopo entrambi noti (sovra): %d' % (nominati, ris['classi']['sovra']))
            info.update(n_segnate=n, con_coppia=con, quota_base=round(b, 4), min_successi=k, nominati=nominati)
        fuori[quale] = info
    with open(os.path.join(CACHE, 'conta.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(fuori, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('scritto', os.path.join(CACHE, 'conta.json'))


if __name__ == '__main__':
    main()
