def rb_to_pn(rb_digits):
    """
    Konwertuje listę cyfr RB na wektory bitowe P i N.
    Wejście: Lista cyfr (1, 0, -1), gdzie indeks 0 to najbardziej znaczący bit (MSB).
    """
    P = []
    N = []
    for digit in rb_digits:
        if digit == 1:
            P.append(1)
            N.append(0)
        elif digit == -1:
            P.append(0)
            N.append(1)
        else:
            P.append(0)
            N.append(0)
    return P, N


def convert_behavioral(P, N):
    """
    Standardowe odejmowanie behawioralne P - N jako punkt odniesienia (Ground Truth).
    Symuluje to, co standardowy (i wolny) procesor zrobiłby z tymi liczbami.
    """
    # Zamiana list binarnych na liczby całkowite
    p_val = int("".join(map(str, P)), 2)
    n_val = int("".join(map(str, N)), 2)

    # Standardowe odejmowanie
    return p_val - n_val


def convert_sahoo_logic(P, N):
    """
    SZKIELET: Tutaj zaimplementujemy sprzętową logikę z artykułu Sahoo (2010).
    Zamiast dodawania/odejmowania (+/-), będziemy używać operacji logicznych:
    & (AND), | (OR), ^ (XOR), ~ (NOT).
    """
    n_bits = len(P)

    # Odwracamy, aby indeks 0 był bitem LSB (ułatwia myślenie o przeniesieniach)
    P_rev = P[::-1]
    N_rev = N[::-1]

    h = [0] * n_bits
    g = [0] * n_bits
    a = [0] * n_bits
    c = [0] * (n_bits + 1)  # Pożyczki (borrows)
    s = [0] * n_bits  # Wynik NB

    # 1. Obliczamy sygnały lokalne dla każdego bitu (Równolegle)
    for i in range(n_bits):
        h[i] = P_rev[i] ^ N_rev[i]  # XOR
        g[i] = (not P_rev[i]) & N_rev[i]  # NOT P AND N
        a[i] = not (P_rev[i] ^ N_rev[i])  # NOT (P XOR N)

    # 2. Obliczamy pożyczki (W sprzęcie Sahoo robi to drzewem prefiksowym,
    # tutaj symulujemy to pętlą dla czytelności)
    c[0] = 0  # Na wejściu LSB nie ma pożyczki
    for i in range(n_bits):
        # Logika: pożyczka jest jeśli ją wygenerowaliśmy LUB
        # jeśli była pożyczka wcześniej i ją propagujemy
        c[i + 1] = g[i] | (a[i] & c[i])

    # 3. Finalny bit wyniku
    for i in range(n_bits):
        s[i] = h[i] ^ c[i]

    return s[::-1]  # Powrót do kolejności MSB...LSB


# ==========================================
# TESTBENCH (Środowisko testowe)
# ==========================================
if __name__ == "__main__":
    # Testujemy nasz przykład z poprzedniego kroku: 1, 0, -1, 1 (dziesiętnie: 7)
    rb_input = [1, 0, -1, 1]

    print("--- KONWERTER RB DO NB ---")
    print(f"Wejście RB:      {rb_input}")

    P, N = rb_to_pn(rb_input)
    print(f"Wektor P:        {P}")
    print(f"Wektor N:        {N}")

    # 1. Wynik referencyjny (zwykłe odejmowanie)
    expected_decimal = convert_behavioral(P, N)
    # Formatowanie do postaci binarnej o stałej długości słowa
    expected_binary = bin(expected_decimal)[2:].zfill(len(rb_input))

    print("-" * 26)
    print(f"Oczekiwany NB:   [{', '.join(expected_binary)}] (Dziesiętnie: {expected_decimal})")

    # 2. Wywołanie logiki Sahoo (obecnie to puste zera)
    sahoo_binary = convert_sahoo_logic(P, N)
    print(f"Wynik Sahoo:     {sahoo_binary}")

    if list(expected_binary) == [str(b) for b in sahoo_binary]:
        print("-> STATUS: SUKCES! Wynik z bramek zgadza się z referencyjnym.")
    else:
        print("-> STATUS: BŁĄD! (Na razie to normalne, bo logika Sahoo jest pusta).")