"""
LFSR Random Number Generator - Modern UI
3-Layer + 16-bit Internal State + P-Box + Dikey XOR

Modular structure using nist_tests and entropy_test functions
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import math
from collections import Counter

# Import modular test functions
from nist_tests import (
    monobit_test, runs_test, longest_run_test,
    frequency_within_block_test, serial_test,
    approximate_entropy_test, byte_distribution_test
)
from generator import Generator, validate_seeds, random_seeds, FORBIDDEN_SEEDS

# Theme Setup
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Modern Color Palette
COLORS = {
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "secondary": "#6366F1",
    "accent": "#14B8A6",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "bg_dark": "#0F172A",
    "bg_card": "#1E293B",
    "bg_input": "#334155",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "border": "#475569",
}

FONT = "Segoe UI"


class ModernLFSRApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("LFSR Random Number Generator")
        self.geometry("1400x900")
        self.resizable(True, True)
        self.minsize(1200, 800)
        self.configure(fg_color=COLORS["bg_dark"])

        self._generated_numbers = None
        self._window_entropies = []

        self._create_ui()

    def _create_ui(self):
        # Main container
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        self._create_header(main)

        # Content
        content = ctk.CTkFrame(main, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(15, 0))

        # Left panel (controls)
        left = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=16, width=450)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        self._create_controls(left)

        # Right panel (results)
        right = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=16)
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self._create_results(right)

    def _create_header(self, parent):
        header = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16)
        header.pack(fill="x")

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left", padx=25, pady=20)

        ctk.CTkLabel(
            left, text="LFSR Random Number Generator",
            font=(FONT, 22, "bold"), text_color=COLORS["text_primary"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            left, text="3-Layer Architecture | 16-bit State | P-Box | Vertical XOR",
            font=(FONT, 11), text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(5, 0))

        right = ctk.CTkFrame(header, fg_color="transparent")
        right.pack(side="right", padx=25, pady=20)

        badge = ctk.CTkFrame(right, fg_color=COLORS["secondary"], corner_radius=8)
        badge.pack()
        ctk.CTkLabel(badge, text="Graduation Project 2024-2025",
                    font=(FONT, 10, "bold"), text_color="white").pack(padx=12, pady=6)

    def _create_controls(self, parent):
        # Seed Section
        seed_section = ctk.CTkFrame(parent, fg_color=COLORS["bg_input"], corner_radius=12)
        seed_section.pack(fill="x", padx=15, pady=15)

        seed_header = ctk.CTkFrame(seed_section, fg_color="transparent")
        seed_header.pack(fill="x", padx=15, pady=(12, 8))

        ctk.CTkLabel(seed_header, text="192-bit Seed (24 values, 0-255, not 0/127)",
                    font=(FONT, 12, "bold"), text_color=COLORS["text_primary"]).pack(side="left")

        btn_frame = ctk.CTkFrame(seed_header, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(btn_frame, text="Random", font=(FONT, 10), width=70, height=26,
                     corner_radius=6, fg_color=COLORS["secondary"], hover_color=COLORS["primary"],
                     command=self._fill_random_seeds).pack(side="right", padx=2)

        ctk.CTkButton(btn_frame, text="Clear", font=(FONT, 10), width=50, height=26,
                     corner_radius=6, fg_color=COLORS["bg_card"], hover_color=COLORS["error"],
                     command=self._clear_seeds).pack(side="right", padx=2)

        # Seed Grid
        seed_grid = ctk.CTkFrame(seed_section, fg_color="transparent")
        seed_grid.pack(fill="x", padx=10, pady=(0, 12))

        self.seed_entries = []
        for i in range(24):
            frame = ctk.CTkFrame(seed_grid, fg_color="transparent")
            frame.grid(row=i // 8, column=i % 8, padx=3, pady=3)

            ctk.CTkLabel(frame, text=f"{i+1}", font=(FONT, 8),
                        text_color=COLORS["text_secondary"]).pack()

            entry = ctk.CTkEntry(frame, width=42, height=30, font=(FONT, 10), justify="center",
                                fg_color=COLORS["bg_card"], border_color=COLORS["border"], corner_radius=6)
            entry.pack()
            self.seed_entries.append(entry)

        # Count Section
        count_frame = ctk.CTkFrame(parent, fg_color="transparent")
        count_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(count_frame, text="Number Count", font=(FONT, 12, "bold"),
                    text_color=COLORS["text_primary"]).pack(anchor="w", pady=(0, 5))

        count_row = ctk.CTkFrame(count_frame, fg_color="transparent")
        count_row.pack(fill="x")

        self.count_entry = ctk.CTkEntry(count_row, width=140, height=38, font=(FONT, 13),
                                        placeholder_text="100000", justify="center",
                                        fg_color=COLORS["bg_input"], border_color=COLORS["border"], corner_radius=8)
        self.count_entry.pack(side="left")

        ctk.CTkLabel(count_row, text="(1 - 1,000,000)", font=(FONT, 10),
                    text_color=COLORS["text_secondary"]).pack(side="left", padx=10)

        # Buttons
        self.generate_btn = ctk.CTkButton(
            parent, text="GENERATE NUMBERS", font=(FONT, 14, "bold"), height=50,
            corner_radius=10, fg_color=COLORS["success"], hover_color="#16A34A",
            command=self._on_generate
        )
        self.generate_btn.pack(fill="x", padx=20, pady=(20, 8))

        self.nist_btn = ctk.CTkButton(
            parent, text="RUN NIST TESTS", font=(FONT, 13, "bold"), height=42,
            corner_radius=10, fg_color=COLORS["secondary"], hover_color=COLORS["primary"],
            command=self._on_nist_test, state="disabled"
        )
        self.nist_btn.pack(fill="x", padx=20, pady=4)

        self.graphs_btn = ctk.CTkButton(
            parent, text="SHOW GRAPHS", font=(FONT, 13, "bold"), height=42,
            corner_radius=10, fg_color=COLORS["warning"], hover_color="#D97706",
            command=self._on_show_graphs, state="disabled"
        )
        self.graphs_btn.pack(fill="x", padx=20, pady=4)

        self.numbers_btn = ctk.CTkButton(
            parent, text="VIEW NUMBERS", font=(FONT, 13, "bold"), height=42,
            corner_radius=10, fg_color=COLORS["accent"], hover_color="#0D9488",
            command=self._on_show_numbers, state="disabled"
        )
        self.numbers_btn.pack(fill="x", padx=20, pady=4)

        self.bitmap_btn = ctk.CTkButton(
            parent, text="VISUAL BITMAP", font=(FONT, 13, "bold"), height=42,
            corner_radius=10, fg_color="#8B5CF6", hover_color="#7C3AED",
            command=self._on_show_bitmap, state="disabled"
        )
        self.bitmap_btn.pack(fill="x", padx=20, pady=4)

        # Progress
        self.progress = ctk.CTkProgressBar(parent, height=4, corner_radius=2,
                                           fg_color=COLORS["bg_input"], progress_color=COLORS["primary"])
        self.progress.pack(fill="x", padx=20, pady=(15, 5))
        self.progress.set(0)

        self.status_label = ctk.CTkLabel(parent, text="", font=(FONT, 10),
                                         text_color=COLORS["accent"])
        self.status_label.pack(pady=5)

    def _create_results(self, parent):
        # Entropy Section
        entropy_section = ctk.CTkFrame(parent, fg_color=COLORS["bg_input"], corner_radius=12)
        entropy_section.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(entropy_section, text="Entropy Analysis", font=(FONT, 14, "bold"),
                    text_color=COLORS["text_primary"]).pack(pady=(12, 8))

        self.entropy_labels = {}
        stats_row = ctk.CTkFrame(entropy_section, fg_color="transparent")
        stats_row.pack(pady=(0, 15), padx=15)

        for key, label in [("shannon", "Shannon"), ("theoretical", "Theoretical"),
                          ("ratio", "Ratio"), ("window_avg", "Window Avg"), ("window_std", "Std Dev")]:
            frame = ctk.CTkFrame(stats_row, fg_color="transparent")
            frame.pack(side="left", padx=15)

            ctk.CTkLabel(frame, text=label, font=(FONT, 9), text_color=COLORS["text_secondary"]).pack()
            self.entropy_labels[key] = ctk.CTkLabel(frame, text="-", font=(FONT, 13, "bold"),
                                                    text_color=COLORS["accent"])
            self.entropy_labels[key].pack()

        # NIST Section
        nist_section = ctk.CTkFrame(parent, fg_color=COLORS["bg_input"], corner_radius=12)
        nist_section.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        ctk.CTkLabel(nist_section, text="NIST SP 800-22 Test Results", font=(FONT, 14, "bold"),
                    text_color=COLORS["text_primary"]).pack(pady=(12, 8))

        self.nist_scroll = ctk.CTkScrollableFrame(nist_section, fg_color=COLORS["bg_card"],
                                                  corner_radius=10, height=350)
        self.nist_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        ctk.CTkLabel(self.nist_scroll, text="Click 'RUN NIST TESTS' to see results",
                    font=(FONT, 11), text_color=COLORS["text_secondary"]).pack(pady=50)

    def _fill_random_seeds(self):
        for entry, value in zip(self.seed_entries, random_seeds(len(self.seed_entries))):
            entry.delete(0, "end")
            entry.insert(0, str(value))

    def _clear_seeds(self):
        for entry in self.seed_entries:
            entry.delete(0, "end")

    def _get_seeds(self):
        seeds = []
        for i, entry in enumerate(self.seed_entries):
            val = entry.get().strip()
            if not val:
                raise ValueError(f"Seed {i+1} is empty")
            try:
                v = int(val)
            except ValueError:
                raise ValueError(f"Seed {i+1} must be an integer")
            if not (0 <= v <= 255):
                raise ValueError(f"Seed {i+1} must be 0-255")
            if v in FORBIDDEN_SEEDS:
                raise ValueError(f"Seed {i+1} cannot be {v}: values "
                                 f"{sorted(FORBIDDEN_SEEDS)} lock the LFSR at zero")
            seeds.append(v)
        validate_seeds(seeds)
        return seeds

    def _on_generate(self):
        try:
            seeds = self._get_seeds()
            count = int(self.count_entry.get() or 100000)
            if count <= 0 or count > 1000000:
                raise ValueError("Count must be 1 - 1,000,000")

            self._disable_buttons()
            self.status_label.configure(text="Generating numbers...")
            self.progress.set(0.1)
            self.update()

            thread = threading.Thread(target=self._generate_thread, args=(seeds, count))
            thread.start()

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _disable_buttons(self):
        self.generate_btn.configure(state="disabled")
        self.nist_btn.configure(state="disabled")
        self.graphs_btn.configure(state="disabled")
        self.numbers_btn.configure(state="disabled")
        self.bitmap_btn.configure(state="disabled")

    def _enable_buttons(self):
        self.generate_btn.configure(state="normal")
        self.nist_btn.configure(state="normal")
        self.graphs_btn.configure(state="normal")
        self.numbers_btn.configure(state="normal")
        self.bitmap_btn.configure(state="normal")

    def _generate_thread(self, seeds, count):
        try:
            self.after(0, lambda: self.progress.set(0.3))
            self.after(0, lambda: self.status_label.configure(text="Generating..."))

            gen = Generator(seeds=seeds, count=count)
            numbers = gen.generate_random_numbers_3layer()

            self.after(0, lambda: self.progress.set(0.6))
            self.after(0, lambda: self.status_label.configure(text="Calculating entropy..."))

            entropy_results = self._calculate_entropy(numbers)

            self._generated_numbers = numbers
            self._window_entropies = entropy_results.get("window_entropies", [])

            self.after(0, lambda: self.progress.set(1.0))
            self.after(0, lambda: self._update_entropy_display(entropy_results))
            self.after(0, lambda: self.status_label.configure(text=f"Generated {len(numbers):,} numbers"))
            self.after(0, self._enable_buttons)
            self.after(1500, lambda: self.progress.set(0))

        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, lambda: self.generate_btn.configure(state="normal"))
            self.after(0, lambda: self.progress.set(0))

    def _calculate_entropy(self, numbers):
        # Shannon entropy
        freq = Counter(numbers)
        total = len(numbers)
        shannon = sum(-p/total * math.log(p/total) for p in freq.values())

        theoretical = math.log(256)

        # Windowed entropy
        entropies = []
        for idx in range(0, len(numbers), 256):
            window = numbers[idx:idx + 256]
            if len(window) == 0:
                continue
            wfreq = Counter(window)
            H = sum(-c/len(window) * math.log(c/len(window)) for c in wfreq.values())
            entropies.append(H)

        avg = sum(entropies) / len(entropies) if entropies else 0
        std = (sum((e - avg)**2 for e in entropies) / len(entropies)) ** 0.5 if entropies else 0

        return {"shannon": shannon, "theoretical": theoretical,
                "ratio": (shannon / theoretical) * 100,
                "window_avg": avg, "window_std": std, "window_entropies": entropies}

    def _update_entropy_display(self, results):
        self.entropy_labels["shannon"].configure(text=f"{results['shannon']:.4f}")
        self.entropy_labels["theoretical"].configure(text=f"{results['theoretical']:.4f}")
        self.entropy_labels["ratio"].configure(text=f"{results['ratio']:.2f}%")
        self.entropy_labels["window_avg"].configure(text=f"{results['window_avg']:.4f}")
        self.entropy_labels["window_std"].configure(text=f"{results['window_std']:.4f}")

    def _on_nist_test(self):
        if self._generated_numbers is None:
            return

        self._disable_buttons()
        self.status_label.configure(text="Running NIST tests...")
        self.progress.set(0.1)
        self.update()

        thread = threading.Thread(target=self._nist_thread)
        thread.start()

    def _nist_thread(self):
        try:
            numbers = self._generated_numbers
            bits = []
            for num in numbers:
                for i in range(7, -1, -1):
                    bits.append((num >> i) & 1)

            results = []

            self.after(0, lambda: self.progress.set(0.2))
            p, passed = monobit_test(bits)
            results.append(("Frequency (Monobit)", f"P = {p:.6f}", passed))

            self.after(0, lambda: self.progress.set(0.3))
            p, passed = runs_test(bits)
            results.append(("Runs Test", f"P = {p:.6f}", passed))

            self.after(0, lambda: self.progress.set(0.4))
            max_run, passed, expected = longest_run_test(bits)
            results.append(("Longest Run", f"Max: {max_run}, Expected: {expected:.1f}", passed))

            self.after(0, lambda: self.progress.set(0.5))
            p, passed = frequency_within_block_test(bits)
            results.append(("Block Frequency", f"P = {p:.6f}", passed))

            self.after(0, lambda: self.progress.set(0.6))
            p1, p2, passed = serial_test(bits, m=8)
            results.append(("Serial Test (m=8)", f"P1 = {p1:.4f}, P2 = {p2:.4f}", passed))

            self.after(0, lambda: self.progress.set(0.7))
            apen, p, passed = approximate_entropy_test(bits)
            results.append(("Approximate Entropy", f"ApEn = {apen:.6f}, P = {p:.6f}", passed))

            self.after(0, lambda: self.progress.set(0.8))
            chi_sq, passed = byte_distribution_test(numbers)
            results.append(("Byte Distribution", f"Chi-sq = {chi_sq:.2f}", passed))

            self.after(0, lambda: self.progress.set(1.0))
            self.after(0, lambda: self._display_nist_results(results))
            self.after(0, lambda: self.status_label.configure(text="NIST tests completed"))
            self.after(0, self._enable_buttons)
            self.after(1500, lambda: self.progress.set(0))

        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, self._enable_buttons)
            self.after(0, lambda: self.progress.set(0))

    def _display_nist_results(self, results):
        for widget in self.nist_scroll.winfo_children():
            widget.destroy()

        for name, info, passed in results:
            row = ctk.CTkFrame(self.nist_scroll, fg_color=COLORS["bg_input"], corner_radius=8)
            row.pack(fill="x", pady=4, padx=5)

            status_color = COLORS["success"] if passed else COLORS["error"]
            status_text = "PASS" if passed else "FAIL"

            ctk.CTkLabel(row, text=status_text, font=(FONT, 11, "bold"), width=50,
                        text_color=status_color).pack(side="left", padx=10, pady=10)

            ctk.CTkLabel(row, text=name, font=(FONT, 12, "bold"),
                        text_color=COLORS["text_primary"]).pack(side="left", padx=5)

            ctk.CTkLabel(row, text=info, font=(FONT, 10),
                        text_color=COLORS["text_secondary"]).pack(side="right", padx=15)

    def _on_show_graphs(self):
        if self._generated_numbers is None:
            return

        self.status_label.configure(text="Generating graphs...")
        self.progress.set(0.5)
        self.update()

        try:
            import matplotlib
            matplotlib.use('TkAgg')
            import matplotlib.pyplot as plt

            numbers = self._generated_numbers
            window_entropies = self._window_entropies

            plt.style.use('dark_background')
            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            fig.suptitle('LFSR Random Number Generator Analysis', fontsize=16, fontweight='bold')
            fig.patch.set_facecolor('#0F172A')

            for ax in axes.flatten():
                ax.set_facecolor('#1E293B')
                ax.tick_params(colors='#94A3B8')
                for spine in ax.spines.values():
                    spine.set_color('#475569')

            # 1. Byte Distribution
            ax1 = axes[0, 0]
            freq = Counter(numbers)
            ax1.bar(range(256), [freq.get(i, 0) for i in range(256)], color='#3B82F6', alpha=0.8, width=1)
            ax1.axhline(y=len(numbers)/256, color='#EF4444', linestyle='--', linewidth=2)
            ax1.set_xlabel('Byte Value')
            ax1.set_ylabel('Frequency')
            ax1.set_title('Byte Distribution')

            # 2. Entropy Comparison
            ax2 = axes[0, 1]
            freq = Counter(numbers)
            shannon = sum(-p/len(numbers) * math.log(p/len(numbers)) for p in freq.values())

            if window_entropies:
                ax2.plot(window_entropies, color='#14B8A6', linewidth=0.8)
                ax2.axhline(y=math.log(256), color='#22C55E', linestyle='--', linewidth=2, label=f'Max: {math.log(256):.4f}')
                ax2.axhline(y=shannon, color='#EF4444', linestyle='-', linewidth=2, label=f'Shannon: {shannon:.4f}')
                avg = sum(window_entropies) / len(window_entropies)
                ax2.axhline(y=avg, color='#F59E0B', linestyle=':', linewidth=2, label=f'Window Avg: {avg:.4f}')
                ax2.legend(loc='lower right', fontsize=9)
            ax2.set_xlabel('Window Index')
            ax2.set_ylabel('Entropy (nat)')
            ax2.set_title('Entropy Comparison')

            # 3. Bit Distribution
            ax3 = axes[1, 0]
            bits = []
            for num in numbers[:50000]:
                for i in range(8):
                    bits.append((num >> i) & 1)
            zeros, ones = bits.count(0), bits.count(1)
            ax3.bar(['0', '1'], [zeros, ones], color=['#6366F1', '#14B8A6'])
            ax3.axhline(y=len(bits)/2, color='#EF4444', linestyle='--', linewidth=2)
            ax3.set_title('Bit Distribution')

            # 4. Entropy Histogram
            ax4 = axes[1, 1]
            if window_entropies:
                ax4.hist(window_entropies, bins=30, color='#22C55E', alpha=0.8)
                ax4.axvline(x=math.log(256), color='#EF4444', linestyle='--', linewidth=2)
            ax4.set_xlabel('Entropy')
            ax4.set_ylabel('Count')
            ax4.set_title('Entropy Distribution')

            plt.tight_layout(rect=[0, 0, 1, 0.96])
            self.progress.set(1.0)
            self.status_label.configure(text="Graphs ready")
            self.after(1000, lambda: self.progress.set(0))
            plt.show(block=False)

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.progress.set(0)

    def _on_show_numbers(self):
        if self._generated_numbers is None:
            return

        popup = ctk.CTkToplevel(self)
        popup.title("Generated Numbers")
        popup.geometry("600x700")
        popup.configure(fg_color=COLORS["bg_dark"])

        numbers = self._generated_numbers

        header = ctk.CTkFrame(popup, fg_color=COLORS["bg_card"], corner_radius=12)
        header.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(header, text=f"Generated Numbers ({len(numbers):,} total)",
                    font=(FONT, 14, "bold"), text_color=COLORS["text_primary"]).pack(pady=10)

        stats = ctk.CTkFrame(popup, fg_color=COLORS["bg_input"], corner_radius=12)
        stats.pack(fill="x", padx=15, pady=(0, 10))

        stats_row = ctk.CTkFrame(stats, fg_color="transparent")
        stats_row.pack(pady=10)

        for label, value in [("Min", min(numbers)), ("Max", max(numbers)),
                            ("Mean", f"{sum(numbers)/len(numbers):.2f}")]:
            frame = ctk.CTkFrame(stats_row, fg_color="transparent")
            frame.pack(side="left", padx=20)
            ctk.CTkLabel(frame, text=label, font=(FONT, 9), text_color=COLORS["text_secondary"]).pack()
            ctk.CTkLabel(frame, text=str(value), font=(FONT, 13, "bold"), text_color=COLORS["accent"]).pack()

        text_frame = ctk.CTkScrollableFrame(popup, fg_color=COLORS["bg_card"], corner_radius=12)
        text_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        display_count = min(len(numbers), 10000)
        for i in range(0, display_count, 10):
            row_nums = numbers[i:i+10]
            row_text = "  ".join([f"{n:3d}" for n in row_nums])
            ctk.CTkLabel(text_frame, text=f"{i:6d}: {row_text}", font=("Courier", 11),
                        text_color=COLORS["text_primary"], anchor="w").pack(fill="x", padx=10, pady=1)

        if len(numbers) > display_count:
            ctk.CTkLabel(text_frame, text=f"... and {len(numbers) - display_count:,} more",
                        font=(FONT, 10, "italic"), text_color=COLORS["text_secondary"]).pack(pady=10)

        ctk.CTkButton(popup, text="Close", font=(FONT, 12), height=40, corner_radius=8,
                     fg_color=COLORS["error"], hover_color="#DC2626", command=popup.destroy).pack(pady=(0, 15))

        popup.focus()

    def _on_show_bitmap(self):
        """Visual Bitmap Test - Bitleri siyah/beyaz matris olarak gösterir"""
        if self._generated_numbers is None:
            return

        self.status_label.configure(text="Generating bitmap...")
        self.progress.set(0.5)
        self.update()

        try:
            import matplotlib
            matplotlib.use('TkAgg')
            import matplotlib.pyplot as plt
            import numpy as np

            numbers = self._generated_numbers

            # Bitleri çıkar
            bits = []
            for num in numbers:
                for i in range(7, -1, -1):
                    bits.append((num >> i) & 1)

            # 512x512 matris oluştur (262144 bit)
            size = 512
            total_bits = size * size
            
            if len(bits) < total_bits:
                # Yeterli bit yoksa, mevcut bitleri tekrarla
                bits = (bits * (total_bits // len(bits) + 1))[:total_bits]
            else:
                bits = bits[:total_bits]

            # 2D matrise dönüştür
            bit_matrix = np.array(bits).reshape(size, size)

            # Figure oluştur
            fig, axes = plt.subplots(1, 2, figsize=(14, 7))
            fig.suptitle('Visual Randomness Test - Bit Pattern Analysis', fontsize=16, fontweight='bold')
            fig.patch.set_facecolor('#0F172A')

            # Sol: LFSR generatör çıktısı
            ax1 = axes[0]
            ax1.imshow(bit_matrix, cmap='binary', interpolation='nearest')
            ax1.set_title('LFSR Generator Output', fontsize=14, color='white')
            ax1.axis('off')
            ones_count = np.sum(bit_matrix)
            total = size * size
            ax1.text(0.5, -0.08, f'1s: {ones_count/total*100:.2f}% | 0s: {(total-ones_count)/total*100:.2f}%',
                    transform=ax1.transAxes, ha='center', fontsize=11, color='#94A3B8')

            # Sağ: Karşılaştırma için pattern örneği (kötü randomness)
            ax2 = axes[1]
            # Düzenli pattern oluştur (kötü örnek)
            pattern_bits = []
            for i in range(total_bits):
                # XOR pattern - belirgin desen oluşturur
                x = i % size
                y = i // size
                pattern_bits.append((x ^ y) & 1)
            pattern_matrix = np.array(pattern_bits).reshape(size, size)
            ax2.imshow(pattern_matrix, cmap='binary', interpolation='nearest')
            ax2.set_title('Bad PRNG Example (XOR Pattern)', fontsize=14, color='white')
            ax2.axis('off')
            ax2.text(0.5, -0.08, 'Visual patterns indicate poor randomness',
                    transform=ax2.transAxes, ha='center', fontsize=11, color='#EF4444')

            plt.tight_layout(rect=[0, 0.05, 1, 0.95])

            # Info text
            fig.text(0.5, 0.02, 
                    'A truly random sequence should appear as uniform noise without visible patterns.',
                    ha='center', fontsize=10, color='#94A3B8')

            self.progress.set(1.0)
            self.status_label.configure(text="Bitmap ready")
            self.after(1000, lambda: self.progress.set(0))

            plt.show(block=False)

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.progress.set(0)


if __name__ == "__main__":
    app = ModernLFSRApp()
    app.mainloop()

