def read_file(filepath: str) -> bytes:
    with open(filepath, 'rb') as f:
        return f.read()


def write_file(filepath: str, data: bytes):
    with open(filepath, 'wb') as f:
        f.write(data)


def compression_ratio(original_size: int, compressed_size: int) -> float:
    if compressed_size == 0:
        return float('inf')
    return original_size / compressed_size
