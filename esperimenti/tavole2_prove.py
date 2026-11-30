# -*- coding: utf-8 -*-
"""IA59 (ia59): prove di codice. Solo tavole costruite col calcolo, testi inventati e tavole vere non Voynich; non legge il manoscritto
(le lunghezze di riga sono inventate: `lunghezze_sintetiche`).

    PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 dati/cache/.venv_lm/Scripts/python esperimenti/tavole2_prove.py
"""
import os
import sys
from fractions import Fraction

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, '..', 'analisi'))
import sacco_dati as SD            # noqa: E402
import tavole_costruzione as TC    # noqa: E402
import tavole_misura as TM         # noqa: E402
import tavole2_costruzione as T2C  # noqa: E402
import tavole2_fonti as T2F        # noqa: E402

ok_tot = []


def prova(nome, ok, dettaglio=''):
    ok_tot.append(bool(ok))
    print(('OK   ' if ok else 'FALLITA ') + nome + ((' - ' + dettaglio) if dettaglio else ''), flush=True)


def parola(w):
    return ''.join(w)


def prova_epatta():
    prova('calcoli interni di IA59 (epatta classica mai uguale al numero aureo, luna XIV legata all\'epatta, parametri dei moti medi)', T2C.controlla())
    vecchia = TC.tavola_pasquale()
    n_vecchia = sum(1 for r in vecchia if r[2] == r[4])
    prova('la tavola di IA58 aveva numero aureo = epatta in 168 righe su 532 (conto di Fable 15)', n_vecchia == 168, '%d righe' % n_vecchia)
    E1 = T2C.tavola_pasquale2('E1')
    D1 = T2C.tavola_pasquale2('D1')
    N1 = T2C.tavola_pasquale2('N1')
    lungE, lungD = [len(r) for r in E1], [len(r) for r in D1]
    prova('E1: 532 righe, 10-12 caselle; D1: 532 righe, 10 caselle; N1: 532 righe, 5 caselle',
          len(E1) == len(D1) == len(N1) == 532 and 10 <= min(lungE) and max(lungE) <= 12 and set(lungD) == {10} and {len(r) for r in N1} == {5},
          'E1 %d caselle, D1 %d, N1 %d' % (sum(lungE), sum(len(r) for r in D1), sum(len(r) for r in N1)))
    prova('E1, D1, N1: numero aureo e epatta non coincidono mai (nessuna riga)',
          all(r[2] != r[4] for r in E1) and all(r[2] != r[4] for r in D1) and all(r[1] != r[3] for r in N1))
    prova('E1 = tavola di IA58 con la sola epatta cambiata (stesse caselle in tutte le altre colonne)',
          all(a[:4] == b[:4] and a[5:] == b[5:] for a, b in zip(E1, vecchia)) and sum(1 for a, b in zip(E1, vecchia) if a[4] != b[4]) > 0)
    prova('il primo anno del ciclo (numero aureo I, anno 532) ha epatta nulla NVL', parola(E1[0][4]) == 'NVL' and parola(E1[0][2]) == 'I')
    # l'anno 532 ha numero aureo 1; anni successivi: epatta 11, 22, 3 (XI, XXII, III)
    prova('epatta dei primi anni del ciclo: NVL, XI, XXII, III', [parola(E1[i][4]) for i in range(4)] == ['NVL', 'XI', 'XXII', 'III'])
    # D1: la casella data e' l'unione delle due caselle di E1 (numero + etichetta)
    ok = True
    for a, b in zip(E1, D1):
        # E1: 7 caselle, poi luna XIV (1 o 2 caselle), Pasqua (1 o 2), luna di Pasqua
        resto = a[7:-1]
        uniti, k = [], 0
        while k < len(resto):
            if parola(resto[k])[:3] in ('KAL', 'NON', 'IDM', 'ID') or parola(resto[k]).startswith(('KAL', 'NON', 'ID')):
                uniti.append(parola(resto[k]))
                k += 1
            else:
                uniti.append(parola(resto[k]) + parola(resto[k + 1]))
                k += 2
        ok = ok and [parola(w) for w in b[7:9]] == uniti and parola(b[-1]) == parola(a[-1])
    prova('D1: ogni data e\' una sola casella (numero e etichetta attaccati)', ok)


def _angolo_indipendente(parametro, giorni):
    """gradi, minuti, secondi interi calcolati con Fraction (indipendente da `moto`)."""
    v = Fraction(parametro[0])
    for k, x in enumerate(parametro[1:], 1):
        v += Fraction(x, 60 ** k)
    v = (v * giorni) % 360
    sec = int(v * 3600 + Fraction(1, 2)) % (360 * 3600)           # arrotondato al secondo
    deg, resto = divmod(sec, 3600)
    mi, se = divmod(resto, 60)
    return deg, mi, se


def prova_moti():
    anni, giorni = T2C.moti_medi_anni(), T2C.moti_medi_giorni()
    prova('moti medi: 532 righe per anno e 365 per giorno, 13 caselle ciascuna', len(anni) == 532 and len(giorni) == 365 and {len(r) for r in anni + giorni} == {13},
          '%d e %d caselle' % (sum(len(r) for r in anni), sum(len(r) for r in giorni)))
    # confronto con un calcolo indipendente (Fraction) su tutte le righe dei giorni e sugli anni
    ok = True
    from tavole_costruzione import romano
    for tab, giorni_di in ((giorni, lambda n: n), (anni, lambda n: 365 * n)):
        for n, r in enumerate(tab, 1):
            esp = [romano(n)]
            for p in (T2C.SOLE, T2C.LUNA_LONG, T2C.LUNA_ANOM):
                deg, mi, se = _angolo_indipendente(p, giorni_di(n))
                esp += [romano(deg // 30), romano(deg % 30), romano(mi), romano(se)]
            ok = ok and [parola(w) for w in r] == esp
    prova('moti medi: tutte le righe coincidono con il calcolo indipendente (Fraction, arrotondato al secondo)', ok)
    # giorno 1: Sole 0;59,8; Luna 13;10,35 (34,58 arrotondato), anomalia 13;3,54
    r = [parola(w) for w in giorni[0]]
    prova('moti medi, giorno 1: Sole NVL NVL LVIIII VIII; Luna NVL XIII X XXXV; anomalia NVL XIII III LIIII',
          r[1:5] == ['NVL', 'NVL', 'LVIIII', 'VIII'] and r[5:9] == ['NVL', 'XIII', 'X', 'XXXV'] and r[9:13] == ['NVL', 'XIII', 'III', 'LIIII'], ' '.join(r))
    s = {parola(w) for r in anni for w in r}
    prova('moti medi per anno: i segni hanno tutti i valori da NVL a XI (il Sole gira di 131 gradi in 532 anni)', {'NVL', 'XI', 'X'} <= s)
    # l'anno tropico: dopo 366 anni di 365 giorni... niente; solo l'incremento del Sole in un anno comune e' -0;14,... mod 360
    deg, mi, se = _angolo_indipendente(T2C.SOLE, 365)
    prova('il Sole in 365 giorni avanza di 359;45,25 (anno comune: 0;14,35 meno di un giro)', (deg, mi, se) == (359, 45, 25), '%d;%d,%d' % (deg, mi, se))


def prova_fonti():
    t = T2F.tavole_numeri()
    f, l = t['F-N feste mobili (soli numeri)'], t['L-N letture (soli numeri)']
    prova('F-N: 50 anni (1912-1961), 11 caselle di soli numeri per riga (550 caselle)', len(f) == 50 and {len(r) for r in f} == {11}
          and parola(f[0][0]) == '1912' and parola(f[-1][0]) == '1961' and sum(len(r) for r in f) == 550, '%d caselle distinte' % len({w for r in f for w in r}))
    prova('F-N: la seconda casella e\' il numero aureo in romano, la terza l\'epatta in cifre', parola(f[0][1]) == 'XIII' and parola(f[0][2]) == '11' and parola(f[7][1]) == 'I' and parola(f[7][2]) == '29')
    prova('L-N: solo cifre; molte righe ma quasi nessuna larga (la lettura B non si fa)', all(all(ch.isdigit() for ch in w) for r in l for w in r)
          and sum(1 for r in l if len(r) >= 10) < 20, '%d righe, %d caselle, %d righe con 10 caselle' % (len(l), sum(len(r) for r in l), sum(1 for r in l if len(r) >= 10)))


def _rr(flusso, lung):
    rr = SD.righe_finte(flusso[:SD.TETTO_PAROLE], lung)
    return rr, TM.unita_righe(len(rr))


def prova_misura(boot=500):
    """Gira la misura sulle tavole (lunghezze di riga inventate): niente sul Voynich. Stampa le attese e i valori visti (direzione delle tavole)."""
    import ia59_tavole as I59
    lung = SD.lunghezze_sintetiche()
    for nome in I59.TAVOLE:
        t = I59.tavola(nome)
        a = TM.misura_A(t, lung, boot, 5)
        b = TM.misura_B(t, boot, 6)
        def f(x):
            return 'non misurabile' if x is None else 'attese %.0f O/E %.2f / %.2f / %.2f' % (x['identica']['d1']['E'], x['identica']['d1']['v'], x['identica']['d2-3']['v'], x['identica']['d4-6']['v'])
        print('  %s: A %s | B %s' % (nome, f(a), f(b)), flush=True)
        prova('misura %s: la lettura A gira' % nome, a is not None and 'giudizio' in a)
    # controlli positivo e negativo (lettura A) per N1 e M1: a caso = 1; con l'accanto evitato O/E(1) <= 0,6
    for nome in list(I59.TAVOLE)[:2]:
        t = I59.tavola(nome)
        pos, neg = [], []
        for s in range(1, 41):
            f_ = TM.testo_a_caso(t, s)
            pos.append(TM._misura_righe(*_rr(f_, lung), boot, 100 + s, len(f_), una_modifica=False))
            g = TM.testo_a_caso(t, s, senza_ripetere=True)
            neg.append(TM._misura_righe(*_rr(g, lung), boot, 200 + s, len(g), una_modifica=False))
        vp, vn = TM.valuta_pos(pos), TM.valuta_neg(neg)
        print('  %s, testo a caso (40 semi): medie %s, d1 contiene 1 in %d, C contiene 0 in %d; evitamento: O/E(1) medio %.2f, semi bene %d' % (
            nome, {k: round(v, 2) for k, v in vp['medie_OE'].items()}, vp['semi_d1_contiene_1'], vp['semi_C_contiene_0'], vn['OE1_medio'], vn['semi_bene']), flush=True)
        prova('%s: il controllo positivo A passa e il negativo A passa' % nome, vp['passa'] and vn['passa'])


def prova_stato():
    """`stato_tavola` e `esito` su numeri a mano: il chiarimento delle due frasi discordi (contano i controlli della lettura che decide)."""
    import ia59_tavole as I59

    def g(v, E=100):
        return {'v': v, 'lo': v - .1, 'hi': v + .1, 'E': E}

    def mis(d1, d23, d46, c23, E=100, comeV=True):
        return {'identica': {'d1': g(d1, E), 'd2-3': g(d23), 'd4-6': g(d46), 'C': g(d1)}, 'C23': {'v': c23, 'lo': c23 - .1, 'hi': c23 + .1},
                'giudizio': TM.giudizio({'identica': {'d1': g(d1, E), 'd2-3': g(d23), 'd4-6': g(d46), 'C': g(d1)}, 'C23': {'v': c23, 'lo': c23 - .1, 'hi': c23 + .1}})}
    ok = lambda: {'passa': True, 'semi': 20}
    no = lambda: {'passa': False, 'semi': 20}
    pochi = mis(0.9, 1.0, 1.0, 0.0, E=10)
    come = mis(0.9, 1.0, 1.0, 0.0)
    non = mis(0.5, 1.0, 1.0, 0.0)
    nome = 'X'
    C = lambda pa, na, pb, nb: {'per_tavola': {nome: {'positivo_A': pa, 'negativo_A': na, 'positivo_B': pb, 'negativo_B': nb}}}
    s1 = I59.stato_tavola(nome, {('A',): pochi, ('B',): come}, C(no(), ok(), ok(), ok()))              # decide la B, controlli B passati
    s2 = I59.stato_tavola(nome, {('A',): pochi, ('B',): come}, C(ok(), ok(), ok(), no()))              # negativo B non passa: la B non decide
    s3 = I59.stato_tavola(nome, {('A',): come, ('B',): non}, C(ok(), ok(), ok(), ok()))                # discordi
    s4 = I59.stato_tavola(nome, {('A',): come}, C(no(), ok(), no(), no()))                             # A misurabile, controllo A non passa
    s5 = I59.stato_tavola(nome, {('A',): non}, C(ok(), ok(), no(), no()))
    prova('stato_tavola: decide la B solo con positivo e negativo B passati', s1 == 'come il Voynich' and s2 == 'pochi dati', '%s / %s' % (s1, s2))
    prova('stato_tavola: letture discordi; controllo A non passato; non come il Voynich', s3 == 'letture discordi' and s4 == 'controllo non passato' and s5 == 'non come il Voynich')
    orig = {'a': 'ricostruita col calcolo', 'b': 'ricostruita col calcolo', 'c': 'vera trascritta'}
    e1 = I59.esito({'a': 'come il Voynich', 'b': 'come il Voynich', 'c': 'pochi dati'}, orig)
    e2 = I59.esito({'a': 'come il Voynich', 'b': 'non come il Voynich', 'c': 'pochi dati'}, orig)
    e3 = I59.esito({'a': 'non come il Voynich', 'b': 'non come il Voynich', 'c': 'come il Voynich'}, orig)
    e4 = I59.esito({'a': 'come il Voynich', 'b': 'pochi dati', 'c': 'pochi dati'}, orig)
    e5 = I59.esito({'a': 'come il Voynich', 'c': 'come il Voynich'}, orig)
    prova('esito: solo ricostruite / separa salvo una / separa / non decidibile / esiste (una vera)',
          e1.startswith('esiste un genere, ma solo con tavole ricostruite') and e2.startswith('il tratto separa') and 'salvo una' in e2
          and e3.startswith('il tratto separa') and 'salvo una' in e3 and e4.startswith('non decidibile') and e5 == 'esiste un genere', ' | '.join([e1[:30], e2[:30], e4[:20]]))


if __name__ == '__main__':
    prova_epatta()
    prova_moti()
    prova_fonti()
    prova_stato()
    prova_misura()
    print('%d prove, %d riuscite' % (len(ok_tot), sum(ok_tot)))
    sys.exit(0 if all(ok_tot) else 1)
