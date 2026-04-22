def rb_to_pn(rb_digits):
    """Konwertuje cyfry RB na bity P i N."""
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


def convert_ebca_truth_table(P, N):
    """
    Implementacja algorytmu EBCA na podstawie poprawnej Tabeli 4
    z artykułu Sahoo (2010), omijająca błędy z Równania 4.
    """
    n_bits = len(P)
    P_rev = P[::-1]
    N_rev = N[::-1]

    # Wyrównanie do parzystości (EBCA działa na parach bitów)
    if n_bits % 2 != 0:
        P_rev.append(0)
        N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0

    for i in range(0, n_bits, 2):
        # Cyfra młodsza y_{2n} (C, D) oraz starsza y_{2n+1} (A, B)
        C, D = P_rev[i], N_rev[i]
        A, B = P_rev[i + 1], N_rev[i + 1]

        # Odtworzenie oryginalnej cyfry ze składowych do sprawdzania tabeli
        y_2n = C - D
        y_2n_plus_1 = A - B

        # --- TABELA 4 Z ARTYKUŁU SAHOO ---
        if y_2n_plus_1 == 0 and y_2n == 0:
            if Cin == 0:
                x[i + 1], x[i], Cout = 0, 0, 0
            else:
                x[i + 1], x[i], Cout = 1, 1, 1
        elif y_2n_plus_1 == 0 and y_2n == -1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 1, 1, 1
            else:
                x[i + 1], x[i], Cout = 0, 1, 1
        elif y_2n_plus_1 == 0 and y_2n == 1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 0, 1, 0
            else:
                x[i + 1], x[i], Cout = 0, 0, 0
        elif y_2n_plus_1 == -1 and y_2n == 0:
            if Cin == 0:
                x[i + 1], x[i], Cout = 1, 0, 1
            else:
                x[i + 1], x[i], Cout = 0, 1, 1
        elif y_2n_plus_1 == -1 and y_2n == -1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 0, 1, 1
            else:
                x[i + 1], x[i], Cout = 0, 0, 1
        elif y_2n_plus_1 == -1 and y_2n == 1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 1, 1, 1
            else:
                x[i + 1], x[i], Cout = 1, 0, 1
        elif y_2n_plus_1 == 1 and y_2n == 0:
            if Cin == 0:
                x[i + 1], x[i], Cout = 1, 0, 0
            else:
                x[i + 1], x[i], Cout = 0, 1, 0
        elif y_2n_plus_1 == 1 and y_2n == -1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 0, 1, 0
            else:
                x[i + 1], x[i], Cout = 0, 0, 0
        elif y_2n_plus_1 == 1 and y_2n == 1:
            if Cin == 0:
                x[i + 1], x[i], Cout = 1, 1, 0
            else:
                x[i + 1], x[i], Cout = 1, 0, 0

        Cin = Cout  # Przekazanie zapożyczenia do kolejnego bloku

    return x[::-1]


if __name__ == "__main__":
    # Test układu z Twojego sprawozdania: Y_RB = 0 0 0 -1
    rb_input = [0, 1, -1, -1]

    P, N = rb_to_pn(rb_input)
    ebc_binary = convert_ebca_truth_table(P, N)

    print("--- KONWERTER EBCA (Oparty na Tabeli 4) ---")
    print(f"Wejście RB:      {rb_input}")
    print(f"Wynik NB układu: {ebc_binary}")
    # 1, 1, 1, 1
