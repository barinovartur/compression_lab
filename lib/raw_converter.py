# конвертация изображений в свой raw-формат
# формат: [тип:1][ширина:4][высота:4][пиксели]
# тип: 1 - ЧБ, 2 - серое, 3 - цветное

import struct
from PIL import Image

TYPE_BW = 1
TYPE_GRAY = 2
TYPE_COLOR = 3


def image_to_raw(input_path: str, output_path: str, img_type: int, max_size=None):
    img = Image.open(input_path)

    if max_size is not None:
        max_w, max_h = max_size
        w, h = img.size
        if w > max_w or h > max_h:
            ratio = min(max_w / w, max_h / h)
            img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

    if img_type == TYPE_BW:
        img = img.convert('L')
        pixels = img.tobytes()
        # бинаризация по порогу 128
        pixels = bytes(255 if p >= 128 else 0 for p in pixels)
        bpp = 1
    elif img_type == TYPE_GRAY:
        img = img.convert('L')
        pixels = img.tobytes()
        bpp = 1
    elif img_type == TYPE_COLOR:
        img = img.convert('RGB')
        pixels = img.tobytes()
        bpp = 3
    else:
        raise ValueError(f"неизвестный тип: {img_type}")

    width, height = img.size

    with open(output_path, 'wb') as f:
        f.write(struct.pack('B', img_type))
        f.write(struct.pack('>II', width, height))
        f.write(pixels)

    return width, height, bpp
