import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from base_algorithms import bwt, mtf, rle, ha


BLOCK_SIZE = 4096


def compress_bytes(data: bytes) -> bytes:
    return ha.encode(rle.encode(mtf.encode(bwt.encode(data, BLOCK_SIZE))))


def decompress_bytes(data: bytes) -> bytes:
    return bwt.decode(mtf.decode(rle.decode(ha.decode(data))))
