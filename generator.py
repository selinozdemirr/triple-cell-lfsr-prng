import random

from LFSR8 import LFSR8

# Bu seed değerleri LFSR8'in rotasyonlu karıştırması nedeniyle durumu kalıcı
# olarak 0'a kilitler (tüm tap setlerinde doğrulandı), bu yüzden reddedilir.
FORBIDDEN_SEEDS = frozenset({0, 127})


def validate_seeds(seeds):
    """24 adet, 0-255 aralığında ve yasaklı olmayan seed değeri bekler."""
    if len(seeds) != 24:
        raise ValueError("Tam olarak 24 seed değeri verilmelidir (her biri 0-255 arası).")
    for i, v in enumerate(seeds):
        if not (0 <= v <= 255):
            raise ValueError(f"Seed {i+1} 0-255 aralığında olmalıdır.")
        if v in FORBIDDEN_SEEDS:
            raise ValueError(f"Seed {i+1} = {v} kullanılamaz (LFSR kilitlenir): "
                             f"{sorted(FORBIDDEN_SEEDS)} dışında bir değer seçin.")


def random_seeds(n=24):
    """Yasaklı değerleri içermeyen rastgele seed listesi üretir."""
    allowed = [v for v in range(256) if v not in FORBIDDEN_SEEDS]
    return [random.choice(allowed) for _ in range(n)]


# P-Box permütasyonu: bit pozisyonlarını karıştırır (diffusion)
PBOX_PERM = [2, 7, 4, 1, 6, 3, 0, 5]

def apply_pbox(value):
    result = 0
    for new_pos, old_pos in enumerate(PBOX_PERM):
        bit = (value >> old_pos) & 1
        result |= (bit << (7 - new_pos))
    return result

class Generator():
    
    def __init__(self, seeds, count=10):
        self.seeds = seeds
        self.count = count
    
    def generate_random_numbers_3layer(self):
        validate_seeds(self.seeds)

        taps_groups = [
            [[7, 5, 3, 2], [7, 6, 5, 4], [7, 6, 3, 1]],
            [[7, 6, 5, 2], [7, 5, 4, 1], [7, 6, 4, 2]],
            [[7, 4, 3, 2], [7, 6, 5, 3], [7, 5, 2, 1]],
            [[7, 6, 4, 3], [7, 5, 3, 1], [7, 4, 2, 0]],
            [[7, 5, 2, 1], [7, 6, 5, 3], [7, 6, 4, 1]],
            [[7, 6, 3, 2], [7, 5, 4, 3], [7, 5, 2, 0]],
            [[7, 5, 4, 1], [7, 6, 3, 2], [7, 4, 3, 0]],
            [[7, 6, 5, 1], [7, 5, 4, 2], [7, 4, 3, 1]],
        ]

        groups = []
        for i in range(8):
            s0, s1, s2 = self.seeds[i*3:(i+1)*3]
            t0, t1, t2 = taps_groups[i]
            control = LFSR8(s0, t0)
            out1 = LFSR8(s1, t1)
            out2 = LFSR8(s2, t2)
            groups.append((control, out1, out2))

        #initial_state = (∑ seeds) mod 2^16
        initial_state = sum(self.seeds) & 0xFFFF
        internal_state = initial_state

        # Warm-up: State'i karıştır
        for _ in range(128):
            for (ctrl, o1, o2) in groups:
                ctrl.step(); o1.step(); o2.step()
            
            # Her gruptan 1 bit al
            update_bits = 0
            for i, (ctrl, o1, o2) in enumerate(groups):
                select = ctrl.peek(0)
                bit = o1.peek(0) if select == 0 else o2.peek(0)
                update_bits |= (bit << i)
            
            # P-Box uygula ve 16-bit'e genişlet
            pbox_result = apply_pbox(update_bits)
            # 16-BIT GENİŞLETME: üst 8-bit = pbox, alt 8-bit = pbox XOR sabit
            update_16bit = (pbox_result << 8) | (pbox_result ^ 0xA5)
            
            internal_state ^= update_16bit
            internal_state = ((internal_state >> 1) | (internal_state << 15)) & 0xFFFF

        random_numbers = []
        bit_buffer = []

        # Her byte için 8 clock cycle
        total_clocks = self.count * 8
        
        for clock in range(total_clocks):
            # ════════════════════════════════════════════════════════════════
            # CLOCK CYCLE
            # ════════════════════════════════════════════════════════════════
            
            # 1. Tüm LFSR'ler 1 adım ilerler
            for (ctrl, o1, o2) in groups:
                ctrl.step(); o1.step(); o2.step()
            
            # ════════════════════════════════════════════════════════════════
            # AŞAMA 1: DİKEY XOR KATMANI (Entropy Fusion)
            # ════════════════════════════════════════════════════════════════
            # Her gruptan 1 bit al (control LFSR seçim yapar)
            group_bits = []
            for i, (ctrl, o1, o2) in enumerate(groups):
                select = ctrl.peek(0)
                bit = o1.peek(0) if select == 0 else o2.peek(0)
                group_bits.append(bit)
            
            # Dikey XOR: 8 grubun bitlerini tek bir bite indir
            # B_xor = b₁ ⊕ b₂ ⊕ b₃ ⊕ b₄ ⊕ b₅ ⊕ b₆ ⊕ b₇ ⊕ b₈
            B_xor = 0
            for bit in group_bits:
                B_xor ^= bit
            
            # Update için 8-bit değer oluştur (state güncelleme için)
            update_bits = 0
            for i, bit in enumerate(group_bits):
                update_bits |= (bit << i)
            
            # P-Box uygula
            pbox_result = apply_pbox(update_bits)
            
            # ════════════════════════════════════════════════════════════════
            # 16-BIT GENİŞLETME (State Expansion)
            # ════════════════════════════════════════════════════════════════
            # Üst 8-bit: P-Box çıktısı
            # Alt 8-bit: P-Box çıktısı ⊕ clock sayacı (temporal diversification)
            update_16bit = (pbox_result << 8) | ((pbox_result ^ (clock & 0xFF)) & 0xFF)
            
            # Internal state güncelle (XOR ile biriktir)
            internal_state ^= update_16bit
            
            # Ek karıştırma: state'i kendi rotasyonuyla XOR
            mixed = ((internal_state << 5) | (internal_state >> 11)) & 0xFFFF
            internal_state ^= mixed
            
            # ════════════════════════════════════════════════════════════════
            # AŞAMA 2: DİNAMİK AKÜMÜLATÖR KATMANI (State Whitening)
            # ════════════════════════════════════════════════════════════════
            # State'ten bit sızdır (farklı pozisyonların XOR'u)
            state_leak_bit = ((internal_state >> 0) ^ (internal_state >> 7) ^ 
                             (internal_state >> 11) ^ (internal_state >> 15)) & 1
            
            # Nihai çıktı: Dikey XOR ⊕ State Leak
            # output_bit = B_xor ⊕ state_leak_bit
            output_bit = B_xor ^ state_leak_bit
            bit_buffer.append(output_bit)
            
            # State'i rotasyon ile karıştır
            internal_state = ((internal_state >> 1) | (internal_state << 15)) & 0xFFFF
            
            # 8 bit toplandığında byte oluştur
            if len(bit_buffer) == 8:
                byte_value = 0
                for b in bit_buffer:
                    byte_value = (byte_value << 1) | b
                random_numbers.append(byte_value)
                bit_buffer = []

        return random_numbers
