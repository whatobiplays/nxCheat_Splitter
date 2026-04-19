# Cheat File Splitter

<img width="256" height="256" alt="converter" src="assets/icon.png" />

A cross-platform tool to split Nintendo Switch cheat files into per-build-ID folders.  
Compatible with Eden Emulator and similar emulators that require cheats in individual folders.  
Supports `Browse .txt File`, manual paste, optional drag-and-drop, dark mode, and Windows/macOS/Linux.

---

## Table of Contents

- [Features](#features)  
- [Compatibility](#compatibility)  
- [Requirements](#requirements)  
- [Installation](#installation)  
  - [Python Version](#python-version)  
  - [Pip Install Option](#pip-install-option)  
  - [Release Artifacts](#release-artifacts)  
  - [Build from Source](#build-from-source)  
- [Usage](#usage)  
- [Screenshots](#screenshots)  
- [Example](#example)  
- [Contributing](#contributing)  
- [Disclaimer](#disclaimer)  

---

## Features

- ✅ `Browse .txt File` and manual paste as first-class input workflows  
- ✅ Optional drag-and-drop `.txt` file loading when supported by the current environment  
- ✅ Auto-detect Build ID from filename  
- ✅ Generates separate folders per Build ID to prevent mix-ups  
- ✅ Light/Dark mode toggle  

---

## Compatibility

- ✅ **Windows:** supported, with a packaged `nxCheat_Splitter-windows.exe` release artifact
- ✅ **macOS:** supported by the `macos-latest` GitHub Actions build job, with `nxCheat_Splitter-macos.app.zip` or `nxCheat_Splitter-macos` as the release artifact
- ✅ **Linux:** supported by the `ubuntu-latest` GitHub Actions build job, with `nxCheat_Splitter-linux` as the release artifact
- ℹ️ Optional drag-and-drop support depends on the local Python/Tk environment and `tkinterdnd2` availability on each platform

---

### Requirements

- Python 3.10+  
- `tkinter` (built-in with Python)  
- Optional, platform-dependent drag-and-drop support:  
  ```
  pip install tkinterdnd2
  ```
  If the library is unavailable for the current environment, the app still works with `Browse .txt File` and manual paste.

* Build tool (for creating standalone platform-native artifacts):

  ```
  pip install pyinstaller
  ```

> **Note:** The package entry point and the `.pyw` launcher use the same dependencies. Drag-and-drop remains optional in both cases.

---

### Installation

#### Python Version

1. Clone or download the repository:

   ```
   git clone https://github.com/Ninjistix/nxCheat_Splitter.git
   ```
2. Navigate to the project folder:

   ```
   cd nxCheat_Splitter
   ```
3. Install base dependencies:

   ```
   pip install -r requirements.txt
   ```
4. Optional: install drag-and-drop support when your platform and Tk setup support `tkinterdnd2`:

   ```
   pip install tkinterdnd2
   ```
5. Run the program:

* **Windows**

  ```
  pythonw src/nxCheat_Splitter.pyw
  ```

  If `pythonw` is not available in your environment, run the same file with `python`.

* **macOS / Linux**

  ```
  python3 src/nxCheat_Splitter.pyw
  ```

  If your environment maps Python 3 to `python`, run the same file with `python` instead.

> **Note:** The shared application code lives in `src/nxCheat_Splitter/`, and the GUI launcher file is `src/nxCheat_Splitter.pyw`.

#### Pip Install Option

Install as a Python package and use the command line:

```
pip install .
nxcheat
```

This launches the GUI directly.

If you also want optional drag-and-drop support through package extras:

```
pip install ".[dnd]"
nxcheat
```

#### Release Artifacts

Download the release artifact that matches your platform from the Releases page. The artifact names come from `.github/workflows/release-build.yml`:

- **Windows:** `nxCheat_Splitter-windows.exe`
- **macOS:** `nxCheat_Splitter-macos.app.zip` (or `nxCheat_Splitter-macos` binary fallback)
- **Linux:** `nxCheat_Splitter-linux` (ELF binary)

#### Build from Source

If you want to create your own standalone build:

1. Ensure `pyinstaller` is installed:

   ```
   pip install pyinstaller
   ```
2. Run the platform build script in the project root:

   - **Windows**

     ```
     build.bat
     ```

   - **macOS / Linux**

     ```
     ./build.sh
     ```

   The scripts:

   * Automatically detect the main Python script (`src/nxCheat_Splitter.py` or `.pyw`).
   * Include the `assets/` directory using OS-specific PyInstaller `--add-data` separator:
     - Windows: `;`
     - macOS/Linux: `:`
   * Produce platform-native outputs in `dist/`:
     - Windows: `nxCheat_Splitter.exe`
     - macOS: `nxCheat_Splitter.app` (or Mach-O binary fallback)
     - Linux: `nxCheat_Splitter` (ELF binary)
   * Remove generated `.spec` and `build/` folders after completion.

> **Note:** The build script works even if the project folder is renamed.

### GitHub Actions Releases

The workflow `.github/workflows/release-build.yml` builds and packages release artifacts from the same source across:

- `windows-latest`
- `macos-latest`
- `ubuntu-latest`

When a GitHub Release is published, the workflow builds and uploads release assets for each OS.
You can also trigger it manually via **workflow_dispatch** to test matrix builds without publishing.

### Icons and Bundled Assets by Platform

- **Windows**
  - Icon preference: `assets/*.ico`
  - Packaged artifact: `nxCheat_Splitter-windows.exe`
- **macOS**
  - Icon preference: `assets/*.icns`
  - Fallback icon: default app icon if `.icns` is missing
  - Packaged artifact: `nxCheat_Splitter-macos.app.zip`, with `nxCheat_Splitter-macos` as the fallback when no `.app` bundle is produced
- **Linux**
  - Icon preference: `assets/*.png`
  - Packaged artifact: `nxCheat_Splitter-linux` ELF binary

All platforms bundle the entire `assets/` directory inside the built artifact using PyInstaller.

---

### Usage

1. Ensure your cheat file is named `BUILDID.txt`, e.g., `421C5411B487EB4D.txt`.
2. Open the program through the `src/nxCheat_Splitter.pyw` launcher, the installed `nxcheat` command, or a packaged executable.
3. Use **Browse .txt File** to load your cheat file, or paste cheats into the text box.
4. If the app shows drag-and-drop as available at startup, you can also drag-and-drop a `.txt` file as an optional shortcut.
5. Enter the Build ID manually if it is not automatically detected.
6. Click **Split Cheat File Into Folders**.

> **Note:** When drag-and-drop support is unavailable in the current environment, the app shows a startup info label and `Browse .txt File` remains the primary supported file-loading workflow.

> **Note:** Output folders are created **next to the launcher or packaged executable that you run**.

Output folders will have this structure:

```
BUILDID/
  CheatName/
    cheats/
      BUILDID.txt
```

---

### Screenshots

**Light & Dark Mode**

<table>
<tr>
<td><img src="assets/lightmode.png" alt="Light Mode" width="350"></td>
<td><img src="assets/darkmode.png" alt="Dark Mode" width="350"></td>
</tr>
<tr>
<td align="center">Light Mode</td>
<td align="center">Dark Mode</td>
</tr>
</table>

**Full Workflow (Input → Output → Subfolders)**

<img src="assets/screenshot.png" alt="Full Splitter Workflow" width="700">

*Screenshot shows the program GUI with cheats input (left), the main output folder for the Build ID (middle), and the subfolders for individual cheats (right/bottom).*

---

### Example

Input file `421C5411B487EB4D.txt`:

```
[4x Shiny Chance]
04000000 00DEF438 11000508
04000000 00DEF448 531E7515
040000
```

---

### Contributing

Contributions are welcome! You can help by:

* Forking the repository and creating a feature branch
* Submitting pull requests with bug fixes or improvements
* Reporting issues on GitHub

Please make sure your code follows the existing style and works on Windows 10/11.

---

### Disclaimer

This program is provided "as-is" and comes with **no warranty**.
The author does not offer support for any issues.

You are welcome to fork the repository, make modifications, and submit pull requests.
