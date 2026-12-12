"""
NIST SP 800-22 Rastgelelik Testleri
Generator: 3-Katmanlı LFSR + 16-bit Internal State + P-Box
"""

from generator import Generator, random_seeds
import math
from collections import Counter
from scipy.special import gammaincc

def monobit_test(bits):
    """NIST Frequency (Monobit) Test"""
    n = len(bits)
    s = sum(bits) * 2 - n
    s_obs = abs(s) / math.sqrt(n)
    p_value = math.erfc(s_obs / math.sqrt(2))
    return p_value, p_value >= 0.01

def runs_test(bits):
    """NIST Runs Test"""
    n = len(bits)
    pi = sum(bits) / n
    
    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        return 0.0, False
    
    runs = 1
    for i in range(1, n):
        if bits[i] != bits[i-1]:
            runs += 1
    
    p_value = math.erfc(abs(runs - 2*n*pi*(1-pi)) / (2*math.sqrt(2*n)*pi*(1-pi)))
    return p_value, p_value >= 0.01

def longest_run_test(bits):
    """Longest Run of Ones Test"""
    n = len(bits)
    max_run = 0
    current_run = 0
    for b in bits:
        if b == 1:
            current_run += 1
            max_run = max(max_run, current_run)
        else:
            current_run = 0
    expected_max = math.log2(n)
    passed = max_run < expected_max * 2
    return max_run, passed, expected_max

def frequency_within_block_test(bits, block_size=128):
    """NIST SP 800-22: Block Frequency Test (gammaincc ile)"""
    n = len(bits)
    M = block_size
    N = n // M
    
    if N == 0:
        return 0.0, False
    
    chi_squared = 0.0
    for i in range(N):
        block = bits[i * M:(i + 1) * M]
        pi_i = sum(block) / M
        chi_squared += (pi_i - 0.5) ** 2
    
    chi_squared = 4 * M * chi_squared
    p_value = gammaincc(N / 2, chi_squared / 2)
    return p_value, p_value >= 0.01

import math
from scipy.special import gammaincc

def serial_test(bits, m=16):
    """NIST SP 800-22 Standartlarına Uygun Serial Test"""
    n = len(bits)
    
    # 1. Patern sayma ve Psi-Kare hesaplama fonksiyonları
    def psi_squared(bits, m):
        if m == 0: return 0
        patterns = {}
        # NIST dairesel (circular) dizi önerir: n bitin sonuna baştaki m-1 biti ekle
        extended_bits = bits + bits[:m-1]
        for i in range(n):
            pattern = tuple(extended_bits[i:i+m])
            patterns[pattern] = patterns.get(pattern, 0) + 1
        
        return (2**m / n) * sum(v**2 for v in patterns.values()) - n
    
    # 2. İstatistikleri hesapla
    psi_m = psi_squared(bits, m)
    psi_m1 = psi_squared(bits, m-1)
    psi_m2 = psi_squared(bits, m-2) if m >= 2 else 0
    
    delta_psi = psi_m - psi_m1
    delta2_psi = psi_m - 2*psi_m1 + psi_m2
    
    # 3. P-Değerlerini Hesapla (Ki-Kare Dağılımı kullanarak)
    # df1 = 2^(m-1), df2 = 2^(m-2)
    p_value1 = gammaincc(2**(m-1) / 2, delta_psi / 2)
    p_value2 = gammaincc(2**(m-2) / 2, delta2_psi / 2)
    
    # Her iki p-değeri de 0.01'den büyükse testten geçer
    passed = (p_value1 >= 0.01) and (p_value2 >= 0.01)
    
    return p_value1, p_value2, passed

def approximate_entropy_test(bits, m=2):
    """Approximate Entropy Test"""
    n = len(bits)
    
    def phi(m):
        if m == 0:
            return 0
        augmented = bits + bits[:m-1]
        patterns = {}
        for i in range(n):
            pattern = tuple(augmented[i:i+m])
            patterns[pattern] = patterns.get(pattern, 0) + 1
        
        c = {k: v/n for k, v in patterns.items()}
        return sum(v * math.log(v) for v in c.values() if v > 0)
    
    apen = phi(m) - phi(m+1)
    chi_squared = 2 * n * (math.log(2) - apen)
    p_value = math.exp(-chi_squared / (2 ** (m+1)))
    return apen, p_value, p_value >= 0.01

def byte_distribution_test(numbers):
    """Byte Distribution Test"""
    freq = Counter(numbers)
    n = len(numbers)
    expected = n / 256
    chi_squared = sum((freq.get(i, 0) - expected)**2 / expected for i in range(256))
    passed = chi_squared < 310
    return chi_squared, passed

def main():
    print("=" * 70)
    print("   NIST SP 800-22 Rastgelelik Testleri")
    print("   Generator: 3-Layer + 16-bit State + P-Box")
    print("=" * 70)
    print()
    
    seeds = random_seeds()
    print(f"Seeds: {seeds[:8]}...")
    print()
    
    COUNT = 100000
    print(f"Üretilen sayı adedi: {COUNT:,}")
    print("Sayılar üretiliyor...")
    
    gen = Generator(seeds=seeds, count=COUNT)
    numbers = gen.generate_random_numbers_3layer()
    print("Üretim tamamlandı!")
    print()
    
    bits = []
    for num in numbers:
        for i in range(7, -1, -1):
            bits.append((num >> i) & 1)
    
    print(f"Toplam bit sayısı: {len(bits):,}")
    print()
    print("-" * 70)
    print("TEST SONUÇLARI")
    print("-" * 70)
    print()
    
    p_val, passed = monobit_test(bits)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"1. Frequency (Monobit) Test")
    print(f"   P-value: {p_val:.6f}")
    print(f"   Sonuç: {status}")
    print()
    
    p_val, passed = runs_test(bits)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"2. Runs Test")
    print(f"   P-value: {p_val:.6f}")
    print(f"   Sonuç: {status}")
    print()
    
    max_run, passed, expected = longest_run_test(bits)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"3. Longest Run of Ones Test")
    print(f"   En uzun 1 serisi: {max_run}")
    print(f"   Beklenen max: ~{expected:.1f}")
    print(f"   Sonuç: {status}")
    print()
    
    p_val, passed = frequency_within_block_test(bits)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"4. Block Frequency Test (128-bit blocks)")
    print(f"   P-value: {p_val:.6f}")
    print(f"   Sonuç: {status}")
    print()
    
    delta1, delta2, passed = serial_test(bits, m=2)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"5. Serial Test (m=2)")
    print(f"   Delta Psi: {delta1:.4f}")
    print(f"   Delta2 Psi: {delta2:.4f}")
    print(f"   Sonuç: {status}")
    print()
    
    apen, p_val, passed = approximate_entropy_test(bits, m=2)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"6. Approximate Entropy Test (m=2)")
    print(f"   ApEn: {apen:.6f}")
    print(f"   P-value: {p_val:.6f}")
    print(f"   Sonuç: {status}")
    print()
    
    chi_sq, passed = byte_distribution_test(numbers)
    status = "✅ PASSED" if passed else "❌ FAILED"
    print(f"7. Byte Distribution (Chi-Squared) Test")
    print(f"   Chi-squared: {chi_sq:.2f}")
    print(f"   Kritik değer (α=0.01): 310")
    print(f"   Sonuç: {status}")
    print()
    
    print("=" * 70)

if __name__ == "__main__":
    main()
