"""News-image 20261128 generator. Reads stories-20261128.json, renders a
deterministic 1024x1024 broadsheet PNG to entry.png. No randomness, no
timestamps, no network — two runs produce byte-identical output."""
import json
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BG = "#f7f3e8"
INK = "#111111"
RED = "#b01e1e"
BADGE_COLORS = {
    "CONFIRMED": "#1a7a2e",
    "OFFICIAL": "#1f5fa8",
    "REPORTED": "#b06a00",
    "CLAIM": "#b01e1e",
}


def bold(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), size)


def reg(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), size)


def wrap_text(text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, fnt, max_w, max_lines):
    lines = wrap_text(text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and fnt.getlength(lines[-1] + "…") > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "…"
    return lines


def draw_badge(d, x, y, text, size=10):
    f = bold(size)
    tw = f.getlength(text)
    pad = 5
    w = int(tw + pad * 2)
    h = size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE_COLORS[text])
    d.text((x + pad, y + 3), text, font=f, fill="white")
    return w


def draw_centered(d, cx, y, text, fnt, fill=INK):
    w = fnt.getlength(text)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- scenes
def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#bcd8ee")
    d.rectangle([x, y + h - 18, x + w, y + h], fill="#7d9b6a")
    bw, bh = w * 0.62, h * 0.62
    bx, by = x + (w - bw) / 2, y + h - 18 - bh
    d.rectangle([bx, by + bh * 0.35, bx + bw, by + bh], fill="#e8e2d0")
    d.pieslice([bx + bw * 0.18, by - bh * 0.28, bx + bw * 0.82, by + bh * 0.45],
               180, 360, fill="#2f5f9e")
    d.rectangle([bx + bw * 0.16, by + bh * 0.30, bx + bw * 0.84, by + bh * 0.38],
                fill="#2f5f9e")
    for i in range(5):
        cx0 = bx + bw * (0.20 + i * 0.14)
        d.rectangle([cx0, by + bh * 0.42, cx0 + bw * 0.07, by + bh * 0.92],
                    fill="#ffffff")
    d.rectangle([bx - 8, by + bh * 0.92, bx + bw + 8, by + bh], fill="#c9c2ae")
    px = bx + bw / 2
    d.line([px, by - bh * 0.28, px, by - bh * 0.62], fill="#333333", width=2)
    d.polygon([(px, by - bh * 0.62), (px + 16, by - bh * 0.55),
               (px, by - bh * 0.48)], fill="#c0392b")


def scene_parade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#a8c8e8")
    d.rectangle([x, y + h - 16, x + w, y + h], fill="#5a5a5a")
    for bx0, bw, bh in [(0, 52, 58), (58, 40, 74), (w - 96, 46, 66), (w - 44, 44, 52)]:
        d.rectangle([x + bx0, y + h - 16 - bh, x + bx0 + bw, y + h - 16],
                    fill="#3a4a6b")
        for wy in range(3):
            for wx in range(2):
                d.rectangle([x + bx0 + 8 + wx * 18, y + h - 16 - bh + 8 + wy * 16,
                             x + bx0 + 14 + wx * 18, y + h - 16 - bh + 14 + wy * 16],
                            fill="#ffd76a")
    balloons = [(x + w * 0.30, y + 16, 34, 26, "#d33a2c"),
                (x + w * 0.55, y + 8, 30, 24, "#2c5fd3"),
                (x + w * 0.76, y + 22, 26, 20, "#e8b90c")]
    for cx, cy, bw, bh, col in balloons:
        d.ellipse([cx - bw / 2, cy, cx + bw / 2, cy + bh], fill=col,
                  outline="#222222")
        d.line([cx, cy + bh, cx, y + h - 16], fill="#333333", width=1)
        d.ellipse([cx - 4, cy + bh * 0.35, cx + 4, cy + bh * 0.55], fill="#ffffff")


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#d9ead0")
    bars = [0.42, 0.55, 0.48, 0.68, 0.82, 0.95]
    bw = w / (len(bars) * 1.6)
    for i, v in enumerate(bars):
        bx0 = x + 12 + i * (w - 24) / len(bars)
        bh = v * (h - 22)
        d.rectangle([bx0, y + h - 8 - bh, bx0 + bw, y + h - 8], fill="#3f7d4e")
    pts = []
    for i, v in enumerate(bars):
        pts.append((x + 12 + i * (w - 24) / len(bars) + bw / 2,
                    y + h - 8 - v * (h - 22) - 6))
    d.line(pts, fill="#c0392b", width=2)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill="#c0392b")


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#2b2b3a")
    d.rectangle([x + 6, y + h - 22, x + w - 6, y + h - 8], fill="#8a6f4d")
    d.polygon([(x + 10, y + h - 22), (x + 16, y + 12), (x + 30, y + 12),
               (x + 36, y + h - 22)], fill="#c9b896")
    d.line([(x + 4, y + 26), (x + 12, y + 26), (x + 16, y + 14), (x + 22, y + 38),
            (x + 28, y + 20), (x + 34, y + 34), (x + 44, y + 26), (x + w - 4, y + 26)],
           fill="#ffffff", width=2)


def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#e8e0c8")
    d.rectangle([x + 10, y + 22, x + w - 10, y + h - 8], fill="#8a5a2b")
    d.rectangle([x + 6, y + 16, x + w - 6, y + 24], fill="#6b4423")
    d.rectangle([x + w / 2 - 8, y + 18, x + w / 2 + 8, y + 21], fill="#111111")
    d.rectangle([x + w / 2 - 9, y + 2, x + w / 2 + 9, y + 18], fill="#ffffff",
                outline="#333333")
    d.line([(x + w / 2 - 6, y + 10), (x + w / 2 - 1, y + 15), (x + w / 2 + 6, y + 5)],
           fill="#1a7a2e", width=2)


def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#4a9e4a")
    d.line([x + 6, y + 6, x + 6, y + h - 6, x + w - 6, y + h - 6], fill="#ffffff",
           width=2)
    d.line([x + 6, y + 6, x + w - 6, y + 6], fill="#ffffff", width=2)
    d.ellipse([x + w * 0.55, y + h * 0.55, x + w * 0.78, y + h * 0.78],
              fill="#ffffff", outline="#222222")
    d.ellipse([x + w * 0.63, y + h * 0.63, x + w * 0.70, y + h * 0.70],
              fill="#222222")


def scene_redcard(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#4a9e4a")
    d.rectangle([x + w * 0.55, y + 8, x + w * 0.80, y + h * 0.62], fill="#d21f1f",
                outline="#7a0d0d")
    d.ellipse([x + 10, y + h - 20, x + 26, y + h - 4], fill="#ffffff",
              outline="#222222")


def scene_bank(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#dfe3e8")
    d.polygon([(x + 6, y + 16), (x + w / 2, y + 4), (x + w - 6, y + 16)],
              fill="#5a6b7d")
    for i in range(4):
        cx0 = x + 8 + i * (w - 16) / 4
        d.rectangle([cx0, y + 18, cx0 + 6, y + h - 10], fill="#ffffff",
                    outline="#8a94a3")
    d.rectangle([x + 6, y + h - 10, x + w - 6, y + h - 6], fill="#5a6b7d")
    d.text((x + w / 2 - 4, y + 22), "$", font=bold(14), fill="#1a7a2e")


def scene_shopping(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#f2e3c9")
    d.polygon([(x + 12, y + 14), (x + w - 12, y + 14), (x + w - 18, y + h - 8),
               (x + 18, y + h - 8)], fill="#c0392b")
    d.arc([x + w / 2 - 10, y + 4, x + w / 2 + 10, y + 22], 180, 360,
          fill="#333333", width=2)
    d.text((x + w / 2 - 5, y + 24), "$", font=bold(16), fill="#ffffff")


def scene_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#bcd8ee")
    for cx, cy, s in [(x + w * 0.30, y + 16, 1.0), (x + w * 0.68, y + 30, 0.8)]:
        d.ellipse([cx - 8 * s, cy - 4 * s, cx + 8 * s, cy + 4 * s], fill="#333333")
        d.ellipse([cx - 14 * s, cy - 6 * s, cx - 2 * s, cy - 2 * s], fill="#888888")
        d.ellipse([cx + 2 * s, cy - 6 * s, cx + 14 * s, cy - 2 * s], fill="#888888")
        d.line([cx, cy + 4 * s, cx, cy + 10 * s], fill="#333333", width=2)


def scene_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#c8d4e0")
    d.polygon([(x + 12, y + h - 10), (x + w - 16, y + 12), (x + w - 8, y + 20),
               (x + 20, y + h - 6)], fill="#8a94a3")
    d.polygon([(x + w - 16, y + 12), (x + w - 4, y + 8), (x + w - 8, y + 20)],
              fill="#c0392b")
    d.arc([x + 6, y + 6, x + 34, y + 34], 0, 360, fill="#1f5fa8", width=3)
    d.line([x + 10, y + 30, x + 30, y + 10], fill="#1f5fa8", width=2)


def scene_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#1d2f4a")
    d.rectangle([x + 6, y + h - 10, x + w - 6, y + h - 6], fill="#5a5a5a")
    cx = x + w / 2
    d.polygon([(cx - 7, y + 12), (cx, y + 2), (cx + 7, y + 12)], fill="#c0392b")
    d.rectangle([cx - 7, y + 12, cx + 7, y + h - 18], fill="#ffffff")
    d.ellipse([cx - 4, y + 20, cx + 4, y + 28], fill="#2c5fd3")
    d.polygon([(cx - 7, y + h - 18), (cx - 13, y + h - 10), (cx - 7, y + h - 10)],
              fill="#c0392b")
    d.polygon([(cx + 7, y + h - 18), (cx + 13, y + h - 10), (cx + 7, y + h - 10)],
              fill="#c0392b")
    d.polygon([(cx - 4, y + h - 10), (cx, y + h - 2), (cx + 4, y + h - 10)],
              fill="#e8b90c")


def scene_school(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#e8dcc0")
    d.rectangle([x + 8, y + 20, x + w - 8, y + h - 8], fill="#b08a5a")
    d.polygon([(x + 4, y + 20), (x + w / 2, y + 8), (x + w - 4, y + 20)],
              fill="#7a4a2b")
    d.rectangle([x + w / 2 - 5, y + 30, x + w / 2 + 5, y + h - 8], fill="#5a3a22")
    d.ellipse([x + w - 18, y + 2, x + w - 6, y + 14], fill="#888888")
    d.ellipse([x + w - 24, y + 8, x + w - 12, y + 20], fill="#aaaaaa")


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#7d8aa0")
    d.ellipse([x + 6, y + 6, x + 30, y + 24], fill="#4a4a5a")
    d.ellipse([x + 20, y + 2, x + 44, y + 20], fill="#5a5a6a")
    d.ellipse([x + 34, y + 8, x + w - 8, y + 26], fill="#4a4a5a")
    for rx in [12, 24, 36]:
        d.line([x + rx, y + 30, x + rx - 3, y + 42], fill="#2c5fd3", width=2)
    d.polygon([(x + w / 2 + 2, y + 28), (x + w / 2 - 4, y + 42),
               (x + w / 2 + 2, y + 42), (x + w / 2 - 2, y + h - 6),
               (x + w / 2 + 6, y + 38)], fill="#e8b90c")


def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#4a9e4a")
    d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], outline="#ffffff", width=2)
    d.line([x + 4, y + h / 2, x + w - 4, y + h / 2], fill="#ffffff", width=2)
    d.ellipse([x + w * 0.60, y + 10, x + w * 0.60 + 16, y + 26], fill="#d4e157",
              outline="#8a9a3a")
    d.arc([x + w * 0.60, y + 10, x + w * 0.60 + 16, y + 26], 90, 270,
          fill="#ffffff", width=2)


HERO_SCENES = {"parliament": scene_parliament, "parade": scene_parade,
               "chart": scene_chart}
THUMB_SCENES = {"quake": scene_quake, "ballot": scene_ballot,
                "football": scene_football, "redcard": scene_redcard,
                "bank": scene_bank, "shopping": scene_shopping,
                "drone": scene_drone, "missile": scene_missile,
                "rocket": scene_rocket, "school": scene_school,
                "storm": scene_storm, "tennis": scene_tennis}


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill="#ece8db", outline="#999999")
    sy = h / 90.0
    continents = [
        [(15, 15), (60, 8), (120, 12), (140, 25), (135, 45), (110, 55),
         (70, 50), (40, 45), (18, 30)],
        [(120, 58), (145, 55), (155, 70), (140, 88), (125, 80), (115, 65)],
        [(225, 10), (265, 8), (275, 20), (260, 32), (240, 30), (228, 20)],
        [(235, 38), (275, 36), (285, 55), (270, 75), (245, 70), (232, 52)],
        [(280, 8), (340, 5), (420, 12), (450, 25), (430, 45), (380, 55),
         (330, 50), (300, 40), (282, 25)],
        [(400, 68), (440, 66), (445, 78), (410, 82), (395, 75)],
    ]
    for poly in continents:
        pts = [(x + px, y + py * sy) for px, py in poly]
        d.polygon(pts, fill="#cfcabb", outline="#8a8578")
    for n, (px, py) in pins:
        cx, cy = x + px, y + py * sy
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline="#ffffff")
        tf = bold(9)
        tw = tf.getlength(str(n))
        d.text((cx - tw / 2, cy - 5), str(n), font=tf, fill="#ffffff")


# ---------------------------------------------------------------- layout
def main():
    with open(os.path.join(BASE, "stories-20261128.json")) as f:
        data = json.load(f)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX
    y = 6

    # masthead
    draw_centered(d, W / 2, y, "THE WORLD TODAY", bold(46))
    y += 50
    draw_centered(d, W / 2, y, data["date"], bold(34))
    y += 40
    d.line([MX, y, W - MX, y], fill=INK, width=2)
    y += 4
    d.line([MX, y, W - MX, y], fill=INK, width=1)
    y += 8

    # red band
    d.rectangle([MX, y, W - MX, y + 24], fill=RED)
    draw_centered(d, W / 2, y + 4, "39 STORIES · EVERY ONE DATED " + data["date"],
                  bold(16), fill="#ffffff")
    y += 28

    # subhead
    draw_centered(d, W / 2, y, data["subhead"], reg(14))
    y += 18

    # region bar
    total = sum(r["count"] for r in data["regions"])
    rx = MX
    for r in data["regions"]:
        rw = CW * r["count"] / total
        d.rectangle([rx, y, rx + rw, y + 16], fill=r["color"])
        label = "%s %d" % (r["name"], r["count"])
        lf = bold(10)
        lw = lf.getlength(label)
        if lw < rw - 4:
            d.text((rx + (rw - lw) / 2, y + 3), label, font=lf, fill="#ffffff")
        rx += rw
    y += 18

    # heroes
    col_w = (CW - 16) // 3
    hy = y
    for i, hero in enumerate(data["heroes"]):
        hx = MX + i * (col_w + 8)
        HERO_SCENES[hero["scene"]](d, hx, hy, col_w, 72)
        cy = hy + 72
        d.rectangle([hx, cy, hx + col_w, cy + 15], fill="#333333")
        cf = bold(11)
        cw = cf.getlength(hero["chip"])
        d.text((hx + (col_w - cw) / 2, cy + 3), hero["chip"], font=cf,
               fill="#ffffff")
        ty = cy + 19
        for line in fit_lines(hero["headline"], bold(19), col_w, 2):
            d.text((hx, ty), line, font=bold(19), fill=INK)
            ty += 20
        for line in fit_lines(hero["body"], reg(12), col_w, 4):
            d.text((hx, ty), line, font=reg(12), fill=INK)
            ty += 13
        ty += 2
        d.text((hx, ty), hero["outlet"], font=reg(10), fill="#444444")
        ow = reg(10).getlength(hero["outlet"])
        draw_badge(d, hx + ow + 6, ty - 1, hero["badge"], size=9)
    y = hy + 72 + 15 + 19 + 40 + 52 + 2 + 13 + 6

    # the day in utc
    d.text((MX, y), "THE DAY IN UTC", font=bold(13), fill=INK)
    y += 14
    slot_w = CW / 7
    for i, slot in enumerate(data["utc"]):
        sx = MX + i * slot_w
        d.text((sx, y), slot["time"], font=bold(13), fill=RED)
        for j, line in enumerate(fit_lines(slot["text"], reg(10), slot_w - 6, 2)):
            d.text((sx, y + 14 + j * 11), line, font=reg(10), fill=INK)
    y += 34

    # numbered stories, 2 columns x 6 rows
    row_h = 52
    col2_w = (CW - 16) // 2
    for i, st in enumerate(data["numbered"]):
        col = i % 2
        row = i // 2
        nx = MX + col * (col2_w + 16)
        ny = y + row * row_h
        THUMB_SCENES[st["scene"]](d, nx, ny + 2, 50, 50)
        tx = nx + 62
        tw = col2_w - 62
        d.text((tx, ny), "%d. %s" % (st["n"], st["headline"]), font=bold(13),
               fill=INK)
        by = ny + 14
        for line in fit_lines(st["body"], reg(11), tw, 2):
            d.text((tx, by), line, font=reg(11), fill=INK)
            by += 12
        why = st["why"]
        badge_w = bold(9).getlength(st["badge"]) + 10 + 6
        while True:
            why_text = "WHY: " + why + "  ·  " + st["outlet"]
            if reg(11).getlength(why_text) + badge_w <= tw or " " not in why:
                break
            why = why.rsplit(" ", 1)[0] + "…"
        d.text((tx, by), why_text, font=reg(11), fill="#8a1a1a")
        ow = reg(11).getlength(why_text)
        draw_badge(d, tx + ow + 6, by - 1, st["badge"], size=9)
    y += 6 * row_h + 4

    # map + numbers
    map_w, num_w = 470, CW - 470 - 16
    map_h = 60
    d.text((MX, y), "WHERE IT HAPPENED", font=bold(13), fill=INK)
    d.text((MX + map_w + 16, y), "THE DAY IN NUMBERS", font=bold(13), fill=INK)
    y += 13
    pins = [(st["n"], tuple(st["pin"])) for st in data["numbered"]]
    draw_map(d, MX, y, map_w, map_h, pins)
    nx0 = MX + map_w + 16
    cell_w = num_w / 5
    for i, num in enumerate(data["numbers"]):
        c, r = i % 5, i // 5
        cx = nx0 + c * cell_w
        cy = y + r * 36
        d.text((cx, cy), num["value"], font=bold(16), fill=INK)
        for line in fit_lines(num["label"], reg(9), cell_w - 4, 2):
            d.text((cx, cy + 18), line, font=reg(9), fill="#444444")
            cy += 10
    y += map_h + 6

    # also today
    d.text((MX, y), "ALSO TODAY", font=bold(13), fill=INK)
    y += 13
    also_col = (CW - 16) // 3
    for i, item in enumerate(data["also"]):
        c, r = i % 3, i // 3
        ax = MX + c * (also_col + 8)
        ay = y + r * 10
        text = "• " + item["headline"] + "  " + item["outlet"]
        f = reg(10)
        while f.getlength(text) > also_col - 2 and len(item["headline"]) > 10:
            item = dict(item)
            item["headline"] = item["headline"][:-1].rstrip()
            text = "• " + item["headline"] + "…  " + item["outlet"]
        d.text((ax, ay), text, font=f, fill=INK)
    y += 8 * 10 + 4

    # date check
    d.text((MX, y), "DATE CHECK — NOT TODAY", font=bold(13), fill=INK)
    y += 13
    dc_col = (CW - 16) // 2
    for i, item in enumerate(data["datecheck"]):
        c, r = i % 2, i // 2
        ax = MX + c * (dc_col + 16)
        ay = y + r * 10
        d.text((ax, ay), "%s — %s" % (item["item"], item["day"]), font=reg(10),
               fill="#555555")
    y += 5 * 10 + 4

    # footer
    d.text((MX, y), "HOW SURE: CONFIRMED = 2+ outlets · OFFICIAL = on record · "
           "REPORTED = single wire · CLAIM = one side's account. "
           "Drawn illustrations, not photographs.",
           font=reg(9), fill="#555555")

    img.save(os.path.join(BASE, "entry.png"))


if __name__ == "__main__":
    main()
