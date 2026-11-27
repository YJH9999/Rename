"""重新生成高分辨率 Windows 应用图标（仅在修改图标时需要）。"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "src" / "rename_app" / "resources" / "icon.ico"
SIZE = 768


def main() -> None:
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    pixels = image.load()
    for y in range(SIZE):
        ratio = y / SIZE
        color = (int(37 + 24 * ratio), int(99 + 35 * ratio), int(235 + 10 * ratio), 255)
        for x in range(SIZE):
            pixels[x, y] = color
    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), radius=170, fill=255)
    image.putalpha(mask)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((164, 205, 500, 584), radius=40, fill=(185, 215, 255, 180))
    draw.rounded_rectangle((224, 145, 574, 536), radius=44, fill=(255, 255, 255, 245))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 210)
    except OSError:
        font = ImageFont.load_default(size=180)
    draw.text((399, 315), "改", font=font, fill=(30, 82, 190), anchor="mm")
    draw.rounded_rectangle((286, 432, 512, 456), radius=12, fill=(37, 99, 235))
    draw.line((365, 590, 588, 590), fill=(255, 255, 255), width=24)
    draw.polygon(((588, 554), (644, 590), (588, 626)), fill=(255, 255, 255))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    image.resize((512, 512), Image.Resampling.LANCZOS).save(OUTPUT.with_suffix(".png"))
    print(OUTPUT)


if __name__ == "__main__":
    main()
