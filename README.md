# MP4 → ASCII Art Converter (Linux)

High-speed MP4 → ASCII video converter and terminal player for Linux, powered by **FFmpeg + NumPy + Pillow + PySide6**.

## Features & ASCII Styles

- **Classic ASCII** (` .:-=+*#%@`)
- **Detailed ASCII (70 Characters)** (rich tonal transitions)
- **Single Letter / Single Character** (ASCII colored according to the video using a single letter/symbol of your choice)
- **Colored Blocks (Shaded)** (` ░▒▓█` colored according to the video)
- **Solid Colored Block (Mosaic)** (`█` vibrant block pixel art)
- **HD Half Block (`▀`)** (high-resolution colored block ASCII with 2 vertical pixels per cell)
- **Braille Dots (`⣿`)** (2×4 sub-pixel Braille matrix)
- **Edge-Detected (Sketch)** (` -/|\` line-art filter using Sobel edge detection)
- **Matrix / Digital (`01`)** (digital code aesthetic)

### Color Modes
- Video Color (Original / Vivid)
- Black & White (Monochrome)
- Matrix Green
- Retro Amber (CRT)
- Neon / Cyberpunk

### Output Formats
- **MP4 (H.264)** — Preserving original audio
- **GIF Animation**
- **WebM (VP9)**
- **ANSI Terminal Text (`.ans`)**
- **Live Playback Directly in Terminal (`--play`)**

<img width="1920" height="1080" alt="screenshot_2026-12-15_23-39-48" src="https://github.com/user-attachments/assets/5fcd93d7-676f-4556-b057-e2d39065f8af" />

<img width="1920" height="1080" alt="screenshot_2026-12-15_23-40-10" src="https://github.com/user-attachments/assets/00ed213f-d456-4a29-bfca-0832f70f89b9" />

## Usage
```bash
pip install pillow numpy PySide6
```
### Graphical User Interface (GUI)
```bash
./mp4-ascii
```

### Command-Line Interface (CLI)
```bash
# Single Letter ('A') ASCII MP4 colored according to the video
./mp4-ascii video.mp4 -o cikti_tek_harf.mp4 --style single --char A --color video --cols 120

# Colored block ASCII MP4
./mp4-ascii video.mp4 -o cikti_blok.mp4 --style blocks --color vivid --cols 110

# HD Half Block (▀) ASCII MP4
./mp4-ascii video.mp4 -o cikti_yarim_blok.mp4 --style half --color video --cols 120

# Play live directly in the terminal
./mp4-ascii video.mp4 --play --style classic --color video

# List all styles
./mp4-ascii --list-styles
```


# MP4 → ASCII Sanat Dönüştürücü (Linux)

Linux için **FFmpeg + NumPy + Pillow + PySide6** tabanlı yüksek hızlı MP4 → ASCII video dönüştürücü ve terminal oynatıcı.

## Özellikler & ASCII Çeşitleri

- **Klasik ASCII** (` .:-=+*#%@`)
- **Detaylı ASCII (70 Karakter)** (zengin ton geçişleri)
- **Tek Harf / Tek Karakter** (seçtiğiniz tek bir harf/sembol ile videoya göre renklenen ASCII)
- **Renkli Bloklar (Gölgeli)** (` ░▒▓█` videoya göre renklenir)
- **Dolu Renkli Blok (Mozaik)** (`█` canlı blok piksel sanatı)
- **HD Yarım Blok (`▀`)** (hücre başına 2 dikey piksel ile yüksek çözünürlüklü renkli blok ASCII)
- **Braille Noktalı (`⣿`)** (2×4 alt-piksel Braille matrisi)
- **Kenar Çizgili (Eskiz)** (Sobel kenar algılama ile ` -/|\` çizgisel filtre)
- **Matrix / Dijital (`01`)** (dijital kod estetiği)

### Renk Modları
- Video Renkli (Orijinal / Canlı)
- Siyah-Beyaz (Monokrom)
- Matrix Yeşili
- Retro Amber (CRT)
- Neon / Cyberpunk

### Çıktı Formatları
- **MP4 (H.264)** — Orijinal sesi koruyarak
- **GIF Animasyon**
- **WebM (VP9)**
- **ANSI Terminal Metni (`.ans`)**
- **Doğrudan Terminalde Canlı Oynatma (`--play`)**

<img width="1920" height="1080" alt="screenshot_2026-12-15_23-39-48" src="https://github.com/user-attachments/assets/5fcd93d7-676f-4556-b057-e2d39065f8af" />

<img width="1920" height="1080" alt="screenshot_2026-12-15_23-40-10" src="https://github.com/user-attachments/assets/00ed213f-d456-4a29-bfca-0832f70f89b9" />

## Kullanım
```bash
pip install pillow numpy PySide6
```
### Masaüstü Arayüzü (GUI)
```
./mp4-ascii
```

### Komut Satırı (CLI)
```bash
# Videoya göre renklenen Tek Harf ('A') ASCII MP4
./mp4-ascii video.mp4 -o cikti_tek_harf.mp4 --style single --char A --color video --cols 120

# Renkli bloklu ASCII MP4
./mp4-ascii video.mp4 -o cikti_blok.mp4 --style blocks --color vivid --cols 110

# HD Yarım Blok (▀) ASCII MP4
./mp4-ascii video.mp4 -o cikti_yarim_blok.mp4 --style half --color video --cols 120

# Doğrudan terminalde canlı oynat
./mp4-ascii video.mp4 --play --style classic --color video

# Tüm tarzları listele
./mp4-ascii --list-styles
```
