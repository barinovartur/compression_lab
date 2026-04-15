import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), 'test_data')
RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'results')


def run_bwt_banana_test():
    from base_algorithms.bwt import bwt_naive_encode, bwt_naive_decode_v1, bwt_naive_decode_v2

    data = b'banana'
    last_col, idx = bwt_naive_encode(data)
    decoded_v1 = bwt_naive_decode_v1(last_col, idx)
    decoded_v2 = bwt_naive_decode_v2(last_col, idx)

    print(f"BWT 'banana': last_col={last_col}, idx={idx}")
    print(f"  v1 (матрица): {decoded_v1} -> {'OK' if decoded_v1 == data else 'FAIL'}")
    print(f"  v2 (перестановка): {decoded_v2} -> {'OK' if decoded_v2 == data else 'FAIL'}")


def run_mtf_entropy_research():
    from lib.entropy import calculate_entropy
    from lib.utils import read_file
    from base_algorithms import bwt, mtf

    print("\nВлияние MTF на энтропию:")
    for filename in ['enwik7', 'russian_text.txt']:
        filepath = os.path.join(TEST_DATA_DIR, filename)
        if not os.path.exists(filepath):
            continue

        data = read_file(filepath)[:50000]
        h_orig = calculate_entropy(data, 1)
        h_mtf = calculate_entropy(mtf.encode(data), 1)
        h_bwt_mtf = calculate_entropy(mtf.encode(bwt.encode(data, 4096)), 1)

        print(f"  {filename}: H={h_orig:.3f} -> MTF={h_mtf:.3f} -> BWT+MTF={h_bwt_mtf:.3f}")


def run_arithmetic_precision_test():
    from base_algorithms.arithmetic import find_precision_limit

    print("\nАрифметическое кодирование - предел double:")
    results = find_precision_limit()
    for data_type, limit in results.items():
        print(f"  {data_type}: сходится при длине {limit}")


def run_rle_analysis():
    from base_algorithms import rle
    from lib.utils import read_file

    print("\nRLE коэффициенты сжатия:")
    for filename in ['enwik7', 'russian_text.txt', 'mmc.exe',
                     'bw_image.raw', 'gray_image.raw', 'color_image.raw']:
        filepath = os.path.join(TEST_DATA_DIR, filename)
        if not os.path.exists(filepath):
            continue
        data = read_file(filepath)
        compressed = rle.encode(data)
        ratio = len(data) / len(compressed) if compressed else 0
        print(f"  {filename}: {ratio:.3f}")


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    any_missing = any(
        not os.path.exists(os.path.join(TEST_DATA_DIR, f))
        for f in ['enwik7', 'russian_text.txt', 'mmc.exe',
                  'bw_image.raw', 'gray_image.raw', 'color_image.raw']
    )
    if any_missing:
        from test_data.prepare_test_data import prepare_all
        prepare_all()

    run_bwt_banana_test()
    run_rle_analysis()
    run_mtf_entropy_research()
    run_arithmetic_precision_test()

    from research.entropy_vs_symbol_length import run as run_entropy_symbol
    from research.entropy_vs_block_size import run as run_entropy_block
    from research.lzss_buffer_size import run as run_lzss
    from research.lzw_dict_size import run as run_lzw

    print("\nСтроим графики...")
    run_entropy_symbol(TEST_DATA_DIR, RESULTS_DIR)
    run_entropy_block(TEST_DATA_DIR, RESULTS_DIR)
    run_lzss(TEST_DATA_DIR, RESULTS_DIR)
    run_lzw(TEST_DATA_DIR, RESULTS_DIR)
    print("Готово.")


if __name__ == '__main__':
    main()
