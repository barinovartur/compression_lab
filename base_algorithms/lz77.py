# LZ77 - кодирование тройками (offset, length, next_char)

import struct
from collections import defaultdict


def _build_hash(data, pos, min_len=3):
    if pos + min_len > len(data):
        return None
    h = data[pos]
    for k in range(1, min_len):
        h = ((h << 5) + h + data[pos + k]) & 0xFFFFFFFF
    return h


# формат: [orig_size:4][buffer_size:2][lookahead_size:2][тройки: offset:2 + length:1 + next_char:1]
def encode(data: bytes, buffer_size: int = 4096, lookahead_size: int = 18) -> bytes:
    n = len(data)
    if n == 0:
        return struct.pack('>IHH', 0, buffer_size, lookahead_size)

    result = bytearray()
    result.extend(struct.pack('>IHH', n, buffer_size, lookahead_size))

    hash_table = defaultdict(list)
    i = 0

    while i < n:
        best_offset = 0
        best_length = 0

        h = _build_hash(data, i, 3)
        if h is not None:
            search_start = max(0, i - buffer_size)
            candidates = hash_table.get(h, [])

            for j in reversed(candidates):
                if j < search_start:
                    break

                length = 0
                max_len = min(lookahead_size, n - i - 1)

                while length < max_len and data[j + length] == data[i + length]:
                    length += 1
                    if j + length >= i:
                        break

                if length > best_length:
                    best_length = length
                    best_offset = i - j
                    if best_length >= lookahead_size:
                        break

        next_idx = i + best_length
        next_char = data[next_idx] if next_idx < n else 0

        result.extend(struct.pack('>HB', best_offset, best_length))
        result.append(next_char)

        for k in range(i, min(i + best_length + 1, n)):
            hk = _build_hash(data, k, 3)
            if hk is not None:
                hash_table[hk].append(k)

        i += best_length + 1

    return bytes(result)


def decode(data: bytes) -> bytes:
    if len(data) < 8:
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

    result = bytearray()

    while pos + 3 < len(data) and len(result) < orig_size:
        offset = struct.unpack('>H', data[pos:pos + 2])[0]
        pos += 2
        length = data[pos]
        pos += 1
        next_char = data[pos]
        pos += 1

        if offset > 0 and length > 0:
            start = len(result) - offset
            for k in range(length):
                result.append(result[start + k])

        if len(result) < orig_size:
            result.append(next_char)

    return bytes(result[:orig_size])
