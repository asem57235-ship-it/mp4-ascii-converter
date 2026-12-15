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

## Kullanım

### Masaüstü Arayüzü (GUI)
```bash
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
