# LZW (Lempel-Ziv-Welch). начальный словарь - все одиночные байты

import struct
import math


def encode(data: bytes, max_dict_size: int = 65536) -> bytes:
    n = len(data)
    if n == 0:
        return struct.pack('>III', 0, max_dict_size, 0)

    dictionary = {bytes([i]): i for i in range(256)}
    next_code = 256

    codes = []
    current = bytes([data[0]])

    for i in range(1, n):
        char = bytes([data[i]])
        combined = current + char

        if combined in dictionary:
            current = combined
        else:
            codes.append(dictionary[current])
            if max_dict_size == 0 or next_code < max_dict_size:
                dictionary[combined] = next_code
                next_code += 1
            current = char

    codes.append(dictionary[current])

    max_code = max(codes) if codes else 255
    code_bytes = max(2, math.ceil(math.ceil(math.log2(max_code + 2)) / 8))
    code_bytes = min(code_bytes, 4)

    result = bytearray()
    result.extend(struct.pack('>III', n, max_dict_size, len(codes)))
    result.append(code_bytes)
    for code in codes:
        result.extend(code.to_bytes(code_bytes, 'big'))

    return bytes(result)


def decode(data: bytes) -> bytes:
    if len(data) < 13:
        return b''

    pos = 0
    orig_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4
    max_dict_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4
    num_codes = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4

    if orig_size == 0 or num_codes == 0:
        return b''

    code_bytes = data[pos]
    pos += 1

    codes = []
    for _ in range(num_codes):
        if pos + code_bytes > len(data):
            break
        code = int.from_bytes(data[pos:pos + code_bytes], 'big')
        pos += code_bytes
        codes.append(code)

    dictionary = {i: bytes([i]) for i in range(256)}
    next_code = 256

    result = bytearray()
    prev_entry = dictionary[codes[0]]
    result.extend(prev_entry)

    for i in range(1, len(codes)):
        code = codes[i]

        if code in dictionary:
            entry = dictionary[code]
        elif code == next_code:
            # код которого еще нет в словаре
            entry = prev_entry + prev_entry[0:1]
        else:
            entry = bytes([code]) if code < 256 else b''

        result.extend(entry)

        if max_dict_size == 0 or next_code < max_dict_size:
            dictionary[next_code] = prev_entry + entry[0:1]
            next_code += 1

        prev_entry = entry

    return bytes(result[:orig_size])
