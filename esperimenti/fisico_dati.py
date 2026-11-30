# -*- coding: utf-8 -*-
"""IA56: i dati fisici pubblicati (a mano, da fonti pubbliche) sulle coppie di fogli che stavano vicini.

Nessun testo della trascrizione qui: solo nomi di fogli, tipo di traccia fisica e fonti. Ogni fonte e' marcata
"verificata" (pagina aperta il 30/11/2026 e letta tramite estratto automatico: non il testo intero) oppure
"vista solo nel riassunto" (citata da un'altra fonte, mai aperta).

Le tracce NON sono misurate da noi: sono osservazioni di altri (Pelling, Zandbergen, Grove, Layfield e Davis).
"""
import re

# ---------------------------------------------------------------------------------------------------------------------
FONTI = {
    'LD26': dict(titolo='Layfield e Davis, Singulion Structure and the Voynich Manuscript, Digital Medievalist 19 (2026)',
                 url='https://journals.openedition.org/digitalmedievalist/2331', stato='verificata',
                 nota='cinque coppie di congiunti (da Pelling 2006); tabelle 14 e 15: ordini dei bifogli da punteggi LSA; i dati propri non risultano pubblicati'),
    'ZN_ORIGINE': dict(titolo='Zandbergen, Special Topics: Origin of the MS (voynich.nu)',
                       url='https://www.voynich.nu/extra/sp_origin.html', stato='verificata',
                       nota='f33v/f40r (disegno e azzurro oltre la piega); f78v+f81r (acqua che scorre da un foglio all\'altro); f67+f68 (cucitura); fogli mancanti del fascicolo 8'),
    'CM_CODICOLOGIA': dict(titolo='Pelling, Voynich Codicology (ciphermysteries.com)',
                           url='https://ciphermysteries.com/the-voynich-manuscript/voynich-codicology', stato='verificata',
                           nota='elenco di Pelling (coppie e ricostruzioni); la stessa pagina contiene commenti di lettori, tenuti separati'),
    'CM_COLORE': dict(titolo='Pelling, Voynich colour inference, a sure path to madness (2011)',
                      url='https://ciphermysteries.com/2011/12/20/voynich-colour-inference-a-sure-path-to-madness', stato='verificata',
                      nota='f84v/f78r; quasi tutti i trasferimenti di colore sono fra pagine nell\'ordine di rilegatura attuale'),
    'CM_FANTASMI': dict(titolo='Pelling, The four main Voynich ghosts (2010)',
                        url='https://ciphermysteries.com/2010/06/15/the-four-main-voynich-ghosts', stato='verificata',
                        nota='nessuna coppia di fogli nominata'),
    'CM_MATERIALITA25': dict(titolo='Resoconto della conferenza di Davis sulla materialita (2025)',
                             url='https://ciphermysteries.com/2025/10/11/lisa-fagin-davis-the-materiality-of-the-voynich-manuscript', stato='verificata',
                             nota='letti i primi 100.000 caratteri su 130.797; f33v/f40r; macchia rossa su f27r di origine incerta'),
    'WIKI': dict(titolo='Wikipedia, Voynich manuscript', url='https://en.wikipedia.org/wiki/Voynich_manuscript', stato='verificata',
                 nota='letti i primi 100.000 caratteri su 236.657; dice che i bifogli furono riordinati, senza nominarli; f78v e f81r un disegno solo'),
    'NINJA_6262': dict(titolo='Forum voynich.ninja, Bifolia created using previous as reference',
                       url='https://www.voynich.ninja/thread-6262.html', stato='verificata',
                       nota='margini e inclinazione del testo da un bifoglio al successivo; non quantificato; nessuna coppia certa; non usata'),
    'NINJA_448': dict(titolo='Forum voynich.ninja, Beige stain on 93r', url='https://www.voynich.ninja/thread-448.html', stato='verificata',
                      nota='macchia su f93r; le risposte sono dietro login, non leggibili; non usata'),
    'PELLING_2006': dict(titolo='Pelling, The Curse of the Voynich (2006), pp. 53-67', url='', stato='vista solo nel riassunto',
                         nota='citato da LD26 e da CM_CODICOLOGIA; mai aperto'),
    'ZYATS_2016': dict(titolo='Zyats e altri, 2016 (cucitura)', url='', stato='vista solo nel riassunto',
                       nota='citato da LD26: un solo schema di cucitura tardo gotico; nessuna coppia'),
}

# Come si usa una coppia (regole scritte in preregistrazioni/ia56.md, prima di contare):
#   R1 la traccia e' riferita da un autore con nome (rivista, libro, sito di riferimento, blog di uno studioso), non da un commento di lettore;
#   R2 le due facce (o i due fogli) sono nominati;
#   R3 la coppia e' univoca (non "A oppure B");
#   R4 i due fogli stanno in bifogli diversi;
#   R5 i due bifogli non sono vicini nella rilegatura attuale (stesso fascicolo, posti di piega vicini).
# 'fonte_ok' = R1, 'univoca' = R3. R2 e' vera per tutte le coppie qui sotto (alcune senza il lato r/v: si lavora sui fogli).

COPPIE = [
    dict(id='c01', a='f78v', b='f81r', traccia='acqua che scorre dalla pagina all\'altra, attraverso la piega (disegno unico)',
         fonti=['LD26', 'ZN_ORIGINE', 'CM_CODICOLOGIA', 'WIKI'], fonte_ok=True, univoca=True),
    dict(id='c02', a='f10v', b='f15r', traccia='macchia schizzata (bifoglio decorato prima di annidarlo); difetti della pergamena',
         fonti=['LD26', 'CM_CODICOLOGIA', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c03', a='f33v', b='f40r', traccia='disegno che scavalca la piega e azzurro passato sulle pagine opposte',
         fonti=['LD26', 'ZN_ORIGINE', 'CM_MATERIALITA25'], fonte_ok=True, univoca=True),
    dict(id='c04', a='f58v', b='f65r', traccia='foglia verde che passa fra i due congiunti',
         fonti=['LD26', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c05', a='f76v', b='f83r', traccia='braccio destro della ninfa nella piega alta',
         fonti=['LD26', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c06', a='f84v', b='f78r', traccia='frutto simmetrico in alto in entrambe le pagine, disegno a due pagine come f78v/f81r (nell\'ordine originale del fascicolo 13 starebbero di fronte); colori diversi fra le due',
         fonti=['CM_CODICOLOGIA', 'CM_COLORE'], fonte_ok=True, univoca=True),
    dict(id='c07', a='f102v', b='f88r', traccia='le file di barattoli continuano da una pagina all\'altra (fascicoli 15 e 19 in ordine inverso, secondo Pelling)',
         fonti=['CM_CODICOLOGIA'], fonte_ok=True, univoca=True),
    dict(id='c08', a='f68v', b='f67r1', traccia='disegni di faccia solare e lunare che si fanno eco; segni di legatura (Grove, Pelling)',
         fonti=['CM_CODICOLOGIA', 'ZN_ORIGINE'], fonte_ok=True, univoca=True),
    dict(id='c09', a='f67r1', b='f67r2', traccia='segni di legatura fra i due: stavano rilegati accanto (Grove)',
         fonti=['CM_CODICOLOGIA'], fonte_ok=True, univoca=True),
    dict(id='c10', a='f2v', b='f3r', traccia='deboli trasferimenti di inchiostro o colore, che sembrano originali',
         fonti=['CM_CODICOLOGIA', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c11', a='f9', b='f10', traccia='difetti della pergamena: forse foglietti vicini (Pelling, ricostruzione ipotetica)',
         fonti=['CM_CODICOLOGIA', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c12', a='f35', b='f36', traccia='difetti della pergamena: forse foglietti vicini (Pelling, ricostruzione ipotetica)',
         fonti=['CM_CODICOLOGIA', 'PELLING_2006'], fonte_ok=True, univoca=True),
    dict(id='c13', a='f37', b='f38', traccia='difetti della pergamena: forse foglietti vicini (Pelling, ricostruzione ipotetica)',
         fonti=['CM_CODICOLOGIA', 'PELLING_2006'], fonte_ok=True, univoca=True),
    # ---- riferite ma non ammesse (il motivo e' nel campo 'traccia'; il programma le conta a parte) ----
    dict(id='x01', a='f27r', b='f53v', traccia='macchia rossa su f27r: la sorgente puo\' essere f53v o f87v, oppure una goccia caduta: coppia non univoca',
         fonti=['CM_MATERIALITA25'], fonte_ok=True, univoca=False),
    dict(id='x02', a='f95v1', b='f96r', traccia='impronta fantasma di una pianta (commento di un lettore, contestato da un altro lettore)',
         fonti=['CM_CODICOLOGIA'], fonte_ok=False, univoca=True),
    dict(id='x03', a='f49', b='f66', traccia='testo numerato che coincide (ipotesi di un lettore, nei commenti)',
         fonti=['CM_CODICOLOGIA'], fonte_ok=False, univoca=True),
    dict(id='x04', a='f57', b='f65', traccia='diagramma circolare accanto alla sezione astronomica (ipotesi di un lettore, nei commenti)',
         fonti=['CM_CODICOLOGIA'], fonte_ok=False, univoca=True),
    dict(id='x05', a='f93r', b='f94r', traccia='macchia beige che continua (descritta da un utente di un forum dalle scansioni; risposte non leggibili)',
         fonti=['NINJA_448'], fonte_ok=False, univoca=True),
]

# Ordini dei bifogli dal testo (non tracce fisiche) di Layfield e Davis 2026: tabelle 14 e 15, viste solo nel riassunto
# della pagina (da rileggere sulla tabella prima di citarle). Sono unita' nel formato dell'e150 ('fA-fB').
ORDINI_LD26 = {
    'tabella 14, fascicolo 13': ['f77-f82', 'f78-f81', 'f75-f84', 'f76-f83', 'f79-f80'],
    'tabella 15, fascicolo 13': ['f76-f83', 'f77-f82', 'f79-f80', 'f75-f84', 'f78-f81'],
    'tabella 14, fascicolo 20': ['f105-f114', 'f104-f115', 'f106-f113', 'f107-f112', 'f108-f111', 'f103-f116'],
}

# Ricostruzioni di Pelling (ordine delle FACCE nel fascicolo 13 e di altri), citate dalla pagina CM_CODICOLOGIA: servono solo
# come promemoria, non entrano nei conteggi.
PROMEMORIA = [
    'Fascicolo 13 (Pelling): f76-f77-f79-f84-f78-(centro)-f81-f75-f80-f82-f83',
    'Fascicoli 15 e 19 in ordine invertito (Pelling, dalle file di barattoli)',
    'Fascicolo 9 rilegato di nuovo dopo che i numeri dei fascicoli erano scritti (Pelling, Grove)',
    'Fascicolo 8: mancano i bifogli 59+64, 60+63, 61+62, gia\' mancanti prima della legatura attuale (conservatori, nov. 2014, da Zandbergen)',
]


def folio(pagina):
    """'f78v' -> 78; 'f67r1' -> 67."""
    m = re.match(r'f(\d+)', pagina)
    return int(m.group(1)) if m else None


def lato(pagina):
    m = re.match(r'f\d+([rv])', pagina)
    return m.group(1) if m else None
