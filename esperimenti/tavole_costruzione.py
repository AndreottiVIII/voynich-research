# -*- coding: utf-8 -*-
"""IA58 (ia58): tavole RICOSTRUITE COL CALCOLO (non trascritte) con la regola classica del computo giuliano.

Una tavola e' una lista di righe; una riga e' una lista di caselle; una casella e' una parola = tupla di segni (una lettera
per segno, come le parole di IA46). Regole (le stesse scritte in preregistrazioni/ia58.md):

Numeri romani alla maniera medievale (`romano`): additivi per unita' (IIII per 4, VIIII per 9, XIIII, XVIIII...), e sottrattivi solo
per 40, 90, 400 e 900 (XL, XC, CD, CM). Lo zero si scrive NVL (nulla). Con `sottrattivo=True` (solo per la prova di sensibilita') anche
IV, IX, XIV...

Computo giuliano (anno d.C. Y):
  numero aureo (ciclo lunare) G = Y mod 19 + 1;  ciclo solare S = (Y + 8) mod 28 + 1;  indizione I = (Y + 2) mod 15 + 1
  epatta = (11 * G) mod 30 (0 = NVL);  concorrenti = giorno della settimana del 24 marzo (domenica 1 ... sabato 7)
  lettera domenicale: lettera (A-G, il 1 gennaio e' A) della prima domenica; anno bisestile: due lettere (la prima fino a febbraio, la seconda da marzo)
  Pasqua (algoritmo giuliano di Meeus): d = (19 (Y mod 19) + 15) mod 30; e = (2 (Y mod 4) + 4 (Y mod 7) - d + 34) mod 7;
      luna XIV pasquale = 21 marzo + d;  Pasqua = 22 marzo + d + e;  luna di Pasqua = 14 + (Pasqua - luna XIV)
  Data alla romana (kalende, none, idi): n. di giorni contati all'indietro, estremi inclusi (il giorno prima = II); le none cadono
      il 7 in marzo, maggio, luglio, ottobre, il 5 negli altri mesi; le idi 8 giorni dopo le none. Una data = due caselle: il numero
      romano (assente per kalende, none e idi stesse) e l'etichetta (KAL/NON/ID + mese, una sola casella: KALAPR, NONMAI, IDMAR).

Niente file, niente rete, niente Voynich.
"""
from collections import OrderedDict

MESI = ('JAN', 'FEB', 'MAR', 'APR', 'MAI', 'IUN', 'IUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC')
GIORNI = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
NONE = {2: 7, 4: 7, 6: 7, 9: 7}          # indice di mese (0 = gennaio): marzo, maggio, luglio, ottobre
LETTERE = 'ABCDEFG'


_SOTTR = [False]


def imposta_sottrattivo(b):
    """Per la prova di sensibilita': i numeri romani delle tavole costruite si scrivono IV, IX, XIX... invece di IIII, VIIII, XVIIII."""
    _SOTTR[0] = bool(b)


def romano(n, sottrattivo=None):
    if sottrattivo is None:
        sottrattivo = _SOTTR[0]
    if n == 0:
        return 'NVL'
    s = ''
    for valore, cifra in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL')):
        while n >= valore:
            s += cifra
            n -= valore
    while n >= 10:
        s += 'X'
        n -= 10
    if sottrattivo:
        tab = {0: '', 1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII', 9: 'IX'}
        return s + tab[n]
    tab = {0: '', 1: 'I', 2: 'II', 3: 'III', 4: 'IIII', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII', 9: 'VIIII'}
    return s + tab[n]


def cas(s):
    """Una casella: la stringa come tupla di segni (una lettera per segno)."""
    return tuple(s)


def bisestile(Y):
    return Y % 4 == 0


def giorni_mese(Y, m):
    return 29 if (m == 1 and bisestile(Y)) else GIORNI[m]


def jdn_giuliano(Y, m, g):
    """Numero del giorno giuliano per una data del calendario giuliano (m: 1 = gennaio)."""
    a = (14 - m) // 12
    y = Y + 4800 - a
    mm = m + 12 * a - 3
    return g + (153 * mm + 2) // 5 + 365 * y + y // 4 - 32083


def giorno_settimana(Y, m, g):
    """0 = domenica ... 6 = sabato."""
    return (jdn_giuliano(Y, m, g) + 1) % 7


def lettere_domenicali(Y):
    """Stringa di 1 lettera (anno comune) o 2 (bisestile: prima quella di gennaio-febbraio, poi quella da marzo)."""
    w1 = giorno_settimana(Y, 1, 1)
    prima_dom = 1 + (7 - w1) % 7
    l1 = LETTERE[(prima_dom - 1) % 7]
    w3 = giorno_settimana(Y, 3, 1)
    dom3 = 1 + (7 - w3) % 7
    # nel conto delle lettere il 1 marzo e' sempre il giorno 60 dell'anno comune (indice 59)
    l3 = LETTERE[(59 + dom3 - 1) % 7]
    return l1 if l1 == l3 else l1 + l3


def concorrenti(Y):
    return giorno_settimana(Y, 3, 24) + 1


def pasqua_giuliana(Y):
    """(mese, giorno) di Pasqua e (mese, giorno) della luna XIV pasquale e luna di Pasqua."""
    d = (19 * (Y % 19) + 15) % 30
    e = (2 * (Y % 4) + 4 * (Y % 7) - d + 34) % 7
    def dmarzo(n):          # n-esimo giorno contando dal 1 marzo (n >= 1)
        return (3, n) if n <= 31 else (4, n - 31)
    mp, gp = dmarzo(22 + d + e)
    ml, gl = dmarzo(21 + d)
    luna = 14 + ((22 + d + e) - (21 + d))
    return (mp, gp), (ml, gl), luna


def data_alla_romana(Y, m, g):
    """m in 1..12. -> (numero romano o None, etichetta)."""
    i = m - 1
    nn = NONE.get(i, 5)
    idi = nn + 8
    if g == 1:
        return None, 'KAL' + MESI[i]
    if g < nn:
        return romano(nn - g + 1), 'NON' + MESI[i]
    if g == nn:
        return None, 'NON' + MESI[i]
    if g < idi:
        return romano(idi - g + 1), 'ID' + MESI[i]
    if g == idi:
        return None, 'ID' + MESI[i]
    prossimo = MESI[m % 12]
    return romano(giorni_mese(Y, i) - g + 2), 'KAL' + prossimo


# --------------------------------------------------------------------------- tavola pasquale di 532 anni
def tavola_pasquale(anno0=532, anni=532):
    """Una riga per anno. Caselle: anno, indizione, ciclo lunare, ciclo solare, epatta, concorrenti, lettera/e domenicale/i,
    [numero] e etichetta della luna XIV, [numero] e etichetta della Pasqua, luna di Pasqua. (12 caselle, meno una o due se la data cade
    su una kalenda, una nona o un'idi.)"""
    righe = []
    for Y in range(anno0, anno0 + anni):
        G = Y % 19 + 1
        S = (Y + 8) % 28 + 1
        I = (Y + 2) % 15 + 1
        ep = (11 * G) % 30
        (mp, gp), (ml, gl), luna = pasqua_giuliana(Y)
        r = [romano(Y), romano(I), romano(G), romano(S), romano(ep), romano(concorrenti(Y)), lettere_domenicali(Y)]
        for (m, g) in ((ml, gl), (mp, gp)):
            n, et = data_alla_romana(Y, m, g)
            if n:
                r.append(n)
            r.append(et)
        r.append(romano(luna))
        righe.append([cas(x) for x in r])
    return righe


# --------------------------------------------------------------------------- calendario perpetuo a dodici mesi
def luna_nuova_per_giorno():
    """Anno comune di 365 giorni (giorno dell'anno 1..365). Per ogni numero aureo g (1..19) il novilunio pasquale cade l'8 marzo + d(g)
    (d = (19 (g - 1) + 15) mod 30; 1 gennaio = giorno 1, 8 marzo = giorno 67); gli altri novilunii si ottengono con mesi lunari che
    alternano 30 e 29 giorni (avanti: 30, 29, 30, ...; indietro: 29, 30, 29, ...), senza il salto lunare. Ricostruzione della sola
    struttura (non coincide con il calendario di un secolo preciso). Ritorna {giorno dell'anno: [numeri aurei]}, e il numero di giorni
    con due numeri nello stesso giorno."""
    giorni = {}
    for g in range(1, 20):
        d = (19 * (g - 1) + 15) % 30
        p = 67 + d
        avanti, x, lunghezze = [p], p, (30, 29)
        k = 0
        while True:
            x += lunghezze[k % 2]
            k += 1
            if x > 365:
                break
            avanti.append(x)
        indietro, x, k = [], p, 0
        while True:
            x -= (29, 30)[k % 2]
            k += 1
            if x < 1:
                break
            indietro.append(x)
        for x in indietro + avanti:
            giorni.setdefault(x, []).append(g)
    doppi = sum(1 for v in giorni.values() if len(v) > 1)
    return giorni, doppi


def calendario_perpetuo():
    """Una riga per giorno del mese (1..31); per ogni mese, nell'ordine: i numeri aurei del giorno (se ci sono, dal piu' alto), la lettera
    (A-G, 1 gennaio = A, anno comune), il numero romano della data (se c'e') e l'etichetta (KAL/NON/ID + mese)."""
    lun, _ = luna_nuova_per_giorno()
    Y = 1                     # anno comune per le etichette di febbraio (28 giorni)
    righe = []
    inizio, tot = [], 0
    for m in range(12):
        inizio.append(tot)
        tot += GIORNI[m]
    for g in range(1, 32):
        r = []
        for m in range(12):
            if g > GIORNI[m]:
                continue
            doy = inizio[m] + g
            for n in sorted(lun.get(doy, []), reverse=True):
                r.append(romano(n))
            r.append(LETTERE[(doy - 1) % 7])
            num, et = data_alla_romana(Y + 2, m + 1, g)       # un anno comune qualunque (3 d.C.)
            if num:
                r.append(num)
            r.append(et)
        righe.append([cas(x) for x in r])
    return righe


def controlla():
    """Controlli interni (le prove del codice li chiamano): Pasqua giuliana nota, lettere, concorrenti, numeri romani, date."""
    # Pasqua giuliana: 1066 = 16 aprile, 1492 = 22 aprile (valori noti)
    assert pasqua_giuliana(1066)[0] == (4, 16), pasqua_giuliana(1066)
    assert pasqua_giuliana(1492)[0] == (4, 22), pasqua_giuliana(1492)
    assert romano(4) == 'IIII' and romano(9) == 'VIIII' and romano(14) == 'XIIII' and romano(19) == 'XVIIII' and romano(40) == 'XL'
    assert romano(532) == 'DXXXII' and romano(1063) == 'MLXIII'
    assert romano(4, True) == 'IV' and romano(19, True) == 'XIX' and romano(19) == 'XVIIII'
    # 24 marzo dell'anno 1 d.C. (giuliano) era giovedi: concorrenti 5
    assert concorrenti(1) == 5, concorrenti(1)
    # il 1 gennaio dell'anno 1 d.C. era sabato: lettera domenicale B; anno 2: A? (1 gen del 2 = domenica) -> A
    assert lettere_domenicali(2) == 'A', lettere_domenicali(2)
    assert data_alla_romana(3, 3, 24) == ('VIIII', 'KALAPR'), data_alla_romana(3, 3, 24)     # 24 marzo = IX kal. apr. (marzo 31 giorni: 31-24+2 = 9)
    assert data_alla_romana(3, 3, 31) == ('II', 'KALAPR')
    assert data_alla_romana(3, 3, 7) == (None, 'NONMAR') and data_alla_romana(3, 3, 15) == (None, 'IDMAR')
    assert data_alla_romana(3, 3, 6) == ('II', 'NONMAR')
    return True


if __name__ == '__main__':
    print(controlla())
    t = tavola_pasquale()
    print(len(t), 'righe', sum(len(r) for r in t), 'caselle')
    c = calendario_perpetuo()
    print(len(c), 'righe', sum(len(r) for r in c), 'caselle', 'giorni con due numeri aurei:', luna_nuova_per_giorno()[1])
