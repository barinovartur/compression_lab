# запуск всех 9 компрессоров на всех тестовых файлах

import os
import sys
import time
import csv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib.utils import read_file, write_file, compression_ratio
from compressors import (
    compressor_ha,
    compressor_rle,
    compressor_bwt_rle,
    compressor_bwt_mtf_ha,
    compressor_bwt_mtf_rle_ha,
    compressor_lzss,
    compressor_lzss_ha,
    compressor_lzw,
    compressor_lzw_ha,
)

TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), 'test_data')
RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'results')
COMPRESSED_DIR = os.path.join(RESULTS_DIR, 'compressed')
DECOMPRESSED_DIR = os.path.join(RESULTS_DIR, 'decompressed')

COMPRESSORS = {
    'HA': compressor_ha,
    'RLE': compressor_rle,
    'BWT+RLE': compressor_bwt_rle,
    'BWT+MTF+HA': compressor_bwt_mtf_ha,
    'BWT+MTF+RLE+HA': compressor_bwt_mtf_rle_ha,
    'LZSS': compressor_lzss,
    'LZSS+HA': compressor_lzss_ha,
    'LZW': compressor_lzw,
    'LZW+HA': compressor_lzw_ha,
}

TEST_FILES = [
    'enwik7',
    'russian_text.txt',
    'mmc.exe',
    'bw_image.raw',
    'gray_image.raw',
    'color_image.raw',
]


def run_all():
    os.makedirs(COMPRESSED_DIR, exist_ok=True)
    os.makedirs(DECOMPRESSED_DIR, exist_ok=True)

    results = []

    for name, comp in COMPRESSORS.items():
        for test_file in TEST_FILES:
            data = read_file(os.path.join(TEST_DATA_DIR, test_file))
            safe = name.replace('+', '_')

            start = time.perf_counter()
            compressed = comp.compress_bytes(data)
            elapsed = time.perf_counter() - start

            write_file(os.path.join(COMPRESSED_DIR, f"{safe}_{test_file}.compressed"), compressed)
            decompressed = comp.decompress_bytes(compressed)
            write_file(os.path.join(DECOMPRESSED_DIR, f"{safe}_{test_file}.decompressed"), decompressed)

            ok = data == decompressed
            ratio = compression_ratio(len(data), len(compressed))
            results.append([name, test_file, len(data), len(compressed), f"{ratio:.3f}", ok, f"{elapsed:.2f}"])
            print(f"{name} {test_file}: ratio={ratio:.3f} {'OK' if ok else 'FAIL'} {elapsed:.2f}s")

    with open(os.path.join(RESULTS_DIR, 'results.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['compressor', 'file', 'orig_size', 'comp_size', 'ratio', 'correct', 'time'])
        writer.writerows(results)

    correct = sum(1 for r in results if r[5])
    print(f"\nвсего {len(results)}, корректных {correct}")


if __name__ == '__main__':
    run_all()
