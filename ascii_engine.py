"""
MP4 -> ASCII Video & Art Conversion Engine (Linux / FFmpeg + NumPy + Pillow)
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif"}
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".flv", ".wmv"}


def is_image_file(path: str) -> bool:
    """Return True if path is a static photo/image (or single-frame image)."""
    ext = os.path.splitext(path)[1].lower()
    if ext in IMAGE_EXTENSIONS:
        return True
    if ext == ".gif" and os.path.isfile(path):
        try:
            with Image.open(path) as im:
                return getattr(im, "n_frames", 1) <= 1
        except Exception:
            return False
    return False

# ---------------------------------------------------------------------------
# Style & Color definitions
# ---------------------------------------------------------------------------

ASCII_STYLES: dict[str, dict[str, str]] = {
    "classic": {
        "name": "Klasik ASCII",
        "desc": "Klasik yoğunluk karakterleri ( .:-=+*#%@)",
        "chars": " .:-=+*#%@",
    },
    "detailed": {
        "name": "Detaylı ASCII (70 Karakter)",
        "desc": "Yüksek ton geçişli zengin ASCII karakter seti",
        "chars": " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    },
    "single": {
        "name": "Tek Harf / Tek Karakter",
        "desc": "Seçtiğin tek bir harf/karakter ile videoya göre renklenen ASCII",
        "chars": "A",
    },
    "blocks": {
        "name": "Renkli Bloklar (Gölgeli)",
        "desc": "Videoya göre renklenen gölgeli blok karakterleri ( ░▒▓█)",
        "chars": " ░▒▓█",
    },
    "solid": {
        "name": "Dolu Renkli Blok (Mozaik)",
        "desc": "Tam dolu bloklarla canlı renkli mozaik piksel sanatı (█)",
        "chars": "█",
    },
    "half": {
        "name": "HD Yarım Blok (▀)",
        "desc": "Hücre başına 2 dikey piksel (▀) ile yüksek çözünürlüklü blok ASCII",
        "chars": "▀",
    },
    "braille": {
        "name": "Braille Noktalı (⣿)",
        "desc": "Hücre başına 2x4 alt-piksel Braille nokta matrisi",
        "chars": "",
    },
    "edges": {
        "name": "Kenar Çizgili (Eskiz)",
        "desc": "Sobel kenar algılama ile çizgisel ASCII eskiz filtresi",
        "chars": " -/|\\.",
    },
    "matrix": {
        "name": "Matrix / Dijital (01)",
        "desc": "Dijital ikili kod ve siber semboller",
        "chars": " 01.:+*#@$",
    },
}

COLOR_MODES: dict[str, dict[str, str]] = {
    "video": {
        "name": "Video Renkli (Orijinal)",
        "desc": "Her karakter bulunduğu video pikselinin rengini alır",
    },
    "vivid": {
        "name": "Video Renkli (Canlı)",
        "desc": "Doygunluğu artırılmış parlak video renkleri",
    },
    "white": {
        "name": "Siyah-Beyaz (Monokrom)",
        "desc": "Klasik siyah zemin üzerinde beyaz/gri tonlar",
    },
    "green": {
        "name": "Matrix Yeşili",
        "desc": "Klasik fosfor yeşil terminal görünümü",
    },
    "amber": {
        "name": "Retro Amber (CRT)",
        "desc": "Eski kehribar CRT monitör tonları",
    },
    "cyberpunk": {
        "name": "Neon / Cyberpunk",
        "desc": "Parlaklığa göre camgöbeği-magenta neon geçişi",
    },
}


# ---------------------------------------------------------------------------
# Font discovery (Linux)
# ---------------------------------------------------------------------------

PREFERRED_FONT_PATHS = [
    os.path.join(os.environ.get("APPDIR", ""), "usr/share/fonts/DejaVuSansMono-Bold.ttf") if os.environ.get("APPDIR") else "",
    "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Regular.ttf",
    "/usr/share/fonts/TTF/Hack-Regular.ttf",
    "/usr/share/fonts/noto/NotoSansMono-Regular.ttf",
    "/usr/share/fonts/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]


def discover_monospace_fonts() -> list[tuple[str, str]]:
    """Return a list of (display_name, path) for monospace fonts available on Linux."""
    found: list[tuple[str, str]] = []
    seen_paths: set[str] = set()

    # Check fc-list first for system-wide discovery
    if shutil.which("fc-list"):
        try:
            proc = subprocess.run(
                ["fc-list", ":spacing=100", "-f", "%{family[0]}|%{style[0]}|%{file}\n"],
                capture_output=True,
                text=True,
                timeout=3,
            )
            if proc.returncode == 0:
                for line in proc.stdout.splitlines():
                    parts = line.strip().split("|")
                    if len(parts) == 3:
                        fam, style, path = parts
                        if path.endswith((".ttf", ".otf")) and os.path.exists(path) and path not in seen_paths:
                            # Prefer regular/bold/medium styles over thin/oblique
                            if any(k in style.lower() for k in ("italic", "oblique", "thin", "light")):
                                continue
                            seen_paths.add(path)
                            found.append((f"{fam} ({style})", path))
        except Exception:
            pass

    for path in PREFERRED_FONT_PATHS:
        if os.path.exists(path) and path not in seen_paths:
            seen_paths.add(path)
            found.append((os.path.basename(path), path))

    # Prioritize DejaVu Sans Mono / JetBrains / Hack / Noto at the top
    def priority(item: tuple[str, str]) -> tuple[int, str]:
        name = item[0].lower()
        if "dejavu sans mono" in name and "bold" in name:
            return (0, name)
        if "dejavu sans mono" in name:
            return (1, name)
        if "jetbrains" in name:
            return (2, name)
        if "hack" in name:
            return (3, name)
        if "noto sans mono" in name:
            return (4, name)
        return (5, name)

    found.sort(key=priority)
    return found


def find_default_font() -> Optional[str]:
    """Return the best available monospace font path on Linux."""
    for path in PREFERRED_FONT_PATHS:
        if os.path.exists(path):
            return path
    if shutil.which("fc-match"):
        try:
            proc = subprocess.run(
                ["fc-match", "-f", "%{file}", "monospace"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            candidate = proc.stdout.strip()
            if candidate and os.path.exists(candidate):
                return candidate
        except Exception:
            pass
    fonts = discover_monospace_fonts()
    return fonts[0][1] if fonts else None


# ---------------------------------------------------------------------------
# Configuration & Video Metadata
# ---------------------------------------------------------------------------

@dataclass
class AsciiConfig:
    style: str = "classic"
    color_mode: str = "video"
    single_char: str = "A"
    cols: int = 120
    font_size: int = 14
    font_path: Optional[str] = None
    contrast: float = 1.15
    brightness: float = 0.0  # -100 .. +100
    saturation: float = 1.15
    invert: bool = False
    dark_threshold: int = 16  # luminance below this becomes space in single/classic
    bg_color: tuple[int, int, int] = (8, 10, 14)
    scanlines: bool = False
    preserve_audio: bool = True
    target_fps: Optional[float] = None
    output_format: str = "mp4"  # mp4 | gif | webm


@dataclass
class VideoInfo:
    path: str
    width: int
    height: int
    fps: float
    duration: float
    frame_count: int
    has_audio: bool
    codec: str = ""
    is_image: bool = False


def _ensure_ffmpeg() -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError(
            "Sistemde 'ffmpeg' veya 'ffprobe' bulunamadı. "
            "Lütfen paket yöneticinizle kurun (ör: sudo pacman -S ffmpeg / sudo apt install ffmpeg)."
        )


def _parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 30.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d != 0 else 30.0
        except ValueError:
            return 30.0
    try:
        return float(rate_str)
    except ValueError:
        return 30.0


def load_image_frame(path: str) -> np.ndarray:
    """Load a photo/image file as RGB24 uint8 numpy array (respecting EXIF orientation)."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Dosya bulunamadı: {path}")
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            bg = Image.new("RGB", im.size, (0, 0, 0))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            rgb_im = bg
        else:
            rgb_im = im.convert("RGB")
        return np.asarray(rgb_im, dtype=np.uint8).copy()


def probe_video(path: str) -> VideoInfo:
    """Inspect video or photo metadata."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Dosya bulunamadı: {path}")

    if is_image_file(path):
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            return VideoInfo(
                path=path,
                width=im.width,
                height=im.height,
                fps=0.0,
                duration=0.0,
                frame_count=1,
                has_audio=False,
                codec=(im.format or "IMAGE").lower(),
                is_image=True,
            )

    _ensure_ffmpeg()

    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if proc.returncode != 0:
        raise RuntimeError(f"Video okunamadı (ffprobe hatası): {proc.stderr.strip()}")

    data = json.loads(proc.stdout or "{}")
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise ValueError("Dosyada geçerli bir video akışı (stream) bulunamadı.")

    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    fps = _parse_fps(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1")
    duration = float(v_stream.get("duration") or fmt.get("duration") or 0.0)
    nb_frames = v_stream.get("nb_frames")
    if nb_frames and str(nb_frames).isdigit():
        frame_count = int(nb_frames)
    elif duration > 0:
        frame_count = max(1, int(round(duration * fps)))
    else:
        frame_count = 0

    return VideoInfo(
        path=path,
        width=width,
        height=height,
        fps=fps,
        duration=duration,
        frame_count=frame_count,
        has_audio=has_audio,
        codec=v_stream.get("codec_name", ""),
    )


def extract_preview_frame(path: str, timestamp_sec: float = 0.0) -> np.ndarray:
    """Extract a single RGB24 frame from a video or photo."""
    info = probe_video(path)
    if info.is_image:
        return load_image_frame(path)
    ts = max(0.0, min(timestamp_sec, max(0.0, info.duration - 0.05))) if info.duration > 0 else 0.0

    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-ss",
        f"{ts:.3f}",
        "-i",
        path,
        "-frames:v",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=20)
    expected = info.width * info.height * 3
    if proc.returncode != 0 or len(proc.stdout) < expected:
        # Retry from start if seeking past keyframe failed
        cmd_fallback = [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-frames:v",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "pipe:1",
        ]
        proc = subprocess.run(cmd_fallback, capture_output=True, timeout=20)
        if proc.returncode != 0 or len(proc.stdout) < expected:
            raise RuntimeError(f"Önizleme karesi çıkarılamadı: {proc.stderr.decode(errors='ignore')}")

    frame = np.frombuffer(proc.stdout[:expected], dtype=np.uint8).reshape((info.height, info.width, 3))
    return frame.copy()


# ---------------------------------------------------------------------------
# Glyph Atlas & Vectorized ASCII Renderer
# ---------------------------------------------------------------------------

class GlyphAtlas:
    """Pre-renders monospace character masks into a NumPy float32 array."""

    def __init__(self, chars: list[str], font_path: Optional[str], font_size: int):
        self.chars = chars
        self.font_size = max(6, int(font_size))
        self.font_path = font_path or find_default_font()

        if self.font_path and os.path.exists(self.font_path):
            self.font = ImageFont.truetype(self.font_path, self.font_size)
        else:
            self.font = ImageFont.load_default()

        # Measure consistent monospace cell width & height
        bbox = self.font.getbbox("█")
        bbox_m = self.font.getbbox("M")
        w_adv = int(round(self.font.getlength("M")))
        self.cell_w = max(4, w_adv, (bbox[2] - bbox[0]), (bbox_m[2] - bbox_m[0]))
        ascent, descent = self.font.getmetrics() if hasattr(self.font, "getmetrics") else (self.font_size, 3)
        self.cell_h = max(6, ascent + descent)

        # Render each glyph mask
        masks = np.zeros((len(chars), self.cell_h, self.cell_w), dtype=np.float32)
        for idx, ch in enumerate(chars):
            if ch == " ":
                continue
            if ch == "█":
                masks[idx, :, :] = 1.0
                continue
            if ch == "▀":
                masks[idx, : self.cell_h // 2, :] = 1.0
                continue
            img = Image.new("L", (self.cell_w, self.cell_h), 0)
            draw = ImageDraw.Draw(img)
            # Center horizontally if narrow
            ch_w = self.font.getlength(ch) if hasattr(self.font, "getlength") else self.cell_w
            x_off = max(0.0, (self.cell_w - ch_w) / 2.0)
            draw.text((x_off, 0), ch, fill=255, font=self.font)
            arr = np.asarray(img, dtype=np.float32) / 255.0
            masks[idx] = arr

        self.masks = masks  # shape: (N, cell_h, cell_w)


def _compute_grid_size(src_w: int, src_h: int, cols: int, cell_w: int, cell_h: int) -> tuple[int, int, int, int]:
    """Compute (cols, rows, out_w, out_h) keeping video aspect ratio and even output dimensions."""
    cols = max(16, int(cols))
    # Aspect ratio preservation: (cols * cell_w) / (rows * cell_h) == src_w / src_h
    target_rows = max(8, int(round((src_h / max(1, src_w)) * cols * (cell_w / max(1, cell_h)))))

    # Ensure output pixel dimensions are divisible by 2 for libx264 yuv420p
    out_w = cols * cell_w
    out_h = target_rows * cell_h
    if out_w % 2 != 0:
        out_w += 1
    if out_h % 2 != 0:
        out_h += 1
    return cols, target_rows, out_w, out_h


class AsciiRenderer:
    """High-speed vectorized NumPy ASCII video frame renderer."""

    def __init__(self, src_w: int, src_h: int, config: AsciiConfig):
        self.src_w = src_w
        self.src_h = src_h
        self.config = config
        self.style = config.style if config.style in ASCII_STYLES else "classic"

        # Build character list for the selected style
        if self.style == "braille":
            # 256 Braille glyphs U+2800 .. U+28FF
            self.chars = [chr(0x2800 + i) for i in range(256)]
        elif self.style == "single":
            ch = (config.single_char or "A").strip()
            ch = ch[0] if ch else "A"
            self.chars = [" ", ch]
        elif self.style == "solid":
            self.chars = [" ", "█"]
        elif self.style == "half":
            self.chars = ["▀"]
        else:
            raw_chars = ASCII_STYLES[self.style]["chars"]
            self.chars = list(raw_chars)

        self.atlas = GlyphAtlas(self.chars, config.font_path, config.font_size)
        self.cols, self.rows, self.out_w, self.out_h = _compute_grid_size(
            src_w, src_h, config.cols, self.atlas.cell_w, self.atlas.cell_h
        )
        self._frame_idx = 0

        # Precompute Braille bit weights for 2x4 block:
        # Braille dot layout:
        # (0,0)=0x01  (0,1)=0x08
        # (1,0)=0x02  (1,1)=0x10
        # (2,0)=0x04  (2,1)=0x20
        # (3,0)=0x40  (3,1)=0x80
        self._braille_bits = np.array(
            [
                [0x01, 0x08],
                [0x02, 0x10],
                [0x04, 0x20],
                [0x40, 0x80],
            ],
            dtype=np.uint8,
        )

    def _adjust_rgb(self, rgb: np.ndarray) -> np.ndarray:
        """Apply brightness, contrast, and saturation adjustments to float32 RGB (0..255)."""
        cfg = self.config
        arr = rgb.astype(np.float32)

        # Contrast & Brightness
        if cfg.contrast != 1.0 or cfg.brightness != 0.0:
            arr = (arr - 127.5) * cfg.contrast + 127.5 + cfg.brightness * 2.55

        # Saturation (boosted automatically in vivid mode)
        sat = cfg.saturation * (1.45 if cfg.color_mode == "vivid" else 1.0)
        if abs(sat - 1.0) > 1e-3:
            lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            arr = lum[..., None] + (arr - lum[..., None]) * sat

        if cfg.invert:
            arr = 255.0 - arr

        return np.clip(arr, 0.0, 255.0)

    def _apply_color_palette(self, rgb_adj: np.ndarray, lum: np.ndarray) -> np.ndarray:
        """Compute per-cell foreground RGB (rows, cols, 3) float32 based on color_mode."""
        mode = self.config.color_mode
        if mode in ("video", "vivid"):
            return rgb_adj

        norm = np.clip(lum / 255.0, 0.0, 1.0)
        # Boost minimum visibility slightly for monochrome palettes
        val = np.clip(norm * 1.15, 0.0, 1.0)

        out = np.zeros_like(rgb_adj)
        if mode == "white":
            c = val * 255.0
            out[..., 0] = c
            out[..., 1] = c
            out[..., 2] = c
        elif mode == "green":
            out[..., 0] = (val ** 2.2) * 90.0
            out[..., 1] = np.clip(val * 255.0, 0.0, 255.0)
            out[..., 2] = (val ** 1.8) * 110.0
        elif mode == "amber":
            out[..., 0] = np.clip(val * 255.0, 0.0, 255.0)
            out[..., 1] = np.clip(val * 175.0, 0.0, 255.0)
            out[..., 2] = (val ** 2.0) * 45.0
        elif mode == "cyberpunk":
            # Blend electric cyan (0, 245, 255) -> neon magenta (255, 45, 210)
            out[..., 0] = val * 255.0
            out[..., 1] = (1.0 - val * 0.75) * 235.0 * np.clip(val * 1.6, 0.0, 1.0)
            out[..., 2] = np.clip(180.0 + val * 75.0, 0.0, 255.0) * np.clip(val * 1.5, 0.0, 1.0)
        else:
            return rgb_adj
        return out

    def _sample_grid(self, rgb_frame: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
        """Resize RGB frame cleanly using Pillow BILINEAR."""
        pil_img = Image.fromarray(rgb_frame, mode="RGB")
        resized = pil_img.resize((target_w, target_h), Image.Resampling.BILINEAR)
        return np.asarray(resized, dtype=np.uint8)

    def _compute_cell_indices_and_colors(
        self, rgb_frame: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, Optional[np.ndarray]]:
        """
        Compute glyph indices (rows, cols) and foreground colors (rows, cols, 3),
        plus optional background colors (rows, cols, 3) for half-block mode.
        """
        style = self.style
        cfg = self.config

        if style == "half":
            # Sample at 2x vertical resolution
            small = self._sample_grid(rgb_frame, self.cols, self.rows * 2)
            adj = self._adjust_rgb(small)
            lum = 0.299 * adj[..., 0] + 0.587 * adj[..., 1] + 0.114 * adj[..., 2]
            pal = self._apply_color_palette(adj, lum)
            top_rgb = pal[0::2]
            bot_rgb = pal[1::2]
            indices = np.zeros((self.rows, self.cols), dtype=np.int32)
            return indices, top_rgb, bot_rgb

        if style == "braille":
            # Sample at (cols*2, rows*4)
            small = self._sample_grid(rgb_frame, self.cols * 2, self.rows * 4)
            adj = self._adjust_rgb(small)
            lum = 0.299 * adj[..., 0] + 0.587 * adj[..., 1] + 0.114 * adj[..., 2]
            thresh = max(25.0, float(cfg.dark_threshold) + 45.0)
            # Reshape into (rows, 4, cols, 2)
            dots = (lum > thresh).reshape(self.rows, 4, self.cols, 2).transpose(0, 2, 1, 3)
            bitmask = np.sum(dots * self._braille_bits[None, None, :, :], axis=(2, 3), dtype=np.int32)
            # Average color per cell
            cell_rgb = adj.reshape(self.rows, 4, self.cols, 2, 3).mean(axis=(1, 3))
            cell_lum = 0.299 * cell_rgb[..., 0] + 0.587 * cell_rgb[..., 1] + 0.114 * cell_rgb[..., 2]
            fg_rgb = self._apply_color_palette(cell_rgb, cell_lum)
            return bitmask, fg_rgb, None

        # Standard 1-to-1 cell sampling
        small = self._sample_grid(rgb_frame, self.cols, self.rows)
        adj = self._adjust_rgb(small)
        lum = 0.299 * adj[..., 0] + 0.587 * adj[..., 1] + 0.114 * adj[..., 2]
        fg_rgb = self._apply_color_palette(adj, lum)

        if style == "single":
            # Single chosen character; dark pixels below threshold become space (0)
            if cfg.dark_threshold > 0:
                indices = (lum >= cfg.dark_threshold).astype(np.int32)
            else:
                indices = np.ones((self.rows, self.cols), dtype=np.int32)
            return indices, fg_rgb, None

        if style == "solid":
            if cfg.dark_threshold > 0:
                indices = (lum >= cfg.dark_threshold).astype(np.int32)
            else:
                indices = np.ones((self.rows, self.cols), dtype=np.int32)
            return indices, fg_rgb, None

        if style == "edges":
            # Sobel gradient on luminance
            pad = np.pad(lum, 1, mode="edge")
            gx = (
                (pad[:-2, 2:] + 2.0 * pad[1:-1, 2:] + pad[2:, 2:])
                - (pad[:-2, :-2] + 2.0 * pad[1:-1, :-2] + pad[2:, :-2])
            )
            gy = (
                (pad[2:, :-2] + 2.0 * pad[2:, 1:-1] + pad[2:, 2:])
                - (pad[:-2, :-2] + 2.0 * pad[:-2, 1:-1] + pad[:-2, 2:])
            )
            mag = np.hypot(gx, gy)
            angle = np.degrees(np.arctan2(gy, gx)) % 180.0
            # chars: " -/|\\." -> 0:space, 1:'-', 2:'/', 3:'|', 4:'\\', 5:'.'
            indices = np.zeros((self.rows, self.cols), dtype=np.int32)
            edge_thresh = max(45.0, 95.0 - cfg.contrast * 25.0)
            strong = mag > edge_thresh
            # Horizontal edge (gy dominant -> angle near 90 deg) -> '-'
            # Vertical edge (gx dominant -> angle near 0/180 deg) -> '|'
            indices[strong & ((angle < 22.5) | (angle >= 157.5))] = 3  # |
            indices[strong & (angle >= 22.5) & (angle < 67.5)] = 2     # /
            indices[strong & (angle >= 67.5) & (angle < 112.5)] = 1    # -
            indices[strong & (angle >= 112.5) & (angle < 157.5)] = 4   # \
            # Subtle dot texture in bright non-edge regions
            indices[(~strong) & (lum > 140.0)] = 5
            # Boost edge brightness
            fg_rgb = np.clip(fg_rgb * 1.25 + 25.0, 0.0, 255.0)
            return indices, fg_rgb, None

        if style == "matrix":
            # Mix deterministic density with pseudo-random digital flicker per frame
            n_chars = len(self.chars)
            norm = np.clip(lum / 255.0, 0.0, 1.0)
            rng = np.random.default_rng(self._frame_idx * 131 + 17)
            jitter = rng.uniform(-0.12, 0.12, size=norm.shape).astype(np.float32)
            mapped = np.clip(norm + jitter, 0.0, 1.0)
            indices = np.clip((mapped * (n_chars - 1)).astype(np.int32), 0, n_chars - 1)
            if cfg.dark_threshold > 0:
                indices[lum < cfg.dark_threshold] = 0
            return indices, fg_rgb, None

        # Classic, Detailed, Blocks: map luminance to char ramp
        n_chars = len(self.chars)
        indices = np.clip(((lum / 255.0) * (n_chars - 1)).astype(np.int32), 0, n_chars - 1)
        if cfg.dark_threshold > 0:
            indices[lum < cfg.dark_threshold] = 0
        return indices, fg_rgb, None

    def render_frame(self, rgb_frame: np.ndarray) -> np.ndarray:
        """Render a single RGB24 video frame into an ASCII-art RGB24 frame."""
        self._frame_idx += 1
        indices, fg_rgb, bot_rgb = self._compute_cell_indices_and_colors(rgb_frame)
        cell_h = self.atlas.cell_h
        cell_w = self.atlas.cell_w

        if self.style == "half" and bot_rgb is not None:
            # Top half gets top_rgb, bottom half gets bot_rgb
            split = cell_h // 2
            canvas = np.empty((self.rows, cell_h, self.cols, cell_w, 3), dtype=np.uint8)
            canvas[:, :split, :, :, :] = np.clip(fg_rgb, 0, 255).astype(np.uint8)[:, None, :, None, :]
            canvas[:, split:, :, :, :] = np.clip(bot_rgb, 0, 255).astype(np.uint8)[:, None, :, None, :]
            out = canvas.reshape(self.rows * cell_h, self.cols * cell_w, 3)
        else:
            # Vectorized glyph composite:
            # alpha: (rows, cols, cell_h, cell_w)
            alpha = self.atlas.masks[indices]
            alpha = alpha[..., None]  # (rows, cols, cell_h, cell_w, 1)
            bg = np.array(self.config.bg_color, dtype=np.float32).reshape(1, 1, 1, 1, 3)
            fg = fg_rgb[:, :, None, None, :]  # (rows, cols, 1, 1, 3)

            composited = bg * (1.0 - alpha) + fg * alpha
            # Transpose (rows, cols, cell_h, cell_w, 3) -> (rows, cell_h, cols, cell_w, 3)
            out = (
                composited.transpose(0, 2, 1, 3, 4)
                .reshape(self.rows * cell_h, self.cols * cell_w, 3)
            )
            out = np.clip(out, 0.0, 255.0).astype(np.uint8)

        # Optional CRT scanlines effect
        if self.config.scanlines:
            out_f = out.astype(np.float32)
            out_f[1::2, :, :] *= 0.72
            out = out_f.astype(np.uint8)

        # Pad by 1 pixel if needed for even H.264 dimensions
        if out.shape[0] < self.out_h or out.shape[1] < self.out_w:
            padded = np.zeros((self.out_h, self.out_w, 3), dtype=np.uint8)
            padded[:, :] = np.array(self.config.bg_color, dtype=np.uint8)
            padded[: out.shape[0], : out.shape[1]] = out
            return padded

        return out

    def render_ansi_frame(self, rgb_frame: np.ndarray) -> str:
        """Render a single video frame as a 24-bit TrueColor ANSI terminal string."""
        self._frame_idx += 1
        indices, fg_rgb, bot_rgb = self._compute_cell_indices_and_colors(rgb_frame)
        fg_u8 = np.clip(fg_rgb, 0, 255).astype(np.uint8)
        chars = self.chars

        lines: list[str] = []
        if self.style == "half" and bot_rgb is not None:
            bg_u8 = np.clip(bot_rgb, 0, 255).astype(np.uint8)
            for r in range(self.rows):
                row_parts: list[str] = []
                prev_fg = None
                prev_bg = None
                for c in range(self.cols):
                    fg = (int(fg_u8[r, c, 0]), int(fg_u8[r, c, 1]), int(fg_u8[r, c, 2]))
                    bg = (int(bg_u8[r, c, 0]), int(bg_u8[r, c, 1]), int(bg_u8[r, c, 2]))
                    if fg != prev_fg or bg != prev_bg:
                        row_parts.append(
                            f"\x1b[38;2;{fg[0]};{fg[1]};{fg[2]};48;2;{bg[0]};{bg[1]};{bg[2]}m"
                        )
                        prev_fg, prev_bg = fg, bg
                    row_parts.append("▀")
                row_parts.append("\x1b[0m")
                lines.append("".join(row_parts))
        else:
            for r in range(self.rows):
                row_parts = []
                prev_fg = None
                for c in range(self.cols):
                    ch = chars[int(indices[r, c])]
                    if ch == " ":
                        if prev_fg is not None:
                            row_parts.append("\x1b[0m")
                            prev_fg = None
                        row_parts.append(" ")
                        continue
                    fg = (int(fg_u8[r, c, 0]), int(fg_u8[r, c, 1]), int(fg_u8[r, c, 2]))
                    if fg != prev_fg:
                        row_parts.append(f"\x1b[38;2;{fg[0]};{fg[1]};{fg[2]}m")
                        prev_fg = fg
                    row_parts.append(ch)
                if prev_fg is not None:
                    row_parts.append("\x1b[0m")
                lines.append("".join(row_parts))

        return "\n".join(lines)

    def render_plain_text(self, rgb_frame: np.ndarray) -> str:
        """Render a single frame as plain UTF-8 ASCII text (no ANSI escape sequences)."""
        self._frame_idx += 1
        if self.style == "half":
            small = self._sample_grid(rgb_frame, self.cols, self.rows * 2)
            adj = self._adjust_rgb(small)
            lum = 0.299 * adj[..., 0] + 0.587 * adj[..., 1] + 0.114 * adj[..., 2]
            thresh = max(32.0, float(self.config.dark_threshold) + 45.0)
            top_on = lum[0::2] > thresh
            bot_on = lum[1::2] > thresh
            # 0 -> ' ', 1 -> '▄', 2 -> '▀', 3 -> '█'
            lookup = (" ", "▄", "▀", "█")
            code = (top_on.astype(np.int32) * 2) + bot_on.astype(np.int32)
            return "\n".join("".join(lookup[int(code[r, c])] for c in range(self.cols)) for r in range(self.rows))

        indices, _, _ = self._compute_cell_indices_and_colors(rgb_frame)
        chars = self.chars
        return "\n".join(
            "".join(chars[int(indices[r, c])] for c in range(self.cols))
            for r in range(self.rows)
        )


def convert_image(
    input_path: str,
    output_path: str,
    config: AsciiConfig,
) -> dict[str, object]:
    """Convert a photo/image to an ASCII-styled image (PNG/JPG/WebP/BMP) or text (.txt / .ans)."""
    start_t = time.monotonic()
    frame = load_image_frame(input_path)
    h, w, _ = frame.shape
    renderer = AsciiRenderer(w, h, config)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    ext = os.path.splitext(output_path)[1].lower().strip(".") or config.output_format.lower().strip(".") or "png"

    if ext == "txt":
        text = renderer.render_plain_text(frame)
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    elif ext in ("ans", "ansi"):
        ansi = renderer.render_ansi_frame(frame)
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(ansi + "\n")
    else:
        ascii_img = renderer.render_frame(frame)
        pil_out = Image.fromarray(ascii_img, mode="RGB")
        if ext in ("jpg", "jpeg"):
            pil_out.save(output_path, quality=95)
        else:
            pil_out.save(output_path)

    return {
        "output_path": output_path,
        "frames": 1,
        "elapsed": time.monotonic() - start_t,
        "resolution": f"{renderer.out_w}x{renderer.out_h}",
        "grid": f"{renderer.cols}x{renderer.rows}",
    }


# ---------------------------------------------------------------------------
# Streaming Video Converter (FFmpeg -> AsciiRenderer -> FFmpeg)
# ---------------------------------------------------------------------------

def convert_video(
    input_path: str,
    output_path: str,
    config: AsciiConfig,
    progress_cb: Optional[Callable[[int, int, float], None]] = None,
    cancel_event: Optional[threading.Event] = None,
) -> dict[str, object]:
    """
    Convert an input video (MP4/etc.) to an ASCII-styled output video (MP4/GIF/WebM).
    progress_cb(current_frame, total_frames, fps_speed)
    """
    _ensure_ffmpeg()
    info = probe_video(input_path)
    renderer = AsciiRenderer(info.width, info.height, config)

    src_fps = info.fps if info.fps > 0 else 30.0
    out_fps = float(config.target_fps) if config.target_fps and config.target_fps > 0 else src_fps
    total_frames = (
        max(1, int(round(info.duration * out_fps)))
        if (config.target_fps and info.duration > 0)
        else max(1, info.frame_count)
    )

    # Decoder command
    dec_cmd = ["ffmpeg", "-v", "error", "-i", input_path]
    if config.target_fps and config.target_fps > 0:
        dec_cmd += ["-vf", f"fps={out_fps:.4f}"]
    dec_cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]

    # Encoder command
    ext = config.output_format.lower().strip(".")
    if not ext:
        ext = os.path.splitext(output_path)[1].lower().strip(".") or "mp4"

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    enc_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{renderer.out_w}x{renderer.out_h}",
        "-r",
        f"{out_fps:.4f}",
        "-i",
        "pipe:0",
    ]

    keep_audio = bool(config.preserve_audio and info.has_audio and ext in ("mp4", "webm", "mkv", "mov"))
    if keep_audio:
        enc_cmd += ["-i", input_path, "-map", "0:v:0", "-map", "1:a:0?"]

    if ext == "gif":
        enc_cmd += [
            "-vf",
            "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
            output_path,
        ]
    elif ext == "webm":
        enc_cmd += ["-c:v", "libvpx-vp9", "-crf", "26", "-b:v", "0", "-pix_fmt", "yuv420p"]
        if keep_audio:
            enc_cmd += ["-c:a", "libopus", "-shortest"]
        enc_cmd.append(output_path)
    else:
        enc_cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        if keep_audio:
            enc_cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
        enc_cmd.append(output_path)

    dec_proc = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    enc_proc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    in_frame_bytes = info.width * info.height * 3
    frame_idx = 0
    start_t = time.monotonic()

    try:
        assert dec_proc.stdout is not None
        assert enc_proc.stdin is not None

        while True:
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Dönüştürme kullanıcı tarafından iptal edildi.")

            raw = dec_proc.stdout.read(in_frame_bytes)
            if not raw or len(raw) < in_frame_bytes:
                break

            frame = np.frombuffer(raw, dtype=np.uint8).reshape((info.height, info.width, 3))
            ascii_frame = renderer.render_frame(frame)
            enc_proc.stdin.write(ascii_frame.tobytes())

            frame_idx += 1
            if progress_cb is not None:
                elapsed = max(0.001, time.monotonic() - start_t)
                speed = frame_idx / elapsed
                progress_cb(frame_idx, max(total_frames, frame_idx), speed)

        enc_proc.stdin.close()
        enc_stderr = enc_proc.stderr.read().decode(errors="ignore") if enc_proc.stderr else ""
        dec_stderr = dec_proc.stderr.read().decode(errors="ignore") if dec_proc.stderr else ""
        enc_ret = enc_proc.wait()
        dec_ret = dec_proc.wait()

        if dec_ret != 0:
            raise RuntimeError(f"Video çözümleme hatası: {dec_stderr.strip()}")
        if enc_ret != 0:
            raise RuntimeError(f"Video kodlama hatası: {enc_stderr.strip()}")

    except Exception:
        for p in (dec_proc, enc_proc):
            if p.poll() is None:
                p.kill()
                p.wait()
        raise

    elapsed = time.monotonic() - start_t
    return {
        "output_path": output_path,
        "frames": frame_idx,
        "elapsed": elapsed,
        "resolution": f"{renderer.out_w}x{renderer.out_h}",
        "grid": f"{renderer.cols}x{renderer.rows}",
    }


def export_ansi_text(
    input_path: str,
    output_path: str,
    config: AsciiConfig,
    progress_cb: Optional[Callable[[int, int, float], None]] = None,
    cancel_event: Optional[threading.Event] = None,
    plain_text: bool = False,
) -> dict[str, object]:
    """Export photo or video frames as ANSI (.ans) or plain UTF-8 ASCII text (.txt)."""
    info = probe_video(input_path)
    if info.is_image:
        res = convert_image(input_path, output_path, config)
        if progress_cb is not None:
            progress_cb(1, 1, 1.0)
        return res

    _ensure_ffmpeg()
    renderer = AsciiRenderer(info.width, info.height, config)
    src_fps = info.fps if info.fps > 0 else 30.0
    out_fps = float(config.target_fps) if config.target_fps and config.target_fps > 0 else min(src_fps, 15.0)
    total_frames = max(1, int(round(info.duration * out_fps))) if info.duration > 0 else max(1, info.frame_count)

    dec_cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        input_path,
        "-vf",
        f"fps={out_fps:.4f}",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]
    dec_proc = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    in_frame_bytes = info.width * info.height * 3
    frame_idx = 0
    start_t = time.monotonic()

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    header_kind = "PLAIN TEXT" if plain_text else "ANSI STREAM"
    try:
        assert dec_proc.stdout is not None
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(f"# MP4-ASCII-CONVERTER {header_kind} | FPS={out_fps:.2f} | GRID={renderer.cols}x{renderer.rows}\n")
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    raise InterruptedError("İptal edildi.")
                raw = dec_proc.stdout.read(in_frame_bytes)
                if not raw or len(raw) < in_frame_bytes:
                    break
                frame = np.frombuffer(raw, dtype=np.uint8).reshape((info.height, info.width, 3))
                body = renderer.render_plain_text(frame) if plain_text else renderer.render_ansi_frame(frame)
                fh.write(f"===FRAME {frame_idx}===\n{body}\n")
                frame_idx += 1
                if progress_cb is not None:
                    elapsed = max(0.001, time.monotonic() - start_t)
                    progress_cb(frame_idx, max(total_frames, frame_idx), frame_idx / elapsed)
        dec_proc.wait()
    except Exception:
        if dec_proc.poll() is None:
            dec_proc.kill()
            dec_proc.wait()
        raise

    return {
        "output_path": output_path,
        "frames": frame_idx,
        "elapsed": time.monotonic() - start_t,
        "grid": f"{renderer.cols}x{renderer.rows}",
    }


def export_plain_text(
    input_path: str,
    output_path: str,
    config: AsciiConfig,
    progress_cb: Optional[Callable[[int, int, float], None]] = None,
    cancel_event: Optional[threading.Event] = None,
) -> dict[str, object]:
    """Export photo or video to plain UTF-8 ASCII .txt file."""
    return export_ansi_text(
        input_path,
        output_path,
        config,
        progress_cb=progress_cb,
        cancel_event=cancel_event,
        plain_text=True,
    )
