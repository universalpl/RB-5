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


def convert_ebca_gates(P, N):
    """
    Zoptymalizowana implementacja układu EBCA na poziomie bramek logicznych.
    Uwzględnia poprawkę na błąd edytorski z Równania 4 (dodano NOT dla A).
    """
    n_bits = len(P)
    P_rev = P[::-1]
    N_rev = N[::-1]


    # Wyrównanie do parzystości (EBCA grupuje po 2 bity)
    if n_bits % 2 != 0:
        P_rev.append(0)
        N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0

    # Symulacja sprzętu - analizujemy bloki 2-bitowe
    for i in range(0, n_bits, 2):
        C, D = P_rev[i], N_rev[i]
        A, B = P_rev[i + 1], N_rev[i + 1]

        # 1. Wyliczanie przeniesienia (Cout) - POPRAWIONA LOGIKA Z RYS. 8a
        if (A | B | C | D) == 0:
            Cout = Cin
        else:
            # W Pythonie 'not A' zamienia 1 na False, zmuszamy do int() by uniknąć problemów bitowych
            # Można też użyć zapisu: Cout = B | ((1 - A) & D)
            Cout = B | (int(not A) & D)

            # 2. Wyliczanie bitów wyjściowych (zależnie od tego czy Cin uderza w multiplekser)
        if Cin == 0:
            x[i] = D ^ (A | B)
            x[i + 1] = C | D
        else:
            x[i] = C ^ (A | B)
            x[i + 1] = int(not (C | D))

            # Sygnał płynie po ścieżce do następnego bloku
        Cin = Cout

    return x[::-1]


if __name__ == "__main__":
    # Test układu z Twojego sprawozdania: Y_RB = 0 0 0 -1
    rb_input = [0, 0, 0, -1]

    P, N = rb_to_pn(rb_input)
    ebc_binary = convert_ebca_gates(P, N)

    print("--- KONWERTER EBCA (Logika Bramkowa) ---")
    print(f"Wejście RB:      {rb_input}")
    print(f"Wynik NB układu: {ebc_binary}")
    if ebc_binary == [1, 1, 1, 1]:
        print("STATUS: Sukces! Kaskada bramek zadziałała bezbłędnie (0 - 1 daje 1111).")