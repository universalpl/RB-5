def rb_to_pn(rb_digits):
    """
    Konwertuje listę cyfr RB na wektory bitowe P (+) i N (-).
    """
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


def convert_ebca_logic(P, N):
    """
    Implementacja algorytmu EBC (Equivalent Bit Conversion Algorithm).
    Zgodna z sekcją 4 i 5 sprawozdania w LaTeX.
    """
    n_bits = len(P)

    # Odwracamy listy, by analizować od LSB (indeks 0 to najmniej znaczący bit)
    P_rev = P[::-1]
    N_rev = N[::-1]

    # Upewniamy się, że mamy parzystą liczbę bitów (wymóg EBCA grupującego po 2 bity)
    if n_bits % 2 != 0:
        P_rev.append(0)
        N_rev.append(0)
        n_bits += 1

    x = [0] * n_bits
    Cin = 0  # Przeniesienie wejściowe dla najniższego bloku

    # Przetwarzamy co 2 bity (n=0, 1, 2...)
    for i in range(0, n_bits, 2):
        # Dekodowanie zmiennych z artykułu
        # y_{2n+1} -> A = y+, B = y-
        # y_{2n}   -> C = y+, D = y-
        C = P_rev[i]
        D = N_rev[i]
        A = P_rev[i + 1]
        B = N_rev[i + 1]

        # Równania EBCA

        # 1. Bity wyjściowe
        if Cin == 0:
            x[i] = D ^ (A | B)  # x_{2n}
            x[i + 1] = C | D  # x_{2n+1} (w logice sprzętowej + to OR)
        else:
            x[i] = C ^ (A | B)  # x_{2n}
            x[i + 1] = int(not (C | D))  # x_{2n+1}

        # 2. Obliczanie przeniesienia (Cout) dla następnego bloku
        if (A | B | C | D) == 0:
            Cout = Cin
        else:
            Cout = B | (A & D)

        # Przepisanie przeniesienia na wejście kolejnego bloku
        Cin = Cout

    return x[::-1]  # Odwracamy wynik z powrotem na MSB...LSB



# TESTBENCH DLA PRZYKŁADU ZE SPRAWOZDANIA

if __name__ == "__main__":
    # Przykład ze sprawozdania: Y_RB = 000-1 (wartość -1 w U2 dla 4 bitów to 1111, po usunięciu znaku 0011 z uwagi na dodatnie wagi)
    rb_input = [0, 0, 0, -1]

    print("--- KONWERTER EBC ---")
    print(f"Wejście RB: {rb_input}")

    P, N = rb_to_pn(rb_input)
    print(f"Wektor P (dodatni): {P}")
    print(f"Wektor N (ujemny):  {N}")

    # Uruchomienie układu EBC
    ebc_binary = convert_ebca_logic(P, N)

    print("-" * 25)
    print(f"Wynik EBC: {ebc_binary}")
    # 0, 0, 1, 1