# RLE: этап A - базовый, B - с литералами, C - параметризованный (Ms, Mc)

import struct
from lib.bitstream import BitWriter, BitReader


# этап A: базовый RLE (счетчик + символ)
def encode_basic(data: bytes) -> bytes:
    if not data:
        return b''

    result = bytearray()
    i = 0
    n = len(data)

    while i < n:
        current = data[i]
        count = 1
        while i + count < n and data[i + count] == current and count < 255:
            count += 1
        result.append(count)
        result.append(current)
        i += count

    return bytes(result)


def decode_basic(data: bytes) -> bytes:
    if not data:
        return b''

    result = bytearray()
    i = 0
    while i < len(data):
        count = data[i]
        symbol = data[i + 1]
        result.extend(bytes([symbol]) * count)
        i += 2

    return bytes(result)


# этап B: с литералами (старший бит управляет: 0 - повтор, 1 - литерал)
def encode_with_literals(data: bytes) -> bytes:
    if not data:
        return b''

    result = bytearray()
    i = 0
    n = len(data)

    while i < n:
        if i + 1 < n and data[i] == data[i + 1]:
            current = data[i]
            count = 1
            while i + count < n and data[i + count] == current and count < 127:
                count += 1
            result.append(count)
            result.append(current)
            i += count
        else:
            start = i
            while i < n and (i + 1 >= n or data[i] != data[i + 1]):
                i += 1
                if i - start >= 127:
                    break
            length = i - start
            result.append(0x80 | length)
            result.extend(data[start:start + length])

    return bytes(result)


def decode_with_literals(data: bytes) -> bytes:
    if not data:
        return b''

    result = bytearray()
    i = 0
    n = len(data)

    while i < n:
        control = data[i]
        i += 1
        if control & 0x80:
            length = control & 0x7F
            result.extend(data[i:i + length])
            i += length
        else:
            count = control
            symbol = data[i]
            i += 1
            result.extend(bytes([symbol]) * count)

    return bytes(result)


# этап C: параметризованный (ms - бит на символ, mc - бит на счетчик)
def encode_parametric(data: bytes, ms: int = 8, mc: int = 8):
    if not data:
        return b'', 0

    symbol_bytes = ms // 8
    if ms % 8 != 0 or symbol_bytes == 0:
        raise ValueError("ms должно быть кратно 8 и > 0")

    n = len(data)
    trimmed = (n // symbol_bytes) * symbol_bytes
    symbols = []
    for i in range(0, trimmed, symbol_bytes):
        symbols.append(data[i:i + symbol_bytes])

    if not symbols:
        return b'', 0

    max_run = (1 << (mc - 1)) - 1 if mc > 1 else (1 << mc) - 1
    use_literals = mc > 1

    writer = BitWriter()
    i = 0
    num_symbols = len(symbols)

    while i < num_symbols:
        if i + 1 < num_symbols and symbols[i] == symbols[i + 1]:
            current = symbols[i]
            count = 1
            limit = max_run if use_literals else (1 << mc) - 1
            while i + count < num_symbols and symbols[i + count] == current and count < limit:
                count += 1
            writer.write_bits(count, mc)
            writer.write_bytes(current)
            i += count
        elif use_literals:
            start = i
            while i < num_symbols and (i + 1 >= num_symbols or symbols[i] != symbols[i + 1]):
                i += 1
                if i - start >= max_run:
                    break
            length = i - start
            writer.write_bits((1 << (mc - 1)) | length, mc)
            for j in range(start, start + length):
                writer.write_bytes(symbols[j])
        else:
            writer.write_bits(1, mc)
            writer.write_bytes(symbols[i])
            i += 1

    return writer.flush()


def decode_parametric(bit_data: bytes, padding: int, ms: int = 8, mc: int = 8) -> bytes:
    if not bit_data:
        return b''

    symbol_bytes = ms // 8
    use_literals = mc > 1

    reader = BitReader(bit_data, padding)
    result = bytearray()

    while reader.bits_remaining() >= mc + ms:
        control = reader.read_bits(mc)

        if use_literals and (control & (1 << (mc - 1))):
            length = control & ((1 << (mc - 1)) - 1)
            for _ in range(length):
                if reader.bits_remaining() < ms:
                    break
                symbol = reader.read_bytes(symbol_bytes)
                result.extend(symbol)
        else:
            count = control
            if count == 0:
                break
            if reader.bits_remaining() < ms:
                break
            symbol = reader.read_bytes(symbol_bytes)
            result.extend(symbol * count)

    return bytes(result)


# обертки с заголовком: [orig_size:4][ms:1][mc:1][padding:1][данные]
def encode(data: bytes, ms: int = 8, mc: int = 8) -> bytes:
    orig_size = len(data)

    if ms == 8 and mc == 8:
        encoded = encode_with_literals(data)
        padding = 0
    else:
        encoded, padding = encode_parametric(data, ms, mc)

    header = struct.pack('>I', orig_size) + struct.pack('BBB', ms, mc, padding)
    return header + encoded


def decode(data: bytes) -> bytes:
    if len(data) < 7:
        return b''
    orig_size = struct.unpack('>I', data[:4])[0]
    ms, mc, padding = struct.unpack('BBB', data[4:7])
    payload = data[7:]

    if ms == 8 and mc == 8:
        decoded = decode_with_literals(payload)
    else:
        decoded = decode_parametric(payload, padding, ms, mc)

    return decoded[:orig_size]
