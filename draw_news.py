#!/usr/bin/env python3
"""Draw the news-image-20261206 entry: one 1024x1024 front page of
Sunday 6 December 2026 world news. All 44 stories were verified from
news reported on 6 Dec 2026 (see stories.md). Run: python3 draw_news.py
Writes entry.png next to this script. Deterministic: no randomness, no
network, no clock reads."""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
RED = (179, 32, 42)
BLUE = (31, 78, 121)
SEA = (214, 230, 240)
LAND = (188, 208, 182)
LAND_EDGE = (110, 130, 110)
GOLD = (176, 132, 30)

F_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = F_DIR + "DejaVuSerif-Bold.ttf"
SERIF_R = F_DIR + "DejaVuSerif.ttf"
SANS = F_DIR + "DejaVuSans.ttf"
SANS_B = F_DIR + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_text(draw, text, max_w, start_size, path=SANS):
    """Largest font size <= start_size whose text fits max_w."""
    for size in range(start_size, 9, -1):
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
    return font(path, 9)


# ---------------------------------------------------------------- stories
# (num, place, headline) — one line each in the story list.
STORIES = [
    (1, "GAZA", "Israel says Hamas military chief killed in overnight strike"),
    (2, "HORMUZ", "Iran claims five tankers ablaze; F-16 down, probe under way"),
    (3, "GAMBIA", "Barrow leads count 49.9% vs Darboe 27.9%; result due tonight"),
    (4, "ISRAEL", "Eisenkot's midnight deadline: 47 seats, needs 61"),
    (5, "PAKISTAN", "Reko Diq: 8 hostages executed; Barrick halts mine"),
    (6, "UKRAINE", "12 killed; 123 drones, 25 missiles; Kaniv dam hit"),
    (7, "CHINA", "26 killed in Fujian tunnel truck fire"),
    (8, "USA", "Fort Hood gunman executed; first military execution since 1961"),
    (9, "AZORES", "Flash floods on Sao Miguel: 5 hurt, dozens displaced"),
    (10, "ABU DHABI", "Hadjar's maiden F1 pole, 1:23.956; finale today"),
    (11, "AUSTRALIA", "Meta cut 1,536,000 under-16 accounts in ban's first year"),
    (12, "S. CHINA SEA", "China fires water cannon at Philippine vessel"),
    (13, "INDONESIA", "Papua unrest toll 62 dead, 11,000+ displaced"),
    (14, "GAZA", "Rain floods 12 tent camps, 4,000+ displaced"),
    (15, "DOHA", "Iran signals regional dialogue; doctrine shift hinted"),
    (16, "YEMEN", "Houthis threaten Riyadh tower and Aramco HQ"),
    (17, "LEBANON", "Hezbollah launches campaign to defend its existence"),
    (18, "FRANCE", "Tourist visas for Russians halved"),
    (19, "SENEGAL", "Faye visits families after Bargny boat tragedy, ~200 dead"),
    (20, "CHANNEL", "Three migrants dead in two days"),
    (21, "AUSTRALIA", "Surfer killed by shark in New South Wales"),
    (22, "ECUADOR", "Floods, landslides: 1 dead, 3 missing"),
    (23, "PHILIPPINES", "ICC witness: Duterte ran Davao police killings"),
    (24, "CHINA", "Satellite-based missile interception tested, Reuters says"),
    (25, "USA", "Payrolls fell 6,000 in November"),
    (26, "USA", "Stocks to trade 23 hours a day from tonight"),
    (27, "USA", "Trump pardons jazz icon Billie Holiday posthumously"),
    (28, "BRAZIL", "Lula undergoes two medical procedures"),
    (29, "INDIA", "Mehndi joins UNESCO heritage list"),
    (30, "SPACE", "Gaia releases 2-billion-star map"),
    (31, "TECH", "AI researchers find encryption weaknesses"),
    (32, "MARKETS", "Bitcoin below $42,000; Nvidia delays 10-Q, -7.8%"),
    (33, "USA", "TSMC breaks ground on 5th Arizona fab with Trump"),
    (34, "ENGLAND", "Chelsea beat 10-man Liverpool 3-0"),
    (35, "INDONESIA", "3 die in East Java market collapse"),
    (36, "CUBA", "Leaflets dropped over Havana call for elections"),
    (37, "USA", "Waltz named White House press secretary"),
    (38, "UK", "Spy chief: 600,000+ Russian troops killed in Ukraine"),
    (39, "THE HAGUE", "ICC holds out as US funding freeze looms"),
    (40, "CHINA", "Xi purges reach Shanghai leader's allies"),
    (41, "USA", "Storms, tornado risk across southern Plains"),
    (42, "UK", "MI6 chief warns of catastrophic AI risks"),
    (43, "HORMUZ", "US destroys Iranian mine-laying sea drone"),
    (44, "EUROPE", 'EU: Putin targeting civilians is "war crimes"'),
]

# (num, lat, lon, nudge_x, nudge_y) for the 13 map pins.
PINS = [
    (1, 31.50, 34.45, -9, 0),
    (2, 26.50, 56.20, 0, 0),
    (3, 13.45, -16.58, 0, 0),
    (4, 31.77, 35.21, 9, 0),
    (5, 29.10, 62.00, 12, 10),
    (6, 50.45, 30.52, 0, 0),
    (7, 27.30, 120.20, 0, 0),
    (8, 31.13, -97.78, 0, 0),
    (9, 37.80, -25.50, 0, 0),
    (10, 24.47, 54.60, 10, -12),
    (11, -33.87, 151.21, 0, 0),
    (12, 20.70, 116.70, 0, 9),
    (13, -4.10, 138.95, 0, 0),
]

# Simplified continent outlines, (lon, lat) pairs, drawn from my own
# rough coordinates. Equirectangular projection over the map box.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 39),
     (-80, 32), (-81, 26), (-90, 21), (-95, 19), (-105, 20), (-110, 23),
     (-117, 33), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-45, 60), (-32, 68), (-22, 70), (-30, 76), (-58, 76), (-68, 70),
     (-55, 64)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
     (-74, -54), (-73, -37), (-70, -20), (-77, -12), (-81, -6), (-80, 1)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 31), (-5, 35), (10, 37), (11, 34),
     (20, 32), (32, 31), (35, 28), (37, 22), (40, 15), (44, 11), (51, 12),
     (48, 11), (42, 4), (40, -5), (36, -18), (33, -26), (28, -33),
     (20, -35), (17, -29), (14, -22), (12, -6), (9, 4), (4, 6), (-8, 5),
     (-13, 8), (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (5, 60), (12, 65), (18, 69), (25, 71), (32, 70), (40, 68),
     (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 71), (140, 72), (150, 70), (160, 70),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 45), (135, 43), (130, 38), (127, 35), (122, 32),
     (120, 28), (115, 23), (109, 18), (105, 10), (100, 8), (98, 12),
     (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12),
     (72, 20), (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30),
     (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (22, 37), (19, 40),
     (15, 44), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -27), (150, -23),
     (146, -19), (142, -11), (136, -12), (132, -12), (126, -14), (122, -17),
     (118, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (141, 39),
     (141, 42), (143, 44), (145, 44), (141, 42), (139, 38), (136, 37),
     (133, 35), (130, 32)],
    # New Zealand
    [(167, -45), (170, -42), (174, -38), (178, -38), (176, -40), (174, -42),
     (168, -46)],
    # Antarctica (strip)
    [(-180, -70), (-120, -72), (-60, -70), (0, -72), (60, -70), (120, -72),
     (180, -70), (180, -90), (-180, -90)],
]
# Island blobs: (lon, lat, rx, ry) ellipses for island SE Asia etc.
ISLANDS = [
    (95, 0, 9, 3), (105, -2, 7, 3), (113, -7, 8, 2), (120, -9, 6, 2),
    (119, -1, 4, 3), (131, -2, 5, 2), (141, -4, 8, 3), (122, 13, 3, 4),
    (121, 17, 2, 4), (100, 13, 2, 3), (103, 1, 2, 2), (-155, 19, 3, 2),
    (18, -34, 2, 3), (-20, 64, 3, 4), (55, -20, 2, 2), (47, -19, 3, 4),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 102], fill=INK)
    f_title = font(SERIF, 32)
    d.text((24, 12), "THE WORLD IN ONE DAY", font=f_title, fill=(245, 240, 225))
    f_date = font(SERIF, 30)
    d.text((24, 58), "Sunday 6 December 2026", font=f_date, fill=(255, 190, 60))
    f_sub = font(SANS_B, 15)
    sub = "44 DATED STORIES  ·  13 REGIONS  ·  6 CONTINENTS"
    tw = d.textlength(sub, font=f_sub)
    d.text((W - 24 - tw, 16), sub, font=f_sub, fill=(245, 240, 225))
    f_sub2 = font(SANS, 14)
    sub2 = "All stories reported 6 December 2026"
    tw2 = d.textlength(sub2, font=f_sub2)
    d.text((W - 24 - tw2, 40), sub2, font=f_sub2, fill=(200, 200, 190))
    d.text((W - 24 - d.textlength("No. 1206", font=f_sub2), 64), "No. 1206",
           font=f_sub2, fill=(200, 200, 190))

    # ---- lead panels ----
    panels = [
        (20, "1  GAZA", "Hamas chief killed in overnight strike",
         "4 killed, 9 hurt — Reuters", "gaza"),
        (352, "2  HORMUZ", "Iran claims five tankers ablaze",
         "F-16 down; friendly-fire probe", "hormuz"),
        (684, "3  GAMBIA", "Barrow leads count, 49.9%",
         "Marble vote; result due tonight", "gambia"),
    ]
    for x, tag, head, tail, kind in panels:
        d.rectangle([x, 112, x + 320, 296], outline=INK, width=2, fill=(255, 255, 255))
        draw_scene(d, x + 4, 116, 312, 112, kind)
        f_tag = font(SANS_B, 16)
        d.text((x + 10, 234), tag, font=f_tag, fill=RED)
        f_head = fit_text(d, head, 300, 17, SANS_B)
        d.text((x + 10, 256), head, font=f_head, fill=INK)
        f_tail = fit_text(d, tail, 300, 14, SANS)
        d.text((x + 10, 278), tail, font=f_tail, fill=(90, 90, 90))

    # ---- map ----
    mx0, my0, mx1, my1 = 20, 308, 1004, 556
    d.rectangle([mx0, my0, mx1, my1], outline=INK, width=2, fill=SEA)
    f_mapt = font(SANS_B, 16)
    d.text((mx0 + 10, my0 + 6), "WHERE IT HAPPENED — 13 PINS, 6 CONTINENTS",
           font=f_mapt, fill=INK)

    def proj(lon, lat):
        px = mx0 + 8 + (lon + 180) / 360.0 * (mx1 - mx0 - 16)
        py = my0 + 30 + (78 - lat) / 136.0 * (my1 - my0 - 38)
        return px, py

    # graticule
    for lon in range(-150, 181, 30):
        x0, _ = proj(lon, 0)
        x1, _ = proj(lon, 0)
        d.line([(x0, my0 + 28), (x1, my1 - 2)], fill=(190, 205, 215), width=1)
    for lat in [60, 30, 0, -30, -60]:
        _, y0 = proj(0, lat)
        d.line([(mx0 + 2, y0), (mx1 - 2, y0)], fill=(190, 205, 215), width=1)
    # continents
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat, rx, ry in ISLANDS:
        cx, cy = proj(lon, lat)
        sx = (mx1 - mx0 - 16) / 360.0
        sy = (my1 - my0 - 38) / 136.0
        d.ellipse([cx - rx * sx, cy - ry * sy, cx + rx * sx, cy + ry * sy],
                  fill=LAND, outline=LAND_EDGE)
    # pins
    f_pin = font(SANS_B, 12)
    for num, lat, lon, nx, ny in PINS:
        px, py = proj(lon, lat)
        px += nx
        py += ny
        r = 10
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        label = str(num)
        lw = d.textlength(label, font=f_pin)
        d.text((px - lw / 2, py - 7), label, font=f_pin, fill=(255, 255, 255))

    # ---- story list ----
    d.line([(20, 566), (1004, 566)], fill=INK, width=2)
    f_list_t = font(SANS_B, 15)
    d.text((20, 572), "THE DAY, STORY BY STORY — 44 DATED ITEMS",
           font=f_list_t, fill=INK)
    f_num = font(SANS_B, 14)
    y = 594
    step = 18
    cols = [(20, 492), (528, 1004)]
    for i, (num, place, head) in enumerate(STORIES):
        cx0, cx1 = cols[0] if i < 22 else cols[1]
        yy = y + (i % 22) * step
        label = "%d." % num
        d.text((cx0, yy), label, font=f_num, fill=RED)
        lx = cx0 + 30
        full = "%s: %s" % (place, head)
        f_line = fit_text(d, full, cx1 - lx, 14, SANS)
        d.text((lx, yy), full, font=f_line, fill=INK)

    # ---- footer ----
    d.line([(20, 988), (1004, 988)], fill=INK, width=2)
    f_foot = font(SANS, 13)
    foot = ("Sources: Reuters · AP · Xinhua · Al Jazeera · AFP — "
            "Date check: 6 Dec 2026 is a Sunday")
    d.text((20, 996), foot, font=f_foot, fill=(70, 70, 70))
    d.text((W - 24 - d.textlength("1206", font=f_foot), 996), "1206",
           font=f_foot, fill=(70, 70, 70))

    img.save("entry.png", optimize=True)
    print("saved entry.png")


def draw_scene(d, x, y, w, h, kind):
    """One small drawn scene inside the box (x, y, w, h)."""
    if kind == "gaza":
        d.rectangle([x, y, x + w, y + h], fill=(16, 22, 48))
        # stars
        for sx, sy in [(20, 12), (60, 22), (110, 8), (170, 18), (230, 10),
                       (280, 26), (140, 30), (90, 14), (200, 30)]:
            d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                      fill=(255, 255, 220))
        # skyline
        base = y + h
        for bx, bw, bh in [(0, 42, 52), (46, 34, 70), (84, 48, 44),
                           (136, 36, 62), (176, 44, 48), (224, 38, 66),
                           (266, 46, 40)]:
            d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(8, 10, 26))
            for wy in range(base - bh + 8, base - 6, 12):
                for wx in range(x + bx + 6, x + bx + bw - 6, 12):
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 200, 90))
        # blast burst
        cx, cy = x + 150, y + 42
        for ang in range(0, 360, 30):
            a = math.radians(ang)
            ex, ey = cx + 34 * math.cos(a), cy + 26 * math.sin(a)
            d.line([(cx, cy), (ex, ey)], fill=(255, 160, 40), width=3)
        d.ellipse([cx - 16, cy - 12, cx + 16, cy + 12], fill=(255, 200, 60))
        d.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill=(255, 240, 180))
        # smoke
        for sx, sy, r in [(120, 26, 12), (140, 18, 9), (185, 24, 11)]:
            d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                      fill=(120, 120, 130))
    elif kind == "hormuz":
        d.rectangle([x, y, x + w, y + h], fill=(135, 180, 205))
        d.ellipse([x + 250, y + 8, x + 282, y + 40], fill=(255, 220, 130))
        # sea bands
        for i, shade in enumerate([(90, 140, 175), (70, 120, 160), (50, 100, 145)]):
            d.rectangle([x, y + 62 + i * 19, x + w, y + 81 + i * 19], fill=shade)
        # tanker 1 (left)
        tx, ty = x + 18, y + 66
        d.rectangle([tx, ty, tx + 120, ty + 16], fill=(20, 20, 20))
        d.rectangle([tx + 96, ty - 14, tx + 112, ty], fill=(20, 20, 20))
        d.rectangle([tx + 8, ty - 8, tx + 26, ty], fill=(40, 40, 40))
        # tanker 2 (right)
        tx2, ty2 = x + 168, y + 78
        d.rectangle([tx2, ty2, tx2 + 110, ty2 + 14], fill=(30, 30, 30))
        d.rectangle([tx2 + 82, ty2 - 12, tx2 + 96, ty2], fill=(30, 30, 30))
        # flames on both tankers
        for fx, fy in [(tx + 40, ty - 4), (tx + 70, ty - 4), (tx2 + 30, ty2 - 4),
                       (tx2 + 58, ty2 - 4)]:
            d.polygon([(fx - 9, fy), (fx, fy - 22), (fx + 9, fy)],
                      fill=(255, 120, 20))
            d.polygon([(fx - 5, fy), (fx, fy - 13), (fx + 5, fy)],
                      fill=(255, 220, 60))
        # smoke plumes
        for sx, sy, r in [(tx + 55, ty - 30, 10), (tx2 + 44, ty2 - 28, 9),
                          (tx + 60, ty - 42, 7)]:
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(90, 90, 95))
    elif kind == "gambia":
        d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
        # ballot drum
        dx, dy = x + 95, y + 34
        d.rectangle([dx, dy, dx + 120, dy + 62], fill=(150, 90, 40))
        d.ellipse([dx, dy - 12, dx + 120, dy + 12], fill=(190, 120, 60))
        d.ellipse([dx + 18, dy - 8, dx + 102, dy + 8], fill=(90, 50, 20))
        d.rectangle([dx, dy + 62, dx + 120, dy + 66], fill=(120, 70, 30))
        # marbles falling into the drum
        for mx, my, col in [(dx + 30, dy - 26, (200, 40, 40)),
                            (dx + 60, dy - 34, (40, 90, 200)),
                            (dx + 90, dy - 24, (40, 160, 80)),
                            (dx + 45, dy - 44, (230, 180, 40))]:
            d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=col,
                      outline=(255, 255, 255), width=1)
        # marble pile on the table
        for mx, my, col in [(x + 30, y + 96, (200, 40, 40)),
                            (x + 48, y + 100, (40, 90, 200)),
                            (x + 66, y + 94, (40, 160, 80)),
                            (x + 260, y + 98, (230, 180, 40)),
                            (x + 278, y + 94, (200, 40, 40))]:
            d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=col,
                      outline=(255, 255, 255), width=1)
        d.rectangle([x, y + 106, x + w, y + 110], fill=(120, 100, 70))


if __name__ == "__main__":
    main()
