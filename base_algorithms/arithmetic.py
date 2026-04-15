# арифметическое кодирование

from collections import Counter


def build_probability_model(data: bytes) -> dict:
    freq = Counter(data)
    total = len(data)

    cum_prob = {}
    cumulative = 0.0
    for s in sorted(freq.keys()):
        low = cumulative
        high = cumulative + freq[s] / total
        cum_prob[s] = (low, high)
        cumulative = high

    return cum_prob


def encode(data: bytes, model: dict = None):
    if not data:
        return 0.0, {}, 0

    if model is None:
        model = build_probability_model(data)

    low = 0.0
    high = 1.0

    for byte in data:
        if byte not in model:
            continue
        range_width = high - low
        sym_low, sym_high = model[byte]
        high = low + range_width * sym_high
        low = low + range_width * sym_low

    code = (low + high) / 2.0
    return code, model, len(data)


def decode(code: float, model: dict, length: int) -> bytes:
    if length == 0 or not model:
        return b''

    result = bytearray()
    for _ in range(length):
        for symbol, (sym_low, sym_high) in model.items():
            if sym_low <= code < sym_high:
                result.append(symbol)
                code = (code - sym_low) / (sym_high - sym_low)
                break
        else:
            break

    return bytes(result)


def find_precision_limit():
    # ищем длину строки, при которой границы low и high совпадают в double
    import random
    random.seed(42)

    results = {}

    # случайные байты
    for length in range(1, 50):
        data = bytes(random.getrandbits(8) for _ in range(length))
        model = build_probability_model(data)

        low = 0.0
        high = 1.0
        for byte in data:
            range_width = high - low
            sym_low, sym_high = model[byte]
            high = low + range_width * sym_high
            low = low + range_width * sym_low
            if low == high:
                if 'random' not in results:
                    results['random'] = length
                break

        if 'random' not in results and length == 49:
            results['random'] = f'>{length}'

    # английский текст
    text = b"the quick brown fox jumps over the lazy dog and then does it again many times"
    model = build_probability_model(text)
    for length in range(1, len(text)):
        data = text[:length]
        low = 0.0
        high = 1.0
        for byte in data:
            range_width = high - low
            sym_low, sym_high = model[byte]
            high = low + range_width * sym_high
            low = low + range_width * sym_low
            if low == high:
                if 'english' not in results:
                    results['english'] = length
                break

    return results
