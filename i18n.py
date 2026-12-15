"""
Turkish (tr) and English (en) localization for MP4/Photo -> ASCII Converter.
Only Turkish and English are supported.
"""

from __future__ import annotations

import json
import locale
import os

SUPPORTED_LANGUAGES = ("tr", "en")
_CONFIG_FILE = os.path.expanduser("~/.config/mp4-ascii-converter/settings.json")
_THEME_KEY = "theme"
_LANG_KEY = "lang"


def _load_config() -> dict:
    """Load the whole settings JSON, returning {} on any error."""
    try:
        if os.path.isfile(_CONFIG_FILE):
            with open(_CONFIG_FILE, "r", encoding="utf-8") as fh:
                return json.load(fh)
    except Exception:
        pass
    return {}


def _save_config(data: dict) -> None:
    """Persist the whole settings JSON."""
    try:
        os.makedirs(os.path.dirname(_CONFIG_FILE), exist_ok=True)
        with open(_CONFIG_FILE, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    except Exception:
        pass


SUPPORTED_THEMES = ("dark", "light", "nord", "classic", "classic_dark", "classic_gtk")


def detect_default_language() -> str:
    """Load saved language ('tr' or 'en'), or infer from system locale (defaults to 'tr')."""
    data = _load_config()
    lang = str(data.get(_LANG_KEY, "")).lower()
    if lang in SUPPORTED_LANGUAGES:
        return lang

    env_lang = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "").lower()
    if env_lang.startswith("en"):
        return "en"
    if env_lang.startswith("tr"):
        return "tr"
    try:
        loc = (locale.getlocale()[0] or "").lower()
        if loc.startswith("en"):
            return "en"
    except Exception:
        pass
    return "tr"


def load_theme() -> str:
    """Load saved theme, defaulting to 'dark'."""
    data = _load_config()
    theme = str(data.get(_THEME_KEY, "dark")).lower()
    if theme in SUPPORTED_THEMES:
        return theme
    return "dark"


def save_language(lang: str) -> None:
    if lang not in SUPPORTED_LANGUAGES:
        return
    data = _load_config()
    data[_LANG_KEY] = lang
    _save_config(data)


def save_theme(theme: str) -> None:
    if theme not in SUPPORTED_THEMES:
        return
    data = _load_config()
    data[_THEME_KEY] = theme
    _save_config(data)


STYLE_TEXTS: dict[str, dict[str, tuple[str, str]]] = {
    "tr": {
        "classic": ("Klasik ASCII", "Klasik yoğunluk karakterleri ( .:-=+*#%@)"),
        "detailed": ("Detaylı ASCII (70 Karakter)", "Yüksek ton geçişli zengin ASCII karakter seti"),
        "single": ("Tek Harf / Tek Karakter", "Seçtiğin tek bir harf/karakter ile medyaya göre renklenen ASCII"),
        "blocks": ("Renkli Bloklar (Gölgeli)", "Görüntüye göre renklenen gölgeli blok karakterleri ( ░▒▓█)"),
        "solid": ("Dolu Renkli Blok (Mozaik)", "Tam dolu bloklarla canlı renkli mozaik piksel sanatı (█)"),
        "half": ("HD Yarım Blok (▀)", "Hücre başına 2 dikey piksel (▀) ile yüksek çözünürlüklü blok ASCII"),
        "braille": ("Braille Noktalı (⣿)", "Hücre başına 2x4 alt-piksel Braille nokta matrisi"),
        "edges": ("Kenar Çizgili (Eskiz)", "Sobel kenar algılama ile çizgisel ASCII eskiz filtresi"),
        "matrix": ("Matrix / Dijital (01)", "Dijital ikili kod ve siber semboller"),
    },
    "en": {
        "classic": ("Classic ASCII", "Classic density characters ( .:-=+*#%@)"),
        "detailed": ("Detailed ASCII (70 Chars)", "Rich 70-character ramp for smooth shading"),
        "single": ("Single Letter / Character", "One chosen character colored dynamically from the video/photo"),
        "blocks": ("Colored Blocks (Shaded)", "Shaded Unicode block characters ( ░▒▓█) colored by the media"),
        "solid": ("Solid Color Blocks (Mosaic)", "Full solid blocks (█) for vibrant mosaic pixel-ASCII art"),
        "half": ("HD Half Blocks (▀)", "2 vertical pixels per cell (▀) for double vertical resolution"),
        "braille": ("Braille Dots (⣿)", "2x4 sub-pixel Braille dot matrix per character cell"),
        "edges": ("Edge Sketch (Sobel)", "Sobel gradient edge detection ASCII line-art filter"),
        "matrix": ("Matrix / Digital (01)", "Digital binary & cyber glyph aesthetic"),
    },
}

COLOR_TEXTS: dict[str, dict[str, str]] = {
    "tr": {
        "video": "Medya Renkli (Orijinal)",
        "vivid": "Medya Renkli (Canlı)",
        "white": "Siyah-Beyaz (Monokrom)",
        "green": "Matrix Yeşili",
        "amber": "Retro Amber (CRT)",
        "cyberpunk": "Neon / Cyberpunk",
    },
    "en": {
        "video": "Media Color (Original)",
        "vivid": "Media Color (Vivid)",
        "white": "Black & White (Monochrome)",
        "green": "Matrix Green",
        "amber": "Retro Amber (CRT)",
        "cyberpunk": "Neon / Cyberpunk",
    },
}

TRANSLATIONS: dict[str, dict[str, str]] = {
    "tr": {
        "app_title": "MP4 & Fotoğraf → ASCII Sanat Dönüştürücü",
        "drop_hint": (
            "🎬 / 🖼️  Bir Video (MP4, MKV...) veya Fotoğraf (PNG, JPG...) seçin ya da sürükleyip bırakın\n\n"
            "Desteklenen ASCII Tarzları:\n"
            "• Klasik & Detaylı ASCII   • Tek Harf / Karakter ASCII\n"
            "• Renkli Bloklu (░▒▓█ / ▀)  • Braille Noktalı  • Kenar Eskiz  • Matrix\n\n"
            "Çıktılar: MP4, GIF, WebM, PNG, JPG, Düz Metin (.txt), ANSI (.ans)"
        ),
        "grp_files": "1. Medya Dosyaları",
        "lbl_input": "Giriş Dosyası (Video / Fotoğraf):",
        "ph_input": "Giriş videosu veya fotoğrafı (.mp4, .png, .jpg...)",
        "btn_browse": "Seç...",
        "lbl_output": "Çıktı Dosyası:",
        "ph_output": "Çıktı dosya yolu...",
        "btn_save_as": "Kaydet...",
        "lbl_format": "Çıktı Formatı:",
        "fmt_mp4": "MP4 Video (H.264)",
        "fmt_gif": "GIF Animasyon",
        "fmt_webm": "WebM Video (VP9)",
        "fmt_png": "PNG Fotoğraf (Kayıpsız)",
        "fmt_jpg": "JPG Fotoğraf",
        "fmt_webp": "WebP Fotoğraf",
        "fmt_txt": "Düz ASCII Metin (.txt)",
        "fmt_ans": "ANSI Renkli Metin (.ans)",
        "grp_style": "2. ASCII Sanat Tarzı ve Renk",
        "lbl_style": "ASCII Çeşidi:",
        "lbl_single_char": "Kullanılacak Tek Karakter:",
        "lbl_color": "Renk Modu:",
        "lbl_bg": "Arka Plan:",
        "bg_space": "Koyu Uzay (#080A0E)",
        "bg_black": "Tam Siyah (#000000)",
        "bg_navy": "Terminal Lacivert (#0B1320)",
        "bg_matrix": "Matrix Koyu Yeşil (#020D05)",
        "bg_custom": "Özel Renk Seç...",
        "dlg_bg_color": "Arka Plan Rengi Seç",
        "grp_tune": "3. Çözünürlük ve Filtre Ayarları",
        "sld_cols": "ASCII Sütun Genişliği",
        "sld_cols_suf": " sütun",
        "sld_font": "Karakter Font Boyutu",
        "sld_font_suf": " px",
        "sld_contrast": "Kontrast",
        "sld_bright": "Parlaklık",
        "sld_sat": "Renk Doygunluğu",
        "sld_thresh": "Karanlık Eşiği (Boşluk)",
        "lbl_font": "Monospace Yazı Tipi:",
        "chk_invert": "Ters Çevir",
        "chk_scanlines": "CRT Tarama Çizgisi",
        "grp_vid": "4. Video ve Ses",
        "chk_audio": "Orijinal Sesi Koru (MP4 / WebM)",
        "lbl_fps": "Hedef FPS:",
        "fps_orig": "Orijinal FPS",
        "fps_15": "15 FPS (Hızlı / Küçük)",
        "fps_24": "24 FPS (Sinema)",
        "fps_30": "30 FPS",
        "fps_60": "60 FPS",
        "no_media": "Dosya seçilmedi",
        "lbl_view": "Görünüm:",
        "view_ascii": "Sadece ASCII",
        "view_split": "Yan Yana (Orijinal | ASCII)",
        "view_orig": "Sadece Orijinal",
        "lbl_lang": "Dil:",
        "view_curtain": "Sürgülü Görünüm",
        "lbl_lang": "Dil:",
        "lbl_curtain": "Sürgü Konumu",
        "btn_pause": "⏸  Duraklat",
        "btn_play": "▶  Oynat",
        "tip_stop": "Oynatmayı Durdur ve Başa Sar",
        "theme_dark": "Karanlık",
        "theme_light": "Aydınlık",
        "theme_nord": "Nord",
        "theme_classic": "Klasik (Linux)",
        "theme_classic_dark": "Klasik Kara (Linux)",
        "theme_classic_gtk": "Klasik GTK",
        "lbl_theme": "Tema:",
        "chk_loop": "Döngü",
        "photo_badge": "🖼️ Fotoğraf Modu",
        "status_ready": "Hazır",
        "status_starting": "Başlatılıyor...",
        "status_cancelling": "İptal ediliyor...",
        "status_stopped": "Durduruldu / Hata",
        "btn_copy_txt": "ASCII Metni Kopyala",
        "btn_save_png": "Kareyi PNG Kaydet",
        "btn_play_term": "Terminalde Oynat",
        "btn_open_out": "Çıktıyı Aç",
        "btn_cancel": "İptal Et",
        "btn_convert_video": "🚀  ASCII Videoya Dönüştür",
        "btn_convert_photo": "🚀  ASCII Fotoğrafa Dönüştür",
        "btn_convert_txt": "📝  TXT Olarak Kaydet",
        "dlg_open_title": "Video veya Fotoğraf Seç",
        "dlg_open_filter": "Medya Dosyaları (*.mp4 *.mkv *.mov *.webm *.avi *.m4v *.png *.jpg *.jpeg *.webp *.bmp *.gif);;Videolar (*.mp4 *.mkv *.mov *.webm *.avi *.m4v);;Fotoğraflar (*.png *.jpg *.jpeg *.webp *.bmp *.tiff);;Tüm Dosyalar (*)",
        "dlg_save_title": "Çıktı Dosyasını Kaydet",
        "dlg_all_files": "Tüm Dosyalar (*)",
        "err_load_title": "Dosya Okuma Hatası",
        "err_preview": "Önizleme hatası: {err}",
        "err_play": "Oynatma hatası: {err}",
        "meta_video": "Video: {w}x{h} @ {fps:.2f} FPS | Süre: {dur} ({audio}) → ASCII: {ow}x{oh} ({cols}x{rows} hücre)",
        "meta_photo": "Fotoğraf: {w}x{h} ({codec}) → ASCII: {ow}x{oh} ({cols}x{rows} hücre)",
        "audio_yes": "Sesli",
        "audio_no": "Sessiz",
        "prog_fmt": "%{pct}  |  Kare: {curr}/{total}  |  Hız: {fps:.1f} FPS  |  Kalan: ~{eta:.1f} sn",
        "done_bar": "Tamamlandı! ({frames} kare, {elapsed:.1f} sn)",
        "done_title": "Dönüştürme Tamamlandı",
        "done_body": "Dosya başarıyla oluşturuldu:\n{path}\n\nIzgara: {grid}  |  Süre: {elapsed:.2f} sn",
        "err_convert_title": "Dönüştürme Durduruldu",
        "saved_title": "Kaydedildi",
        "saved_png_title": "ASCII Kareyi PNG Olarak Kaydet",
        "saved_png_body": "Önizleme karesi kaydedildi:\n{path}",
        "copied_title": "Kopyalandı",
        "copied_body": "Mevcut karenin düz ASCII metni panoya kopyalandı ({cols}x{rows}).",
        "term_cmd_title": "Terminal Komutu",
        "term_cmd_body": "Otomatik terminal uygulaması bulunamadı. Aşağıdaki komutu terminalinizde çalıştırabilirsiniz:\n\n{cmd}",
    },
    "en": {
        "app_title": "MP4 & Photo → ASCII Art Converter",
        "drop_hint": (
            "🎬 / 🖼️  Select or drag & drop a Video (MP4, MKV...) or Photo (PNG, JPG...)\n\n"
            "Supported ASCII Styles:\n"
            "• Classic & Detailed ASCII   • Single Letter / Character ASCII\n"
            "• Colored Blocks (░▒▓█ / ▀)  • Braille Dots  • Edge Sketch  • Matrix\n\n"
            "Outputs: MP4, GIF, WebM, PNG, JPG, Plain Text (.txt), ANSI (.ans)"
        ),
        "grp_files": "1. Media Files",
        "lbl_input": "Input File (Video / Photo):",
        "ph_input": "Input video or photo (.mp4, .png, .jpg...)",
        "btn_browse": "Browse...",
        "lbl_output": "Output File:",
        "ph_output": "Output file path...",
        "btn_save_as": "Save As...",
        "lbl_format": "Output Format:",
        "fmt_mp4": "MP4 Video (H.264)",
        "fmt_gif": "GIF Animation",
        "fmt_webm": "WebM Video (VP9)",
        "fmt_png": "PNG Photo (Lossless)",
        "fmt_jpg": "JPG Photo",
        "fmt_webp": "WebP Photo",
        "fmt_txt": "Plain ASCII Text (.txt)",
        "fmt_ans": "ANSI Colored Text (.ans)",
        "grp_style": "2. ASCII Art Style & Color",
        "lbl_style": "ASCII Style:",
        "lbl_single_char": "Single Character to Use:",
        "lbl_color": "Color Mode:",
        "lbl_bg": "Background:",
        "bg_space": "Dark Space (#080A0E)",
        "bg_black": "Pure Black (#000000)",
        "bg_navy": "Terminal Navy (#0B1320)",
        "bg_matrix": "Matrix Dark Green (#020D05)",
        "bg_custom": "Custom Color...",
        "dlg_bg_color": "Choose Background Color",
        "grp_tune": "3. Resolution & Filter Settings",
        "sld_cols": "ASCII Column Width",
        "sld_cols_suf": " cols",
        "sld_font": "Character Font Size",
        "sld_font_suf": " px",
        "sld_contrast": "Contrast",
        "sld_bright": "Brightness",
        "sld_sat": "Color Saturation",
        "sld_thresh": "Dark Threshold (Space)",
        "lbl_font": "Monospace Font:",
        "chk_invert": "Invert",
        "chk_scanlines": "CRT Scanlines",
        "grp_vid": "4. Video & Audio",
        "chk_audio": "Preserve Original Audio (MP4 / WebM)",
        "lbl_fps": "Target FPS:",
        "fps_orig": "Original FPS",
        "fps_15": "15 FPS (Fast / Small)",
        "fps_24": "24 FPS (Cinema)",
        "fps_30": "30 FPS",
        "fps_60": "60 FPS",
        "no_media": "No file selected",
        "lbl_view": "View:",
        "view_ascii": "ASCII Only",
        "view_split": "Side by Side (Original | ASCII)",
        "view_orig": "Original Only",
        "lbl_lang": "Language:",
        "view_curtain": "Curtain View",
        "lbl_lang": "Language:",
        "lbl_curtain": "Curtain Position",
        "btn_pause": "⏸  Pause",
        "btn_play": "▶  Play",
        "tip_stop": "Stop Playback & Rewind",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "theme_nord": "Nord",
        "theme_classic": "Classic (Linux)",
        "theme_classic_dark": "Classic Dark (Linux)",
        "theme_classic_gtk": "Classic GTK",
        "lbl_theme": "Theme:",
        "chk_loop": "Loop",
        "photo_badge": "🖼️ Photo Mode",
        "status_ready": "Ready",
        "status_starting": "Starting...",
        "status_cancelling": "Cancelling...",
        "status_stopped": "Stopped / Error",
        "btn_copy_txt": "Copy ASCII Text",
        "btn_save_png": "Save Frame PNG",
        "btn_play_term": "Play in Terminal",
        "btn_open_out": "Open Output",
        "btn_cancel": "Cancel",
        "btn_convert_video": "🚀  Convert to ASCII Video",
        "btn_convert_photo": "🚀  Convert to ASCII Photo",
        "btn_convert_txt": "📝  Export as TXT",
        "dlg_open_title": "Select Video or Photo",
        "dlg_open_filter": "Media Files (*.mp4 *.mkv *.mov *.webm *.avi *.m4v *.png *.jpg *.jpeg *.webp *.bmp *.gif);;Videos (*.mp4 *.mkv *.mov *.webm *.avi *.m4v);;Photos (*.png *.jpg *.jpeg *.webp *.bmp *.tiff);;All Files (*)",
        "dlg_save_title": "Save Output File",
        "dlg_all_files": "All Files (*)",
        "err_load_title": "File Load Error",
        "err_preview": "Preview error: {err}",
        "err_play": "Playback error: {err}",
        "meta_video": "Video: {w}x{h} @ {fps:.2f} FPS | Duration: {dur} ({audio}) → ASCII: {ow}x{oh} ({cols}x{rows} cells)",
        "meta_photo": "Photo: {w}x{h} ({codec}) → ASCII: {ow}x{oh} ({cols}x{rows} cells)",
        "audio_yes": "With Audio",
        "audio_no": "Silent",
        "prog_fmt": "{pct}%  |  Frame: {curr}/{total}  |  Speed: {fps:.1f} FPS  |  ETA: ~{eta:.1f}s",
        "done_bar": "Completed! ({frames} frame(s), {elapsed:.2f}s)",
        "done_title": "Conversion Complete",
        "done_body": "File created successfully:\n{path}\n\nGrid: {grid}  |  Elapsed: {elapsed:.2f}s",
        "err_convert_title": "Conversion Stopped",
        "saved_title": "Saved",
        "saved_png_title": "Save ASCII Frame as PNG",
        "saved_png_body": "Preview frame saved:\n{path}",
        "copied_title": "Copied",
        "copied_body": "Plain ASCII text for the current frame was copied to the clipboard ({cols}x{rows}).",
        "term_cmd_title": "Terminal Command",
        "term_cmd_body": "No automatic terminal emulator found. You can run this command in your terminal:\n\n{cmd}",
    },
}
