import json
from pathlib import Path

DEFAULT_OUTPUT_DIR: Path = Path.home() / "Pictures" / "pixelated"
DEFAULT_FORMAT: str = "JPEG"
DEFAULT_BLOCK_SIZE: int = 10
SUPPORTED_FORMATS = {"JPEG", "PNG"}
MIN_BLOCK_SIZE = 1


class Settings:
    """Holds user-configurable app settings with save/load support."""

    def __init__(self) -> None:
        self._output_dir: Path = DEFAULT_OUTPUT_DIR
        self._output_format: str = DEFAULT_FORMAT
        self._block_size: int = DEFAULT_BLOCK_SIZE

    # ------------------------------------------------------------------
    # output_dir
    # ------------------------------------------------------------------

    @property
    def output_dir(self) -> Path:
        return self._output_dir

    @output_dir.setter
    def output_dir(self, value: Path) -> None:
        self._output_dir = Path(value)

    # ------------------------------------------------------------------
    # output_format
    # ------------------------------------------------------------------

    @property
    def output_format(self) -> str:
        return self._output_format

    @output_format.setter
    def output_format(self, value: str) -> None:
        value = value.upper()
        if value not in SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format '{value}'. Choose from {SUPPORTED_FORMATS}.")
        self._output_format = value

    # ------------------------------------------------------------------
    # block_size
    # ------------------------------------------------------------------

    @property
    def block_size(self) -> int:
        return self._block_size

    @block_size.setter
    def block_size(self, value: int) -> None:
        if value < MIN_BLOCK_SIZE:
            raise ValueError(f"block_size must be >= {MIN_BLOCK_SIZE}, got {value}.")
        self._block_size = int(value)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self, path: Path) -> None:
        """Serialise settings to a JSON file at *path*."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "output_dir": str(self._output_dir),
            "output_format": self._output_format,
            "block_size": self._block_size,
        }
        path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: Path) -> "Settings":
        """Load settings from *path*. Returns defaults if the file is missing."""
        path = Path(path)
        s = cls()
        if not path.exists():
            return s

        data = json.loads(path.read_text())
        if "output_dir" in data:
            s.output_dir = Path(data["output_dir"])
        if "output_format" in data:
            s.output_format = data["output_format"]
        if "block_size" in data:
            s.block_size = data["block_size"]
        return s
