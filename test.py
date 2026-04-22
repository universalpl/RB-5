# Symulacja sprzętowej pamięci LUT (Look-Up Table) na podstawie Tabeli 4
# Klucz to krotka: (cyfra_starsza, cyfra_młodsza, Cin)
# Wartość to krotka: (x_{2n+1}, x_{2n}, Cout)
EBCA_LUT = {
    (0, 0, 0): (0, 0, 0), (0, 0, 1): (1, 1, 1),
    (0, -1, 0): (1, 1, 1), (0, -1, 1): (0, 1, 1),
    (0, 1, 0): (0, 1, 0), (0, 1, 1): (0, 0, 0),
    (-1, 0, 0): (1, 0, 1), (-1, 0, 1): (0, 1, 1),
    (-1, -1, 0): (0, 1, 1), (-1, -1, 1): (0, 0, 1),
    (-1, 1, 0): (1, 1, 1), (-1, 1, 1): (1, 0, 1),
    (1, 0, 0): (1, 0, 0), (1, 0, 1): (0, 1, 0),
    (1, -1, 0): (0, 1, 0), (1, -1, 1): (0, 0, 0),
    (1, 1, 0): (1, 1, 0), (1, 1, 1): (1, 0, 0),
}


def convert_ebca_lut(P, N):
    n_bits = len(P)
    P_rev, N_rev = P[::-1], N[::-1]

    # Wyrównanie do parzystości (EBCA działa na parach bitów)
    if n_bits % 2 != 0:
        P_rev.append(0);
        N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0

    for i in range(0, n_bits, 2):
        # Odtworzenie oryginalnych cyfr ze składowych P i N
        y_2n = P_rev[i] - N_rev[i]
        y_2n_plus_1 = P_rev[i + 1] - N_rev[i + 1]

        # MAGIA LUT: Pobieramy wynik z naszej "pamięci" sprzętowej
        # Zamiast 30 linijek if/elif, mamy jedną linijkę odpytującą słownik
        x[i + 1], x[i], Cout = EBCA_LUT[(y_2n_plus_1, y_2n, Cin)]

        Cin = Cout  # Przekazanie zapożyczenia do kolejnego bloku

    return x[::-1]