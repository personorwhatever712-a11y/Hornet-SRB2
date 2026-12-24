#!/usr/bin/env python3
"""Build HornetSRB2.pk3 from the curated frame set in assets/frames."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FRAMES = ROOT / "assets" / "frames"
SRC = ROOT / "src"
DIST = ROOT / "dist"
PK3_NAME = "HornetSRB2.pk3"

# Sprite canvas. Character sprites are centred horizontally, feet near the bottom.
SPRITE_W, SPRITE_H = 96, 96
BOTTOM_MARGIN = 2

# (SRB2 lump name, source frame, height on the canvas in pixels)
# Prefixes: STND/WAIT/RUN_/JUMP/FALL/GLID/CLNG/CLMB/LAND/PAIN/DEAD, XTRA = misc art.
SPRITES = [
    ("STNDA0", "Hornet_Ritual0000.png", 62),
    ("WAITA0", "weaver_hornet_idle0000.png", 58),
    ("WAITB0", "weaver_hornet_idle0003.png", 58),
    ("WALKA0", "summit_hornet0000.png", 62),
    ("WALKB0", "summit_hornet0006.png", 62),
    ("RUN_A0", "summit_hornet0000.png", 62),
    ("RUN_B0", "summit_hornet0006.png", 62),
    ("JUMPA0", "hornet_last_dive0010.png", 62),
    ("FALLA0", "hornet_last_dive0010.png", 62),
    ("GLIDA0", "hornet_last_dive0010.png", 62),
    ("CLNGA0", "weaver_hornet_idle0000.png", 58),
    ("CLMBA0", "summit_hornet0006.png", 60),
    ("LANDA0", "Hornet_Ritual0000.png", 62),
    ("PAINA0", "Hornet_death0005.png", 56),
    ("DEADA0", "Hornet_death0005.png", 56),
    ("DEADB0", "Hornet_death0006.png", 56),
    ("XTRAA0", "weaver_hornet_idle0000.png", 30),
    ("XTRAB0", "Hornet_Ritual0000.png", 80),
]


def render(src: Path, height: int) -> Image.Image:
    """Crop a source frame to its content and fit it onto the sprite canvas."""
    img = Image.open(src).convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    w, h = img.size
    new_h = height
    new_w = max(1, round(w * new_h / h))
    if new_w > SPRITE_W - 4:
        scale = (SPRITE_W - 4) / new_w
        new_w = SPRITE_W - 4
        new_h = max(1, round(new_h * scale))
    img = img.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("RGBA", (SPRITE_W, SPRITE_H), (0, 0, 0, 0))
    canvas.paste(img, ((SPRITE_W - new_w) // 2, SPRITE_H - new_h - BOTTOM_MARGIN), img)
    return canvas


def main() -> None:
    DIST.mkdir(exist_ok=True)
    pk3 = DIST / PK3_NAME

    with zipfile.ZipFile(pk3, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        # S_SKIN must come before the character's sprites
        z.writestr("Hornet/S_SKIN", (SRC / "Hornet" / "S_SKIN").read_bytes())
        canvas_frames = []
        for name, filename, height in SPRITES:
            canvas = render(FRAMES / filename, height)
            canvas_frames.append(canvas)
            buf = io.BytesIO()
            canvas.save(buf, format="PNG", optimize=True)
            z.writestr(f"Hornet/{name}.png", buf.getvalue())
        z.writestr("Lua/hornet.lua", (SRC / "Lua" / "hornet.lua").read_bytes())
        z.writestr("SOC/hornet.txt", (SRC / "SOC" / "hornet.txt").read_bytes())

    make_preview(canvas_frames)
    print(f"built {pk3} ({pk3.stat().st_size} bytes)")


def make_preview(frames: list[Image.Image]) -> None:
    """Contact sheet of every sprite frame, for checking the build at a glance."""
    cols = 6
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * SPRITE_W, rows * SPRITE_H), (32, 32, 48, 255))
    for i, frame in enumerate(frames):
        x = (i % cols) * SPRITE_W
        y = (i // cols) * SPRITE_H
        sheet.paste(frame, (x, y), frame)
    sheet.save(DIST / "preview.png", optimize=True)


if __name__ == "__main__":
    main()
