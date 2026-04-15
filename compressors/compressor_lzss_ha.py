import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from base_algorithms import lzss, ha


BUFFER_SIZE = 4096
LOOKAHEAD_SIZE = 18


def compress_bytes(data: bytes) -> bytes:
    return ha.encode(lzss.encode(data, BUFFER_SIZE, LOOKAHEAD_SIZE))


def decompress_bytes(data: bytes) -> bytes:
    return lzss.decode(ha.decode(data))
