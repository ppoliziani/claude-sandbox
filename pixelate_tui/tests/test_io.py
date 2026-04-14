import pytest
from pathlib import Path
from PIL import Image

from pixelate_tui.io import load_image, save_image


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_rgb_image(width: int = 40, height: int = 30) -> Image.Image:
    img = Image.new("RGB", (width, height), (100, 150, 200))
    return img


# ---------------------------------------------------------------------------
# Cycle 3 – load_image
# ---------------------------------------------------------------------------

class TestLoadImage:
    def test_load_jpeg(self, tmp_path):
        path = tmp_path / "sample.jpg"
        make_rgb_image().save(path, format="JPEG")
        result = load_image(path)
        assert isinstance(result, Image.Image)

    def test_load_png(self, tmp_path):
        path = tmp_path / "sample.png"
        make_rgb_image().save(path, format="PNG")
        result = load_image(path)
        assert isinstance(result, Image.Image)

    def test_load_preserves_dimensions(self, tmp_path):
        path = tmp_path / "sample.png"
        img = make_rgb_image(width=60, height=45)
        img.save(path)
        result = load_image(path)
        assert result.size == (60, 45)

    def test_load_unsupported_format_raises(self, tmp_path):
        path = tmp_path / "file.bmp"
        make_rgb_image().save(path, format="BMP")
        with pytest.raises(ValueError, match="Unsupported"):
            load_image(path)

    def test_load_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_image(tmp_path / "ghost.png")


# ---------------------------------------------------------------------------
# Cycle 3 – save_image
# ---------------------------------------------------------------------------

class TestSaveImage:
    def test_save_as_jpeg(self, tmp_path):
        out = tmp_path / "out.jpg"
        save_image(make_rgb_image(), out, fmt="JPEG")
        assert out.exists()
        reopened = Image.open(out)
        assert reopened.format == "JPEG"

    def test_save_as_png(self, tmp_path):
        out = tmp_path / "out.png"
        save_image(make_rgb_image(), out, fmt="PNG")
        assert out.exists()
        reopened = Image.open(out)
        assert reopened.format == "PNG"

    def test_save_creates_parent_dirs(self, tmp_path):
        out = tmp_path / "deep" / "nested" / "out.png"
        save_image(make_rgb_image(), out, fmt="PNG")
        assert out.exists()

    def test_save_unsupported_format_raises(self, tmp_path):
        out = tmp_path / "out.bmp"
        with pytest.raises(ValueError, match="Unsupported"):
            save_image(make_rgb_image(), out, fmt="BMP")

    def test_save_returns_output_path(self, tmp_path):
        out = tmp_path / "out.png"
        returned = save_image(make_rgb_image(), out, fmt="PNG")
        assert returned == out
