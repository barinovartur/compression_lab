# генерация raw-изображений из исходного JPG

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from lib.raw_converter import image_to_raw, TYPE_BW, TYPE_GRAY, TYPE_COLOR

TEST_DATA_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_IMAGE = 'cats_colors.JPG'


def prepare_images():
    source_path = os.path.join(TEST_DATA_DIR, SOURCE_IMAGE)

    bw_path = os.path.join(TEST_DATA_DIR, 'bw_image.raw')
    gray_path = os.path.join(TEST_DATA_DIR, 'gray_image.raw')
    color_path = os.path.join(TEST_DATA_DIR, 'color_image.raw')

    max_size = (1200, 1200)

    w, h, _ = image_to_raw(source_path, color_path, TYPE_COLOR, max_size=max_size)
    print(f"  color_image.raw: {os.path.getsize(color_path)} байт ({w}x{h})")

    w, h, _ = image_to_raw(source_path, gray_path, TYPE_GRAY, max_size=max_size)
    print(f"  gray_image.raw: {os.path.getsize(gray_path)} байт ({w}x{h})")

    w, h, _ = image_to_raw(source_path, bw_path, TYPE_BW, max_size=max_size)
    print(f"  bw_image.raw: {os.path.getsize(bw_path)} байт ({w}x{h})")


def prepare_all():
    prepare_images()


if __name__ == '__main__':
    prepare_all()
