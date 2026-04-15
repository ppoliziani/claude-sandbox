import pytest
from PIL import Image

from pixelate_tui.pixelate import pixelate


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_rgb_image(width: int = 100, height: int = 80, color: tuple = (128, 64, 32)) -> Image.Image:
    """Return a solid-colour RGB image for use in tests."""
    img = Image.new("RGB", (width, height), color)
    return img


# ---------------------------------------------------------------------------
# Cycle 1 – basic contract
# ---------------------------------------------------------------------------

class TestPixelateReturnsImage:
    def test_returns_pil_image(self):
        img = make_rgb_image()
        result = pixelate(img, block_size=10)
        assert isinstance(result, Image.Image)

    def test_preserves_width(self):
        img = make_rgb_image(width=100, height=80)
        result = pixelate(img, block_size=10)
        assert result.size[0] == 100

    def test_preserves_height(self):
        img = make_rgb_image(width=100, height=80)
        result = pixelate(img, block_size=10)
        assert result.size[1] == 80

    def test_preserves_mode(self):
        img = make_rgb_image()
        result = pixelate(img, block_size=10)
        assert result.mode == "RGB"


# ---------------------------------------------------------------------------
# Cycle 2 – block averaging
# ---------------------------------------------------------------------------

class TestBlockAveraging:
    def test_block_size_1_is_identity(self):
        """Block size 1 should produce a pixel-identical image."""
        img = make_rgb_image(width=4, height=4, color=(10, 20, 30))
        result = pixelate(img, block_size=1)
        assert list(result.get_flattened_data()) == list(img.get_flattened_data())

    def test_solid_colour_image_unchanged(self):
        """Pixelating a solid colour image must yield the same solid colour."""
        color = (200, 100, 50)
        img = make_rgb_image(width=30, height=30, color=color)
        result = pixelate(img, block_size=10)
        pixels = list(result.get_flattened_data())
        assert all(p == color for p in pixels)

    def test_block_pixels_are_uniform(self):
        """Every pixel within a block must share the same colour."""
        # Two-colour image: left half red, right half blue (20x10)
        img = Image.new("RGB", (20, 10), (255, 0, 0))
        for x in range(10, 20):
            for y in range(10):
                img.putpixel((x, y), (0, 0, 255))

        result = pixelate(img, block_size=10)

        # Left block – all pixels must be the same colour
        left_pixels = {result.getpixel((x, y)) for x in range(10) for y in range(10)}
        assert len(left_pixels) == 1, "Left block pixels are not uniform"

        # Right block – all pixels must be the same colour
        right_pixels = {result.getpixel((x, y)) for x in range(10, 20) for y in range(10)}
        assert len(right_pixels) == 1, "Right block pixels are not uniform"

    def test_block_colour_is_average_of_region(self):
        """Each block's colour must be the average of the original region's pixels."""
        # 2x2 image: top-left (0,0,0), top-right (100,100,100),
        #            bottom-left (0,0,0), bottom-right (100,100,100)
        img = Image.new("RGB", (2, 2))
        img.putpixel((0, 0), (0, 0, 0))
        img.putpixel((1, 0), (100, 100, 100))
        img.putpixel((0, 1), (0, 0, 0))
        img.putpixel((1, 1), (100, 100, 100))

        result = pixelate(img, block_size=2)

        # Average of 0 and 100 is 50
        for pixel in result.get_flattened_data():
            assert pixel == (50, 50, 50)
