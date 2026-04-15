import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from lib.entropy import calculate_entropy
from lib.utils import read_file


def run(test_data_dir: str, output_dir: str = None):
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    os.makedirs(output_dir, exist_ok=True)

    enwik_path = os.path.join(test_data_dir, 'enwik7')
    if os.path.exists(enwik_path):
        data = read_file(enwik_path)
    else:
        data = b"The quick brown fox jumps over the lazy dog. " * 5000

    # фильтруем символы > 127
    filtered = bytes(b for b in data if b < 128)

    symbol_lengths = [1, 2, 3, 4]
    entropies = []
    entropies_per_byte = []

    for sl in symbol_lengths:
        h = calculate_entropy(filtered, sl)
        entropies.append(h)
        entropies_per_byte.append(h / sl)
        print(f"  длина {sl}: H={h:.3f} бит/символ, {h/sl:.3f} бит/байт")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.plot(symbol_lengths, entropies, 'o-')
    ax1.set_xlabel('длина кода (байт)')
    ax1.set_ylabel('энтропия (бит/символ)')
    ax1.set_title('энтропия vs длина кода')
    ax1.grid(True)
    ax1.set_xticks(symbol_lengths)

    ax2.plot(symbol_lengths, entropies_per_byte, 'o-')
    ax2.set_xlabel('длина кода (байт)')
    ax2.set_ylabel('энтропия (бит/байт)')
    ax2.set_title('энтропия на байт vs длина кода')
    ax2.grid(True)
    ax2.set_xticks(symbol_lengths)

    plt.tight_layout()
    out_path = os.path.join(output_dir, 'entropy_vs_symbol_length.png')
    plt.savefig(out_path)
    plt.close()

    return entropies, entropies_per_byte


if __name__ == '__main__':
    run(os.path.join(os.path.dirname(__file__), '..', 'test_data'))
