#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 28 November 2026.

Draws a one-page newspaper image summing up the world news of
Saturday 28 November 2026. Deterministic: no network, no clock,
no randomness. Writes /output/entry.png (1024 x 1024, under 1 MiB).
Standard library + Pillow only.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
PATH = os.path.join(OUT, "entry.png")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap, returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, width, fill, spacing=3, max_lines=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    x, y = xy
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 24, 34)
NAVY = (16, 32, 58)
NAVY_ALT = (52, 68, 100)
RED = (178, 34, 34)
GOLD = (184, 134, 11)
TEAL = (13, 110, 110)
GREY = (90, 96, 104)
RULE = (150, 142, 124)
WHITE = (255, 255, 255)
SEA = (214, 228, 240)
LAND = (120, 140, 160)

REGION_COLORS = [
    ("ASIA", 4, (196, 84, 32)),
    ("EUROPE", 7, (32, 84, 150)),
    ("MIDDLE EAST", 5, (146, 32, 96)),
    ("AMERICAS", 5, (24, 130, 84)),
    ("AFRICA", 2, (176, 128, 16)),
    ("OCEANIA", 2, (96, 96, 160)),
    ("GLOBAL", 5, (90, 96, 104)),
]

TIMELINE = [
    ("OVERNIGHT", "Drone wave over Moscow"),
    ("MORNING", "Kunar blast; Taiwan polls"),
    ("MIDDAY", "Victoria result; Gaza strike"),
    ("AFTERNOON", "Myanmar strike reported"),
    ("EVENING", "Germany budget; markets up"),
]

# ---------------------------------------------------------------- stories
LEADS = [
    {
        "n": 1, "place": "KUNAR, AFGHANISTAN", "badge": "REPORTED",
        "badge_fill": RED,
        "head": "Blast beside a school kills 10, most of them students",
        "body": "A depot holding mining explosives, beside a middle school "
                "in Asadabad, exploded, killing 10 and wounding about 110. "
                "Officials blame negligence.",
        "scene": "school",
    },
    {
        "n": 2, "place": "TAIPEI, TAIWAN", "badge": "REPORTED",
        "badge_fill": TEAL,
        "head": "Taiwan votes as China sends 33 warplanes around the island",
        "body": "Voters chose mayors and councils in 22 cities and counties, "
                "and voted on the nuclear-free energy policy. The Kuomintang "
                "held Taipei.",
        "scene": "vote",
    },
    {
        "n": 3, "place": "KYIV / MOSCOW", "badge": "CLAIM",
        "badge_fill": GOLD,
        "head": "Russia claims 1,246 drones downed; Kyiv offers Black Sea truce",
        "body": "Moscow says its defences shot down a record 1,246 Ukrainian "
                "drones overnight, a claim not verified. Kyiv proposed a "
                "Black Sea ceasefire.",
        "scene": "drones",
    },
]

MIDS = [
    ("RIYADH", "Houthi missile over Riyadh shot down", "Saudi defences downed a cruise missile over Riyadh.", "missile", "ONGOING"),
    ("GAZA CITY", "Two MSF staff killed; storms flood shelters", "Israel confirmed a strike that killed two MSF guards.", "tent", "ONGOING"),
    ("MELBOURNE", "Labor loses Victoria after 12 years", "Ben Carroll conceded after 12 years of Labor rule.", "ballot", "REPORTED"),
    ("MADRID", "Spain votes tomorrow; right leads polls", "Snap election Sunday; polls put the People's Party ahead.", "vote", "REPORTED"),
    ("BERLIN", "Germany passes record \u20ac556bn budget", "Budget passed 317-260, with \u20ac12bn of aid for Ukraine.", "coins", "REPORTED"),
    ("KENYA", "Cult leader guilty of 123 more deaths", "Court convicted Paul Mackenzie over 123 deaths.", "gavel", "REPORTED"),
    ("MYANMAR", "Airstrike on wedding venue kills about 20", "Airstrike on a wedding killed about 20, witnesses say.", "blast", "REPORTED"),
    ("PERU", "Helicopter crash kills 8; floods hit Andes", "Helicopter crashed in the VRAEM valley; floods hit Peru.", "heli", "REPORTED"),
    ("MARKETS", "Stocks rebound as AI fears ease", "S&P 500 rose 1.6%, Shanghai 3.7%; Brent crude near $91.", "chart", "REPORTED"),
    ("UGANDA", "Africa's first mRNA Ebola vaccine trial", "Uganda began Africa's first mRNA Ebola vaccine trial.", "vial", "REPORTED"),
    ("GULF OF OMAN", "US disables ship over Iran blockade", "US disabled the Pacific Archer over the Iran blockade.", "ship", "ONGOING"),
    ("LONDON", "UK energy bills to rise 26% in January", "January cap rise driven by energy costs, Ofgem says.", "coins", "REPORTED"),
]

ALSO = [
    ("FALKLANDS", "Tribunal rejects Argentina's bid to halt oil drilling off the islands."),
    ("OTTAWA", "Canada's top court largely upholds Quebec's religious-symbols ban."),
    ("PYONGYANG", "North Korean hackers laundered a $6.3bn crypto haul, investigators say."),
    ("KUWAIT", "Iranian-made drone killed two Italians in Kuwait, Italy says."),
    ("ROME", "UN warns hunger will deepen in 16 crisis hotspots as aid is cut."),
    ("GENEVA", "WHO says progress against measles has stalled worldwide."),
    ("SAN FRANCISCO", "OpenAI countersues Apple over trade secrets."),
    ("SPACE", "Event Horizon Telescope images a black hole's jet in fine detail."),
    ("SPACE", "NASA's Escapade probes photograph Earth on their way to Mars."),
    ("DAVIS CUP", "Spain beat Great Britain; Alcaraz beat Fery to reach the final."),
    ("RUGBY", "Wales beat Japan 40-10 to end the Nations Championship."),
    ("CANBERRA", "Matildas beat Colombia 3-1 in Steph Catley's 150th game."),
    ("JERUSALEM", "Netanyahu offers a rotating premiership to Gadi Eisenkot."),
    ("MEXICO CITY", "Mexico files a complaint over US DEA tip lines."),
    ("CANARY ISLANDS", "At least eight bodies found on a migrant boat."),
]

DATE_CHECK = ("DATE CHECK \u2014 big stories NOT from 28 Nov, so NOT counted: "
              "COP31 climate talks collapsed in Antalya on 22 Nov; Argentina's "
              "central-bank printing ban was voted on Thu 26 Nov; the US "
              "Thanksgiving storm and Macy's parade were 27 Nov.")

NUMBERS = [
    ("10", "killed in the Kunar school blast"),
    ("1,246", "drones Russia claims it downed"),
    ("33", "Chinese warplanes around Taiwan"),
    ("\u20ac556bn", "Germany's record 2027 budget"),
    ("123", "deaths in Kenya cult conviction"),
]

# Land as lon/lat boxes (lon0, lon1, lat0, lat1); sampled on a grid.
LAND_BOXES = [
    (-168, -95, 50, 72), (-125, -66, 25, 50), (-105, -80, 15, 32),
    (-92, -80, 7, 16),
    (-80, -38, -2, 12), (-73, -42, -30, -2), (-70, -55, -55, -30),
    (-58, -22, 60, 83),
    (-10, 40, 36, 70), (-5, 2, 50, 59),
    (-18, 35, 10, 35), (-10, 45, -8, 10), (10, 40, -35, -8),
    (30, 42, -30, -12),
    (40, 180, 45, 75), (60, 140, 25, 45), (70, 100, 8, 30),
    (95, 108, 8, 25), (130, 142, 31, 45),
    (113, 154, -40, -11), (166, 178, -47, -34),
]
MAP_LAT_TOP, MAP_LAT_BOT = 78, -56

PINS = [  # (num, lon, lat)
    (1, 70.6, 34.9), (2, 121.0, 23.5), (3, 37.6, 55.7),
    (4, 46.7, 24.6), (5, 34.5, 31.5), (6, 145.0, -37.8),
    (7, -3.7, 40.4), (8, 13.4, 52.5), (9, 40.0, -3.2),
    (10, 96.0, 21.0), (11, -74.0, -12.0), (13, 32.6, 0.3),
    (14, 58.0, 24.0),
]

MAP_LEGEND = [
    "1 Kunar school blast     8 Berlin budget",
    "2 Taiwan elections       9 Kenya cult verdict",
    "3 Moscow drone wave   10 Myanmar wedding strike",
    "4 Riyadh missile        11 Peru crash + floods",
    "5 Gaza MSF deaths      13 Uganda Ebola trial",
    "6 Victoria election     14 Gulf of Oman ship",
    "7 Madrid: Spain votes",
]


def is_land(lon, lat):
    for lo0, lo1, la0, la1 in LAND_BOXES:
        if lo0 <= lon <= lo1 and la0 <= lat <= la1:
            return True
    return False


def draw_scene(draw, kind, box):
    """Draw a small scene-specific illustration inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "school":
        draw.rectangle(box, fill=(232, 214, 176))
        draw.polygon([(x0, y0 + h * 0.55), (x0 + w * 0.5, y0 + h * 0.15),
                      (x1, y0 + h * 0.55)], fill=(120, 90, 70))
        draw.rectangle([x0 + w * 0.14, y0 + h * 0.55, x0 + w * 0.86, y1 - 8],
                       fill=(246, 236, 210), outline=(120, 90, 70), width=2)
        for i in range(4):
            wx = x0 + w * (0.22 + i * 0.17)
            draw.rectangle([wx, y0 + h * 0.62, wx + w * 0.09, y0 + h * 0.78],
                           fill=(60, 90, 120))
        draw.rectangle([x0 + w * 0.46, y0 + h * 0.78, x0 + w * 0.56, y1 - 8],
                       fill=(90, 60, 40))
        draw.ellipse([x0 + w * 0.62, y0 + 4, x0 + w * 0.95, y0 + h * 0.5],
                     fill=(226, 110, 40))
        draw.ellipse([x0 + w * 0.70, y0 + h * 0.22, x0 + w * 0.98, y0 + h * 0.62],
                     fill=(150, 150, 150))
        draw.ellipse([x0 + w * 0.55, y0 + h * 0.30, x0 + w * 0.80, y0 + h * 0.68],
                     fill=(110, 110, 110))
    elif kind == "vote":
        draw.rectangle(box, fill=(214, 228, 240))
        draw.rectangle([x0 + w * 0.30, y0 + h * 0.42, x0 + w * 0.72, y1 - 6],
                       fill=(200, 40, 40), outline=(120, 20, 20), width=2)
        draw.rectangle([x0 + w * 0.38, y0 + h * 0.42, x0 + w * 0.64, y0 + h * 0.50],
                       fill=(30, 30, 30))
        draw.polygon([(x0 + w * 0.44, y0 + h * 0.42), (x0 + w * 0.52, y0 + h * 0.14),
                      (x0 + w * 0.60, y0 + h * 0.42)], fill=(247, 243, 232),
                     outline=(18, 24, 34))
        draw.line([x0 + w * 0.50, y0 + h * 0.20, x0 + w * 0.54, y0 + h * 0.28],
                  fill=TEAL, width=3)
        draw.line([x0 + w * 0.54, y0 + h * 0.28, x0 + w * 0.47, y0 + h * 0.36],
                  fill=TEAL, width=3)
        for i, jx in enumerate((0.12, 0.30, 0.80)):
            jx0 = x0 + w * jx
            jy = y0 + h * (0.16 + i * 0.10)
            draw.polygon([(jx0, jy), (jx0 + 26, jy - 6), (jx0 + 34, jy + 2),
                          (jx0 + 8, jy + 8)], fill=(70, 80, 95))
    elif kind == "drones":
        draw.rectangle(box, fill=(14, 22, 44))
        for sx in (0.08, 0.30, 0.55, 0.78, 0.92):
            bx = x0 + w * sx
            bh = h * (0.45 + (sx * 7 % 3) * 0.12)
            draw.rectangle([bx, y1 - bh, bx + w * 0.10, y1], fill=(40, 52, 80))
        for i in range(9):
            dx = x0 + w * (0.06 + i * 0.10)
            dy = y0 + h * (0.12 + (i * 37 % 40) / 100.0)
            draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 210, 90))
            draw.line([dx, dy, dx + 14, dy + 6], fill=(255, 210, 90), width=1)
        draw.ellipse([x0 + w * 0.60, y0 + h * 0.10, x0 + w * 0.78, y0 + h * 0.34],
                     fill=(226, 60, 40))
        draw.ellipse([x0 + w * 0.18, y0 + h * 0.30, x0 + w * 0.30, y0 + h * 0.46],
                     fill=(255, 150, 60))
    elif kind == "missile":
        draw.rectangle(box, fill=(240, 226, 200))
        draw.arc([x0 + 8, y0 + 8, x0 + w - 8, y0 + h + 30], 200, 340,
                 fill=RED, width=4)
        draw.polygon([(x0 + w * 0.72, y0 + h * 0.30), (x0 + w * 0.84, y0 + h * 0.22),
                      (x0 + w * 0.80, y0 + h * 0.40)], fill=(60, 60, 60))
        draw.ellipse([x0 + w * 0.60, y0 + h * 0.55, x0 + w * 0.72, y0 + h * 0.75],
                     fill=(255, 170, 60))
    elif kind == "tent":
        draw.rectangle(box, fill=(226, 232, 238))
        for i in range(3):
            tx = x0 + w * (0.12 + i * 0.28)
            draw.polygon([(tx, y0 + h * 0.75), (tx + w * 0.14, y0 + h * 0.25),
                          (tx + w * 0.28, y0 + h * 0.75)], fill=(250, 244, 224),
                         outline=(120, 110, 90))
        for i in range(14):
            lx = x0 + 6 + i * 12
            draw.line([lx, y0 + 6, lx - 4, y0 + h * 0.45], fill=(90, 140, 200), width=2)
    elif kind == "ballot":
        draw.rectangle(box, fill=(220, 232, 220))
        draw.rectangle([x0 + w * 0.30, y0 + h * 0.45, x0 + w * 0.70, y1 - 4],
                       fill=(24, 110, 70))
        draw.polygon([(x0 + w * 0.42, y0 + h * 0.45), (x0 + w * 0.50, y0 + h * 0.18),
                      (x0 + w * 0.58, y0 + h * 0.45)], fill=(247, 243, 232))
        draw.line([x0 + w * 0.48, y0 + h * 0.26, x0 + w * 0.52, y0 + h * 0.33],
                  fill=TEAL, width=3)
    elif kind == "coins":
        draw.rectangle(box, fill=(244, 232, 200))
        for i in range(3):
            cx = x0 + w * (0.25 + i * 0.22)
            draw.ellipse([cx - 16, y0 + h * 0.55 - i * 8, cx + 16, y0 + h * 0.55 - i * 8 + 26],
                         fill=(212, 175, 55), outline=(150, 110, 20), width=2)
        draw.rectangle([x0 + w * 0.62, y0 + h * 0.30, x0 + w * 0.88, y0 + h * 0.42],
                       fill=(24, 110, 70))
    elif kind == "gavel":
        draw.rectangle(box, fill=(232, 226, 214))
        draw.line([x0 + w * 0.25, y0 + h * 0.65, x0 + w * 0.75, y0 + h * 0.30],
                  fill=(90, 60, 30), width=6)
        draw.rectangle([x0 + w * 0.58, y0 + h * 0.18, x0 + w * 0.82, y0 + h * 0.42],
                       fill=(120, 80, 40))
        draw.rectangle([x0 + w * 0.15, y0 + h * 0.72, x0 + w * 0.45, y0 + h * 0.82],
                       fill=(150, 110, 60))
    elif kind == "blast":
        draw.rectangle(box, fill=(238, 226, 210))
        draw.ellipse([x0 + w * 0.28, y0 + h * 0.15, x0 + w * 0.72, y0 + h * 0.85],
                     fill=(226, 110, 40))
        draw.ellipse([x0 + w * 0.38, y0 + h * 0.30, x0 + w * 0.62, y0 + h * 0.70],
                     fill=(255, 190, 80))
        for a in range(8):
            ang = a * 0.785
            x2 = x0 + w * 0.5 + math.cos(ang) * w * 0.42
            y2 = y0 + h * 0.5 + math.sin(ang) * h * 0.42
            draw.line([x0 + w * 0.5, y0 + h * 0.5, x2, y2], fill=(200, 60, 30), width=2)
    elif kind == "heli":
        draw.rectangle(box, fill=(214, 228, 240))
        draw.ellipse([x0 + w * 0.28, y0 + h * 0.35, x0 + w * 0.62, y0 + h * 0.62],
                     fill=(70, 110, 60))
        draw.line([x0 + w * 0.18, y0 + h * 0.32, x0 + w * 0.82, y0 + h * 0.32],
                  fill=(40, 40, 40), width=3)
        draw.line([x0 + w * 0.62, y0 + h * 0.48, x0 + w * 0.88, y0 + h * 0.40],
                  fill=(40, 40, 40), width=3)
        draw.polygon([(x0 + w * 0.10, y0 + h * 0.62), (x0 + w * 0.20, y0 + h * 0.80),
                      (x0 + w * 0.28, y0 + h * 0.62)], fill=(110, 80, 50))
    elif kind == "chart":
        draw.rectangle(box, fill=(224, 238, 228))
        pts = [(x0 + 8, y0 + h * 0.75), (x0 + w * 0.3, y0 + h * 0.6),
               (x0 + w * 0.5, y0 + h * 0.68), (x0 + w * 0.7, y0 + h * 0.35),
               (x0 + w - 8, y0 + h * 0.18)]
        draw.line(pts, fill=(24, 130, 84), width=4, joint="curve")
        draw.polygon([(x0 + w - 8, y0 + h * 0.18), (x0 + w - 22, y0 + h * 0.16),
                      (x0 + w - 12, y0 + h * 0.30)], fill=(24, 130, 84))
    elif kind == "vial":
        draw.rectangle(box, fill=(226, 236, 240))
        draw.rectangle([x0 + w * 0.42, y0 + h * 0.25, x0 + w * 0.58, y0 + h * 0.80],
                       fill=(180, 220, 235), outline=(40, 90, 130), width=2)
        draw.rectangle([x0 + w * 0.38, y0 + h * 0.12, x0 + w * 0.62, y0 + h * 0.25],
                       fill=(90, 90, 90))
        draw.line([x0 + w * 0.44, y0 + h * 0.45, x0 + w * 0.56, y0 + h * 0.45],
                  fill=RED, width=3)
    elif kind == "ship":
        draw.rectangle(box, fill=(210, 226, 238))
        draw.polygon([(x0 + w * 0.15, y0 + h * 0.55), (x0 + w * 0.85, y0 + h * 0.55),
                      (x0 + w * 0.75, y0 + h * 0.80), (x0 + w * 0.25, y0 + h * 0.80)],
                     fill=(60, 60, 70))
        draw.rectangle([x0 + w * 0.38, y0 + h * 0.30, x0 + w * 0.55, y0 + h * 0.55],
                       fill=(150, 150, 150))
        draw.line([x0 + w * 0.10, y0 + h * 0.82, x0 + w * 0.90, y0 + h * 0.82],
                  fill=(40, 90, 140), width=3)
    else:
        draw.rectangle(box, fill=(226, 222, 210))


def badge(draw, x, y, text, fill):
    f = font(SANS_B, 11)
    w = draw.textlength(text, font=f) + 12
    draw.rectangle([x, y, x + w, y + 18], fill=fill)
    draw.text((x + 6, y + 3), text, font=f, fill=WHITE)
    return w


def section_head(draw, y, text, x=16):
    f = font(SANS_B, 13)
    draw.text((x, y), text, font=f, fill=NAVY)
    draw.line([x, y + 20, W - 16, y + 20], fill=RULE, width=1)
    return y + 26


def draw_map(draw, box):
    """Dotted world map from land boxes, with numbered pins."""
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    draw.rectangle(box, fill=SEA, outline=RULE, width=1)
    lon = -178
    while lon <= 178:
        lat = MAP_LAT_TOP
        while lat >= MAP_LAT_BOT:
            if is_land(lon, lat):
                px = x0 + int((lon + 180) / 360 * mw)
                py = y0 + int((MAP_LAT_TOP - lat) / (MAP_LAT_TOP - MAP_LAT_BOT) * mh)
                draw.ellipse([px, py, px + 3, py + 3], fill=LAND)
            lat -= 4
        lon += 4
    for num, plon, plat in PINS:
        px = x0 + int((plon + 180) / 360 * mw)
        py = y0 + int((MAP_LAT_TOP - plat) / (MAP_LAT_TOP - MAP_LAT_BOT) * mh)
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                     outline=WHITE, width=2)
        draw.text((px - 3, py - 7), str(num), font=font(SANS_B, 11), fill=WHITE)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=font(SERIF, 52), fill=(247, 243, 232))
    d.text((16, 72), "SATURDAY  28  NOVEMBER  2026",
           font=font(SANS_B, 24), fill=(232, 196, 90))
    d.text((16, 100), "30 stories: Kunar school blast  \u00b7  Taiwan votes  \u00b7  drone war over Moscow",
           font=font(SANS, 13), fill=(200, 208, 220))

    # ---- big numbers ----
    y = 128
    bw = (W - 32 - 4 * 8) // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = 16 + i * (bw + 8)
        d.rectangle([x, y, x + bw, y + 44], fill=WHITE, outline=RULE, width=1)
        d.text((x + 8, y + 3), num, font=font(SERIF, 20), fill=RED)
        para(d, (x + 8, y + 27), label, font(SANS, 10), bw - 16, INK, spacing=0,
             max_lines=1)

    # ---- region strip ----
    y = 180
    total = sum(c for _, c, _ in REGION_COLORS)
    x = 16
    for name, count, color in REGION_COLORS:
        seg = int((W - 32) * count / total)
        d.rectangle([x, y, x + seg - 2, y + 24], fill=color)
        lab = f"{name} {count}"
        f = font(SANS_B, 10)
        tw = d.textlength(lab, font=f)
        d.text((x + (seg - tw) / 2 - 1, y + 6), lab, font=f, fill=WHITE)
        x += seg
    d.text((16, y + 28), "30 stories across 7 regions \u2014 every big story of the day, nothing from another day.",
           font=font(SANS, 11), fill=GREY)

    # ---- leads ----
    y = section_head(d, 226, "THE THREE BIGGEST STORIES")
    lw = (W - 32 - 2 * 12) // 3
    lh = 200
    for i, lead in enumerate(LEADS):
        x = 16 + i * (lw + 12)
        d.rectangle([x, y, x + lw, y + lh], fill=WHITE, outline=RULE, width=1)
        draw_scene(d, lead["scene"], (x + 1, y + 1, x + lw - 1, y + 84))
        bx = badge(d, x + 8, y + 90, lead["badge"], lead["badge_fill"])
        d.text((x + 8 + bx + 8, y + 92), lead["place"], font=font(SANS_B, 10),
               fill=GREY)
        yy = para(d, (x + 8, y + 114), lead["head"], font(SANS_B, 15), lw - 16,
                  INK, spacing=2, max_lines=2)
        para(d, (x + 8, yy + 2), lead["body"], font(SANS, 11), lw - 16, INK,
             spacing=2, max_lines=3)

    # ---- mid grid ----
    y = section_head(d, y + lh + 8, "MORE OF THE DAY")
    cols = 6
    mw = (W - 32 - (cols - 1) * 8) // cols
    mh = 104
    for idx, (place, head, body, scene, bd) in enumerate(MIDS):
        r, c = divmod(idx, cols)
        x = 16 + c * (mw + 8)
        yy = y + r * (mh + 8)
        d.rectangle([x, yy, x + mw, yy + mh], fill=WHITE, outline=RULE, width=1)
        draw_scene(d, scene, (x + 1, yy + 1, x + mw - 1, yy + 28))
        bw2 = badge(d, x + 6, yy + 32, bd, TEAL if bd == "REPORTED" else RED)
        d.text((x + 6 + bw2 + 5, yy + 34), place, font=font(SANS_B, 8), fill=GREY)
        para(d, (x + 6, yy + 54), head, font(SANS_B, 11), mw - 12, INK,
             spacing=1, max_lines=2)
        para(d, (x + 6, yy + 80), body, font(SANS, 9), mw - 12, INK,
             spacing=1, max_lines=2)
    y = y + 2 * (mh + 8)

    # ---- UTC timeline strip ----
    tw = (W - 32) // 5
    for i, (when, what) in enumerate(TIMELINE):
        x = 16 + i * tw
        d.rectangle([x, y, x + tw - 4, y + 22],
                    fill=NAVY if i % 2 == 0 else NAVY_ALT)
        d.text((x + 6, y + 2), when, font=font(SANS_B, 9), fill=(232, 196, 90))
        d.text((x + 6, y + 12), what, font=font(SANS, 8), fill=WHITE)
    y = y + 28

    # ---- map ----
    y = section_head(d, y, "WHERE IT HAPPENED \u2014 13 PLACES, NUMBERED")
    draw_map(d, (16, y, 16 + 620, y + 96))
    lx = 16 + 620 + 12
    for j, line in enumerate(MAP_LEGEND):
        d.text((lx, y + j * 15), line, font=font(SANS, 11), fill=INK)
    y = y + 96 + 6

    # ---- also list ----
    y = section_head(d, y, "ALSO ON SATURDAY \u2014 15 MORE STORIES")
    col_w = (W - 32 - 16) // 2
    half = 8
    first_no = len(LEADS) + len(MIDS) + 1  # 16
    for i, (place, text) in enumerate(ALSO):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        x = 16 + col * (col_w + 16)
        yy = y + row * 12
        d.text((x, yy), f"{i + first_no}.", font=font(SANS_B, 10), fill=RED)
        d.text((x + 26, yy), f"{place} \u2014 {text}", font=font(SANS, 10), fill=INK)
    y = y + half * 12 + 4

    # ---- date check footer ----
    d.rectangle([0, H - 30, W, H], fill=NAVY)
    para(d, (16, H - 27), DATE_CHECK, font(SANS, 10), W - 32, (232, 196, 90),
         spacing=1, max_lines=2)

    os.makedirs(OUT, exist_ok=True)
    img.save(PATH, "PNG", optimize=True)
    print(f"wrote {PATH} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
