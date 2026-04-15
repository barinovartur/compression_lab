import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from base_algorithms import rle


def compress_bytes(data: bytes) -> bytes:
    return rle.encode(data)


def decompress_bytes(data: bytes) -> bytes:
    return rle.decode(data)
