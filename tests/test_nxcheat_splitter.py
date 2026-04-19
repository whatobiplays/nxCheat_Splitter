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
    _apply_theme_to_widgets,
    _capture_control_theme_defaults,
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

    def __init__(self, **options):
        self.options = dict(options)

    def cget(self, option):
        return self.options[option]

    def configure(self, **options):
        self.options.update(options)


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

    def test_capture_control_theme_defaults_reads_widget_values_from_the_widgets(self):
        darkmode_button = FakeWidget(bg="toolbar", fg="icon-foreground", text="sun")
        browse_button = FakeWidget(bg="browse-bg", fg="browse-fg")
        convert_button = FakeWidget(bg="convert-bg", fg="convert-fg")
        checkbox_include_name = FakeWidget(
            bg="checkbox-bg",
            fg="checkbox-fg",
            selectcolor="checkbox-select",
        )

        defaults = _capture_control_theme_defaults(
            darkmode_button=darkmode_button,
            browse_button=browse_button,
            convert_button=convert_button,
            checkbox_include_name=checkbox_include_name,
        )

        self.assertEqual(
            defaults,
            {
                "darkmode_button": {
                    "bg": "toolbar",
                    "fg": "icon-foreground",
                    "text": "sun",
                },
                "browse_button": {"bg": "browse-bg", "fg": "browse-fg"},
                "convert_button": {"bg": "convert-bg", "fg": "convert-fg"},
                "checkbox_include_name": {
                    "bg": "checkbox-bg",
                    "fg": "checkbox-fg",
                    "selectcolor": "checkbox-select",
                },
            },
        )

    def test_apply_theme_to_widgets_applies_dark_palette_to_controls(self):
        window = FakeWidget(bg="light-window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        label_dnd_status = FakeWidget(bg="status-bg", fg="status-fg")
        checkbox_include_name = FakeWidget(
            bg="checkbox-bg",
            fg="checkbox-fg",
            selectcolor="checkbox-select",
        )
        entry_buildid = FakeWidget(bg="entry-bg", fg="entry-fg", insertbackground="entry-insert")
        text_cheats = FakeWidget(bg="text-bg", fg="text-fg", insertbackground="text-insert")
        browse_button = FakeWidget(bg="browse-bg", fg="browse-fg")
        convert_button = FakeWidget(bg="convert-bg", fg="convert-fg")
        darkmode_button = FakeWidget(bg="darkmode-bg", fg="darkmode-fg", text="sun")

        defaults = _capture_control_theme_defaults(
            darkmode_button=darkmode_button,
            browse_button=browse_button,
            convert_button=convert_button,
            checkbox_include_name=checkbox_include_name,
        )

        _apply_theme_to_widgets(
            dark_mode_on=True,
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
            control_theme_defaults=defaults,
        )

        self.assertEqual(window.options["bg"], "#1e1e1e")
        self.assertEqual(label_buildid.options["fg"], "#ffffff")
        self.assertEqual(label_cheats.options["fg"], "#ffffff")
        self.assertEqual(label_dnd_status.options["fg"], "#ffd27f")
        self.assertEqual(checkbox_include_name.options["bg"], "#1e1e1e")
        self.assertEqual(checkbox_include_name.options["fg"], "#ffffff")
        self.assertEqual(checkbox_include_name.options["selectcolor"], "#1e1e1e")
        self.assertEqual(entry_buildid.options["bg"], "#2b2b2b")
        self.assertEqual(entry_buildid.options["insertbackground"], "#ffffff")
        self.assertEqual(text_cheats.options["bg"], "#2b2b2b")
        self.assertEqual(text_cheats.options["insertbackground"], "#ffffff")
        self.assertEqual(browse_button.options["bg"], "#3c3c3c")
        self.assertEqual(browse_button.options["fg"], "#ffffff")
        self.assertEqual(convert_button.options["bg"], "#3c3c3c")
        self.assertEqual(convert_button.options["fg"], "#ffffff")
        self.assertEqual(darkmode_button.options["bg"], "#3c3c3c")
        self.assertEqual(darkmode_button.options["fg"], "#ffffff")
        self.assertEqual(darkmode_button.options["text"], "🌑")

    def test_apply_theme_to_widgets_restores_cached_control_defaults_in_light_mode(self):
        window = FakeWidget(bg="light-window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        label_dnd_status = FakeWidget(bg="status-bg", fg="status-fg")
        checkbox_include_name = FakeWidget(
            bg="checkbox-bg",
            fg="checkbox-fg",
            selectcolor="checkbox-select",
        )
        entry_buildid = FakeWidget(bg="entry-bg", fg="entry-fg", insertbackground="entry-insert")
        text_cheats = FakeWidget(bg="text-bg", fg="text-fg", insertbackground="text-insert")
        browse_button = FakeWidget(bg="browse-bg", fg="browse-fg")
        convert_button = FakeWidget(bg="convert-bg", fg="convert-fg")
        darkmode_button = FakeWidget(bg="darkmode-bg", fg="darkmode-fg", text="sun")

        defaults = _capture_control_theme_defaults(
            darkmode_button=darkmode_button,
            browse_button=browse_button,
            convert_button=convert_button,
            checkbox_include_name=checkbox_include_name,
        )

        _apply_theme_to_widgets(
            dark_mode_on=True,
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
            control_theme_defaults=defaults,
        )

        _apply_theme_to_widgets(
            dark_mode_on=False,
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
            control_theme_defaults=defaults,
        )

        self.assertEqual(window.options["bg"], "#f0f0f0")
        self.assertEqual(label_buildid.options["fg"], "#000000")
        self.assertEqual(label_cheats.options["fg"], "#000000")
        self.assertEqual(label_dnd_status.options["fg"], "#8a5c00")
        self.assertEqual(checkbox_include_name.options["bg"], "checkbox-bg")
        self.assertEqual(checkbox_include_name.options["fg"], "checkbox-fg")
        self.assertEqual(checkbox_include_name.options["selectcolor"], "checkbox-select")
        self.assertEqual(entry_buildid.options["bg"], "white")
        self.assertEqual(entry_buildid.options["fg"], "#000000")
        self.assertEqual(text_cheats.options["bg"], "white")
        self.assertEqual(text_cheats.options["fg"], "#000000")
        self.assertEqual(browse_button.options["bg"], "browse-bg")
        self.assertEqual(browse_button.options["fg"], "browse-fg")
        self.assertEqual(convert_button.options["bg"], "convert-bg")
        self.assertEqual(convert_button.options["fg"], "convert-fg")
        self.assertEqual(darkmode_button.options["bg"], "darkmode-bg")
        self.assertEqual(darkmode_button.options["fg"], "darkmode-fg")
        self.assertEqual(darkmode_button.options["text"], "sun")

    def test_apply_theme_to_widgets_allows_missing_drag_and_drop_status_label(self):
        window = FakeWidget(bg="light-window")
        label_buildid = FakeWidget(bg="label-bg", fg="label-fg")
        label_cheats = FakeWidget(bg="label-bg", fg="label-fg")
        checkbox_include_name = FakeWidget(
            bg="checkbox-bg",
            fg="checkbox-fg",
            selectcolor="checkbox-select",
        )
        entry_buildid = FakeWidget(bg="entry-bg", fg="entry-fg", insertbackground="entry-insert")
        text_cheats = FakeWidget(bg="text-bg", fg="text-fg", insertbackground="text-insert")
        browse_button = FakeWidget(bg="browse-bg", fg="browse-fg")
        convert_button = FakeWidget(bg="convert-bg", fg="convert-fg")
        darkmode_button = FakeWidget(bg="darkmode-bg", fg="darkmode-fg", text="sun")

        defaults = _capture_control_theme_defaults(
            darkmode_button=darkmode_button,
            browse_button=browse_button,
            convert_button=convert_button,
            checkbox_include_name=checkbox_include_name,
        )

        _apply_theme_to_widgets(
            dark_mode_on=False,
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
            control_theme_defaults=defaults,
        )

        self.assertEqual(window.options["bg"], "#f0f0f0")
        self.assertEqual(darkmode_button.options["text"], "sun")


if __name__ == "__main__":
    unittest.main()
