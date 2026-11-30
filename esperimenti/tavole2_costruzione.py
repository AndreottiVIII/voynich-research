# -*- coding: utf-8 -*-
"""IA59 (ia59): tavole RICOSTRUITE COL CALCOLO (non trascritte), seguito di `tavole_costruzione.py` (IA58, non modificato).

Due cose nuove:

1. La tavola pasquale di 532 anni con l'EPATTA CLASSICA, 11 x (numero aureo - 1) mod 30 (il primo anno del ciclo ha epatta nulla), in tre forme:
     E1  come IA58 (12 caselle: anno, indizione, numero aureo, ciclo solare, epatta, concorrenti, lettera/e domenicale/i, data della luna XIV in due
         caselle, data della Pasqua in due caselle, luna di Pasqua), con la sola epatta corretta;
     D1  come E1 ma ogni data e' UNA casella (numero romano e etichetta attaccati, es. VIIIIKALAPR; per kalende, none e idi solo l'etichetta): 10 caselle;
     N1  SOLE COLONNE DI NUMERI: indizione, numero aureo, ciclo solare, epatta, concorrenti (5 caselle; niente anno, lettere, date, luna di Pasqua).
   Nella formula di IA58 (11 x numero aureo mod 30) l'epatta era scorretta: numero aureo ed epatta coincidevano in 6 anni su 19.
   Controllo di coerenza (nelle prove): la luna XIV pasquale e l'epatta della stessa riga sono legate da (d + epatta) mod 30 = 15,
   dove la luna XIV cade il 21 marzo + d (l'epatta e' l'eta' della luna il 22 marzo).

2. Una TAVOLA DEI MOTI MEDI di sole e luna, ricostruita col calcolo e dichiarata tale (non e' la tavola di un manoscritto preciso):
   parametri tolemaici (Almagesto), quelli che il Medioevo ereditava e che le tavole alfonsine ritoccano appena, in gradi al giorno
   (sessagesimali, 6 posti dopo il punto):
       Sole, longitudine media            0;59,8,17,13,12,31
       Luna, longitudine media            13;10,34,58,33,30,30
       Luna, anomalia media               13;3,53,56,17,51,59
   I valori sono quelli ricordati dal coordinatore del lavoro (non copiati da una fonte aperta mentre si scriveva): le prove controllano che
   diano l'anno tropico di Ippàrco (365;14,48 giorni, entro 0,001 giorni) e le medie noti (Luna 13,17636, anomalia 13,06499 gradi al giorno,
   entro 1e-4); l'esattezza storica non conta, conta che i numeri siano fissi, medievali e scritti prima.
   Una riga = un argomento (anno comune di 365 giorni, n = 1..532; oppure giorno n = 1..365). 13 caselle per riga, numeri romani alla maniera
   medievale (IIII, VIIII; lo zero e' NVL): l'argomento, poi per il Sole, la Luna (longitudine) e l'anomalia della Luna i quattro numeri
   segno (0-11), gradi (0-29), minuti, secondi. Aritmetica intera esatta (nessun calcolo in virgola mobile); arrotondato al secondo piu' vicino.

Niente file, niente rete, niente Voynich.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import tavole_costruzione as TC  # noqa: E402

romano, cas = TC.romano, TC.cas


def epatta(G):
    """Epatta classica (eta' della luna il 22 marzo) per il numero aureo G = 1..19: 11 x (G - 1) mod 30. Il primo anno del ciclo ha epatta nulla."""
    return (11 * (G - 1)) % 30


def _anni(anno0, anni):
    return range(anno0, anno0 + anni)


def _numeri(Y):
    G = Y % 19 + 1
    S = (Y + 8) % 28 + 1
    I = (Y + 2) % 15 + 1
    return I, G, S, epatta(G)


def _data_unica(Y, m, g):
    n, et = TC.data_alla_romana(Y, m, g)
    return (n or '') + et


def tavola_pasquale2(forma, anno0=532, anni=532):
    """forma 'E1' (come IA58, epatta corretta), 'D1' (data in una casella sola) o 'N1' (sole colonne di numeri)."""
    righe = []
    for Y in _anni(anno0, anni):
        I, G, S, ep = _numeri(Y)
        (mp, gp), (ml, gl), luna = TC.pasqua_giuliana(Y)
        if forma == 'N1':
            r = [romano(I), romano(G), romano(S), romano(ep), romano(TC.concorrenti(Y))]
        else:
            r = [romano(Y), romano(I), romano(G), romano(S), romano(ep), romano(TC.concorrenti(Y)), TC.lettere_domenicali(Y)]
            for (m, g) in ((ml, gl), (mp, gp)):
                if forma == 'D1':
                    r.append(_data_unica(Y, m, g))
                else:
                    n, et = TC.data_alla_romana(Y, m, g)
                    if n:
                        r.append(n)
                    r.append(et)
            r.append(romano(luna))
        righe.append([cas(x) for x in r])
    return righe


# --------------------------------------------------------------------------- moti medi di sole e luna
SOLE = (0, 59, 8, 17, 13, 12, 31)
LUNA_LONG = (13, 10, 34, 58, 33, 30, 30)
LUNA_ANOM = (13, 3, 53, 56, 17, 51, 59)
# ogni tupla e' (gradi; 6 posti sessagesimali dopo il punto), cioe' unita' di 60^-6 di grado
POSTI = len(SOLE) - 1                 # 6 posti sessagesimali dopo il punto
UNITA = 60 ** POSTI                   # unita' di calcolo: 60^-6 di grado
GIRO = 360 * UNITA
SECONDO = 60 ** (POSTI - 2)           # unita' di calcolo contenute in un secondo (60^-2 di grado)


def sess(t):
    """(gradi; p1, p2, ...) -> intero in unita' di 60^-POSTI di grado."""
    v = t[0]
    for x in t[1:]:
        v = v * 60 + x
    return v


def gradi_decimali(t):
    return sess(t) / UNITA


def moto(parametro, giorni_x4):
    """Moto in `giorni_x4` / 4 giorni (cosi' un anno giuliano e' esatto): intero in unita' di 60^-POSTI, modulo un giro."""
    return ((sess(parametro) * giorni_x4 + 2) // 4) % GIRO


def casella_angolo(v):
    """v (unita' di calcolo, modulo un giro) -> 4 caselle romane: segno, gradi nel segno, minuti, secondi (arrotondato al secondo piu' vicino)."""
    s = ((v + SECONDO // 2) // SECONDO) % (360 * 3600)
    deg, resto = divmod(s, 3600)
    mi, se = divmod(resto, 60)
    sign, g = divmod(deg, 30)
    return [romano(sign), romano(g), romano(mi), romano(se)]


def riga_moti(arg, giorni):
    g4 = 4 * giorni
    r = [romano(arg)]
    for p in (SOLE, LUNA_LONG, LUNA_ANOM):
        r += casella_angolo(moto(p, g4))
    return [cas(x) for x in r]


def moti_medi_anni(anni=532):
    """Una riga per anno comune di 365 giorni (n = 1..anni): 13 caselle."""
    return [riga_moti(n, 365 * n) for n in range(1, anni + 1)]


def moti_medi_giorni(giorni=365):
    """Una riga per giorno (n = 1..giorni): 13 caselle."""
    return [riga_moti(n, n) for n in range(1, giorni + 1)]


def controlla():
    """Controlli interni (le prove li chiamano)."""
    # epatta classica: mai uguale al numero aureo, tutte e 19 diverse, nulla per il primo anno, legata alla luna XIV
    assert [epatta(G) for G in (1, 2, 3, 19)] == [0, 11, 22, 18]
    assert all(epatta(G) != G for G in range(1, 20))
    assert len({epatta(G) for G in range(1, 20)}) == 19
    date = set()
    for G in range(1, 20):
        Y = 532 + ((G - 1 - 532) % 19)
        assert Y % 19 + 1 == G
        d = (19 * (Y % 19) + 15) % 30
        assert (d + epatta(G)) % 30 == 15, (G, d)
        (_, _), (ml, gl), _ = TC.pasqua_giuliana(Y)
        assert (3, 21) <= (ml, gl) <= (4, 18)
        date.add((ml, gl))
    assert len(date) == 19
    assert TC.pasqua_giuliana(532)[1] == (4, 5)          # numero aureo 1: luna XIV il 5 aprile
    assert TC.pasqua_giuliana(533)[1] == (3, 25)     # numero aureo 2: luna XIV il 25 marzo
    # parametri dei moti medi: anno tropico di Ipparco 365;14,48 giorni; Luna e anomalia (gradi al giorno)
    assert abs(360 / gradi_decimali(SOLE) - (365 + 14 / 60 + 48 / 3600)) < 0.001
    assert abs(gradi_decimali(LUNA_LONG) - 13.17636) < 1e-4
    assert abs(gradi_decimali(LUNA_ANOM) - 13.06499) < 1e-4
    return True


if __name__ == '__main__':
    print(controlla())
    for f in ('E1', 'D1', 'N1'):
        t = tavola_pasquale2(f)
        print(f, len(t), 'righe', sum(len(r) for r in t), 'caselle')
    for nome, t in (('anni', moti_medi_anni()), ('giorni', moti_medi_giorni())):
        print('moti medi', nome, len(t), 'righe', sum(len(r) for r in t), 'caselle')
