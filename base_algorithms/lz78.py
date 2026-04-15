# LZ78 - словарный алгоритм, кодирует парами (dict_index, next_char)
# начальный словарь пуст, декодер восстанавливает его сам

import struct
import math


def encode(data: bytes, max_dict_size: int = 0) -> bytes:
    # max_dict_size=0 - без ограничения
    n = len(data)

    if n == 0:
        return struct.pack('>III', 0, max_dict_size, 0)

    dictionary = {}
    next_index = 1
    pairs = []
    i = 0

    while i < n:
        current = b''
        dict_idx = 0

        while i < n:
            new = current + bytes([data[i]])
            if new in dictionary:
                dict_idx = dictionary[new]
                current = new
                i += 1
            else:
                pairs.append((dict_idx, data[i]))
                dictionary[new] = next_index
                next_index += 1
                i += 1

                if max_dict_size > 0 and len(dictionary) >= max_dict_size:
                    dictionary.clear()
                    next_index = 1

                break
        else:
            if current:
                pairs.append((dict_idx, 0))

    max_index = max((p[0] for p in pairs), default=0)
    index_bytes = max(1, math.ceil(math.ceil(math.log2(max_index + 2)) / 8)) if max_index > 0 else 1
    index_bytes = min(index_bytes, 4)

    result = bytearray()
    result.extend(struct.pack('>III', n, max_dict_size, len(pairs)))
    result.append(index_bytes)

    for idx, char in pairs:
        result.extend(idx.to_bytes(index_bytes, 'big'))
        result.append(char)

    return bytes(result)


def decode(data: bytes) -> bytes:
    if len(data) < 13:
        return b''

    pos = 0
    orig_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4
    max_dict_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4
    num_pairs = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4

    if orig_size == 0:
        return b''

    index_bytes = data[pos]
    pos += 1

    dictionary = {0: b''}
    next_index = 1
    result = bytearray()

    for _ in range(num_pairs):
        if pos + index_bytes + 1 > len(data):
            break

        dict_idx = int.from_bytes(data[pos:pos + index_bytes], 'big')
        pos += index_bytes
        char = data[pos]
        pos += 1

        base = dictionary.get(dict_idx, b'')
        new_entry = base + bytes([char])
        result.extend(new_entry)

        dictionary[next_index] = new_entry
        next_index += 1

        if max_dict_size > 0 and len(dictionary) - 1 >= max_dict_size:
            dictionary = {0: b''}
            next_index = 1

    return bytes(result[:orig_size])
