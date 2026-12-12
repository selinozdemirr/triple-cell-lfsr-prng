
from typing import List, Iterable

class LFSR8:
    """
    8 bitlik Linear Feedback Shift Register (LFSR)
    """

    def __init__(self, seed, taps=[7, 5, 4, 3]):
        #& operatörü (bitwise AND) bit bazında AND işlemi yapar
        self.state = seed & 0xFF  # sadece 8 bitlik state tut
        self.taps = taps

    def step(self):
        feedback = 0
        for t in self.taps:
            feedback ^= (self.state >> t) & 1

        self.state = ((self.state << 1) & 0xFF) | feedback
    
        mixed = ((self.state << 3) | (self.state >> 5)) & 0xFF
        self.state ^= mixed

    def peek(self, pos):
        """State içinden belirli bir bit pozisyonunu döndürür (0 = LSB, 7 = MSB)"""
        return (self.state >> pos) & 1