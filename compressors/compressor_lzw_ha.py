import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from base_algorithms import lzw, ha


MAX_DICT_SIZE = 65536


def compress_bytes(data: bytes) -> bytes:
    return ha.encode(lzw.encode(data, MAX_DICT_SIZE))


def decompress_bytes(data: bytes) -> bytes:
    return lzw.decode(ha.decode(data))
