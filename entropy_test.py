"""
Entropi Analizi - Generator
3-Katmanlı LFSR + 16-bit Internal State + P-Box
"""

from generator import Generator, random_seeds
import math
from collections import Counter

def compute_shannon_entropy(numbers):
    """Shannon Entropi Hesaplama (nat cinsinden)"""
    freq = Counter(numbers)
    total = len(numbers)
    entropy = 0.0
    for cnt in freq.values():
        p = cnt / total
        entropy -= p * math.log(p)
    return entropy

def windowed_entropy(data, window_size=256):
    """Pencereli Entropi Hesaplama"""
    entropies = []
    for idx in range(0, len(data), window_size):
        window = data[idx:idx + window_size]
        if len(window) == 0:
            continue
        freq = Counter(window)
        window_total = len(window)
        H = 0
        for c in freq.values():
            p = c / window_total
            H -= p * math.log(p)
        entropies.append(H)
    return entropies

if __name__ == "__main__":
    COUNT = 1_000_000
    WINDOW_SIZE = 256
    
    print("=" * 70)
    print("Generator: 3-Layer + 16-bit State + P-Box Entropi Analizi")
    print("=" * 70)
    print(f"Üretilecek sayı adedi: {COUNT:,}")
    print(f"Pencere boyutu: {WINDOW_SIZE}")
    print()
    
    seeds = random_seeds()
    print(f"Seeds (ilk 8): {seeds[:8]}...")
    print()
    
    print("Sayılar üretiliyor...")
    gen = Generator(seeds=seeds, count=COUNT)
    numbers = gen.generate_random_numbers_3layer()
    print("Üretim tamamlandı!")
    print()
    
    total_entropy = compute_shannon_entropy(numbers)
    window_entropies = windowed_entropy(numbers, WINDOW_SIZE)
    avg_window_entropy = sum(window_entropies) / len(window_entropies)
    min_window_entropy = min(window_entropies)
    max_window_entropy = max(window_entropies)
    std_window_entropy = (sum((e - avg_window_entropy)**2 for e in window_entropies) / len(window_entropies)) ** 0.5
    theoretical_max = math.log(256)
    
    print("-" * 70)
    print("SONUÇLAR")
    print("-" * 70)
    print(f"Toplam sayı           : {len(numbers):,}")
    print(f"Min değer             : {min(numbers)}")
    print(f"Max değer             : {max(numbers)}")
    print(f"Ortalama değer        : {sum(numbers) / len(numbers):.2f}")
    print()
    print("-" * 70)
    print("SHANNON ENTROPİ (Genel)")
    print("-" * 70)
    print(f"Genel Entropi         : {total_entropy:.6f} nat")
    print(f"Teorik Maksimum       : {theoretical_max:.6f} nat (ln(256))")
    print(f"Genel/Teorik Oran     : {(total_entropy / theoretical_max) * 100:.4f}%")
    print()
    print("-" * 70)
    print("WINDOWED ENTROPİ (Pencereli)")
    print("-" * 70)
    print(f"Pencere Sayısı        : {len(window_entropies):,}")
    print(f"Ortalama Pencere Ent. : {avg_window_entropy:.6f} nat")
    print(f"Min Pencere Entropi   : {min_window_entropy:.6f} nat")
    print(f"Max Pencere Entropi   : {max_window_entropy:.6f} nat")
    print(f"Standart Sapma        : {std_window_entropy:.6f} nat")
    print(f"Ort/Teorik Oran       : {(avg_window_entropy / theoretical_max) * 100:.4f}%")
    print()
    print("-" * 70)
    print("KARŞILAŞTIRMA")
    print("-" * 70)
    print(f"Fark (Genel - Ort.)   : {total_entropy - avg_window_entropy:.6f} nat")
    print("=" * 70)
