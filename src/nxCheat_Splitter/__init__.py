import os
import re
import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext, ttk

# Optional drag-and-drop support.
try:
    from tkdnd import DND_FILES
    dnd_available = True
except ImportError:
    try:
        from tkinterdnd2 import TkinterDnD, DND_FILES
        dnd_available = True
    except ImportError:
        dnd_available = False

# ------------------------
# Version
# ------------------------
VERSION = "1.1.0"

_TTK_STYLE_NAMES = {
    "button": "NxCheat.TButton",
    "toggle_button": "NxCheat.Toggle.TButton",
    "entry": "NxCheat.TEntry",
    "checkbutton": "NxCheat.TCheckbutton",
}

_THEME_PALETTES = {
    "light": {
        "window_bg": "#f3f5f8",
        "label_fg": "#111827",
        "info_fg": "#9a6b16",
        "input_bg": "#ffffff",
        "input_fg": "#111827",
        "input_border": "#c8d0db",
        "text_bg": "#ffffff",
        "text_fg": "#111827",
        "placeholder_fg": "#6b7280",
        "text_border": "#c8d0db",
        "button_bg": "#ffffff",
        "button_fg": "#111827",
        "button_border": "#c8d0db",
        "button_hover_bg": "#e8edf4",
        "button_pressed_bg": "#dce5ef",
        "button_disabled_bg": "#eef2f7",
        "button_disabled_fg": "#8c97a8",
        "focus_ring": "#4a8df6",
        "selection_bg": "#c7ddff",
        "selection_fg": "#111827",
        "toggle_icon": "🔆",
    },
    "dark": {
        "window_bg": "#1f2329",
        "label_fg": "#f5f7fa",
        "info_fg": "#d7a74a",
        "input_bg": "#2b3139",
        "input_fg": "#f5f7fa",
        "input_border": "#566274",
        "text_bg": "#2b3139",
        "text_fg": "#f5f7fa",
        "placeholder_fg": "#9aa5b5",
        "text_border": "#566274",
        "button_bg": "#323944",
        "button_fg": "#f5f7fa",
        "button_border": "#5d6a7f",
        "button_hover_bg": "#3c4653",
        "button_pressed_bg": "#475365",
        "button_disabled_bg": "#262c34",
        "button_disabled_fg": "#a5b0c0",
        "focus_ring": "#7ab0ff",
        "selection_bg": "#345b94",
        "selection_fg": "#f5f7fa",
        "toggle_icon": "🌑",
    },
}

# ------------------------
# Utility Functions
# ------------------------

def sanitize_name(name):
    """Return a filesystem-safe cheat name for the output folder."""

    invalid = r'<>:"/\|?*'
    for ch in invalid:
        name = name.replace(ch, "_")
    return name.strip()

def extract_build_id_from_filename(path):
    """Return the build ID encoded in the selected cheat filename."""

    filename = os.path.basename(path)
    build_id, _ = os.path.splitext(filename)
    return build_id.strip()

def parse_cheats(cheat_text):
    """Extract non-empty cheat blocks while ignoring section markers."""

    pattern = r"\[([^\]]+)\]\s*([^[]*)"
    matches = re.findall(pattern, cheat_text, flags=re.MULTILINE)
    cleaned = []

    for name, body in matches:
        name = name.strip()
        body = body.strip()

        if not body or "SectionStart" in name or "SectionEnd" in name:
            continue

        cleaned.append((name, body))

    return cleaned

def create_eden_files(build_id, cheats, include_name):
    """Write one cheat file per parsed cheat block under the build ID folder."""

    output_root = os.path.join(build_id)
    os.makedirs(output_root, exist_ok=True)
    created = []

    for cheat_name, cheat_body in cheats:
        safe_name = sanitize_name(cheat_name)
        cheat_folder = os.path.join(output_root, safe_name, "cheats")
        os.makedirs(cheat_folder, exist_ok=True)

        file_path = os.path.join(cheat_folder, f"{build_id}.txt")

        with open(file_path, "w", encoding="utf-8") as f:
            if include_name:
                f.write(f"[{cheat_name}]\n")
            f.write(cheat_body)

        created.append(file_path)

    return created

def get_placeholder_text(dnd_is_available):
    """Return text box instructions that match the current input options."""

    instructions = [
        "Instructions:",
        " • Use 'Browse .txt File' to load a cheat file",
        " • Or paste cheat text here",
    ]

    if dnd_is_available:
        instructions.append(" • Optional: drag and drop a cheat file")

    instructions.extend(
        [
            "",
            "⚠ Warning: The file must be named BUILDID.txt!",
        ]
    )

    return "\n".join(instructions)

def get_dnd_unavailable_message(dnd_is_available):
    """Return startup guidance when drag-and-drop support is not available."""

    if dnd_is_available:
        return None

    return (
        "Drag-and-drop is unavailable in this environment. "
        "Use 'Browse .txt File' to load a cheat file, or paste cheat text manually."
    )


def _get_theme_palette(dark_mode_on):
    """Return the explicit app palette for the requested light or dark theme."""

    theme_name = "dark" if dark_mode_on else "light"
    return dict(_THEME_PALETTES[theme_name])


def _detect_dark_mode(widget, option="bg"):
    """Infer dark mode from a Tk color by converting it to RGB luminance."""

    try:
        red, green, blue = widget.winfo_rgb(widget.cget(option))
    except Exception:
        return False

    luminance = (
        (0.2126 * red) +
        (0.7152 * green) +
        (0.0722 * blue)
    ) / 65535
    return luminance < 0.5


def _configure_ttk_styles(style, palette):
    """Apply the active app palette to the ttk controls used by the GUI."""

    try:
        if "clam" in style.theme_names() and style.theme_use() != "clam":
            style.theme_use("clam")
    except Exception:
        pass

    base_button_options = {
        "background": palette["button_bg"],
        "foreground": palette["button_fg"],
        "bordercolor": palette["button_border"],
        "darkcolor": palette["button_bg"],
        "lightcolor": palette["button_bg"],
        "focuscolor": palette["focus_ring"],
        "padding": (14, 8),
        "relief": "flat",
        "anchor": "center",
    }
    button_map = {
        "background": [
            ("pressed", palette["button_pressed_bg"]),
            ("active", palette["button_hover_bg"]),
        ],
        "foreground": [
            ("disabled", palette["button_disabled_fg"]),
        ],
    }

    style.configure(_TTK_STYLE_NAMES["button"], **base_button_options)
    style.map(_TTK_STYLE_NAMES["button"], **button_map)

    toggle_button_options = dict(base_button_options)
    toggle_button_options["padding"] = (6, 5)
    style.configure(
        _TTK_STYLE_NAMES["toggle_button"],
        **toggle_button_options,
    )
    style.map(_TTK_STYLE_NAMES["toggle_button"], **button_map)

    style.configure(
        _TTK_STYLE_NAMES["entry"],
        fieldbackground=palette["input_bg"],
        foreground=palette["input_fg"],
        insertcolor=palette["input_fg"],
        bordercolor=palette["input_border"],
        lightcolor=palette["input_bg"],
        darkcolor=palette["input_bg"],
        focuscolor=palette["focus_ring"],
        padding=(8, 6),
    )
    style.map(
        _TTK_STYLE_NAMES["entry"],
        bordercolor=[("focus", palette["focus_ring"])],
        foreground=[("disabled", palette["button_disabled_fg"])],
    )

    style.configure(
        _TTK_STYLE_NAMES["checkbutton"],
        background=palette["window_bg"],
        foreground=palette["label_fg"],
        focuscolor=palette["focus_ring"],
    )
    style.map(
        _TTK_STYLE_NAMES["checkbutton"],
        background=[
            ("active", palette["window_bg"]),
            ("selected", palette["window_bg"]),
        ],
        foreground=[("disabled", palette["button_disabled_fg"])],
    )


def _get_text_foreground(palette, text_is_placeholder):
    """Return the correct text color for placeholder or loaded cheat content."""

    if text_is_placeholder:
        return palette["placeholder_fg"]
    return palette["text_fg"]


def _apply_theme_to_widgets(
    *,
    palette,
    style,
    window,
    label_buildid,
    label_cheats,
    label_dnd_status,
    checkbox_include_name,
    entry_buildid,
    text_cheats,
    browse_button,
    convert_button,
    darkmode_button,
    text_is_placeholder,
):
    """Apply the active palette to ttk controls and the remaining Tk widgets."""

    _configure_ttk_styles(style, palette)

    window.configure(bg=palette["window_bg"])
    label_buildid.configure(bg=palette["window_bg"], fg=palette["label_fg"])
    label_cheats.configure(bg=palette["window_bg"], fg=palette["label_fg"])
    if label_dnd_status is not None:
        label_dnd_status.configure(bg=palette["window_bg"], fg=palette["info_fg"])

    checkbox_include_name.configure(style=_TTK_STYLE_NAMES["checkbutton"])
    entry_buildid.configure(style=_TTK_STYLE_NAMES["entry"])
    browse_button.configure(style=_TTK_STYLE_NAMES["button"])
    convert_button.configure(style=_TTK_STYLE_NAMES["button"])
    darkmode_button.configure(
        style=_TTK_STYLE_NAMES["toggle_button"],
        text=palette["toggle_icon"],
    )

    text_cheats.configure(
        bg=palette["text_bg"],
        fg=_get_text_foreground(palette, text_is_placeholder),
        insertbackground=palette["text_fg"],
        selectbackground=palette["selection_bg"],
        selectforeground=palette["selection_fg"],
        relief="flat",
        borderwidth=1,
        highlightthickness=1,
        highlightbackground=palette["text_border"],
        highlightcolor=palette["focus_ring"],
    )

# ------------------------
# GUI Functions
# ------------------------

def main():
    if dnd_available and "TkinterDnD" in globals():
        window = TkinterDnD.Tk()
    else:
        window = tk.Tk()

    window.title(f"nxCheat_Splitter v{VERSION}")
    window.geometry("820x650")

    style = ttk.Style(window)
    dark_mode_on = _detect_dark_mode(window)
    include_name_var = tk.BooleanVar(value=True)
    placeholder = get_placeholder_text(dnd_available)
    placeholder_visible = True

    # ------------------------
    # GUI Actions
    # ------------------------

    def apply_current_theme():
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
            text_is_placeholder=placeholder_visible,
        )

    def set_cheat_text(content, *, is_placeholder):
        nonlocal placeholder_visible
        placeholder_visible = is_placeholder
        text_cheats.delete("1.0", tk.END)
        if content:
            text_cheats.insert(tk.END, content)
        apply_current_theme()

    def load_file(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                set_cheat_text(f.read(), is_placeholder=False)

            build_id = extract_build_id_from_filename(path)
            entry_buildid.delete(0, tk.END)
            entry_buildid.insert(0, build_id)

            messagebox.showinfo("Loaded", f"Loaded cheats from:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def browse_file():
        path = filedialog.askopenfilename(
            title="Select Cheat File",
            filetypes=[("Text Files", "*.txt")]
        )
        if path:
            load_file(path)

    def drop_file(event):
        path = event.data.strip("{}")
        if os.path.isfile(path):
            load_file(path)

    def convert_now():
        build_id = entry_buildid.get().strip()
        cheats_text = text_cheats.get("1.0", tk.END).strip()

        if not build_id:
            messagebox.showerror("Error", "No Build ID detected or entered.")
            return

        if placeholder_visible or not cheats_text:
            messagebox.showerror("Error", "Cheat text is empty.")
            return

        cheats = parse_cheats(cheats_text)

        if not cheats:
            messagebox.showerror("Error", "No valid cheat blocks found.")
            return

        created = create_eden_files(
            build_id,
            cheats,
            include_name_var.get()
        )

        messagebox.showinfo(
            "Success",
            f"Created {len(created)} cheat files under:\n{build_id}/"
        )

    # ------------------------
    # Dark Mode Toggle
    # ------------------------

    def toggle_dark_mode():
        nonlocal dark_mode_on
        dark_mode_on = not dark_mode_on

        apply_current_theme()

    # ------------------------
    # GUI Setup
    # ------------------------

    darkmode_button = ttk.Button(window, command=toggle_dark_mode)
    darkmode_button.place(x=770, y=10, width=40, height=30)

    label_buildid = tk.Label(window, text="Build ID:")
    label_buildid.pack(pady=5)

    entry_buildid = ttk.Entry(window, width=50)
    entry_buildid.pack(pady=3)

    browse_button = ttk.Button(window, text="Browse .txt File", command=browse_file)
    browse_button.pack(pady=5)

    dnd_status_message = get_dnd_unavailable_message(dnd_available)
    label_dnd_status = None
    if dnd_status_message is not None:
        label_dnd_status = tk.Label(
            window,
            text=dnd_status_message,
            fg="#8a5c00",
            wraplength=720,
            justify="center",
        )
        label_dnd_status.pack(pady=(0, 5))

    label_cheats = tk.Label(window, text="Cheat Text:")
    label_cheats.pack(pady=5)

    text_cheats = scrolledtext.ScrolledText(
        window,
        width=100,
        height=25,
        padx=10,
        pady=10,
    )
    text_cheats.pack(pady=5)

    text_cheats.insert(tk.END, placeholder)

    def on_focus_in(event):
        if placeholder_visible:
            set_cheat_text("", is_placeholder=False)

    def on_focus_out(event):
        if text_cheats.get("1.0", tk.END).strip() == "":
            set_cheat_text(placeholder, is_placeholder=True)

    text_cheats.bind("<FocusIn>", on_focus_in)
    text_cheats.bind("<FocusOut>", on_focus_out)

    checkbox_include_name = ttk.Checkbutton(
        window,
        text="Include cheat name in output file (required for Yuzu-based emulators)",
        variable=include_name_var
    )
    checkbox_include_name.pack(pady=5)

    convert_button = ttk.Button(
        window,
        text="Split Cheat File Into Folders",
        command=convert_now,
    )
    convert_button.pack(pady=10)

    if dnd_available:
        text_cheats.drop_target_register(DND_FILES)
        text_cheats.dnd_bind("<<Drop>>", drop_file)

    apply_current_theme()
    window.mainloop()

if __name__ == "__main__":
    main()
