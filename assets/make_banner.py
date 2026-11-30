"""Profile README banner (light + dark), matching the ashokmurugan.com hero and brand tokens.

Run from anywhere:  python make_banner.py
Needs Pillow and Segoe UI (Windows fonts). Writes banner-light.png and banner-dark.png next to this file.
Colors come from brand.css in the portal repos; change them there first, then here.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
FONTS = Path("C:/Windows/Fonts")
W, H = 1600, 440   # final size; README shows it at full width
S = 2              # supersample factor for smooth edges

THEMES = {
    "light": {
        "bg": "#ffffff", "border": "#e2e8f0", "ink": "#0f172a", "lede": "#475569",
        "eyebrow": "#1d4ed8", "eyebrow_bg": "#eff6ff", "eyebrow_border": "#dbeafe",
        "red": "#ef4444", "green": "#22c55e", "blue": "#3b82f6",
        "glow_blue": (219, 234, 254, 150), "glow_green": (220, 252, 231, 150),
    },
    "dark": {
        "bg": "#23242a", "border": "#3c3e42", "ink": "#f8fafc", "lede": "#bdc1c6",
        "eyebrow": "#7aa7e8", "eyebrow_bg": "#2b2c32", "eyebrow_border": "#3c3e42",
        "red": "#e07a7a", "green": "#6fbf8a", "blue": "#7aa7e8",
        "glow_blue": (30, 58, 138, 70), "glow_green": (6, 95, 70, 60),
    },
}

# The AM mark keeps the light R/G/B in both themes (brand-fixed, like the site logo).
MARK = ("#ef4444", "#22c55e", "#3b82f6")


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size * S)


def rgb(hex_):
    hex_ = hex_.lstrip("#")
    return tuple(int(hex_[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def diagonal_gradient(size, stops):
    """135deg gradient (top-left to bottom-right) through the given hex stops."""
    w, h = size
    cols = [rgb(c) for c in stops]
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = (x / max(w - 1, 1) + y / max(h - 1, 1)) / 2
            seg = min(int(t * (len(cols) - 1)), len(cols) - 2)
            local = t * (len(cols) - 1) - seg
            px[x, y] = lerp(cols[seg], cols[seg + 1], local)
    return img


def gradient_text(canvas, xy, text, fnt, stops):
    """Draw text filled with a horizontal gradient."""
    xy = (round(xy[0]), round(xy[1]))
    x0, y0, x1, y1 = (round(v) for v in ImageDraw.Draw(canvas).textbbox(xy, text, font=fnt))
    w, h = x1 - x0, y1 - y0
    grad = Image.new("RGB", (w, h))
    a, b = rgb(stops[0]), rgb(stops[1])
    gd = ImageDraw.Draw(grad)
    for x in range(w):
        gd.line([(x, 0), (x, h)], fill=lerp(a, b, x / max(w - 1, 1)))
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255)
    canvas.paste(grad, (x0, y0), mask.crop((x0, y0, x1, y1)))


def glow(size, center, radius, color):
    # Transparent pixels carry the glow color too, so the blur fades alpha only (no gray fringe).
    layer = Image.new("RGBA", size, color[:3] + (0,))
    cx, cy = center
    ImageDraw.Draw(layer).ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=color)
    return layer.filter(ImageFilter.GaussianBlur(radius * 0.45))


def render(theme):
    t = THEMES[theme]
    w, h = W * S, H * S
    radius, bar = 28 * S, 8 * S

    # Card body with soft hero glows (blue top-left, green bottom-right).
    body = Image.new("RGBA", (w, h), rgb(t["bg"]) + (255,))
    body = Image.alpha_composite(body, glow((w, h), (int(w * 0.08), int(h * 0.1)), int(h * 0.75), t["glow_blue"]))
    body = Image.alpha_composite(body, glow((w, h), (int(w * 0.95), int(h * 0.95)), int(h * 0.7), t["glow_green"]))
    d = ImageDraw.Draw(body)

    # RGB bar across the top, in equal thirds (footer-rgb / og-card).
    for i, key in enumerate(("red", "green", "blue")):
        d.rectangle((w * i // 3, 0, w * (i + 1) // 3, bar), fill=t[key])

    # Fonts and the text block width, so mark + text can be centered as one group.
    am = font("seguibl.ttf", 66)
    eb_font = font("segoeuib.ttf", 19)
    name_font = font("seguibl.ttf", 104)
    lede_font = font("seguisb.ttf", 30)
    lede = "Architecting resilient systems and exploring the digital frontier."
    text_w = max(d.textlength("Ashok Murugan.", font=name_font), d.textlength(lede, font=lede_font) + 4 * S)

    # AM mark.
    mark, gap = 168 * S, 64 * S
    mx = round((w - (mark + gap + text_w)) / 2)
    my = (h + bar - mark) // 2
    tile = diagonal_gradient((mark // 4, mark // 4), MARK).resize((mark, mark), Image.BICUBIC)
    tile_mask = Image.new("L", (mark, mark), 0)
    ImageDraw.Draw(tile_mask).rounded_rectangle((0, 0, mark - 1, mark - 1), radius=38 * S, fill=255)
    body.paste(tile, (mx, my), tile_mask)
    d.text((mx + mark // 2, my + mark // 2), "AM", font=am, fill="#ffffff", anchor="mm")

    # Text block: eyebrow pill, name, lede.
    tx = mx + mark + gap
    eb_text = "ENGINEER  \u2022  EXPLORER  \u2022  ENTREPRENEUR"
    spacing = 3 * S
    eb_w = sum(d.textlength(c, font=eb_font) + spacing for c in eb_text) - spacing
    pad_x, pad_y = 20 * S, 11 * S
    eb_h = 19 * S + pad_y * 2
    ey = 100 * S
    d.rounded_rectangle((tx, ey, tx + eb_w + pad_x * 2, ey + eb_h), radius=eb_h // 2,
                        fill=t["eyebrow_bg"], outline=t["eyebrow_border"], width=2 * S)
    cx = tx + pad_x
    for c in eb_text:
        d.text((cx, ey + eb_h // 2), c, font=eb_font, fill=t["eyebrow"], anchor="lm")
        cx += d.textlength(c, font=eb_font) + spacing

    ny = ey + eb_h + 22 * S
    d.text((tx, ny), "Ashok ", font=name_font, fill=t["ink"])
    gradient_text(body, (tx + d.textlength("Ashok ", font=name_font), ny), "Murugan.", name_font, (t["red"], t["blue"]))
    d.text((tx + 4 * S, ny + 150 * S), lede, font=lede_font, fill=t["lede"])

    # Rounded card with a hairline border, transparent outside so it sits on any GitHub theme.
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card.paste(body, (0, 0), mask)
    ImageDraw.Draw(card).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, outline=t["border"], width=2 * S)
    # Re-draw the RGB bar inside the border so the top edge stays colored.
    top = Image.new("L", (w, h), 0)
    ImageDraw.Draw(top).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    ImageDraw.Draw(top).rectangle((0, bar, w, h), fill=0)
    bar_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar_layer)
    for i, key in enumerate(("red", "green", "blue")):
        bd.rectangle((w * i // 3, 0, w * (i + 1) // 3, bar), fill=t[key])
    card.paste(bar_layer, (0, 0), top)

    out = card.resize((W, H), Image.LANCZOS)
    path = OUT / f"banner-{theme}.png"
    out.save(path, optimize=True)
    print(f"wrote {path.name} {out.size}")


if __name__ == "__main__":
    for name in THEMES:
        render(name)
