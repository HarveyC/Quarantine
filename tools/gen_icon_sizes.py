#!/usr/bin/env python3
"""Build the small-size icon atlases (dev tool, needs Pillow):

    python3 tools/gen_icon_sizes.py

The icon art under assets/icons/ is drawn at 256 px with hairline strokes. Scaled straight down to
the 16 to 60 px the UI uses, those strokes fall between pixels and the icon breaks into dots. This
packs every icon at a few small sizes, thickening the strokes a little more the smaller it gets, into
assets/icons/atlas/icons_<px>.png with the regions in icons.json. Run it after adding icon art
(tests/test_icon_art.gd fails when an icon is missing from the atlas).
"""
import json, os, glob
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/icons")
OUT = os.path.join(SRC, "atlas")
# Longest side in px, stroke growth at 256 px (odd filter size) and alpha gain after the resize.
SIZES = [(20, 5, 1.35), (32, 3, 1.5), (52, 3, 1.3), (88, 3, 1.1)]
PAD = 2
WIDTH = 1024


def small(img: Image.Image, px: int, grow: int, gain: float) -> Image.Image:
    a = img.getchannel("A")
    # The glow round each stroke turns to grey mush when small: keep the stroke, drop the haze.
    a = a.point([0 if v < 60 else min(255, int((v - 60) * 255 / 150)) for v in range(256)])
    if grow > 1:
        pad = Image.new("L", (a.width + grow * 2, a.height + grow * 2))
        pad.paste(a, (grow, grow))
        a = pad.filter(ImageFilter.MaxFilter(grow))
    k = px / max(a.size)
    a = a.resize((max(1, round(a.width * k)), max(1, round(a.height * k))), Image.LANCZOS)
    a = a.point([min(255, int(v * gain)) for v in range(256)])
    out = Image.new("RGBA", a.size, (255, 255, 255, 0))
    out.putalpha(a)
    return out


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    files = sorted(glob.glob(SRC + "/*.png")) + sorted(glob.glob(SRC + "/items/*.png"))
    art = {os.path.relpath(f, SRC)[:-4].replace(os.sep, "/"): Image.open(f).convert("RGBA") for f in files}
    regions = {}
    for px, grow, gain in SIZES:
        tiles = {n: small(im, px, grow, gain) for n, im in art.items()}
        x = y = PAD
        row = 0
        spots = {}
        for n, t in tiles.items():
            if x + t.width + PAD > WIDTH:
                x, y, row = PAD, y + row + PAD, 0
            spots[n] = [x, y, t.width, t.height]
            x += t.width + PAD
            row = max(row, t.height)
        sheet = Image.new("RGBA", (WIDTH, y + row + PAD), (255, 255, 255, 0))
        for n, t in tiles.items():
            sheet.paste(t, (spots[n][0], spots[n][1]))
        sheet.convert("LA").save(os.path.join(OUT, "icons_%d.png" % px))
        regions[str(px)] = spots
        print(px, sheet.size)
    with open(os.path.join(OUT, "icons.json"), "w") as f:
        json.dump(regions, f, separators=(",", ":"), sort_keys=True)


if __name__ == "__main__":
    main()
