#!/usr/bin/env python3
"""
MP4 & Photo -> ASCII Converter CLI & Terminal Player (Linux)
Bilingual: Turkish (tr) and English (en) only.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from typing import Optional

import numpy as np

from ascii_engine import (
    ASCII_STYLES,
    COLOR_MODES,
    AsciiConfig,
    AsciiRenderer,
    convert_image,
    convert_video,
    export_ansi_text,
    export_plain_text,
    probe_video,
)
from i18n import COLOR_TEXTS, STYLE_TEXTS, detect_default_language


def _play_in_terminal(input_path: str, config: AsciiConfig) -> int:
    info = probe_video(input_path)
    if info.is_image:
        from ascii_engine import load_image_frame
        renderer = AsciiRenderer(info.width, info.height, config)
        print(renderer.render_ansi_frame(load_image_frame(input_path)))
        return 0

    term_size = shutil.get_terminal_size(fallback=(100, 35))
    cols = min(config.cols, max(20, term_size.columns - 1))
    play_cfg = AsciiConfig(
        style=config.style,
        color_mode=config.color_mode,
        single_char=config.single_char,
        cols=cols,
        font_size=config.font_size,
        font_path=config.font_path,
        contrast=config.contrast,
        brightness=config.brightness,
        saturation=config.saturation,
        invert=config.invert,
        dark_threshold=config.dark_threshold,
        bg_color=config.bg_color,
        scanlines=config.scanlines,
        preserve_audio=config.preserve_audio,
        target_fps=config.target_fps,
    )
    renderer = AsciiRenderer(info.width, info.height, play_cfg)
    max_rows = max(10, term_size.lines - 2)
    if renderer.rows > max_rows:
        scale = max_rows / renderer.rows
        play_cfg.cols = max(20, int(cols * scale))
        renderer = AsciiRenderer(info.width, info.height, play_cfg)

    fps = float(play_cfg.target_fps) if play_cfg.target_fps else (info.fps if info.fps > 0 else 24.0)
    frame_period = 1.0 / max(1.0, fps)

    dec_cmd = ["ffmpeg", "-v", "error", "-i", input_path]
    if play_cfg.target_fps:
        dec_cmd += ["-vf", f"fps={fps:.4f}"]
    dec_cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]

    audio_proc: Optional[subprocess.Popen] = None
    if play_cfg.preserve_audio and info.has_audio and shutil.which("ffplay"):
        audio_proc = subprocess.Popen(
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", input_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    dec_proc = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    in_bytes = info.width * info.height * 3

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()
    t0 = time.monotonic()
    frame_idx = 0

    try:
        assert dec_proc.stdout is not None
        while True:
            raw = dec_proc.stdout.read(in_bytes)
            if not raw or len(raw) < in_bytes:
                break
            frame = np.frombuffer(raw, dtype=np.uint8).reshape((info.height, info.width, 3))
            ansi = renderer.render_ansi_frame(frame)

            target_t = t0 + frame_idx * frame_period
            now = time.monotonic()
            if now < target_t:
                time.sleep(target_t - now)
            sys.stdout.write("\x1b[H" + ansi)
            sys.stdout.flush()
            frame_idx += 1
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        sys.stdout.flush()
        if dec_proc.poll() is None:
            dec_proc.kill()
            dec_proc.wait()
        if audio_proc is not None and audio_proc.poll() is None:
            audio_proc.kill()
            audio_proc.wait()

    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="mp4-ascii",
        description="MP4 & Photo -> ASCII Art Converter & Player (TR / EN)",
    )
    parser.add_argument("input", nargs="?", help="Input video or photo (.mp4, .png, .jpg...)")
    parser.add_argument("-o", "--output", help="Output path (.mp4, .gif, .webm, .png, .jpg, .txt, .ans)")
    parser.add_argument("--gui", action="store_true", help="Launch PySide6 desktop GUI")
    parser.add_argument("--play", action="store_true", help="Play/print colored ASCII directly in terminal")
    parser.add_argument("--lang", choices=["tr", "en"], default=None, help="UI language: tr or en")
    parser.add_argument(
        "-s",
        "--style",
        choices=list(ASCII_STYLES.keys()),
        default="classic",
        help="ASCII style (default: classic)",
    )
    parser.add_argument(
        "-c",
        "--color",
        choices=list(COLOR_MODES.keys()),
        default="video",
        help="Color mode (default: video)",
    )
    parser.add_argument("--char", default="A", help="Single character for --style single (default: A)")
    parser.add_argument("--cols", type=int, default=120, help="ASCII column width (default: 120)")
    parser.add_argument("--font-size", type=int, default=14, help="Glyph font size in px (default: 14)")
    parser.add_argument("--contrast", type=float, default=1.15, help="Contrast multiplier (default: 1.15)")
    parser.add_argument("--brightness", type=float, default=0.0, help="Brightness -60..60 (default: 0)")
    parser.add_argument("--saturation", type=float, default=1.15, help="Color saturation (default: 1.15)")
    parser.add_argument("--threshold", type=int, default=16, help="Dark blank threshold 0..80 (default: 16)")
    parser.add_argument("--invert", action="store_true", help="Invert brightness")
    parser.add_argument("--scanlines", action="store_true", help="Apply CRT scanlines filter")
    parser.add_argument("--no-audio", action="store_true", help="Do not preserve audio in output video")
    parser.add_argument("--fps", type=float, default=None, help="Target FPS (default: original)")
    parser.add_argument("--list-styles", action="store_true", help="List all ASCII styles and color modes")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    lang = args.lang or detect_default_language()

    if args.list_styles:
        st = STYLE_TEXTS[lang]
        ct = COLOR_TEXTS[lang]
        print("ASCII Styles (--style):" if lang == "en" else "ASCII Tarzları (--style):")
        for k in ASCII_STYLES:
            name, desc = st[k]
            print(f"  {k:<10} : {name} — {desc}")
        print("\nColor Modes (--color):" if lang == "en" else "\nRenk Modları (--color):")
        for k in COLOR_MODES:
            print(f"  {k:<10} : {ct[k]}")
        return 0

    if args.gui or not args.input:
        from app import launch_gui
        return launch_gui(args.input, lang=args.lang)

    info = probe_video(args.input)
    config = AsciiConfig(
        style=args.style,
        color_mode=args.color,
        single_char=args.char,
        cols=args.cols,
        font_size=args.font_size,
        contrast=args.contrast,
        brightness=args.brightness,
        saturation=args.saturation,
        invert=args.invert,
        dark_threshold=args.threshold,
        scanlines=args.scanlines,
        preserve_audio=not args.no_audio,
        target_fps=args.fps,
    )

    if args.play:
        return _play_in_terminal(args.input, config)

    output_path = args.output
    if not output_path:
        base, _ = os.path.splitext(args.input)
        default_ext = "png" if info.is_image else "mp4"
        output_path = f"{base}_ascii_{args.style}.{default_ext}"

    ext = os.path.splitext(output_path)[1].lower().strip(".") or ("png" if info.is_image else "mp4")
    config.output_format = ext

    last_print = [0.0]

    def on_progress(curr: int, total: int, fps_speed: float) -> None:
        now = time.monotonic()
        if now - last_print[0] >= 0.25 or curr >= total:
            last_print[0] = now
            pct = min(100, int((curr / max(1, total)) * 100))
            msg = "Converting" if lang == "en" else "Dönüştürülüyor"
            sys.stdout.write(f"\r{msg}: {pct:3d}% ({curr}/{total}, {fps_speed:.1f} FPS)")
            sys.stdout.flush()

    if ext == "txt":
        res = export_plain_text(args.input, output_path, config, progress_cb=on_progress)
    elif ext in ("ans", "ansi"):
        res = export_ansi_text(args.input, output_path, config, progress_cb=on_progress)
    elif info.is_image or ext in ("png", "jpg", "jpeg", "webp", "bmp"):
        res = convert_image(args.input, output_path, config)
    else:
        res = convert_video(args.input, output_path, config, progress_cb=on_progress)

    done_lbl = "Done!" if lang == "en" else "Tamamlandı!"
    print(
        f"\n{done_lbl} {res['output_path']} | Grid: {res['grid']} | "
        f"Frames: {res['frames']} | {res['elapsed']:.2f}s"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
