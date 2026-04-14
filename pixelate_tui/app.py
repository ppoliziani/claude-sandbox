from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import ModalScreen
from textual.widgets import (
    Button,
    DirectoryTree,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
)
from pixelate_tui.widgets import Slider

from pixelate_tui.io import load_image, save_image
from pixelate_tui.pixelate import pixelate
from pixelate_tui.settings import DEFAULT_BLOCK_SIZE, Settings

SETTINGS_PATH = Path.home() / ".config" / "pixelate_tui" / "settings.json"


# ---------------------------------------------------------------------------
# Settings modal screen
# ---------------------------------------------------------------------------


class SettingsScreen(ModalScreen):
    """Modal that lets the user configure output directory."""

    CSS = """
    SettingsScreen {
        align: center middle;
    }

    #settings-dialog {
        width: 60;
        height: auto;
        border: thick $primary 80%;
        background: $surface;
        padding: 1 2;
    }

    #settings-dialog Label {
        margin-top: 1;
    }

    #settings-actions {
        margin-top: 1;
        align: right middle;
    }
    """

    def compose(self) -> ComposeResult:
        settings: Settings = self.app.settings  # type: ignore[attr-defined]
        with Vertical(id="settings-dialog"):
            yield Label("Output directory")
            yield Input(
                value=str(settings.output_dir),
                placeholder="/path/to/output",
                id="output-dir-input",
            )
            with Horizontal(id="settings-actions"):
                yield Button("Cancel", variant="default", id="cancel-btn")
                yield Button("Save", variant="primary", id="save-btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss(None)
        elif event.button.id == "save-btn":
            inp = self.query_one("#output-dir-input", Input)
            self.dismiss(inp.value)


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------


class PixelateApp(App):
    """TUI image pixelator."""

    TITLE = "Pixelate"
    CSS = """
    Screen {
        layout: horizontal;
    }

    #left-panel {
        width: 40%;
        border: solid $primary;
        padding: 0 1;
    }

    #right-panel {
        width: 60%;
        padding: 1 2;
    }

    #file-browser {
        height: 1fr;
    }

    #controls {
        height: auto;
        margin-top: 1;
    }

    #slider-row {
        height: auto;
        margin-top: 1;
    }

    #block-size-slider {
        width: 1fr;
    }

    #slider-value {
        width: 6;
        text-align: right;
    }

    #format-row {
        height: auto;
        margin-top: 1;
    }

    #format-select {
        width: 1fr;
    }

    #action-row {
        height: auto;
        margin-top: 1;
        align: right middle;
    }

    #status-label {
        margin-top: 1;
        color: $success;
    }

    #status-label.error {
        color: $error;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("s", "open_settings", "Settings"),
    ]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.settings: Settings = Settings.load(SETTINGS_PATH)
        self._selected_file: Path | None = None

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="left-panel"):
                yield Label("Select an image file:")
                yield DirectoryTree(str(Path.home()), id="file-browser")
            with Vertical(id="right-panel"):
                with Vertical(id="controls"):
                    with Horizontal(id="slider-row"):
                        yield Label("Block size:")
                        yield Slider(
                            min=1,
                            max=64,
                            value=self.settings.block_size,
                            id="block-size-slider",
                        )
                        yield Label(
                            str(self.settings.block_size),
                            id="slider-value",
                        )
                    with Horizontal(id="format-row"):
                        yield Label("Output format:")
                        yield Select(
                            options=[("JPEG", "JPEG"), ("PNG", "PNG")],
                            value=self.settings.output_format,
                            id="format-select",
                        )
                    with Horizontal(id="action-row"):
                        yield Button(
                            "Settings",
                            variant="default",
                            id="settings-btn",
                        )
                        yield Button(
                            "Process",
                            variant="primary",
                            id="process-btn",
                            disabled=True,
                        )
                yield Label("", id="status-label")
        yield Footer()

    # ------------------------------------------------------------------
    # Public helper used by tests to inject a selected file
    # ------------------------------------------------------------------

    def set_selected_file(self, path: Path) -> None:
        """Select *path* as the active image (used in tests and file-browser handler)."""
        self._selected_file = Path(path)
        self.query_one("#process-btn", Button).disabled = False
        self.query_one("#status-label", Label).update("")
        self.query_one("#status-label", Label).remove_class("error")

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def on_directory_tree_file_selected(
        self, event: DirectoryTree.FileSelected
    ) -> None:
        path = Path(event.path)
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            self.set_selected_file(path)
            self._set_status(f"Selected: {path.name}")
        else:
            self._set_status(f"Not a JPEG/PNG: {path.name}", error=True)

    def on_slider_changed(self, event: Slider.Changed) -> None:
        value = int(event.value)
        self.query_one("#slider-value", Label).update(str(value))
        self.settings.block_size = value

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.value and event.value != Select.BLANK:
            self.settings.output_format = str(event.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "process-btn":
            self._process_image()
        elif event.button.id == "settings-btn":
            self.action_open_settings()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def action_open_settings(self) -> None:
        def handle_result(new_dir: str | None) -> None:
            if new_dir is not None:
                self.settings.output_dir = Path(new_dir)
                self.settings.save(SETTINGS_PATH)

        self.push_screen(SettingsScreen(), handle_result)

    # ------------------------------------------------------------------
    # Processing
    # ------------------------------------------------------------------

    def _process_image(self) -> None:
        if self._selected_file is None:
            return

        try:
            image = load_image(self._selected_file)
        except Exception as exc:
            self._set_status(f"Load error: {exc}", error=True)
            return

        pixelated = pixelate(image, block_size=self.settings.block_size)

        stem = self._selected_file.stem
        fmt = self.settings.output_format
        ext = ".jpg" if fmt == "JPEG" else ".png"
        out_path = self.settings.output_dir / f"{stem}_pixelated{ext}"

        try:
            save_image(pixelated, out_path, fmt=fmt)
        except Exception as exc:
            self._set_status(f"Save error: {exc}", error=True)
            return

        self.settings.save(SETTINGS_PATH)
        self._set_status(f"Saved: {out_path}")

    def _set_status(self, message: str, *, error: bool = False) -> None:
        label = self.query_one("#status-label", Label)
        label.update(message)
        if error:
            label.add_class("error")
        else:
            label.remove_class("error")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    PixelateApp().run()


if __name__ == "__main__":
    main()
