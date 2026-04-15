# энтропия Шеннона

import math
from collections import Counter


def calculate_entropy(data: bytes, symbol_length_bytes: int = 1) -> float:
    if len(data) == 0:
        return 0.0

    n = symbol_length_bytes
    trimmed_len = (len(data) // n) * n
    if trimmed_len == 0:
        return 0.0

    symbols = []
    for i in range(0, trimmed_len, n):
        symbols.append(data[i:i + n])

    total = len(symbols)
    counts = Counter(symbols)

    entropy = 0.0
    for count in counts.values():
        p = count / total
        if p > 0:
            entropy -= p * math.log2(p)

    return entropy
