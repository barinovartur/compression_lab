# побитовый ввод/вывод


class BitWriter:
    def __init__(self):
        self._buffer = bytearray()
        self._current_byte = 0
        self._bit_pos = 0

    def write_bit(self, bit: int):
        self._current_byte = (self._current_byte << 1) | (bit & 1)
        self._bit_pos += 1
        if self._bit_pos == 8:
            self._buffer.append(self._current_byte)
            self._current_byte = 0
            self._bit_pos = 0

    def write_bits(self, value: int, num_bits: int):
        for i in range(num_bits - 1, -1, -1):
            self.write_bit((value >> i) & 1)

    def write_bytes(self, data: bytes):
        for b in data:
            self.write_bits(b, 8)

    def flush(self):
        # возвращает (данные, padding)
        padding = 0
        if self._bit_pos > 0:
            padding = 8 - self._bit_pos
            self._current_byte <<= padding
            self._buffer.append(self._current_byte)
            self._current_byte = 0
            self._bit_pos = 0
        return bytes(self._buffer), padding


class BitReader:
    def __init__(self, data: bytes, padding: int = 0):
        self._data = data
        self._total_bits = len(data) * 8 - padding
        self._pos = 0

    def read_bit(self) -> int:
        if self._pos >= self._total_bits:
            raise EOFError("больше нет битов")
        byte_idx = self._pos // 8
        bit_idx = 7 - (self._pos % 8)
        self._pos += 1
        return (self._data[byte_idx] >> bit_idx) & 1

    def read_bits(self, num_bits: int) -> int:
        value = 0
        for _ in range(num_bits):
            value = (value << 1) | self.read_bit()
        return value

    def read_bytes(self, num_bytes: int) -> bytes:
        result = bytearray()
        for _ in range(num_bytes):
            result.append(self.read_bits(8))
        return bytes(result)

    def bits_remaining(self) -> int:
        return self._total_bits - self._pos
