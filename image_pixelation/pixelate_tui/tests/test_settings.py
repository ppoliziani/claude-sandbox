import json
import pytest
from pathlib import Path

from pixelate_tui.settings import Settings, DEFAULT_OUTPUT_DIR, DEFAULT_FORMAT


# ---------------------------------------------------------------------------
# Cycle 4 – defaults and mutation
# ---------------------------------------------------------------------------

class TestSettingsDefaults:
    def test_default_output_dir(self):
        s = Settings()
        assert s.output_dir == DEFAULT_OUTPUT_DIR

    def test_default_format_is_jpeg_or_png(self):
        assert DEFAULT_FORMAT in {"JPEG", "PNG"}

    def test_default_format_applied(self):
        s = Settings()
        assert s.output_format == DEFAULT_FORMAT

    def test_default_block_size(self):
        s = Settings()
        assert isinstance(s.block_size, int)
        assert s.block_size >= 2

    def test_set_output_dir(self, tmp_path):
        s = Settings()
        s.output_dir = tmp_path
        assert s.output_dir == tmp_path

    def test_set_output_format_jpeg(self):
        s = Settings()
        s.output_format = "JPEG"
        assert s.output_format == "JPEG"

    def test_set_output_format_png(self):
        s = Settings()
        s.output_format = "PNG"
        assert s.output_format == "PNG"

    def test_set_invalid_format_raises(self):
        s = Settings()
        with pytest.raises(ValueError, match="Unsupported"):
            s.output_format = "BMP"

    def test_set_block_size(self):
        s = Settings()
        s.block_size = 20
        assert s.block_size == 20

    def test_set_block_size_below_minimum_raises(self):
        s = Settings()
        with pytest.raises(ValueError, match="block_size"):
            s.block_size = 0


# ---------------------------------------------------------------------------
# Cycle 5 – persistence
# ---------------------------------------------------------------------------

class TestSettingsPersistence:
    def test_save_creates_file(self, tmp_path):
        cfg = tmp_path / "settings.json"
        s = Settings()
        s.save(cfg)
        assert cfg.exists()

    def test_save_writes_valid_json(self, tmp_path):
        cfg = tmp_path / "settings.json"
        s = Settings()
        s.save(cfg)
        data = json.loads(cfg.read_text())
        assert isinstance(data, dict)

    def test_round_trip_output_dir(self, tmp_path):
        cfg = tmp_path / "settings.json"
        s = Settings()
        s.output_dir = tmp_path / "my_output"
        s.save(cfg)
        loaded = Settings.load(cfg)
        assert loaded.output_dir == tmp_path / "my_output"

    def test_round_trip_format(self, tmp_path):
        cfg = tmp_path / "settings.json"
        s = Settings()
        s.output_format = "PNG"
        s.save(cfg)
        loaded = Settings.load(cfg)
        assert loaded.output_format == "PNG"

    def test_round_trip_block_size(self, tmp_path):
        cfg = tmp_path / "settings.json"
        s = Settings()
        s.block_size = 16
        s.save(cfg)
        loaded = Settings.load(cfg)
        assert loaded.block_size == 16

    def test_load_missing_file_returns_defaults(self, tmp_path):
        cfg = tmp_path / "nonexistent.json"
        loaded = Settings.load(cfg)
        assert loaded.output_format == DEFAULT_FORMAT
        assert loaded.output_dir == DEFAULT_OUTPUT_DIR
