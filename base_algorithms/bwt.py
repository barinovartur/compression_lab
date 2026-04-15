# BWT (Burrows-Wheeler Transform)

import struct


# наивное BWT через матрицу циклических сдвигов
def bwt_naive_encode(data: bytes):
    n = len(data)
    if n == 0:
        return b'', 0

    indices = list(range(n))
    indices.sort(key=lambda i: data[i:] + data[:i])

    last_column = bytes(data[(i - 1) % n] for i in indices)
    original_index = indices.index(0)

    return last_column, original_index


# обратное BWT через построение матрицы (медленный вариант)
def bwt_naive_decode_v1(last_column: bytes, original_index: int) -> bytes:
    n = len(last_column)
    if n == 0:
        return b''

    table = [b''] * n
    for _ in range(n):
        table = [bytes([last_column[i]]) + table[i] for i in range(n)]
        table.sort()

    return table[original_index]


# обратное BWT через вектор перестановки (быстрый вариант)
def bwt_naive_decode_v2(last_column: bytes, original_index: int) -> bytes:
    n = len(last_column)
    if n == 0:
        return b''

    count = [0] * 256
    for b in last_column:
        count[b] += 1

    cumsum = [0] * 256
    total = 0
    for i in range(256):
        cumsum[i] = total
        total += count[i]

    T = [0] * n
    pos = list(cumsum)
    for i in range(n):
        symbol = last_column[i]
        T[i] = pos[symbol]
        pos[symbol] += 1

    result = bytearray(n)
    idx = original_index
    for i in range(n - 1, -1, -1):
        result[i] = last_column[idx]
        idx = T[idx]

    return bytes(result)


# суффиксный массив с удвоением длины префикса
def build_suffix_array(data: bytes):
    n = len(data)
    if n == 0:
        return []

    sa = list(range(n))
    rank = list(data)
    tmp = [0] * n

    k = 1
    while k < n:
        def sort_key(i):
            return (rank[i], rank[(i + k) % n])

        sa.sort(key=sort_key)

        tmp[sa[0]] = 0
        for i in range(1, n):
            tmp[sa[i]] = tmp[sa[i - 1]]
            if sort_key(sa[i]) != sort_key(sa[i - 1]):
                tmp[sa[i]] += 1

        rank = tmp[:]

        if rank[sa[-1]] == n - 1:
            break

        k *= 2

    return sa


def bwt_efficient_encode(data: bytes):
    if not data:
        return b'', 0

    sa = build_suffix_array(data)
    n = len(data)
    last_column = bytes(data[(sa[i] - 1) % n] for i in range(n))
    original_index = sa.index(0)

    return last_column, original_index


def bwt_encode(data: bytes):
    if len(data) <= 256:
        return bwt_naive_encode(data)
    return bwt_efficient_encode(data)


def bwt_decode(last_column: bytes, original_index: int) -> bytes:
    return bwt_naive_decode_v2(last_column, original_index)


# блочное BWT для больших файлов: [total_size:4][block_size:4][orig_idx:4 + блок]*
def encode(data: bytes, block_size: int = 4096) -> bytes:
    n = len(data)
    result = bytearray()
    result.extend(struct.pack('>II', n, block_size))

    for start in range(0, n, block_size):
        block = data[start:start + block_size]
        last_col, orig_idx = bwt_encode(block)
        result.extend(struct.pack('>I', orig_idx))
        result.extend(last_col)

    return bytes(result)


def decode(data: bytes) -> bytes:
    total_size, block_size = struct.unpack('>II', data[:8])
    pos = 8
    result = bytearray()

    remaining = total_size
    while remaining > 0:
        orig_idx = struct.unpack('>I', data[pos:pos + 4])[0]
        pos += 4
        current_block_size = min(block_size, remaining)
        last_col = data[pos:pos + current_block_size]
        pos += current_block_size

        decoded = bwt_decode(last_col, orig_idx)
        result.extend(decoded)
        remaining -= current_block_size

    return bytes(result)
