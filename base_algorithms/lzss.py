# LZSS: 1 бит флаг + либо литерал (8 бит), либо ссылка (offset, length)

import struct
import math
from collections import defaultdict
from lib.bitstream import BitWriter, BitReader


MIN_MATCH_LENGTH = 3


def _hash3(data, pos):
    # хеш по 3 байтам для быстрого поиска совпадений
    if pos + 3 > len(data):
        return None
    h = data[pos]
    h = ((h << 5) + h + data[pos + 1]) & 0xFFFFFFFF
    h = ((h << 5) + h + data[pos + 2]) & 0xFFFFFFFF
    return h


def encode(data: bytes, buffer_size: int = 4096, lookahead_size: int = 18) -> bytes:
    n = len(data)

    offset_bits = max(1, math.ceil(math.log2(buffer_size + 1))) if buffer_size > 0 else 12
    length_bits = max(1, math.ceil(math.log2(lookahead_size + 1))) if lookahead_size > 0 else 5

    header = struct.pack('>IHH', n, buffer_size, lookahead_size)

    if n == 0:
        return header + bytes([0, 0])

    writer = BitWriter()
    hash_table = defaultdict(list)
    i = 0

    while i < n:
        best_offset = 0
        best_length = 0

        h = _hash3(data, i)
        if h is not None:
            search_start = max(0, i - buffer_size)
            for j in reversed(hash_table.get(h, [])):
                if j < search_start:
                    break
                length = 0
                max_len = min(lookahead_size, n - i)
                while length < max_len:
                    if data[j + (length % (i - j))] == data[i + length]:
                        length += 1
                    else:
                        break
                if length > best_length:
                    best_length = length
                    best_offset = i - j
                    if best_length >= lookahead_size:
                        break

        if best_length >= MIN_MATCH_LENGTH:
            writer.write_bit(1)
            writer.write_bits(best_offset, offset_bits)
            writer.write_bits(best_length, length_bits)
            for k in range(i, i + best_length):
                hk = _hash3(data, k)
                if hk is not None:
                    hash_table[hk].append(k)
            i += best_length
        else:
            writer.write_bit(0)
            writer.write_bits(data[i], 8)
            hk = _hash3(data, i)
            if hk is not None:
                hash_table[hk].append(i)
            i += 1

    bit_data, padding = writer.flush()

    result = bytearray(header)
    result.append(padding)
    result.extend(bit_data)
    return bytes(result)


def decode(data: bytes) -> bytes:
    if len(data) < 9:
        return b''

    pos = 0
    orig_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4
    buffer_size = struct.unpack('>H', data[pos:pos + 2])[0]
    pos += 2
    lookahead_size = struct.unpack('>H', data[pos:pos + 2])[0]
    pos += 2

    if orig_size == 0:
        return b''

    offset_bits = max(1, math.ceil(math.log2(buffer_size + 1))) if buffer_size > 0 else 12
    length_bits = max(1, math.ceil(math.log2(lookahead_size + 1))) if lookahead_size > 0 else 5

    padding = data[pos]
    pos += 1
    bit_data = data[pos:]

    reader = BitReader(bit_data, padding)
    result = bytearray()

    while len(result) < orig_size and reader.bits_remaining() > 0:
        flag = reader.read_bit()

        if flag == 1:
            if reader.bits_remaining() < offset_bits + length_bits:
                break
            offset = reader.read_bits(offset_bits)
            length = reader.read_bits(length_bits)
            start = len(result) - offset
            for k in range(length):
                result.append(result[start + k])
        else:
            if reader.bits_remaining() < 8:
                break
            literal = reader.read_bits(8)
            result.append(literal)

    return bytes(result[:orig_size])
