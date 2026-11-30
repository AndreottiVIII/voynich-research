# -*- coding: utf-8 -*-
"""Dati di ia50 ("il legame fra disegni e vocabolario e' fatto di pagine scritte insieme?"): struttura fisica delle pagine (fascicolo, foglio,
bifoglio), impaginazione (righe, paragrafi, parole, etichette, quota coperta dai riquadri), e le due immagini nuove: la SAGOMA del testo (disegno
cancellato, restano i riquadri delle parole pieni, nero su bianco) e il CENTRO della pagina (testo coperto, margini tagliati).

Riusa senza cambiarli i moduli di ia29 (`immagini_dati`, `immagini_vettori`, `immagini_legame`). Nessuna funzione di questo modulo scrive parole o
immagini in `risultati/`. Con SOLO_CONTROLLI le funzioni che toccano immagini o riquadri del Voynich non si chiamano mai: dal Voynich si leggono
soltanto le intestazioni (fascicolo, foglio, bifoglio, sezione, mano, lingua) e i NUMERI di righe, paragrafi e parole (come ia07 e ia29).
"""
import os, re, sys
from collections import OrderedDict

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
sys.path.insert(0, QUI)
import trascrizione  # noqa: E402
import immagini_dati as ID  # noqa: E402

FRAZIONE_CENTRO = 0.10        # come la "cornice vuota" di ia29: 10% da ogni lato
LARGHEZZA_SAGOMA = 448        # pixel della sagoma prima che il modello la porti a 224


# ---------------------------------------------------------------- struttura fisica
def struttura():
    """pagina -> variabili di intestazione IVTFF ($Q fascicolo, $F foglio, $B bifoglio, ...), con i valori interi (anche di piu' caratteri).
    Solo metadati: nessuna parola. (`immagini_dati.intestazioni` legge un solo carattere per valore: qui $B e $F non rischiano collisioni.)"""
    out = OrderedDict()
    for linea in open(ID.ZL, encoding='latin-1'):
        m = re.match(r'^<(f[^.>\s]+)>\s*<!(.*)>', linea)
        if m:
            out[m.group(1)] = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
    return out


def arricchisci(elenco):
    """Aggiunge a ogni pagina dell'elenco di ia29 il campo `foglio` (stesso fascicolo e stesso $F: le due facce di una foglia, e i pannelli di
    una stessa faccia). `bifoglio` resta quello di ia29 (fascicolo + $B): contiene i due fogli del bifoglio. Restituisce la lista (modificata)."""
    s = struttura()
    for x in elenco:
        v = s.get(x['pagina'], {})
        x['foglio'] = '%s/%s' % (x['fascicolo'], v['F']) if 'F' in v else 'solo_' + x['pagina']
    return elenco


# ---------------------------------------------------------------- impaginazione (solo numeri)
def impaginazione():
    """pagina -> dict(righe, paragrafi, parole, etichette): righe = righe di paragrafo; paragrafi = inizi di paragrafo; parole = tutte le parole
    trascritte della pagina (di ogni tipo di riga, anche quelle con segni incerti); etichette = righe che non sono di paragrafo (etichette,
    cerchi, raggi). Solo conteggi."""
    out = OrderedDict()
    for r in trascrizione.leggi('ZL'):
        x = out.setdefault(r.pagina, dict(righe=0, paragrafi=0, parole=0, etichette=0))
        x['parole'] += len(r.parole)
        if r.tipo[0] == trascrizione.PARAGRAFO:
            x['righe'] += 1
            if r.inizio_par:
                x['paragrafi'] += 1
        else:
            x['etichette'] += 1
    return out


def aggiungi_impaginazione(elenco, quota):
    """Aggiunge `righe`, `paragrafi`, `parole`, `etichette` (1 se c'e' almeno una riga non di paragrafo, altrimenti 0) e `quota` (frazione
    dell'immagine coperta dai riquadri, dict pagina -> numero) a ogni pagina dell'elenco."""
    imp = impaginazione()
    for x in elenco:
        v = imp.get(x['pagina'], dict(righe=0, paragrafi=0, parole=0, etichette=0))
        x['righe'], x['paragrafi'], x['parole'] = v['righe'], v['paragrafi'], v['parole']
        x['etichette'] = 1 if v['etichette'] > 0 else 0
        x['quota'] = float(quota[x['pagina']])
    return elenco


# ---------------------------------------------------------------- riquadri, sagoma, centro
def maschera_riquadri(riquadri, w, h, scala=1.0):
    """Maschera booleana (h*scala x w*scala) con i riquadri pieni; l'unione, non la somma, delle aree."""
    W, H = max(1, int(round(w * scala))), max(1, int(round(h * scala)))
    m = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in riquadri:
        a, b, c, d = int(max(0, np.floor(x0 * scala))), int(max(0, np.floor(y0 * scala))), int(min(W, np.ceil(x1 * scala))), int(min(H, np.ceil(y1 * scala)))
        if c > a and d > b:
            m[b:d, a:c] = True
    return m


def quota_riquadri(riquadri, w, h):
    """Frazione dell'immagine (w x h) coperta dai riquadri."""
    return float(maschera_riquadri(riquadri, w, h, 0.5).mean())


def sagoma(riquadri, w, h, larghezza=LARGHEZZA_SAGOMA):
    """Immagine PIL RGB (larghezza x altezza proporzionale) bianca con i riquadri del testo pieni di nero: di una pagina resta solo dove sta
    il testo e quante righe ha. Nessun disegno, nessuna pergamena."""
    from PIL import Image
    s = larghezza / float(w)
    m = maschera_riquadri(riquadri, w, h, s)
    a = np.where(m, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([a, a, a], axis=-1))


def centro(im, quadro=None, frazione=FRAZIONE_CENTRO):
    """Il centro della pagina: l'immagine (gia' con il testo coperto) tagliata del `frazione` da ogni lato. `quadro` = (x0, y0, x1, y1) e' il
    rettangolo della pagina dentro l'immagine (per le scansioni IIIF, dove la pagina non riempie l'immagine); senza, l'immagine intera."""
    w, h = im.size
    if quadro is None:
        quadro = (0, 0, w, h)
    qx0, qy0, qx1, qy1 = quadro
    dx, dy = (qx1 - qx0) * frazione, (qy1 - qy0) * frazione
    box = (int(max(0, round(qx0 + dx))), int(max(0, round(qy0 + dy))), int(min(w, round(qx1 - dx))), int(min(h, round(qy1 - dy))))
    if box[2] - box[0] < 16 or box[3] - box[1] < 16:
        raise ValueError('centro troppo piccolo: %s su %s' % (box, im.size))
    return im.crop(box)


# ---------------------------------------------------------------- immagini del Voynich (mai in SOLO_CONTROLLI)
def quota_voynich(elenco):
    """pagina -> quota coperta dai riquadri (immagine voynichese.com)."""
    from PIL import Image
    out = {}
    for x in elenco:
        w, h = Image.open(ID.percorso_voynichese(x['pagina'])).size
        out[x['pagina']] = quota_riquadri(ID.riquadri_voynichese(x['pagina']), w, h)
    return out


def immagini_voynich(elenco, sorgente, tipo):
    """Lista di immagini PIL per le pagine dell'elenco. sorgente: 'voynichese' (principale) o 'iiif'. tipo: 'sagoma' o 'centro'."""
    from PIL import Image
    out = []
    reg = ID.registrazioni_iiif() if sorgente == 'iiif' else None
    for x in elenco:
        pag = x['pagina']
        if sorgente == 'voynichese':
            im = Image.open(ID.percorso_voynichese(pag)).convert('RGB')
            bb = ID.riquadri_voynichese(pag)
            quadro = None
            canvas = im.size
        else:
            im = Image.open(ID.percorso_iiif(pag)).convert('RGB')
            bb = ID.riquadri_iiif(pag)
            canvas = im.size
            w0, h0 = Image.open(ID.percorso_voynichese(pag)).size
            _, s, dx, dy = reg[pag]
            quadro = (dx, dy, dx + w0 * s, dy + h0 * s)       # dove sta la pagina dentro l'immagine IIIF
        if tipo == 'sagoma':
            out.append(sagoma(bb, canvas[0], canvas[1]))
        elif tipo == 'centro':
            out.append(centro(ID.mascherata(im, bb), quadro))
        else:
            raise ValueError(tipo)
    return out


def elenco_iiif(elenco):
    """Indici delle pagine che hanno anche l'immagine IIIF registrata: la stessa regola (e lo stesso ordine) di ia29."""
    return [i for i, x in enumerate(elenco) if ID.percorso_iiif(x['pagina']) and ID.riquadri_iiif(x['pagina']) is not None]
