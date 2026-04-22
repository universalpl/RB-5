def rb_to_pn(rb_digits):
    """Konwertuje cyfry RB na wektory P i N."""
    P, N = [], []
    for digit in rb_digits:
        if digit == 1:
            P.append(1);
            N.append(0)
        elif digit == -1:
            P.append(0);
            N.append(1)
        else:
            P.append(0);
            N.append(0)
    return P, N


def convert_ebca_true_gates(P, N):
    """
    Prawdziwa implementacja sprzętowa układu EBCA na podstawie bramek.
    Używa poprawnych równań zminimalizowanych bezpośrednio z Tabeli 4.
    """
    n_bits = len(P)
    P_rev, N_rev = P[::-1], N[::-1]

    if n_bits % 2 != 0:
        P_rev.append(0);
        N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0

    for i in range(0, n_bits, 2):
        C, D = P_rev[i], N_rev[i]
        A, B = P_rev[i + 1], N_rev[i + 1]

        # 1. Zapożyczenie (Cout) - to jedyne co autorzy napisali dobrze
        if (A | B | C | D) == 0:
            Cout = Cin
        else:
            Cout = B | (int(not A) & D)

        # 2. NASZE POPRAWIONE RÓWNANIA BRAMKOWE
        # Najmłodszy bit (Elegancki XOR z Cin)
        x[i] = (C | D) ^ Cin

        # Starszy bit (Zależny od multipleksera Cin)
        if Cin == 0:
            x[i + 1] = (A | B) ^ D
        else:
            x[i + 1] = (A | B) ^ int(not C)

        Cin = Cout

    return x[::-1]


if __name__ == "__main__":
    rb_input = [0, 1, -1, -1]

    P, N = rb_to_pn(rb_input)
    ebc_binary = convert_ebca_true_gates(P, N)

    print("--- KONWERTER EBCA (Poprawiona Logika Bramkowa) ---")
    print(f"Wejście RB:      {rb_input}")
    print(f"Wynik NB układu: {ebc_binary}")
    if ebc_binary == [1, 1, 1, 1]:
        print("STATUS: Sukces! Matematyka bramek działa idealnie.")