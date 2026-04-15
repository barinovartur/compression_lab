# алгоритм Хаффмана (канонические коды)

import heapq
import struct
from collections import Counter
from lib.bitstream import BitWriter, BitReader


class HuffNode:
    def __init__(self, symbol=None, freq=0, left=None, right=None):
        self.symbol = symbol
        self.freq = freq
        self.left = left
        self.right = right

    def is_leaf(self):
        return self.left is None and self.right is None

    def __lt__(self, other):
        return self.freq < other.freq


def build_tree(freq_table):
    if not freq_table:
        return None

    heap = [HuffNode(symbol=s, freq=f) for s, f in freq_table.items()]
    heapq.heapify(heap)

    if len(heap) == 1:
        node = heapq.heappop(heap)
        return HuffNode(freq=node.freq, left=node)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffNode(freq=left.freq + right.freq, left=left, right=right)
        heapq.heappush(heap, merged)

    return heap[0]


def get_code_lengths(root):
    lengths = {}
    if root is None:
        return lengths

    def traverse(node, depth):
        if node.is_leaf():
            lengths[node.symbol] = max(depth, 1)
            return
        if node.left:
            traverse(node.left, depth + 1)
        if node.right:
            traverse(node.right, depth + 1)

    traverse(root, 0)
    return lengths


def build_canonical_codes(code_lengths):
    if not code_lengths:
        return {}

    sorted_symbols = sorted(code_lengths.items(), key=lambda x: (x[1], x[0]))

    codes = {}
    code = 0
    prev_length = sorted_symbols[0][1]

    for symbol, length in sorted_symbols:
        if length > prev_length:
            code <<= (length - prev_length)
            prev_length = length
        codes[symbol] = format(code, f'0{length}b')
        code += 1

    return codes


def serialize_code_lengths(code_lengths):
    # 256 байт - длины кодов для символов 0..255
    result = bytearray(256)
    for symbol, length in code_lengths.items():
        result[symbol] = length
    return bytes(result)


def deserialize_code_lengths(data):
    lengths = {}
    for i in range(256):
        if data[i] > 0:
            lengths[i] = data[i]
    return lengths


def encode(data: bytes) -> bytes:
    if not data:
        return b''

    freq = Counter(data)
    tree = build_tree(freq)
    lengths = get_code_lengths(tree)
    codes = build_canonical_codes(lengths)

    writer = BitWriter()
    for byte in data:
        for bit in codes[byte]:
            writer.write_bit(int(bit))

    bit_data, padding = writer.flush()

    result = bytearray()
    result.extend(struct.pack('>I', len(data)))
    result.extend(serialize_code_lengths(lengths))
    result.append(padding)
    result.extend(bit_data)

    return bytes(result)


def decode(data: bytes) -> bytes:
    if not data:
        return b''

    pos = 0
    orig_size = struct.unpack('>I', data[pos:pos + 4])[0]
    pos += 4

    lengths = deserialize_code_lengths(data[pos:pos + 256])
    pos += 256

    padding = data[pos]
    pos += 1

    bit_data = data[pos:]

    if not lengths:
        return b''

    codes = build_canonical_codes(lengths)
    decode_table = {code: symbol for symbol, code in codes.items()}

    reader = BitReader(bit_data, padding)
    result = bytearray()
    current_code = ''
    max_code_len = max(lengths.values())

    while len(result) < orig_size:
        if reader.bits_remaining() <= 0:
            break
        current_code += str(reader.read_bit())
        if current_code in decode_table:
            result.append(decode_table[current_code])
            current_code = ''
        elif len(current_code) > max_code_len:
            break

    return bytes(result)
