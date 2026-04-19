#!/usr/bin/env bash
set -euo pipefail

# ========================================
# nxCheat_Splitter Build Script (macOS/Linux)
# Builds standalone artifacts from src/*.pyw or src/*.py using PyInstaller
# ========================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$ROOT_DIR/src"
ASSETS_DIR="$ROOT_DIR/assets"
DIST_DIR="$ROOT_DIR/dist"
BUILD_DIR="$ROOT_DIR/build"
SPEC_NAME="nxCheat_Splitter.spec"
ADD_DATA_SEP=":"

MAIN_SCRIPT="$(find "$SRC_DIR" -maxdepth 1 -type f -name '*.pyw' | head -n 1 || true)"
if [[ -z "$MAIN_SCRIPT" ]]; then
  MAIN_SCRIPT="$(find "$SRC_DIR" -maxdepth 1 -type f -name '*.py' | head -n 1 || true)"
fi

if [[ -z "$MAIN_SCRIPT" ]]; then
  echo "ERROR: No Python script found in $SRC_DIR."
  exit 1
fi

ICON_OPTION=()
OS_NAME="$(uname -s)"
APP_NAME="nxCheat_Splitter"

if [[ "$OS_NAME" == "Darwin" ]]; then
  ICON_FILE="$(find "$ASSETS_DIR" -maxdepth 1 -type f -name '*.icns' | head -n 1 || true)"
  if [[ -n "$ICON_FILE" ]]; then
    ICON_OPTION=(--icon "$ICON_FILE")
  else
    echo "WARNING: No .icns found in $ASSETS_DIR. macOS bundle will use default icon."
  fi

  rm -rf "$DIST_DIR" "$BUILD_DIR"
  pyinstaller --noconsole --windowed --onedir "${ICON_OPTION[@]}" --add-data "$ASSETS_DIR${ADD_DATA_SEP}assets" -n "$APP_NAME" "$MAIN_SCRIPT"

  if [[ -d "$DIST_DIR/$APP_NAME.app" ]]; then
    echo "Build complete: $DIST_DIR/$APP_NAME.app"
  else
    echo "Build complete: $DIST_DIR/$APP_NAME (Mach-O binary fallback)"
  fi
else
  ICON_FILE="$(find "$ASSETS_DIR" -maxdepth 1 -type f -name '*.png' | head -n 1 || true)"
  if [[ -n "$ICON_FILE" ]]; then
    ICON_OPTION=(--icon "$ICON_FILE")
  else
    echo "WARNING: No .png found in $ASSETS_DIR. Using default icon."
  fi

  rm -rf "$DIST_DIR" "$BUILD_DIR"
  pyinstaller --noconsole --windowed --onefile "${ICON_OPTION[@]}" --add-data "$ASSETS_DIR${ADD_DATA_SEP}assets" -n "$APP_NAME" "$MAIN_SCRIPT"
  echo "Build complete: $DIST_DIR/$APP_NAME (ELF binary)"
fi

rm -f "$ROOT_DIR/$SPEC_NAME"
rm -rf "$BUILD_DIR"
