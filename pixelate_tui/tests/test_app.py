import pytest
from pathlib import Path
from PIL import Image

from pixelate_tui.app import PixelateApp


# ---------------------------------------------------------------------------
# Cycle 6 – widget presence
# ---------------------------------------------------------------------------

class TestAppWidgets:
    async def test_app_mounts_file_browser(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#file-browser") is not None

    async def test_app_mounts_block_size_slider(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#block-size-slider") is not None

    async def test_app_mounts_format_select(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#format-select") is not None

    async def test_app_mounts_process_button(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#process-btn") is not None

    async def test_app_mounts_status_label(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#status-label") is not None

    async def test_app_mounts_settings_button(self):
        async with PixelateApp().run_test() as pilot:
            assert pilot.app.query_one("#settings-btn") is not None


# ---------------------------------------------------------------------------
# Cycle 6 – initial widget state
# ---------------------------------------------------------------------------

class TestAppInitialState:
    async def test_slider_default_value(self):
        from pixelate_tui.widgets import Slider
        async with PixelateApp().run_test() as pilot:
            slider = pilot.app.query_one("#block-size-slider", Slider)
            assert slider.value >= 2

    async def test_process_button_disabled_by_default(self):
        """Process button should be disabled until a file is selected."""
        from textual.widgets import Button
        async with PixelateApp().run_test() as pilot:
            btn = pilot.app.query_one("#process-btn", Button)
            assert btn.disabled is True

    async def test_status_label_empty_by_default(self):
        from textual.widgets import Label
        async with PixelateApp().run_test() as pilot:
            label = pilot.app.query_one("#status-label", Label)
            assert str(label.content).strip() == ""


# ---------------------------------------------------------------------------
# Cycle 7 – settings screen
# ---------------------------------------------------------------------------

class TestSettingsScreen:
    async def test_settings_button_opens_settings_screen(self):
        async with PixelateApp().run_test() as pilot:
            await pilot.click("#settings-btn")
            await pilot.pause()
            # The modal is the active screen; query from there
            assert pilot.app.screen.query_one("#output-dir-input") is not None

    async def test_settings_screen_shows_current_output_dir(self):
        from textual.widgets import Input
        async with PixelateApp().run_test() as pilot:
            await pilot.click("#settings-btn")
            await pilot.pause()
            inp = pilot.app.screen.query_one("#output-dir-input", Input)
            assert inp.value != ""


# ---------------------------------------------------------------------------
# Cycle 7 – process flow
# ---------------------------------------------------------------------------

class TestProcessFlow:
    async def test_selecting_valid_file_enables_process_button(self, tmp_path):
        """Simulates the app receiving a file-selected event."""
        from textual.widgets import Button
        img_path = tmp_path / "test.png"
        Image.new("RGB", (20, 20), (255, 0, 0)).save(img_path)

        async with PixelateApp().run_test() as pilot:
            pilot.app.set_selected_file(img_path)
            await pilot.pause()
            btn = pilot.app.query_one("#process-btn", Button)
            assert btn.disabled is False

    async def test_process_saves_output_file(self, tmp_path):
        """Clicking Process with a valid file produces an output image."""
        img_path = tmp_path / "input.png"
        Image.new("RGB", (20, 20), (100, 100, 100)).save(img_path)

        async with PixelateApp().run_test() as pilot:
            pilot.app.settings.output_dir = tmp_path
            pilot.app.settings.output_format = "PNG"
            pilot.app.set_selected_file(img_path)
            await pilot.pause()
            await pilot.click("#process-btn")
            await pilot.pause()

            output_files = list(tmp_path.glob("*.png"))
            # Expect at least 2 files: input + output
            assert len(output_files) >= 2

    async def test_process_updates_status_label(self, tmp_path):
        """After processing, the status label should show a non-empty message."""
        from textual.widgets import Label
        img_path = tmp_path / "input.png"
        Image.new("RGB", (20, 20), (50, 50, 50)).save(img_path)

        async with PixelateApp().run_test() as pilot:
            pilot.app.settings.output_dir = tmp_path
            pilot.app.set_selected_file(img_path)
            await pilot.pause()
            await pilot.click("#process-btn")
            await pilot.pause()
            label = pilot.app.query_one("#status-label", Label)
            assert str(label.content).strip() != ""
