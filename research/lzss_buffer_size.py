import os
import sys
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from base_algorithms import lzss
from lib.utils import read_file


MAX_DATA_SIZE = 50_000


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

    buffer_sizes = [128, 256, 512, 1024, 2048, 4096, 8192]
    lookahead = 18

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    for filename, label in test_files.items():
        filepath = os.path.join(test_data_dir, filename)
        if not os.path.exists(filepath):
            continue

        data = read_file(filepath)[:MAX_DATA_SIZE]
        orig_size = len(data)

        ratios = []
        times = []

        for bs in buffer_sizes:
            start = time.perf_counter()
            compressed = lzss.encode(data, bs, lookahead)
            times.append(time.perf_counter() - start)
            ratios.append(orig_size / len(compressed) if compressed else 0)

        print(f"  {label}: лучший ratio={max(ratios):.3f}")

        ax1.plot(buffer_sizes, ratios, 'o-', label=label)
        ax2.plot(buffer_sizes, times, 'o-', label=label)

    ax1.set_xlabel('размер буфера (байт)')
    ax1.set_ylabel('коэффициент сжатия')
    ax1.set_title('сжатие vs размер буфера LZSS')
    ax1.set_xscale('log', base=2)
    ax1.legend()
    ax1.grid(True)

    ax2.set_xlabel('размер буфера (байт)')
    ax2.set_ylabel('время (сек)')
    ax2.set_title('время vs размер буфера LZSS')
    ax2.set_xscale('log', base=2)
    ax2.legend()
    ax2.grid(True)

    plt.tight_layout()
    out_path = os.path.join(output_dir, 'lzss_buffer_size.png')
    plt.savefig(out_path)
    plt.close()


if __name__ == '__main__':
    run(os.path.join(os.path.dirname(__file__), '..', 'test_data'))
