from PIL import Image


def pixelate(image: Image.Image, block_size: int) -> Image.Image:
    """Return a new image with classic block-mosaic pixelation applied.

    Each block_size × block_size region is replaced by its average colour.
    The output has the same dimensions and mode as the input.
    """
    if block_size <= 1:
        return image.copy()

    width, height = image.size
    result = image.copy()

    for top in range(0, height, block_size):
        for left in range(0, width, block_size):
            right = min(left + block_size, width)
            bottom = min(top + block_size, height)

            region = image.crop((left, top, right, bottom))
            avg_color = _average_color(region)

            for x in range(left, right):
                for y in range(top, bottom):
                    result.putpixel((x, y), avg_color)

    return result


def _average_color(region: Image.Image) -> tuple:
    """Return the per-channel average colour of a PIL Image region."""
    pixels = list(region.get_flattened_data())
    n = len(pixels)
    channels = len(pixels[0])
    avg = tuple(round(sum(p[c] for p in pixels) / n) for c in range(channels))
    return avg
