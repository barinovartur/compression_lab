# MTF (Move-to-Front)


def encode(data: bytes) -> bytes:
    alphabet = list(range(256))
    result = bytearray(len(data))

    for i, byte in enumerate(data):
        idx = alphabet.index(byte)
        result[i] = idx
        alphabet.pop(idx)
        alphabet.insert(0, byte)

    return bytes(result)


def decode(data: bytes) -> bytes:
    alphabet = list(range(256))
    result = bytearray(len(data))

    for i, idx in enumerate(data):
        byte = alphabet[idx]
        result[i] = byte
        alphabet.pop(idx)
        alphabet.insert(0, byte)

    return bytes(result)
