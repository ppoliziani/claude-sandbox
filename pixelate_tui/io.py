from pathlib import Path
from PIL import Image

SUPPORTED_FORMATS = {"JPEG", "PNG"}


def load_image(path: Path) -> Image.Image:
    """Load a JPEG or PNG image from *path*.

    Raises FileNotFoundError if the file does not exist.
    Raises ValueError for any format other than JPEG or PNG.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {path}")

    suffix = path.suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png"}:
        raise ValueError(f"Unsupported format '{suffix}'. Only JPEG and PNG are supported.")

    return Image.open(path).convert("RGB")


def save_image(image: Image.Image, path: Path, fmt: str) -> Path:
    """Save *image* to *path* in the given *fmt* (``'JPEG'`` or ``'PNG'``).

    Creates any missing parent directories automatically.

    Returns the output *path*.
    Raises ValueError for unsupported formats.
    """
    fmt = fmt.upper()
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported format '{fmt}'. Choose from {SUPPORTED_FORMATS}.")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format=fmt)
    return path
