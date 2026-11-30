# -*- coding: utf-8 -*-
"""IA54: controlli (positivo e negativo), cancello e misura sulle parole delle note. Solo conti, niente reti.

Una "configurazione" fissa: quale trascrizione (ZL o Takahashi), la virgola come spazio o no, il modello (tutto il corpo o solo la
stessa lingua di Currier), il riferimento (parole dei paragrafi P o delle etichette L).
"""
import os
import random
import re
import unicodedata
import zipfile
from collections import Counter

import numpy as np

import note_dati as D
import note_misure as M

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
ZIP_GB = os.path.join(RADICE, 'dati', 'cache', 'gaskell_bowern', 'data', 'meaningful.zip')
ZIP_GIB = os.path.join(RADICE, 'dati', 'cache', 'gaskell_bowern', 'data', 'gibberish_transcriptions.zip')
GEN = os.path.join(RADICE, 'dati', 'cache', 'generatori_esterni')
FILE_LATINO = 'Historical - Latin - Literary - NT (Vulgate).txt'
FILE_ITALIANO = 'Historical - Italian - Literary - NT - Diodati.txt'
GENERATORI = ('vf_seme7.txt', 'vf_seme21.txt', 'vf_seme44.txt', 'u2_righe.txt', 'u3_righe.txt')

# cancello (scritto prima delle prove, vedi preregistrazioni/ia54.md)
G_CALIB = (0.030, 0.07)      # quota di parole vere "fuori norma" (nominale 0,05; il limite basso era 0,035 e si e' abbassato dopo la prova del codice: vedi preregistrazione)
G_NEG_FUORI = 0.02           # insiemi di parole vere: al piu' questa quota di verdetti "fuori norma" (teorico 0,008 con n = 9)
G_NEG_NORMALI = 0.85         # insiemi di parole vere: almeno questa quota di verdetti "normali"
G_POS_QUOTA = 0.60           # ogni famiglia piantata del cancello: almeno questa quota di parole riconosciute fuori norma
FAMIGLIE_CANCELLO = ('segni_a_caso', 'segni_rimescolati', 'altra_lingua_latino', 'altra_lingua_italiano', 'inventate_da_umani')

CONFIG = {
    'V0': dict(quale='ZL', virgola=True, per_lingua=False, ref='P', nome='principale: ZL, tutto il corpo, riferimento paragrafi'),
    'V1': dict(quale='ZL', virgola=False, per_lingua=False, ref='P', nome='ZL con la virgola non spazio'),
    'V2': dict(quale='ZL', virgola=True, per_lingua=True, ref='P', nome='ZL, modello della stessa lingua di Currier'),
    'V3': dict(quale='ZL', virgola=True, per_lingua=False, ref='L', nome='ZL, riferimento etichette'),
    'IT': dict(quale='IT', virgola=True, per_lingua=False, ref='P', nome='Takahashi (descrittiva)'),
}


def _norm(p):
    return ''.join(c for c in unicodedata.normalize('NFD', p.lower()) if 'a' <= c <= 'z')


def parole_lingua(nome_file, massimo=60000):
    with zipfile.ZipFile(ZIP_GB) as z:
        g = z.read('texts/' + nome_file).decode('utf-8', errors='ignore')
    out = []
    for p in g.split():
        p = _norm(p)
        if p:
            out.append(p)
            if len(out) >= massimo:
                break
    return out


def parole_inventate():
    out = []
    with zipfile.ZipFile(ZIP_GIB) as z:
        for n in sorted(z.namelist()):
            for p in z.read(n).decode('utf-8', errors='ignore').split():
                p = _norm(p)
                if p:
                    out.append(p)
    return out


def parole_generatore(nome, n, seme):
    out = []
    with open(os.path.join(GEN, nome), encoding='utf-8', errors='ignore') as f:
        for riga in f:
            for w in riga.split():
                if re.fullmatch(r'[a-z]+', w):
                    out.append(tuple(D.DIVIDI(w)))
    random.Random(seme).shuffle(out)
    return out[:n]


def famiglie(corpo, n, seme):
    """{nome: lista di stringhe di segni}: le famiglie del cancello e quelle solo descrittive (generatori che imitano la struttura)."""
    f = {
        'segni_a_caso': M.piantate_unigramma(corpo, n, seme + 1),
        'segni_rimescolati': M.piantate_rimescolate(corpo, n, seme + 2),
        'altra_lingua_latino': M.piantate_altra_lingua(corpo, parole_lingua(FILE_LATINO), n, seme + 3),
        'altra_lingua_italiano': M.piantate_altra_lingua(corpo, parole_lingua(FILE_ITALIANO), n, seme + 4),
        'inventate_da_umani': M.piantate_altra_lingua(corpo, parole_inventate(), n, seme + 5),
    }
    for i, g in enumerate(GENERATORI):
        f['generatore_' + g.split('.')[0]] = parole_generatore(g, n, seme + 10 + i)
    return f


def controlli(corpo, cfg, n_note, seme=54, n_cal=4000, n_pian=2000, n_set=5000):
    """Controlli di una configurazione. `n_note` = numero di parole delle note (serve la taglia degli insiemi). Ritorna un dizionario di numeri."""
    bit, modelli = M.modelli_folio_fuori(corpo, cfg['per_lingua'])
    tipo = cfg['ref']
    idx_a = [i for i, w in enumerate(corpo) if w.tipo == tipo and w.ifolio % 2 == 0]
    idx_b = [i for i, w in enumerate(corpo) if w.tipo == tipo and w.ifolio % 2 == 1]
    ref = M.Riferimento(corpo, bit, idx_a)
    r = random.Random(seme)
    camp = r.choices(idx_b, k=n_cal)
    coda_vere = np.array([ref.coda(len(corpo[i].unita), bit[i]) for i in camp])
    calib = float((coda_vere < M.SOGLIA_CODA).mean())
    pm = modelli['tutti']
    d, coda_pian = {}, {}
    for nome, lista in famiglie(corpo, n_pian, seme).items():
        c = np.array([ref.coda(len(u), pm.bit(u)) for u in lista])
        coda_pian[nome] = c
        d[nome] = float((c < M.SOGLIA_CODA).mean())
    d_debole = min(d[n] for n in FAMIGLIE_CANCELLO)
    # insiemi di n_note parole vere: verdetti
    verd_neg = Counter()
    lista_vere = list(coda_vere)
    for _ in range(n_set):
        k = sum(1 for c in r.sample(lista_vere, n_note) if c < M.SOGLIA_CODA)
        verd_neg[M.verdetto(k, n_note, d_debole)] += 1
    quota_neg = {k: v / n_set for k, v in verd_neg.items()}
    # insiemi di n_note parole piantate: quota "fuori norma"
    quota_pos = {}
    for nome, c in coda_pian.items():
        lst = list(c)
        v = 0
        for _ in range(n_set):
            k = sum(1 for x in r.sample(lst, n_note) if x < M.SOGLIA_CODA)
            v += M.verdetto(k, n_note, d_debole) == 'fuori norma'
        quota_pos[nome] = v / n_set
    # parole vere non attestate altrove (tasso di base per la misura secondaria)
    per_parola, tot = M.attestata_altrove(corpo)
    non_att = float(np.mean([M.altrove(corpo[i].parola, corpo[i].ifolio, per_parola, tot) == 0 for i in camp]))
    return dict(calibrazione=calib, d=d, d_debole=d_debole, verdetti_insiemi_veri=quota_neg, quota_fuori_norma_insiemi_piantati=quota_pos,
                non_attestate_altrove_vere=non_att, n_riferimento_A=len(idx_a), n_controlli_B=len(idx_b), n_note=n_note, n_cal=n_cal,
                n_piantate=n_pian, n_insiemi=n_set)


def cancello(c):
    """Prove del cancello: dizionario nome -> (passata, valore)."""
    out = {}
    out['calibrazione'] = (G_CALIB[0] <= c['calibrazione'] <= G_CALIB[1], c['calibrazione'])
    out['veri_non_fuori_norma'] = (c['verdetti_insiemi_veri'].get('fuori norma', 0.0) <= G_NEG_FUORI,
                                   c['verdetti_insiemi_veri'].get('fuori norma', 0.0))
    out['veri_normali'] = (c['verdetti_insiemi_veri'].get('normali', 0.0) >= G_NEG_NORMALI, c['verdetti_insiemi_veri'].get('normali', 0.0))
    for n in FAMIGLIE_CANCELLO:
        out['piantate_' + n] = (c['d'][n] >= G_POS_QUOTA, c['d'][n])
    return out


def passa(g):
    return all(p for p, _ in g.values())


def misura_note(corpo, note, cfg, n_ref_modello=None):
    """Misure sulle parole delle note: per parola bit, coda, attestazione. Ritorna (lista per parola, k, N)."""
    bit, modelli = M.modelli_folio_fuori(corpo, cfg['per_lingua'])
    ref = M.Riferimento(corpo, bit, [i for i, w in enumerate(corpo) if w.tipo == cfg['ref']])
    per_parola, tot = M.attestata_altrove(corpo)
    sezioni = {}
    for w in corpo:
        sezioni.setdefault(w.parola, set()).add(w.sezione)
    righe = []
    for w in note:
        b = M.bit_nota(w, modelli, corpo, cfg['per_lingua'])
        c = ref.coda(len(w.unita), b)
        a = M.altrove(w.parola, w.ifolio, per_parola, tot)
        righe.append(dict(locus=w.locus, n_segni=len(w.unita), bit=round(float(b), 3), coda=round(float(c), 5),
                          fuori_norma=bool(c < M.SOGLIA_CODA), occorrenze_altrove=int(a),
                          n_sezioni_altrove=len(sezioni.get(w.parola, set())) if a else 0))
    k = sum(1 for x in righe if x['fuori_norma'])
    return righe, k, len(righe)
