# -*- coding: utf-8 -*-
"""IA63 (ia63): le fonti degli elenchi veri. Un download per fonte (con ripresa e pausa), poi tutto in locale.

Testi in `dati/cache/ia63/` (protetta, non si committa); niente testo delle fonti in `risultati/`. Ogni file scaricato registra la sua impronta
sha256 in `dati/cache/ia63/impronte.json` la prima volta; le volte dopo la si controlla (un testo diverso da quello preregistrato ferma la corsa).
Le fonti sono pubbliche (archive.org, Wikisource): robots.txt rispettato (nessuna pagina esclusa), un solo scaricamento per fonte, pausa fra una
richiesta e l'altra, nome del programma nell'intestazione (nessun nome di persona o di azienda).
"""
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..')
CACHE = os.path.join(RADICE, 'dati', 'cache', 'ia63')
IMPRONTE = os.path.join(CACHE, 'impronte.json')
UA = 'testi-di-ricerca-voynich/1.0 (un solo scaricamento per fonte, con pause)'
PAUSA = 6.0

# nome breve -> (file in cache, indirizzo, descrizione per il rapporto, licenza)
FONTI = {
    'durham': ('durham_liber_vitae_1841.txt', 'https://archive.org/download/libervitaeeccles00durhrich/libervitaeeccles00durhrich_djvu.txt',
               'Liber Vitae Ecclesiae Dunelmensis (ed. Stevenson, Surtees Society, 1841), testo OCR di archive.org', 'pubblico dominio (edizione del 1841)'),
    'becker': ('becker_catalogi_1885.txt', 'https://archive.org/download/catalogibiblioth00beck/catalogibiblioth00beck_djvu.txt',
               'Catalogi bibliothecarum antiqui (ed. Becker, 1885), testo OCR di archive.org', 'pubblico dominio (edizione del 1885)'),
    'cordus': ('cordus_dispensatorium_1553.txt', 'https://archive.org/download/bub_gb_-Y8JIN31X8oC/bub_gb_-Y8JIN31X8oC_djvu.txt',
               'Valerius Cordus, Dispensatorium (ed. 1553), testo OCR di Google Libri via archive.org', 'Public Domain Mark 1.0 (indicato da archive.org)'),
    'agricola_metalli': ('agricola_rei_metallicae_nomina.txt', 'wikisource:De re metallica/Rei metallicae nomina latina graeca',
                         'Agricola, De re metallica (1556), elenco "Rei metallicae nomina latina graeca", Wikisource latino', 'testo antico di pubblico dominio; trascrizione Wikisource CC BY-SA'),
    'agricola_animali': ('agricola_animantium_nomina.txt', 'wikisource:De re metallica/Animantium nomina',
                         'Agricola, De re metallica (1556), elenco "Animantium nomina", Wikisource latino', 'testo antico di pubblico dominio; trascrizione Wikisource CC BY-SA'),
}


def _get(url):
    for k in range(5):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120)
            return r.read()
        except Exception as e:                       # 429 e simili: si aspetta di piu' e si riprova
            sys.stderr.write('  riprovo (%s)\n' % e)
            time.sleep(10 * (k + 1))
    raise RuntimeError('scaricamento fallito: ' + url)


def _wikisource(titolo):
    """Il testo reso (con le pagine incluse) della pagina Wikisource, in una sola richiesta (`parse`), poi senza marcatori HTML."""
    import html
    import re
    u = 'https://la.wikisource.org/w/api.php?action=parse&prop=text&format=json&formatversion=2&disableeditsection=1&page=' + urllib.parse.quote(titolo)
    h = json.loads(_get(u).decode('utf-8'))['parse']['text']
    h = re.sub(r'(?is)<(script|style).*?</\1>', '', h)
    h = re.sub(r'(?i)<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>', '\n', h)
    h = re.sub(r'(?s)<[^>]+>', '', h)
    return html.unescape(h).encode('utf-8')


def percorso(nome):
    return os.path.join(CACHE, FONTI[nome][0])


def impronta(dati):
    return hashlib.sha256(dati).hexdigest()


def leggi_impronte():
    return json.load(open(IMPRONTE, encoding='utf-8')) if os.path.exists(IMPRONTE) else {}


def scarica(nomi=None):
    """Scarica le fonti mancanti (una sola volta ciascuna). Ritorna {nome: (percorso, sha256)}."""
    os.makedirs(CACHE, exist_ok=True)
    imp = leggi_impronte()
    out = {}
    for nome in (nomi or FONTI):
        f, url, _, _ = FONTI[nome]
        p = os.path.join(CACHE, f)
        if not os.path.exists(p):
            print('scarico %s' % nome, flush=True)
            dati = _wikisource(url[len('wikisource:'):]) if url.startswith('wikisource:') else _get(url)
            with open(p, 'wb') as fh:
                fh.write(dati)
            time.sleep(PAUSA)
        dati = open(p, 'rb').read()
        s = impronta(dati)
        if nome not in imp:
            imp[nome] = s
            json.dump(imp, open(IMPRONTE, 'w', encoding='utf-8'), indent=1)
        elif imp[nome] != s:
            raise SystemExit('fonte diversa da quella registrata: %s' % nome)
        out[nome] = (p, s)
    return out


if __name__ == '__main__':
    for n, (p, s) in scarica(sys.argv[1:] or None).items():
        print(n, os.path.getsize(p), s[:12])
