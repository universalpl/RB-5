import random
import time
import timeit

# ─────────────────────────────────────────────────────────────────────────────
# ISTNIEJĄCY KOD SYMULATORA
# ─────────────────────────────────────────────────────────────────────────────

def rb_to_pn(rb_digits):
    """Konwertuje cyfry RB na wektory P i N."""
    P, N = [], []
    for digit in rb_digits:
        if digit == 1:
            P.append(1); N.append(0)
        elif digit == -1:
            P.append(0); N.append(1)
        else:
            P.append(0); N.append(0)
    return P, N


def convert_ebca_true_gates(P, N):
    """
    Implementacja sprzętowa układu EBCA na podstawie poprawnych równań z Tabeli 4.
    """
    n_bits = len(P)
    P_rev, N_rev = P[::-1], N[::-1]

    if n_bits % 2 != 0:
        P_rev.append(0); N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0

    for i in range(0, n_bits, 2):
        C, D = P_rev[i], N_rev[i]
        A, B = P_rev[i + 1], N_rev[i + 1]

        if (A | B | C | D) == 0:
            Cout = Cin
        else:
            Cout = B | (int(not A) & D)

        x[i] = (C | D) ^ Cin

        if Cin == 0:
            x[i + 1] = (A | B) ^ D
        else:
            x[i + 1] = (A | B) ^ int(not C)

        Cin = Cout

    return x[::-1]


# ─────────────────────────────────────────────────────────────────────────────
# KONWERTER REFERENCYJNY – metoda tradycyjna (Y+ - Y-) z pracy Sahoo, Sekcja 3
# ─────────────────────────────────────────────────────────────────────────────

def convert_traditional_nb(rb_digits):
    """
    Metoda tradycyjna z pracy Sahoo (Sekcja 3, Rys. 4):
    X = Y+ + ~Y- + 1  (czyli Y+ - Y-)
    Operuje na wektorach P (Y+) i N (Y-), wykonuje zwykłe dodawanie binarne.
    Złożoność O(n) z propagacją przeniesienia przez całe słowo.
    """
    n = len(rb_digits)
    P, N = rb_to_pn(rb_digits)

    # Oblicz Y+ i Y- jako liczby całkowite
    y_plus  = sum(P[i] * (2 ** (n - 1 - i)) for i in range(n))
    y_minus = sum(N[i] * (2 ** (n - 1 - i)) for i in range(n))

    # X = Y+ - Y- (wynik w U2, ignorujemy overflow dla n-bitowego słowa)
    result_int = y_plus - y_minus

    # Konwersja na listę bitów U2 (n-bitową reprezentację ze znakiem)
    if result_int >= 0:
        bits = []
        val = result_int
        for _ in range(n):
            bits.append(val & 1)
            val >>= 1
        bits.reverse()
    else:
        # Uzupełnienie do dwóch dla liczb ujemnych
        val = (1 << n) + result_int
        bits = []
        for _ in range(n):
            bits.append(val & 1)
            val >>= 1
        bits.reverse()

    return bits


# ─────────────────────────────────────────────────────────────────────────────
# GENERATOR LOSOWYCH LICZB RB
# ─────────────────────────────────────────────────────────────────────────────

def generate_random_rb(n_bits):
    """Generuje losową n-bitową liczbę w systemie RB (cyfry z {-1, 0, 1})."""
    return [random.choice([-1, 0, 1]) for _ in range(n_bits)]


def rb_to_int(rb_digits):
    """Oblicza wartość dziesiętną liczby RB."""
    n = len(rb_digits)
    return sum(rb_digits[i] * (2 ** (n - 1 - i)) for i in range(n))


def bits_to_int_u2(bits):
    """Konwertuje listę bitów U2 na liczbę całkowitą ze znakiem."""
    n = len(bits)
    val = sum(bits[i] * (2 ** (n - 1 - i)) for i in range(n))
    if bits[0] == 1:  # bit znaku
        val -= (1 << n)
    return val


# ─────────────────────────────────────────────────────────────────────────────
# SEKCJA 1: WERYFIKACJA POPRAWNOŚCI (porównanie z metodą tradycyjną)
# ─────────────────────────────────────────────────────────────────────────────

def verify_correctness(n_tests=10000, n_bits=8):
    """
    Sprawdza poprawność EBCA vs metody tradycyjnej na n_tests losowych próbach.
    Testuje tylko liczby mieszczące się w zakresie n-bitowego kodu U2.
    """
    max_val = (1 << (n_bits - 1)) - 1   # 127 dla 8 bitów
    min_val = -(1 << (n_bits - 1))       # -128 dla 8 bitów
    errors = 0
    tested = 0
    skipped = 0
    for _ in range(n_tests):
        rb = generate_random_rb(n_bits)
        expected_val = rb_to_int(rb)
        # Pomiń liczby poza zakresem U2 – układ nie jest zdefiniowany dla overflow
        if expected_val > max_val or expected_val < min_val:
            skipped += 1
            continue
        tested += 1

        P, N = rb_to_pn(rb)
        ebca_bits = convert_ebca_true_gates(P, N)
        trad_bits = convert_traditional_nb(rb)

        ebca_val = bits_to_int_u2(ebca_bits)
        trad_val = bits_to_int_u2(trad_bits)

        if ebca_val != expected_val or trad_val != expected_val:
            errors += 1
            if errors <= 5:
                print(f"  BŁĄD: RB={rb}, oczekiwano={expected_val}, "
                      f"EBCA={ebca_val}, trad={trad_val}")

    return errors, tested, skipped


# ─────────────────────────────────────────────────────────────────────────────
# SEKCJA 2: WERYFIKACJA TABELI 4 Z PUBLIKACJI
# ─────────────────────────────────────────────────────────────────────────────

# Tabela 4 z pracy Sahoo – wszystkie 9 kombinacji cyfr dla Cin=0 i Cin=1
TABLE_4 = {
    # (y2n+1, y2n): (x2n+1, x2n, Cout) dla Cin=0 oraz (x2n+1, x2n, Cout) dla Cin=1
    ( 0,  0): ((0, 0, 0), (1, 1, 1)),
    ( 0, -1): ((1, 1, 1), (1, 0, 1)),
    ( 0,  1): ((0, 1, 0), (0, 0, 0)),
    (-1,  0): ((1, 0, 1), (0, 1, 1)),
    (-1, -1): ((0, 1, 1), (0, 0, 1)),
    (-1,  1): ((1, 1, 1), (1, 0, 1)),
    ( 1,  0): ((1, 0, 0), (0, 1, 0)),
    ( 1, -1): ((0, 1, 0), (0, 0, 0)),
    ( 1,  1): ((1, 1, 0), (1, 0, 0)),
}

def verify_truth_table():
    """
    Weryfikuje każdy wiersz Tabeli 4 z pracy Sahoo bezpośrednio
    na układzie EBCA (jako izolowany blok, 2-bitowe wejście).
    """
    passed = 0
    failed = 0
    results = []

    for (y_high, y_low), (expected_cin0, expected_cin1) in TABLE_4.items():
        for cin_val, expected in [(0, expected_cin0), (1, expected_cin1)]:
            # Kodowanie pary cyfr RB jako wektory P, N (2 cyfry = 4 bity)
            rb_pair = [y_high, y_low]
            P, N = rb_to_pn(rb_pair)

            # Ręczne wykonanie jednego kroku EBC (blok n=0)
            P_rev, N_rev = P[::-1], N[::-1]
            C, D = P_rev[0], N_rev[0]
            A, B = P_rev[1], N_rev[1]

            if (A | B | C | D) == 0:
                Cout = cin_val
            else:
                Cout = B | (int(not A) & D)

            x0 = (C | D) ^ cin_val
            if cin_val == 0:
                x1 = (A | B) ^ D
            else:
                x1 = (A | B) ^ int(not C)

            got = (x1, x0, Cout)
            ok = (got == expected)
            if ok:
                passed += 1
            else:
                failed += 1

            results.append((y_high, y_low, cin_val, expected, got, ok))

    return passed, failed, results


# ─────────────────────────────────────────────────────────────────────────────
# SEKCJA 3: ANALIZA CZASOWA
# ─────────────────────────────────────────────────────────────────────────────

WORD_SIZES = [8, 16, 32, 64, 128, 256]
TIMING_REPEATS = 5000  # liczba powtórzeń dla timeit

def run_timing_analysis():
    """
    Mierzy średni czas wykonania obu metod konwersji dla różnych rozmiarów słowa.
    Zwraca słownik: {n_bits: (czas_ebca_us, czas_trad_us)}
    """
    timing_results = {}

    for n_bits in WORD_SIZES:
        rb_sample = generate_random_rb(n_bits)
        P_sample, N_sample = rb_to_pn(rb_sample)

        # Pomiar EBCA
        t_ebca = timeit.timeit(
            lambda: convert_ebca_true_gates(list(P_sample), list(N_sample)),
            number=TIMING_REPEATS
        )
        avg_ebca_us = (t_ebca / TIMING_REPEATS) * 1e6

        # Pomiar metody tradycyjnej
        t_trad = timeit.timeit(
            lambda: convert_traditional_nb(list(rb_sample)),
            number=TIMING_REPEATS
        )
        avg_trad_us = (t_trad / TIMING_REPEATS) * 1e6

        timing_results[n_bits] = (avg_ebca_us, avg_trad_us)

    return timing_results


# ─────────────────────────────────────────────────────────────────────────────
# WYDRUK WYNIKÓW
# ─────────────────────────────────────────────────────────────────────────────

def print_separator(char="─", width=65):
    print(char * width)

def main():
    print_separator("═")
    print("  ANALIZA SYMULATORA KONWERTERA EBCA (RB-5)")
    print_separator("═")

    # ── 1. Weryfikacja tabeli prawdy ──────────────────────────────────────────
    print("\n[1] WERYFIKACJA TABELI 4 (Sahoo et al., 2010)")
    print_separator()
    passed, failed, results = verify_truth_table()

    header = f"{'y2n+1':>6} {'y2n':>5} {'Cin':>4} | {'Oczekiwano':>12} | {'Otrzymano':>12} | {'Status':>6}"
    print(header)
    print_separator("-")
    for y_high, y_low, cin_val, expected, got, ok in results:
        status = "  OK" if ok else "BŁĄD"
        print(f"  {y_high:>4}   {y_low:>4}   {cin_val:>3}  |  "
              f"x1={expected[0]} x0={expected[1]} C={expected[2]}  |  "
              f"x1={got[0]} x0={got[1]} C={got[2]}  |  {status}")

    print_separator("-")
    print(f"  Wynik: {passed}/18 przypadków poprawnych, {failed} błędów.")

    # ── 2. Weryfikacja losowa ────────────────────────────────────────────────
    print("\n[2] WERYFIKACJA LOSOWA (10 000 prób, słowo 8-bitowe)")
    print_separator()
    errors, tested, skipped = verify_correctness(n_tests=10000, n_bits=8)
    print(f"  Przetestowano: {tested} przypadków (pominięto {skipped} z overflow).")
    if errors == 0:
        print("  Brak błędów. EBCA i metoda tradycyjna zwracają identyczne wyniki.")
    else:
        print(f"  Wykryto {errors} niezgodności!")

    # ── 3. Analiza czasowa ────────────────────────────────────────────────────
    print("\n[3] ANALIZA CZASOWA – EBCA vs. METODA TRADYCYJNA")
    print_separator()
    print(f"  (Każdy pomiar: {TIMING_REPEATS} powtórzeń, wynik uśredniony)")
    print()
    print(f"  {'Słowo [bit]':>11} | {'EBCA [μs]':>11} | {'Tradycyjna [μs]':>15} | {'Stosunek':>9}")
    print_separator("-")

    timing_results = run_timing_analysis()

    for n_bits, (t_ebca, t_trad) in timing_results.items():
        ratio = t_trad / t_ebca if t_ebca > 0 else float('inf')
        print(f"  {n_bits:>11} | {t_ebca:>11.4f} | {t_trad:>15.4f} | {ratio:>8.2f}x")

    print_separator()
    print("  Uwaga: oba algorytmy w symulatorze Python mają złożoność O(n).")
    print("  Różnica wynika z narzutu operacji (tradycyjna wykonuje dwa")
    print("  przejścia przez bity + dodawanie; EBCA przetwarza pary w jednym kroku).")

    # ── 4. Przykłady konwersji ────────────────────────────────────────────────
    print("\n[4] PRZYKŁADY KONWERSJI")
    print_separator()
    examples = [
        [0,  1, -1, -1],        # z oryginalnego kodu: wartość 1
        [1,  0,  0, -1],        # 8 - 1 = 7
        [-1, 1,  0,  1],        # negatywna cyfra na MSB: -3
        [0,  0,  0,  0],        # zero
        [0,  1,  1,  0],        # 6
        [-1, 0,  0,  1],        # -7
    ]
    for rb in examples:
        P, N = rb_to_pn(rb)
        ebca_bits = convert_ebca_true_gates(P, N)
        trad_bits = convert_traditional_nb(rb)
        expected_val = rb_to_int(rb)
        ebca_val = bits_to_int_u2(ebca_bits)
        match = "✓" if ebca_val == expected_val else "✗"
        print(f"  RB={str(rb):25s}  → U2={ebca_bits}  "
              f"(dziesiętnie: {expected_val:4d})  {match}")

    print_separator("═")
    print("  Analiza zakończona.")
    print_separator("═")


if __name__ == "__main__":
    main()
