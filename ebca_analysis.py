import tkinter as tk
from tkinter import ttk
import time
import random
import timeit

def rb_to_pn(rb_digits):
    P, N = [], []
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

def evaluate_block(A, B, C, D, Cin):
    if (A | B | C | D) == 0:
        Cout = Cin
    else:
        Cout = B | (int(not A) & D)

    x_mlodszy = (C | D) ^ Cin
    if Cin == 0:
        x_starszy = (A | B) ^ D
    else:
        x_starszy = (A | B) ^ int(not C)

    return x_starszy, x_mlodszy, Cout

def convert_ebca_true_gates(P, N):
    n_bits = len(P)
    P_rev, N_rev = P[::-1], N[::-1]
    if n_bits % 2 != 0:
        P_rev.append(0)
        N_rev.append(0)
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

def convert_traditional_nb(rb_digits):
    n = len(rb_digits)
    P, N = rb_to_pn(rb_digits)
    y_plus = sum(P[i] * (2 ** (n - 1 - i)) for i in range(n))
    y_minus = sum(N[i] * (2 ** (n - 1 - i)) for i in range(n))
    result_int = y_plus - y_minus
    if result_int >= 0:
        bits = []
        val = result_int
        for _ in range(n):
            bits.append(val & 1)
            val >>= 1
        bits.reverse()
    else:
        val = (1 << n) + result_int
        bits = []
        for _ in range(n):
            bits.append(val & 1)
            val >>= 1
        bits.reverse()
    return bits

def generate_random_rb(n_bits):
    return [random.choice([-1, 0, 1]) for _ in range(n_bits)]

def rb_to_int(rb_digits):
    n = len(rb_digits)
    return sum(rb_digits[i] * (2 ** (n - 1 - i)) for i in range(n))

def bits_to_int_u2(bits):
    n = len(bits)
    val = sum(bits[i] * (2 ** (n - 1 - i)) for i in range(n))
    if bits[0] == 1:
        val -= (1 << n)
    return val

TABLE_4 = {
    (0, 0): ((0, 0, 0), (1, 1, 1)),
    (0, -1): ((1, 1, 1), (1, 0, 1)),
    (0, 1): ((0, 1, 0), (0, 0, 0)),
    (-1, 0): ((1, 0, 1), (0, 1, 1)),
    (-1, -1): ((0, 1, 1), (0, 0, 1)),
    (-1, 1): ((1, 1, 1), (1, 0, 1)),
    (1, 0): ((1, 0, 0), (0, 1, 0)),
    (1, -1): ((0, 1, 0), (0, 0, 0)),
    (1, 1): ((1, 1, 0), (1, 0, 0)),
}

class UltimateEBCA_App:
    def __init__(self, root):
        self.root = root
        self.root.title("Symulator Konwertera EBC (RB -> U2)")
        self.root.geometry("1000x850")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.tab_visual = ttk.Frame(self.notebook)
        self.tab_advanced = ttk.Frame(self.notebook)
        self.tab_tests = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_visual, text="Tryb Podstawowy (Wizualizacja)")
        self.notebook.add(self.tab_advanced, text="Tryb Zaawansowany (Analiza i Tabela)")
        self.notebook.add(self.tab_tests, text="Laboratorium Testowe (Logi)")

        self.anim_step = 0
        self.anim_cin = 0
        self.result_bits = [0] * 8

        self.build_visual_tab()
        self.build_advanced_tab()
        self.build_tests_tab()

    def build_visual_tab(self):
        lbl = ttk.Label(self.tab_visual, text="Schemat Blokowy Konwertera EBC dla 8-bitowego słowa (4 bloki)",
                        font=("Arial", 12, "bold"))
        lbl.pack(pady=10)

        in_frame = ttk.Frame(self.tab_visual)
        in_frame.pack(pady=5)
        self.vis_rb_vars = [tk.IntVar(value=0) for _ in range(8)]
        for i in range(8):
            ttk.Label(in_frame, text=f"y{7 - i}").grid(row=0, column=i, padx=8)
            cb = ttk.Combobox(in_frame, textvariable=self.vis_rb_vars[i], values=[-1, 0, 1], width=3, state="readonly")
            cb.grid(row=1, column=i, padx=8)

        self.canvas = tk.Canvas(self.tab_visual, height=350, bg="#fdfdfd", relief="ridge", borderwidth=2)
        self.canvas.pack(fill="x", padx=20, pady=10)

        ctrl_frame = ttk.Frame(self.tab_visual)
        ctrl_frame.pack(pady=5)
        ttk.Button(ctrl_frame, text="Wykonaj Krok", command=self.step_animation).grid(row=0, column=0, padx=5)
        ttk.Button(ctrl_frame, text="Kontynuuj", command=self.continue_animation).grid(row=0, column=1, padx=5)
        ttk.Button(ctrl_frame, text="Resetuj", command=self.reset_animation).grid(row=0, column=2, padx=5)

        log_frame = ttk.Frame(self.tab_visual)
        log_frame.pack(fill="x", padx=20, pady=10)
        self.vis_log = tk.Text(log_frame, height=6, bg="#f0f8ff", fg="darkblue", font=("Consolas", 11),
                               state="disabled")
        self.vis_log.pack(side="left", fill="x", expand=True)
        scroll = ttk.Scrollbar(log_frame, command=self.vis_log.yview)
        scroll.pack(side="right", fill="y")
        self.vis_log.config(yscrollcommand=scroll.set)

        self.draw_blocks_centered()
        self.add_vis_log("Ustaw wartości i kliknij 'Wykonaj Krok'.")

    def add_vis_log(self, msg):
        self.vis_log.config(state="normal")
        self.vis_log.insert("end", f"> {msg}\n")
        self.vis_log.see("end")
        self.vis_log.config(state="disabled")

    def draw_blocks_centered(self):
        self.canvas.delete("all")
        self.block_centers = []
        num_blocks = 4
        start_x = 830
        spacing = 220

        for i in range(num_blocks):
            x0 = start_x - (i * spacing)
            self.block_centers.append(x0)

            self.canvas.create_rectangle(x0 - 60, 100, x0 + 60, 180, fill="#e1f5fe", outline="#01579b", width=2)
            self.canvas.create_text(x0, 140, text=f"Blok {i}", font=("Arial", 11, "bold"))

            self.canvas.create_line(x0 - 25, 50, x0 - 25, 100, arrow=tk.LAST)
            self.canvas.create_line(x0 + 25, 50, x0 + 25, 100, arrow=tk.LAST)
            self.canvas.create_text(x0 - 25, 35, text=f"y{i * 2 + 1}")
            self.canvas.create_text(x0 + 25, 35, text=f"y{i * 2}")

            self.canvas.create_line(x0 - 25, 180, x0 - 25, 235, arrow=tk.LAST, fill="gray", dash=(2, 2))
            self.canvas.create_line(x0 + 25, 180, x0 + 25, 235, arrow=tk.LAST, fill="gray", dash=(2, 2))

            self.canvas.create_text(x0 - 25, 260, text=f"x{i * 2 + 1}", fill="gray")
            self.canvas.create_text(x0 + 25, 260, text=f"x{i * 2}", fill="gray")

        self.canvas.create_line(start_x + 120, 140, start_x + 60, 140, arrow=tk.LAST, fill="gray", width=2)
        self.canvas.create_text(start_x + 90, 125, text="Cin=0", font=("Arial", 9, "bold"))

    def reset_animation(self):
        self.anim_step = 0
        self.anim_cin = 0
        self.result_bits = [0] * 8
        self.draw_blocks_centered()
        self.vis_log.config(state="normal")
        self.vis_log.delete(1.0, "end")
        self.vis_log.config(state="disabled")
        self.add_vis_log("Zresetowano symulację. Ustaw wartości i kliknij 'Wykonaj Krok'.")

    def step_animation(self):
        if self.anim_step >= 4:
            self.add_vis_log("Zresetuj Symulacje, aby rozpocząć od nowa.")
            return

        rb_input = [v.get() for v in self.vis_rb_vars]
        P, N = rb_to_pn(rb_input)
        P_rev, N_rev = P[::-1], N[::-1]

        i = self.anim_step
        x0 = self.block_centers[i]

        C, D = P_rev[i * 2], N_rev[i * 2]
        A, B = P_rev[i * 2 + 1], N_rev[i * 2 + 1]

        x_H, x_L, Cout = evaluate_block(A, B, C, D, self.anim_cin)

        self.result_bits[i * 2] = x_L
        self.result_bits[i * 2 + 1] = x_H

        self.canvas.create_line(x0 - 25, 180, x0 - 25, 235, arrow=tk.LAST, fill="black", width=2)
        self.canvas.create_line(x0 + 25, 180, x0 + 25, 235, arrow=tk.LAST, fill="black", width=2)

        self.canvas.create_text(x0 - 25, 240, text=str(x_H), font=("Arial", 18, "bold"), fill="blue")
        self.canvas.create_text(x0 + 25, 240, text=str(x_L), font=("Arial", 18, "bold"), fill="blue")

        if i < 3:
            next_x = self.block_centers[i + 1]
            color = "red" if Cout == 1 else "green"
            self.canvas.create_line(x0 - 60, 140, next_x + 60, 140, arrow=tk.LAST, fill=color, width=3)
            mid_x = (x0 - 60 + next_x + 60) / 2
            self.canvas.create_text(mid_x, 125, text=f"C={Cout}", fill=color, font=("Arial", 11, "bold"))

        self.add_vis_log(f"BLOK {i} zakończony: bity = {x_H}{x_L}, Cout = {Cout}")

        self.anim_cin = Cout
        self.anim_step += 1

        if self.anim_step == 4:
            final_u2_bits = self.result_bits[::-1]
            final_str = "".join(map(str, final_u2_bits))
            final_dec = bits_to_int_u2(final_u2_bits)

            self.canvas.create_text(500, 310, text=f"WYNIK KOŃCOWY U2: {final_str}  -->   Dziesiętnie: {final_dec}",
                                    font=("Arial", 16, "bold"), fill="darkgreen")
            self.add_vis_log(f"Wynik końcowy = {final_str} (Dziesiętnie: {final_dec})")

    def continue_animation(self):
        if self.anim_step < 4:
            self.step_animation()
            self.root.after(800, self.continue_animation)

    def build_advanced_tab(self):
        top_frame = ttk.Frame(self.tab_advanced)
        top_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(top_frame, text="Liczba bitów słowa (N):", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        self.bit_count = ttk.Combobox(top_frame, values=[2, 4, 6, 8, 12, 16, 24, 32], width=5, state="readonly")
        self.bit_count.set(8)
        self.bit_count.pack(side="left", padx=5)
        self.bit_count.bind("<<ComboboxSelected>>", self.update_dynamic_inputs)

        self.dyn_input_frame = ttk.LabelFrame(self.tab_advanced, text="Wejście RB (Wartości cyfr y)", padding=10)
        self.dyn_input_frame.pack(fill="x", padx=20, pady=5)
        self.adv_rb_vars = []

        bottom_main_frame = ttk.Frame(self.tab_advanced)
        bottom_main_frame.pack(fill="both", expand=True, padx=20, pady=5)

        left_results = ttk.LabelFrame(bottom_main_frame, text="Podsumowanie konwersji", padding=10)
        left_results.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.lbl_adv_dec_in = ttk.Label(left_results, text="Wartość wejścia: 0", font=("Arial", 10, "bold"))
        self.lbl_adv_dec_in.pack(anchor="w", pady=2)

        self.lbl_adv_u2 = ttk.Label(left_results, text="Wynik U2 (EBCA): []", font=("Arial", 11, "bold"),
                                    foreground="blue")
        self.lbl_adv_u2.pack(anchor="w", pady=8)

        cols = ("Blok", "y_2n+1", "y_2n", "Cin", "P", "N", "Cout", "Wynik_x")
        self.adv_tree = ttk.Treeview(left_results, columns=cols, show="headings", height=8)
        for c in cols:
            self.adv_tree.heading(c, text=c)
            self.adv_tree.column(c, width=70, anchor="center")
        self.adv_tree.pack(fill="both", expand=True, pady=5)

        right_ref = ttk.LabelFrame(bottom_main_frame, text="Referencyjna Tabela 4 (Sahoo)", padding=10)
        right_ref.pack(side="right", fill="y", padx=(5, 0))

        ref_cols = ("y_2n+1", "y_2n", "Cin", "x_2n+1", "x_2n", "Cout")
        self.ref_tree = ttk.Treeview(right_ref, columns=ref_cols, show="headings", height=12)
        for rc in ref_cols:
            self.ref_tree.heading(rc, text=rc)
            self.ref_tree.column(rc, width=55, anchor="center")
        self.ref_tree.pack(fill="y")

        self.ref_tree.tag_configure("active", background="#ffffcc", foreground="red")
        self.fill_reference_table()

        self.update_dynamic_inputs()

    def fill_reference_table(self):
        data = [
            (0, 0, 0, 0, 0, 0), (0, 0, 1, 1, 1, 1),
            (0, -1, 0, 1, 1, 1), (0, -1, 1, 1, 0, 1),
            (0, 1, 0, 0, 1, 0), (0, 1, 1, 0, 0, 0),
            (-1, 0, 0, 1, 0, 1), (-1, 0, 1, 0, 1, 1),
            (-1, -1, 0, 0, 1, 1), (-1, -1, 1, 0, 0, 1),
            (-1, 1, 0, 1, 1, 1), (-1, 1, 1, 1, 0, 1),
            (1, 0, 0, 1, 0, 0), (1, 0, 1, 0, 1, 0),
            (1, -1, 0, 0, 1, 0), (1, -1, 1, 0, 0, 0),
            (1, 1, 0, 1, 1, 0), (1, 1, 1, 1, 0, 0)
        ]
        for row in data:
            self.ref_tree.insert("", "end", values=row)

    def update_dynamic_inputs(self, event=None):
        for widget in self.dyn_input_frame.winfo_children(): widget.destroy()
        n = int(self.bit_count.get())
        self.adv_rb_vars = []
        max_cols = 8
        for i in range(n):
            var = tk.IntVar(value=0)
            self.adv_rb_vars.append(var)
            row, col = (i // max_cols) * 2, i % max_cols
            idx_label = f"y_{n - 1 - i}"
            ttk.Label(self.dyn_input_frame, text=idx_label).grid(row=row, column=col, padx=8, pady=2)
            cb = ttk.Combobox(self.dyn_input_frame, textvariable=var, values=[-1, 0, 1], width=4, state="readonly")
            cb.grid(row=row + 1, column=col, padx=8, pady=2)
            cb.bind("<<ComboboxSelected>>", self.run_advanced_analysis)
        self.run_advanced_analysis()

    def run_advanced_analysis(self, event=None):
        for item in self.adv_tree.get_children(): self.adv_tree.delete(item)
        n = int(self.bit_count.get())
        rb_input = [v.get() for v in self.adv_rb_vars]
        P, N = rb_to_pn(rb_input)
        P_rev, N_rev = P[::-1], N[::-1]

        dec_in = rb_to_int(rb_input)
        ebca_bits = convert_ebca_true_gates(P, N)
        self.lbl_adv_dec_in.config(text=f"Wartość wejścia: {dec_in}")
        self.lbl_adv_u2.config(text=f"Wynik U2 (EBCA): {ebca_bits}")

        cin = 0
        active_row_values = None
        for i in range(0, n, 2):
            C, D = P_rev[i], N_rev[i]
            A, B = P_rev[i + 1], N_rev[i + 1]
            xH, xL, cout = evaluate_block(A, B, C, D, cin)
            y_H, y_L = (A - B), (C - D)
            self.adv_tree.insert("", "end",
                                 values=(f"#{i // 2}", y_H, y_L, cin, f"{A}{C}", f"{B}{D}", cout, f"{xH}{xL}"))

            active_row_values = (y_H, y_L, cin)
            cin = cout

        for item in self.ref_tree.get_children():
            self.ref_tree.item(item, tags=())
            vals = self.ref_tree.item(item, "values")
            if active_row_values and int(vals[0]) == active_row_values[0] and \
                    int(vals[1]) == active_row_values[1] and int(vals[2]) == active_row_values[2]:
                self.ref_tree.item(item, tags=("active",))

    def build_tests_tab(self):
        btn_frame = ttk.Frame(self.tab_tests)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Wygeneruj Raport ", command=self.run_full_tests).pack()

        log_frame = ttk.Frame(self.tab_tests)
        log_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.test_console = tk.Text(log_frame, bg="black", fg="lime", font=("Consolas", 10), state="disabled")
        self.test_console.pack(side="left", fill="both", expand=True)

        sc = ttk.Scrollbar(log_frame, command=self.test_console.yview)
        sc.pack(side="right", fill="y")
        self.test_console.config(yscrollcommand=sc.set)

    def print_log(self, msg=""):
        self.test_console.config(state="normal")
        self.test_console.insert("end", f"{msg}\n")
        self.test_console.see("end")
        self.test_console.config(state="disabled")
        self.root.update()

    def run_full_tests(self):
        self.test_console.config(state="normal")
        self.test_console.delete(1.0, "end")
        self.test_console.config(state="disabled")

        self.print_log("═════════════════════════════════════════════════════════════════")
        self.print_log("  ANALIZA SYMULATORA KONWERTERA EBCA (RB-5)")
        self.print_log("═════════════════════════════════════════════════════════════════\n")

        self.print_log("[1] WERYFIKACJA TABELI 4")
        self.print_log("─────────────────────────────────────────────────────────────────")
        self.print_log(" y2n+1   y2n     Cin |   Oczekiwano    |    Otrzymano    | Status")
        self.print_log("-----------------------------------------------------------------")

        passed = 0
        for (y_high, y_low), (exp_cin0, exp_cin1) in TABLE_4.items():
            for cin_val, expected in [(0, exp_cin0), (1, exp_cin1)]:
                A, B = (1, 0) if y_high == 1 else ((0, 1) if y_high == -1 else (0, 0))
                C, D = (1, 0) if y_low == 1 else ((0, 1) if y_low == -1 else (0, 0))

                got_xH, got_xL, got_C = evaluate_block(A, B, C, D, cin_val)
                got = (got_xH, got_xL, got_C)

                status = "OK" if got == expected else "BŁĄD"
                if status == "OK": passed += 1

                self.print_log(
                    f"  {y_high:>2}      {y_low:>2}      {cin_val}  |  x1={expected[0]} x0={expected[1]} C={expected[2]}  |  x1={got[0]} x0={got[1]} C={got[2]}  |    {status}")

        self.print_log("-----------------------------------------------------------------")
        self.print_log(f"  Wynik: {passed}/18 przypadków poprawnych, {18 - passed} błędów.\n")

        self.print_log("[2] WERYFIKACJA LOSOWA (10 000 prób, słowo 8-bitowe)")
        self.print_log("─────────────────────────────────────────────────────────────────")

        max_val = 127
        min_val = -128
        errors = 0
        tested = 0
        skipped = 0
        for _ in range(10000):
            rb = generate_random_rb(8)
            expected_val = rb_to_int(rb)
            if expected_val > max_val or expected_val < min_val:
                skipped += 1
                continue
            tested += 1
            P, N = rb_to_pn(rb)
            ebca_bits = convert_ebca_true_gates(P, N)
            trad_bits = convert_traditional_nb(rb)
            if bits_to_int_u2(ebca_bits) != expected_val or bits_to_int_u2(trad_bits) != expected_val:
                errors += 1

        self.print_log(f"  Przetestowano: {tested} przypadków (pominięto {skipped} z overflow).")
        if errors == 0:
            self.print_log("  Brak błędów. EBCA i metoda tradycyjna zwracają identyczne wyniki.\n")
        else:
            self.print_log(f"  Wykryto {errors} niezgodności!\n")

        self.print_log("[3] ANALIZA CZASOWA – EBCA vs. METODA TRADYCYJNA")
        self.print_log("─────────────────────────────────────────────────────────────────")
        self.print_log("  (Każdy pomiar: 5000 powtórzeń, wynik uśredniony)\n")
        self.print_log(f"  {'Słowo [bit]':>11} | {'EBCA [μs]':>11} | {'Tradycyjna [μs]':>15} | {'Stosunek':>9}")
        self.print_log("-----------------------------------------------------------------")

        WORD_SIZES = [8, 16, 32, 64, 128, 256]
        TIMING_REPEATS = 5000

        for n_bits in WORD_SIZES:
            rb_sample = generate_random_rb(n_bits)
            P_sample, N_sample = rb_to_pn(rb_sample)

            t_ebca = timeit.timeit(lambda: convert_ebca_true_gates(list(P_sample), list(N_sample)),
                                   number=TIMING_REPEATS)
            avg_ebca = (t_ebca / TIMING_REPEATS) * 1e6

            t_trad = timeit.timeit(lambda: convert_traditional_nb(list(rb_sample)), number=TIMING_REPEATS)
            avg_trad = (t_trad / TIMING_REPEATS) * 1e6

            ratio = avg_trad / avg_ebca if avg_ebca > 0 else 0
            self.print_log(f"  {n_bits:>11} | {avg_ebca:>11.4f} | {avg_trad:>15.4f} | {ratio:>8.2f}x")

        self.print_log("─────────────────────────────────────────────────────────────────\n")

        self.print_log("[4] PRZYKŁADY KONWERSJI")
        self.print_log("─────────────────────────────────────────────────────────────────")
        examples = [
            [0, 1, -1, -1],
            [1, 0, 0, -1],
            [-1, 1, 0, 1],
            [0, 0, 0, 0],
            [0, 1, 1, 0],
            [-1, 0, 0, 1],
        ]
        for rb in examples:
            P, N = rb_to_pn(rb)
            ebca_bits = convert_ebca_true_gates(P, N)
            expected_val = rb_to_int(rb)
            ebca_val = bits_to_int_u2(ebca_bits)
            match = "✓" if ebca_val == expected_val else "✗"
            self.print_log(f"  RB={str(rb):20s}  → U2={ebca_bits}  (dziesiętnie: {expected_val:4d})  {match}")

        self.print_log("═════════════════════════════════════════════════════════════════")
        self.print_log("  Analiza zakończona.")
        self.print_log("═════════════════════════════════════════════════════════════════")

if __name__ == "__main__":
    root = tk.Tk()
    app = UltimateEBCA_App(root)
    root.mainloop()