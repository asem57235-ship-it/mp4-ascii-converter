#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="${1:-/home/yigitd/.gemini/antigravity/brain/42815fb3-38f7-482a-b519-b52842c83999/scratch/appimage_build}"
DOWNLOADS_DIR="$(xdg-user-dir DOWNLOAD 2>/dev/null || echo "$HOME/Downloads")"
OUT_APPIMAGE="$DOWNLOADS_DIR/MP4-ASCII-Converter-x86_64.AppImage"

mkdir -p "$BUILD_DIR" "$DOWNLOADS_DIR"

# 1. Setup PyInstaller build venv if missing
if [ ! -x "$BUILD_DIR/venv/bin/pyinstaller" ]; then
    uv venv -p /usr/bin/python3 --system-site-packages "$BUILD_DIR/venv"
    uv pip install --python "$BUILD_DIR/venv/bin/python" pyinstaller
fi

# 2. Download appimagetool if missing
APPIMAGETOOL="$BUILD_DIR/appimagetool-x86_64.AppImage"
if [ ! -x "$APPIMAGETOOL" ]; then
    curl -fsSL -o "$APPIMAGETOOL" \
        "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
    chmod +x "$APPIMAGETOOL"
fi

# 3. Build frozen directory via PyInstaller
rm -rf "$BUILD_DIR/dist" "$BUILD_DIR/work" "$BUILD_DIR/AppDir"
"$BUILD_DIR/venv/bin/pyinstaller" \
    --noconfirm \
    --clean \
    --onedir \
    --name mp4-ascii-converter \
    --paths "$PROJECT_DIR" \
    --distpath "$BUILD_DIR/dist" \
    --workpath "$BUILD_DIR/work" \
    --specpath "$BUILD_DIR/work" \
    --hidden-import app \
    --hidden-import ascii_engine \
    --hidden-import i18n \
    --exclude-module PySide6.QtWebEngineCore \
    --exclude-module PySide6.QtWebEngineWidgets \
    --exclude-module PySide6.Qt3DCore \
    --exclude-module PySide6.Qt3DRender \
    --exclude-module PySide6.QtQuick \
    --exclude-module PySide6.QtQml \
    --exclude-module PySide6.QtMultimedia \
    --exclude-module PySide6.QtPdf \
    --exclude-module tkinter \
    "$PROJECT_DIR/cli.py"

# 4. Assemble AppDir
APPDIR="$BUILD_DIR/AppDir"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/fonts" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/scalable/apps"

cp -a "$BUILD_DIR/dist/mp4-ascii-converter/." "$APPDIR/usr/bin/"
if [ -f "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf" ]; then
    cp "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf" "$APPDIR/usr/share/fonts/"
fi

cp "$PROJECT_DIR/icon.svg" "$APPDIR/mp4-ascii-converter.svg"
cp "$PROJECT_DIR/icon.svg" "$APPDIR/usr/share/icons/hicolor/scalable/apps/mp4-ascii-converter.svg"
# .DirIcon must be PNG (SVG is hard to parse for file managers / thumbnailers)
rsvg-convert -w 256 -h 256 "$PROJECT_DIR/icon.svg" -o "$APPDIR/mp4-ascii-converter.png"
cp "$APPDIR/mp4-ascii-converter.png" "$APPDIR/.DirIcon"

cat > "$APPDIR/mp4-ascii-converter.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=MP4 & Photo → ASCII Converter
Name[tr]=MP4 & Fotoğraf → ASCII Dönüştürücü
Comment=Convert MP4 videos and photos into ASCII art
Comment[tr]=MP4 videoları ve fotoğrafları ASCII sanata dönüştürün
Exec=mp4-ascii-converter --gui %f
Icon=mp4-ascii-converter
Terminal=false
Categories=AudioVideo;Video;Graphics;
MimeType=video/mp4;video/x-matroska;video/webm;video/quicktime;image/png;image/jpeg;image/webp;
EOF

cp "$APPDIR/mp4-ascii-converter.desktop" "$APPDIR/usr/share/applications/mp4-ascii-converter.desktop"

cat > "$APPDIR/AppRun" <<'EOF'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "${0}")")"
export APPDIR="$HERE"
export PATH="$HERE/usr/bin:$PATH"
exec "$HERE/usr/bin/mp4-ascii-converter" "$@"
EOF
chmod +x "$APPDIR/AppRun"

# 5. Package AppImage
ARCH=x86_64 "$APPIMAGETOOL" --no-appstream "$APPDIR" "$OUT_APPIMAGE"
chmod +x "$OUT_APPIMAGE"
ls -lh "$OUT_APPIMAGE"
