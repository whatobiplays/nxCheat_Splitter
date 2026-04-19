import os
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from nxCheat_Splitter import (  # noqa: E402
    _TTK_STYLE_NAMES,
    _apply_theme_to_widgets,
    _configure_ttk_styles,
    _detect_dark_mode,
    _get_theme_palette,
    create_eden_files,
    extract_build_id_from_filename,
    get_dnd_unavailable_message,
    get_placeholder_text,
    parse_cheats,
    sanitize_name,
)


class PathContext:
    """Temporarily switch the working directory for filesystem assertions."""

    def __init__(self, path):
        self.path = path
        self.original = Path.cwd()

    def __enter__(self):
        os.chdir(self.path)

    def __exit__(self, exc_type, exc, tb):
        os.chdir(self.original)


class FakeWidget:
    """Small Tk-like test double for exercising theme helpers without a GUI."""

    def __init__(self, rgb_map=None, **options):
        self.options = dict(options)
        self.rgb_map = dict(rgb_map or {})

    def cget(self, option):
        return self.options[option]

    def configure(self, **options):
        self.options.update(options)

    def winfo_rgb(self, color):
        if color not in self.rgb_map:
            raise ValueError(color)
        return self.rgb_map[color]


class FakeStyle:
    """Record ttk style configuration so theme helpers can be tested offline."""

    def __init__(self, themes=("clam",), current_theme="default"):
        self.themes = tuple(themes)
        self.current_theme = current_theme
        self.used_themes = []
        self.configured = {}
        self.mapped = {}

    def theme_names(self):
        return self.themes

    def theme_use(self, theme=None):
        if theme is None:
            return self.current_theme
        self.current_theme = theme
        self.used_themes.append(theme)

    def configure(self, style_name, **options):
        self.configured.setdefault(style_name, {}).update(options)

    def map(self, style_name, **options):
        self.mapped.setdefault(style_name, {}).update(options)


class NxCheatSplitterTests(unittest.TestCase):
    def test_sanitize_name_replaces_invalid_characters_and_trims_outer_whitespace(self):
        sanitized = sanitize_name('  <Rare>:"/\\\\|?* Cheat  ')
        self.assertEqual(sanitized, "_Rare_________ Cheat")

    def test_extract_build_id_from_filename_returns_file_stem(self):
        build_id = extract_build_id_from_filename("/tmp/421C5411B487EB4D.txt")
        self.assertEqual(build_id, "421C5411B487EB4D")

    def test_parse_cheats_discards_empty_and_section_marker_blocks(self):
        cheat_text = """
        [Inf HP]
        04000000 11111111 22222222

        [SectionStart]
        1234

        [Empty Cheat]

        [Max Money]
        04000000 33333333 44444444

        [SectionEnd]
        5678
        """

        parsed = parse_cheats(cheat_text)

        self.assertEqual(
            parsed,
            [
                ("Inf HP", "04000000 11111111 22222222"),
                ("Max Money", "04000000 33333333 44444444"),
            ],
        )

    def test_create_eden_files_writes_named_output_files_when_include_name_is_true(self):
        cheats = [("Inf HP", "04000000 11111111 22222222")]

        with tempfile.TemporaryDirectory() as temp_dir, PathContext(temp_dir):
            created = create_eden_files("421C5411B487EB4D", cheats, include_name=True)

            self.assertEqual(len(created), 1)
            output_path = Path(created[0])
            self.assertTrue(output_path.is_file())
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "[Inf HP]\n04000000 11111111 22222222",
            )

    def test_create_eden_files_omits_cheat_name_when_include_name_is_false(self):
        cheats = [("Inf HP", "04000000 11111111 22222222")]

        with tempfile.TemporaryDirectory() as temp_dir, PathContext(temp_dir):
            created = create_eden_files("421C5411B487EB4D", cheats, include_name=False)

            self.assertEqual(len(created), 1)
            output_path = Path(created[0])
            self.assertTrue(output_path.is_file())
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "04000000 11111111 22222222",
            )

    def test_get_placeholder_text_mentions_drag_and_drop_only_when_available(self):
        available_text = get_placeholder_text(True)
        unavailable_text = get_placeholder_text(False)

        self.assertIn("Browse .txt File", available_text)
        self.assertIn("drag and drop", available_text.lower())
        self.assertIn("optional", available_text.lower())
        self.assertIn("Browse .txt File", unavailable_text)
        self.assertNotIn("drag and drop", unavailable_text.lower())

    def test_get_dnd_unavailable_message_returns_browse_guidance_only_when_dnd_is_missing(self):
        self.assertIsNone(get_dnd_unavailable_message(True))

        message = get_dnd_unavailable_message(False)

        self.assertIsInstance(message, str)
        self.assertIn("drag-and-drop is unavailable", message.lower())
        self.assertIn("Browse .txt File", message)

    def test_detect_dark_mode_returns_true_for_dark_backgrounds(self):
        window = FakeWidget(
            bg="systemDark",
            rgb_map={"systemDark": (4096, 4096, 4096)},
        )

        self.assertTrue(_detect_dark_mode(window))

    def test_detect_dark_mode_returns_false_for_light_backgrounds(self):
        window = FakeWidget(
            bg="systemLight",
            rgb_map={"systemLight": (61680, 61680, 61680)},
        )

        self.assertFalse(_detect_dark_mode(window))

    def test_detect_dark_mode_falls_back_to_light_when_color_lookup_fails(self):
        window = FakeWidget(bg="unknownColor")

        self.assertFalse(_detect_dark_mode(window))

    def test_configure_ttk_styles_uses_clam_and_applies_palette_colors(self):
        style = FakeStyle(themes=("aqua", "clam"), current_theme="aqua")
        palette = _get_theme_palette(True)

        _configure_ttk_styles(style, palette)

        self.assertEqual(style.used_themes, ["clam"])
        self.assertEqual(
            style.configured[_TTK_STYLE_NAMES["button"]]["background"],
            palette["button_bg"],
        )
        self.assertEqual(
            style.configured[_TTK_STYLE_NAMES["entry"]]["fieldbackground"],
            palette["input_bg"],
        )
        self.assertEqual(
            style.configured[_TTK_STYLE_NAMES["checkbutton"]]["foreground"],
            palette["label_fg"],
        )
        self.assertEqual(
            style.mapped[_TTK_STYLE_NAMES["toggle_button"]]["background"],
            [
                ("pressed", palette["button_pressed_bg"]),
                ("active", palette["button_hover_bg"]),
            ],
        )

    def test_apply_theme_to_widgets_applies_dark_palette_and_placeholder_text(self):
        style = FakeStyle()
        palette = _get_theme_palette(True)
        window = FakeWidget(bg="light-window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        label_dnd_status = FakeWidget(bg="status-bg", fg="status-fg")
        checkbox_include_name = FakeWidget()
        entry_buildid = FakeWidget()
        text_cheats = FakeWidget()
        browse_button = FakeWidget()
        convert_button = FakeWidget()
        darkmode_button = FakeWidget(text="placeholder")

        _apply_theme_to_widgets(
            palette=palette,
            style=style,
            window=window,
            label_buildid=label_buildid,
            label_cheats=label_cheats,
            label_dnd_status=label_dnd_status,
            checkbox_include_name=checkbox_include_name,
            entry_buildid=entry_buildid,
            text_cheats=text_cheats,
            browse_button=browse_button,
            convert_button=convert_button,
            darkmode_button=darkmode_button,
            text_is_placeholder=True,
        )

        self.assertEqual(window.options["bg"], palette["window_bg"])
        self.assertEqual(label_buildid.options["fg"], palette["label_fg"])
        self.assertEqual(label_cheats.options["fg"], palette["label_fg"])
        self.assertEqual(label_dnd_status.options["fg"], palette["info_fg"])
        self.assertEqual(text_cheats.options["bg"], palette["text_bg"])
        self.assertEqual(text_cheats.options["fg"], palette["placeholder_fg"])
        self.assertEqual(text_cheats.options["insertbackground"], palette["text_fg"])
        self.assertEqual(text_cheats.options["highlightbackground"], palette["text_border"])
        self.assertEqual(text_cheats.options["highlightcolor"], palette["focus_ring"])
        self.assertEqual(browse_button.options["style"], _TTK_STYLE_NAMES["button"])
        self.assertEqual(convert_button.options["style"], _TTK_STYLE_NAMES["button"])
        self.assertEqual(darkmode_button.options["style"], _TTK_STYLE_NAMES["toggle_button"])
        self.assertEqual(darkmode_button.options["text"], palette["toggle_icon"])
        self.assertEqual(checkbox_include_name.options["style"], _TTK_STYLE_NAMES["checkbutton"])
        self.assertEqual(entry_buildid.options["style"], _TTK_STYLE_NAMES["entry"])

    def test_apply_theme_to_widgets_applies_light_palette_and_loaded_text(self):
        style = FakeStyle()
        palette = _get_theme_palette(False)
        window = FakeWidget(bg="dark-window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        checkbox_include_name = FakeWidget()
        entry_buildid = FakeWidget()
        text_cheats = FakeWidget()
        browse_button = FakeWidget()
        convert_button = FakeWidget()
        darkmode_button = FakeWidget(text="placeholder")

        _apply_theme_to_widgets(
            palette=palette,
            style=style,
            window=window,
            label_buildid=label_buildid,
            label_cheats=label_cheats,
            label_dnd_status=None,
            checkbox_include_name=checkbox_include_name,
            entry_buildid=entry_buildid,
            text_cheats=text_cheats,
            browse_button=browse_button,
            convert_button=convert_button,
            darkmode_button=darkmode_button,
            text_is_placeholder=False,
        )

        self.assertEqual(window.options["bg"], palette["window_bg"])
        self.assertEqual(text_cheats.options["bg"], palette["text_bg"])
        self.assertEqual(text_cheats.options["fg"], palette["text_fg"])
        self.assertEqual(text_cheats.options["selectbackground"], palette["selection_bg"])
        self.assertEqual(text_cheats.options["selectforeground"], palette["selection_fg"])
        self.assertEqual(darkmode_button.options["text"], palette["toggle_icon"])

    def test_apply_theme_to_widgets_handles_dark_light_dark_toggle_sequence(self):
        style = FakeStyle(themes=("aqua", "clam"), current_theme="aqua")
        window = FakeWidget(bg="window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        label_dnd_status = FakeWidget(bg="status-bg", fg="status-fg")
        checkbox_include_name = FakeWidget()
        entry_buildid = FakeWidget()
        text_cheats = FakeWidget()
        browse_button = FakeWidget()
        convert_button = FakeWidget()
        darkmode_button = FakeWidget(text="placeholder")

        for dark_mode_on in (True, False, True):
            _apply_theme_to_widgets(
                palette=_get_theme_palette(dark_mode_on),
                style=style,
                window=window,
                label_buildid=label_buildid,
                label_cheats=label_cheats,
                label_dnd_status=label_dnd_status,
                checkbox_include_name=checkbox_include_name,
                entry_buildid=entry_buildid,
                text_cheats=text_cheats,
                browse_button=browse_button,
                convert_button=convert_button,
                darkmode_button=darkmode_button,
                text_is_placeholder=False,
            )

        final_palette = _get_theme_palette(True)
        self.assertEqual(window.options["bg"], final_palette["window_bg"])
        self.assertEqual(text_cheats.options["fg"], final_palette["text_fg"])
        self.assertEqual(darkmode_button.options["text"], final_palette["toggle_icon"])
        self.assertEqual(
            style.configured[_TTK_STYLE_NAMES["button"]]["background"],
            final_palette["button_bg"],
        )

    def test_apply_theme_to_widgets_handles_light_dark_light_toggle_sequence(self):
        style = FakeStyle()
        window = FakeWidget(bg="window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        label_dnd_status = FakeWidget(bg="status-bg", fg="status-fg")
        checkbox_include_name = FakeWidget()
        entry_buildid = FakeWidget()
        text_cheats = FakeWidget()
        browse_button = FakeWidget()
        convert_button = FakeWidget()
        darkmode_button = FakeWidget(text="placeholder")

        _apply_theme_to_widgets(
            palette=_get_theme_palette(False),
            style=style,
            window=window,
            label_buildid=label_buildid,
            label_cheats=label_cheats,
            label_dnd_status=label_dnd_status,
            checkbox_include_name=checkbox_include_name,
            entry_buildid=entry_buildid,
            text_cheats=text_cheats,
            browse_button=browse_button,
            convert_button=convert_button,
            darkmode_button=darkmode_button,
            text_is_placeholder=True,
        )
        _apply_theme_to_widgets(
            palette=_get_theme_palette(True),
            style=style,
            window=window,
            label_buildid=label_buildid,
            label_cheats=label_cheats,
            label_dnd_status=label_dnd_status,
            checkbox_include_name=checkbox_include_name,
            entry_buildid=entry_buildid,
            text_cheats=text_cheats,
            browse_button=browse_button,
            convert_button=convert_button,
            darkmode_button=darkmode_button,
            text_is_placeholder=True,
        )
        _apply_theme_to_widgets(
            palette=_get_theme_palette(False),
            style=style,
            window=window,
            label_buildid=label_buildid,
            label_cheats=label_cheats,
            label_dnd_status=label_dnd_status,
            checkbox_include_name=checkbox_include_name,
            entry_buildid=entry_buildid,
            text_cheats=text_cheats,
            browse_button=browse_button,
            convert_button=convert_button,
            darkmode_button=darkmode_button,
            text_is_placeholder=True,
        )

        final_palette = _get_theme_palette(False)
        self.assertEqual(window.options["bg"], final_palette["window_bg"])
        self.assertEqual(text_cheats.options["fg"], final_palette["placeholder_fg"])
        self.assertEqual(darkmode_button.options["text"], final_palette["toggle_icon"])


if __name__ == "__main__":
    unittest.main()
