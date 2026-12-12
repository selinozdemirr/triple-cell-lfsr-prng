# Multi-Layer Non-Linear LFSR Pseudo-Random Number Generator (PRNG)

A cryptographic-inspired pseudo-random number generator built with **24 8-bit Linear Feedback Shift Registers (LFSRs)** arranged in **8 multiplexer-controlled Triple Cells**, combined with a linear bit-permutation (P-Box) diffusion layer, internal state mixing, and a real-time statistical validation suite.

> **Academic Context:** Developed as a senior Computer Engineering graduation project at Hasan Kalyoncu University.

---

## 1. System Architecture & Bit-Generation Pipeline

Classical linear Fibonacci LFSRs are vulnerable to Berlekamp-Massey linear complexity attacks. This architecture introduces non-linearity via multiplexer-based output selection alongside multi-stage bit diffusion:

```text
[24 × 8-bit LFSRs (192-bit Seed)]
       │  (step + rotl3 XOR diffusion)
       ▼
[8 × Triple Cell Multiplexers] ──► 8-bit Non-Linear Intermediate Vector
       │
       ├──► 8-bit P-Box Permutation ──► 16-bit Expansion (clock-mixed)
       │                                          │
       │                                          ▼
       │                           [16-bit Internal State (rotl5)]
       │                                          │
       │                                          ▼
       │                      State_Leak = s[0] ^ s[7] ^ s[11] ^ s[15]
       │                                          │
       └──► Vertical XOR (B_xor) ─────────────────┤
                                                  ▼
                                  Output Bit = B_xor ^ State_Leak
```

## 2. Statistical Validation & Empirical Results

Two command-line scripts validate the output stream. Both draw 24 new random seeds on every run, so exact values differ from run to run.

- **`nist_tests.py`** generates 100,000 bytes (800,000 bits) and applies six tests from NIST SP 800-22 plus a byte-level chi-square test, each at α = 0.01.
- **`entropy_test.py`** generates 1,000,000 bytes and reports Shannon entropy for the whole stream and for 256-byte windows. It prints values in nats.

| Test | Parameters | Sample run (100,000 bytes) | Result |
|---|---|---|---|
| Frequency (Monobit) | — | p = 0.158 | Pass |
| Runs | — | p = 0.804 | Pass |
| Block Frequency | M = 128 | p = 0.606 | Pass |
| Serial | m = 2 (GUI: m = 8) | p₁ = 0.357, p₂ = 0.802 | Pass |
| Approximate Entropy | m = 2 | p = 0.503 | Pass |
| Longest Run of Ones | pass if longest run < 2·log₂ n ≈ 39.2 | longest run = 20 | Pass |
| Byte Chi-Square | 256 bins, df = 255, critical value 310 | χ² = 207.0 | Pass |

All seven tests passed in each of 10 runs with independently drawn seeds.

Over 1,000,000 bytes the Shannon entropy was **7.9998 bits per byte** (5.5450 nat, against a maximum of 8 bits = ln 256 ≈ 5.5452 nat). A perfectly uniform source would also measure about 7.9998 bits at this sample size, because a finite sample slightly underestimates entropy.

## 3. Desktop UI & Visualization (CustomTkinter)

`ui.py` provides a dark-themed CustomTkinter desktop app on top of the generator and the test functions. Generation and testing run on a background thread with a progress bar.

- **Seed input:** 24 fields (one byte each, 192-bit seed) with **Random** and **Clear** buttons. Each field accepts 0–255; 0 and 127 are rejected with an error message (see section 4).
- **Output size:** 1 to 1,000,000 bytes per run.
- **Entropy panel:** Shannon entropy, the ln 256 maximum, their ratio, and the mean and standard deviation of 256-byte windowed entropy, updated after each run.
- **NIST panel:** PASS/FAIL for the seven tests with their p-values or test statistics.
- **Visual bitmap:** the first 262,144 bits as a 512 × 512 black-and-white image, next to a deliberately patterned "bad PRNG" (XOR pattern) for comparison. With fewer than 32,768 bytes generated, the available bits are repeated to fill the image.
- **Graphs:** a 4-panel Matplotlib figure: byte-value histogram, windowed entropy per window, 0/1 bit balance (first 50,000 bytes), and a histogram of window entropies.
- **View numbers:** a scrollable list of the first 10,000 values, with the minimum, maximum and mean of the full output.

## 4. Engineering Trade-offs & Known Limitations

1. **Short register periods.** The `rotl3` diffusion step (`state ^= rotl(state, 3)`) always produces an even-parity byte, so after its first step each register is confined to 128 states and its period cannot exceed 127. Measured per register, the longest reachable cycle is 9 to 127 states. Only 8 of the 24 tap sets are maximal-length to begin with; without the `rotl3` step, the other 16 would also fall short of the 255-state maximum.
2. **Degenerate seeds.** Seed 0 is a fixed point, and seed 127 (`0x7F`) shifts to `0xFF`, which the `rotl3` step maps to 0. Both lock a register in the all-zero state, so the generator and the GUI reject them. Seeds that lead to short cycles are not filtered: in 10 of the 24 registers, two seeds lead to the non-zero fixed point `0xE2`, and about 4% of all register/seed combinations end in a cycle shorter than 8 states.
3. **Pure-Python speed.** Generation runs bit by bit in Python: about 9 s for 100,000 bytes and about 90 s for 1,000,000 bytes on the development machine (Python 3.11).
4. **Partial NIST coverage.** Validation uses an in-house Python subset (six core SP 800-22 tests plus a byte chi-square test) instead of the official 15-test NIST STS C package. Longest Run uses a simplified bound rather than NIST's block-based χ² test, the Approximate Entropy p-value uses a simplified formula, and each run evaluates a single sequence rather than the multi-sequence pass-rate analysis that SP 800-22 recommends.

## 5. Setup & Usage

Tested with Python 3.11. Tkinter must be available (it ships with the python.org installers; on Debian/Ubuntu install `python3-tk`).

```bash
git clone https://github.com/selinozdemirr/triple-cell-lfsr-prng.git
cd triple-cell-lfsr-prng
pip install -r requirements.txt
```

```bash
python ui.py            # desktop GUI
python nist_tests.py    # statistical tests on 100,000 bytes
python entropy_test.py  # entropy analysis on 1,000,000 bytes
```
