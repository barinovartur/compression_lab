import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from lib.entropy import calculate_entropy
from lib.utils import read_file
from base_algorithms import bwt, mtf


MAX_DATA_SIZE = 100_000


def run(test_data_dir: str, output_dir: str = None):
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    os.makedirs(output_dir, exist_ok=True)

    test_files = {
        'enwik7': 'enwik7',
        'russian_text.txt': 'русский текст',
        'mmc.exe': 'mmc.exe',
        'bw_image.raw': 'ЧБ',
        'gray_image.raw': 'серое',
        'color_image.raw': 'цветное',
    }

    block_sizes = [256, 512, 1024, 2048, 4096, 8192, 16384, 32768]

    fig, ax = plt.subplots(figsize=(10, 6))

    for filename, label in test_files.items():
        filepath = os.path.join(test_data_dir, filename)
        if not os.path.exists(filepath):
            continue

        data = read_file(filepath)[:MAX_DATA_SIZE]
        entropies = []

        for bs in block_sizes:
            bwt_data = bwt.encode(data, bs)
            mtf_data = mtf.encode(bwt_data)
            entropies.append(calculate_entropy(mtf_data, 1))

        ax.plot(block_sizes, entropies, 'o-', label=label)
        print(f"  {label}: H={entropies[-1]:.3f} (block=32768)")

    ax.set_xlabel('размер блока BWT (байт)')
    ax.set_ylabel('энтропия после BWT+MTF (бит/символ)')
    ax.set_title('энтропия vs размер блока BWT+MTF')
    ax.set_xscale('log', base=2)
    ax.legend()
    ax.grid(True)

    plt.tight_layout()
    out_path = os.path.join(output_dir, 'entropy_vs_block_size.png')
    plt.savefig(out_path)
    plt.close()


if __name__ == '__main__':
    run(os.path.join(os.path.dirname(__file__), '..', 'test_data'))
