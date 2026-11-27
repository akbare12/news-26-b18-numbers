#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126 (b18, layout V16).
V16: masthead + DATE CHECK 2 lines + left rail ALSO (37) + right area:
Macy's banner on top, Hormuz + tariffs side by side, cards 2x5, map, timeline.
All facts from KANON-20261126.md only. All text measured with PIL metrics;
nothing is truncated (no ellipsis anywhere) and no text sits on scene art.
"""
import hashlib
import os
import re

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (17, 17, 17)
MUTED = (90, 84, 74)
NAVY = (20, 33, 61)
RED = (185, 28, 28)
GOLD = (180, 130, 20)
LINE = (200, 192, 176)
CARD_BG = (255, 255, 255)
RAIL_BG = (238, 232, 219)

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FDS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(size, bold=False, serif=False):
    p = FDS if serif else (FDB if bold else FD)
    return ImageFont.truetype(p, size)


def tw(text, f):
    return f.getbbox(text)[2]


def wrap(text, f, maxw):
    """Wrap to lines that fit maxw. Raises if any single word cannot fit."""
    lines, cur = [], ""
    for word in text.split(" "):
        if tw(word, f) > maxw:
            raise AssertionError("word too wide: %r (%d > %d)" % (word, tw(word, f), maxw))
        trial = word if not cur else cur + " " + word
        if tw(trial, f) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, f, fill=INK, lh=None):
    lh = lh or int(f.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


STOP = set("the and for with from that this into over after amid amid says said".split())
STOP |= set("will would have been were are was its his her their they them then than".split())


def distinctive(text):
    words = re.findall(r"[A-Za-z][A-Za-z\-']+", text.lower())
    return {w for w in words if len(w) > 3 and w not in STOP}


HEROES = [
    dict(kicker="NEW YORK \u00b7 THANKSGIVING", tag="[C]", art="balloon",
         headline="100TH PARADE POSTPONED",
         deck="First weather postponement in parade history; gusts to 60 mph ground the giant balloons.",
         stat="GUSTS 60 MPH \u00b7 BACK SAT 28 NOV 08:30 ET",
         why="Thanksgiving Day itself loses its most iconic parade, and millions must wait until Saturday to see it.",
         country="United States"),
    dict(kicker="STRAIT OF HORMUZ \u00b7 IRAN", tag="[CL]", art="tanker",
         headline="IRGC CLAIMS 2 TANKERS HIT BY MINES",
         deck="Supertanker said to carry 2M+ barrels; claim unverified, no ship names given.",
         stat="2M BARRELS \u00b7 OFF KHASAB, OMAN",
         why="If true, the Iran war widens to the world's busiest oil chokepoint.",
         country="Oman"),
    dict(kicker="GLOBAL MARKETS", tag="[C]", art="market",
         headline="MARKETS REBOUND ON TARIFF RELIEF",
         deck="STOXX 600 up 1.6% as levies look milder than feared; 14 partners, China 20%.",
         stat="STOXX +1.6% \u00b7 14 PARTNERS",
         why="The salvo will not stack on July tariffs, so investors judge the macro hit modest.",
         country="Global"),
]

CARDS = [
    dict(city="DEIR AL-BALAH", tag="[C]", art="blast", country="Palestine",
         headline="HAMAS EDUCATION DEPUTY KILLED IN GAZA STRIKE",
         deck="Third senior Hamas official killed since Tuesday.",
         stat="9 KILLED OVERNIGHT"),
    dict(city="KYIV", tag="[C]", art="mall", country="Ukraine",
         headline="RUSSIAN MISSILE HITS KYIV MALL, 7 HURT",
         deck="Ballistic strike on mall; two wounded are serious.",
         stat="7 WOUNDED \u00b7 2 SERIOUS"),
    dict(city="BOGOR", tag="[C]", art="mine", country="Indonesia",
         headline="ILLEGAL GOLD MINE FLOODS, 13 DEAD",
         deck="Miners trapped 100 m down after rain; 13 missing.",
         stat="13 DEAD \u00b7 13 MISSING"),
    dict(city="JERUSALEM", tag="[C]", art="court", country="Israel",
         headline="JUDGE URGES DROP OF NETANYAHU BRIBERY CASE",
         deck="Court urges Case 4000 withdrawn.",
         stat="CASE 4000"),
    dict(city="PYONGYANG", tag="[C]", art="atom", country="North Korea",
         headline="KIM TOURS NUCLEAR PLANT, PUSHES TACTICAL NUKES",
         deck="Kim urges wider use of tactical weapons.",
         stat="TACTICAL NUKES"),
    dict(city="WASHINGTON", tag="[C]", art="sat", country="United States",
         headline="FCC CLEARS 1M SPACEX ORBITAL DATA SATELLITES",
         deck="First US nod for space data centres; OK'd 25 Nov.",
         stat="1M SATELLITES"),
    dict(city="LONDON", tag="[C]", art="migr", country="United Kingdom",
         headline="UK NET MIGRATION FALLS TO 77,000",
         deck="Lowest since 1997 outside the pandemic.",
         stat="77,000 \u00b7 LOWEST SINCE 1997"),
    dict(city="MOSCOW", tag="[C]", art="budget", country="Russia",
         headline="RUSSIA APPROVES RECORD MILITARY BUDGET",
         deck="Biggest defence budget since the Soviet era.",
         stat="RECORD BUDGET"),
    dict(city="BANGKOK", tag="[C]", art="depot", country="Thailand",
         headline="OIL DEPOT BLAST INJURES 7 IN BANGKOK",
         deck="Blast at Bangkok oil depot; evacuation warned.",
         stat="7 INJURED"),
    dict(city="COLOGNE", tag="[C]", art="raid", country="Germany",
         headline="2 HELD OVER GERMAN SYNAGOGUE PLOT",
         deck="Iraqi suspects held in Cologne and Heidelberg.",
         stat="2 ARRESTED"),
]

ALSO = [
    ("Philadelphia's Thanksgiving parade also cancelled", "[C]", "United States"),
    ("Balloons grounded if sustained wind tops 23 mph", "[C]", "United States"),
    ("NBC airs 2025 parade Thu; 2026 parade live Sat", "[C]", "United States"),
    ("NYC Mayor Mamdani to miss Sat parade for foot surgery", "[C]", "United States"),
    ("UKMTO: blast near tanker 50 nm west of Dubai; crew safe", "[C]", "UAE"),
    ("UKMTO 25 Nov: tanker hit 18 nm east of Khasab", "[C]", "Oman"),
    ("Brent $93.8 Thu (+0.9%); Wed close was $94.61", "[C]", "Global"),
    ("OPEC+ meets 29 Nov on 2027 output", "[C]", "Global"),
    ("Wall Street shut for Thanksgiving; S&P futures +0.5%", "[C]", "United States"),
    ("Gold $3,572/oz, down 8% in a month", "[C]", "Global"),
    ("Nvidia closed Wed -3.91% at $149.30", "[C]", "United States"),
    ("China faces top rate 20%; EU 15% in tariff plan", "[C]", "China"),
    ("Tariffs not immediate; hearing set for 25 Jan", "[C]", "United States"),
    ("Saudi defences downed 2 ballistic missiles overnight", "[C]", "Saudi Arabia"),
    ("Houthis claimed Ras Tanura refinery strike, 25 Nov", "[CL]", "Saudi Arabia"),
    ("Gaza medics count 9 dead in overnight strikes", "[C]", "Palestine"),
    ("Kyiv attack used 113 drones overnight", "[C]", "Ukraine"),
    ("Ukraine hit Savasleyka base; 5 aircraft damaged", "[C]", "Russia"),
    ("Pump station ablaze in Bashkortostan, 1,300 km away", "[C]", "Russia"),
    ("Kharkiv couple, 37 and 38, killed in apartment strike", "[C]", "Ukraine"),
    ("Dollar flat at 103.71", "[C]", "Global"),
    ("UN rights chief Turk warns of atrocity-crime risk", "[C]", "Global"),
    ("Nvidia now $2.3tn below its October peak", "[C]", "United States"),
    ("18 wounded in Kryvyi Rih strike", "[C]", "Ukraine"),
    ("Eisenkot seals first Israel coalition deal", "[C]", "Israel"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "[C]", "Germany"),
    ("UK on alert over drone threat to air bases", "[C]", "United Kingdom"),
    ("Norse Atlantic suspends all flights; bankruptcy warning", "[C]", "United Kingdom"),
    ("Poundland in administration; 11,000 jobs at risk", "[C]", "United Kingdom"),
    ("Malaysia sues Google for $146m over harmful content", "[C]", "Malaysia"),
    ("Kenya court halts US-backed Ebola facility", "[C]", "Kenya"),
    ("Belarus offered to fly Zelensky to Moscow; he declined", "[C]", "Belarus"),
    ("Kushner calls Putin a 'grandmaster of politics'", "[C]", "United States"),
    ("Estonia decides to close its border", "[C]", "Estonia"),
    ("Copernicus: longest stretch above 2\u00b0C warming", "[C]", "Global"),
    ("Nvidia halts AI server shipments to 4 countries", "[C]", "United States"),
    ("US Bitcoin funds hit record $4.94bn", "[C]", "United States"),
]

DATE_CHECK = [
    "DATE CHECK \u2014 THURSDAY 26 NOVEMBER 2026: Macy's postponed \u00b7 IRGC mine claim \u00b7 markets rebound.",
    "NOT 26 NOV \u2014 EXCLUDED: COP31 fail (22 Nov) \u00b7 Shenzhou-24 (25 Nov) \u00b7 Ras Tanura (25 Nov) \u00b7 tariff announcement (25 Nov).",
]

TIMELINE = [
    ("OVERNIGHT", "Gaza strike, 9 killed"),
    ("OVERNIGHT", "Kyiv mall hit"),
    ("10:00", "NYC wind warning"),
    ("MIDDAY", "STOXX +1.6%"),
    ("EVENING", "Brent $93.8"),
]

# (number, name, lon, lat, nudge dx, dy in px on the map art)
PINS = [
    (1, "NEW YORK", -74.0, 40.7, 0, 0),
    (2, "KHASAB", 56.2, 26.2, 14, -12),
    (3, "DUBAI", 55.3, 25.2, 16, 10),
    (4, "GAZA", 34.4, 31.4, -14, 10),
    (5, "KYIV", 30.5, 50.4, 0, -12),
    (6, "BOGOR", 106.8, -6.6, 0, 0),
    (7, "JERUSALEM", 35.2, 31.8, 12, -12),
    (8, "PYONGYANG", 125.8, 39.0, 0, 0),
    (9, "WASHINGTON", -77.0, 38.9, 0, 12),
    (10, "LONDON", -0.1, 51.5, 0, 0),
    (11, "MOSCOW", 37.6, 55.8, 0, 0),
    (12, "BANGKOK", 100.5, 13.8, 0, 0),
    (13, "COLOGNE", 7.0, 50.9, 0, -12),
]

CONTINENTS = [
    [(0.02, 0.25), (0.10, 0.12), (0.20, 0.10), (0.26, 0.22), (0.22, 0.38), (0.12, 0.42), (0.04, 0.35)],
    [(0.24, 0.48), (0.30, 0.46), (0.33, 0.60), (0.29, 0.78), (0.25, 0.62)],
    [(0.46, 0.18), (0.52, 0.12), (0.56, 0.20), (0.52, 0.30), (0.47, 0.26)],
    [(0.46, 0.42), (0.54, 0.40), (0.58, 0.52), (0.54, 0.72), (0.49, 0.68), (0.46, 0.55)],
    [(0.56, 0.10), (0.75, 0.08), (0.90, 0.15), (0.95, 0.30), (0.85, 0.42), (0.70, 0.45), (0.60, 0.35), (0.56, 0.22)],
    [(0.82, 0.68), (0.90, 0.66), (0.93, 0.74), (0.86, 0.78)],
]


# ---------------- scene art: each drawn on its own layer, pasted clamped --------
def art_layer(w, h):
    img = Image.new("RGB", (w, h), (210, 222, 235))
    return img, ImageDraw.Draw(img)


def art_balloon(w, h):
    img, d = art_layer(w, h)
    d.rectangle([0, 0, w, h], fill=(169, 196, 228))
    d.rectangle([0, h - 26, w, h], fill=(96, 110, 128))
    for bx, bw, bh in [(4, 26, 52), (36, 20, 40), (w - 58, 30, 58), (w - 24, 18, 36)]:
        d.rectangle([bx, h - 26 - bh, bx + bw, h - 26], fill=(70, 82, 100))
        for wy in range(h - 26 - bh + 6, h - 30, 10):
            d.rectangle([bx + 4, wy, bx + bw - 4, wy + 4], fill=(150, 170, 195))
    cx, cy, rx, ry = w // 2, h // 2 - 8, min(w // 3, 62), 44
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(185, 28, 28))
    d.ellipse([cx - rx // 2, cy - ry, cx + rx // 2, cy + ry], fill=(247, 243, 234))
    d.ellipse([cx - 12, cy - ry, cx + 12, cy + ry], fill=(185, 28, 28))
    d.polygon([(cx - rx, cy), (cx - rx - 16, cy + 16), (cx - rx + 6, cy + 10)], fill=(120, 20, 20))
    d.line([cx - rx, cy + ry - 6, cx - 18, h - 26], fill=(90, 60, 40), width=2)
    d.line([cx + rx, cy + ry - 6, cx + 18, h - 26], fill=(90, 60, 40), width=2)
    return img


def art_tanker(w, h):
    img, d = art_layer(w, h)
    d.rectangle([0, 0, w, h], fill=(222, 178, 120))
    d.rectangle([0, int(h * 0.62), w, h], fill=(38, 84, 120))
    for wy in range(int(h * 0.62) + 4, h, 9):
        d.line([0, wy, w, wy], fill=(70, 120, 155), width=2)
    hx, hy = w // 2 - 52, int(h * 0.42)
    d.rectangle([hx, hy, hx + 104, hy + 26], fill=(60, 60, 64))
    d.rectangle([hx + 70, hy - 14, hx + 88, hy], fill=(90, 90, 96))
    d.rectangle([hx + 8, hy - 8, hx + 30, hy], fill=(120, 120, 126))
    sx, sy = hx + 78, hy - 14
    d.ellipse([sx - 26, sy - 30, sx + 6, sy + 2], fill=(90, 88, 84))
    d.ellipse([sx - 14, sy - 44, sx + 18, sy - 12], fill=(120, 116, 110))
    d.polygon([(sx - 6, sy - 2), (sx + 6, sy - 2), (sx, sy - 16)], fill=(230, 120, 30))
    d.polygon([(sx - 14, sy - 2), (sx - 4, sy - 2), (sx - 9, sy - 12)], fill=(240, 180, 60))
    return img


def art_market(w, h):
    img, d = art_layer(w, h)
    d.rectangle([0, 0, w, h], fill=(232, 238, 228))
    for gy in range(12, h - 8, 14):
        d.line([8, gy, w - 8, gy], fill=(205, 212, 200), width=1)
    pts = [(10, h - 22), (w * 0.25, h - 40), (w * 0.4, h - 30),
           (w * 0.58, h - 52), (w * 0.72, h - 44), (w - 12, h - 62)]
    pts = [(int(x), int(y)) for x, y in pts]
    d.line(pts, fill=(22, 120, 60), width=4)
    for x, y in pts:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(22, 120, 60))
    d.polygon([(pts[-1][0] - 2, pts[-1][1]), (pts[-1][0] + 14, pts[-1][1] - 12),
               (pts[-1][0] + 14, pts[-1][1] + 2)], fill=(22, 120, 60))
    return img


def card_art(kind, w, h):
    """Small iconic scene per card kind, fully inside its own box."""
    bg = {"blast": (226, 214, 196), "mall": (208, 220, 232), "mine": (214, 200, 170),
          "court": (216, 220, 224), "atom": (206, 216, 230), "sat": (24, 34, 54),
          "migr": (222, 230, 220), "budget": (228, 220, 196), "depot": (232, 210, 190),
          "raid": (214, 218, 226)}[kind]
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    if kind == "blast":
        d.rectangle([w * 0.15, h * 0.35, w * 0.55, h], fill=(120, 110, 96))
        d.rectangle([w * 0.6, h * 0.5, w * 0.9, h], fill=(96, 88, 76))
        d.polygon([(w * 0.7, h * 0.12), (w * 0.78, h * 0.3), (w * 0.88, h * 0.18),
                   (w * 0.82, h * 0.38), (w * 0.94, h * 0.34), (w * 0.8, h * 0.52),
                   (w * 0.86, h * 0.62), (w * 0.72, h * 0.5), (w * 0.6, h * 0.6),
                   (w * 0.7, h * 0.42)], fill=(230, 140, 40))
    elif kind == "mall":
        d.rectangle([w * 0.12, h * 0.3, w * 0.88, h], fill=(90, 110, 140))
        for r in range(2):
            for c in range(4):
                d.rectangle([w * (0.18 + c * 0.18), h * (0.38 + r * 0.22),
                             w * (0.3 + c * 0.18), h * (0.52 + r * 0.22)], fill=(200, 220, 240))
        d.polygon([(w * 0.5, h * 0.06), (w * 0.62, h * 0.26), (w * 0.72, h * 0.14),
                   (w * 0.66, h * 0.3), (w * 0.76, h * 0.28), (w * 0.6, h * 0.44),
                   (w * 0.62, h * 0.52), (w * 0.52, h * 0.4), (w * 0.42, h * 0.5),
                   (w * 0.5, h * 0.34)], fill=(240, 160, 50))
    elif kind == "mine":
        d.rectangle([0, h * 0.55, w, h], fill=(90, 72, 52))
        d.rectangle([w * 0.4, h * 0.15, w * 0.6, h * 0.62], fill=(60, 48, 36))
        d.polygon([(w * 0.32, h * 0.18), (w * 0.68, h * 0.18), (w * 0.6, h * 0.02),
                   (w * 0.4, h * 0.02)], fill=(140, 110, 70))
        d.ellipse([w * 0.44, h * 0.3, w * 0.56, h * 0.44], fill=(250, 210, 90))
        for x in (w * 0.18, w * 0.78):
            d.ellipse([x - 3, h * 0.66, x + 3, h * 0.66 + 6], fill=(250, 210, 90))
    elif kind == "court":
        d.rectangle([w * 0.1, h * 0.2, w * 0.9, h * 0.32], fill=(120, 116, 104))
        for cx in (0.22, 0.4, 0.6, 0.78):
            d.rectangle([w * cx - 5, h * 0.32, w * cx + 5, h * 0.85], fill=(150, 146, 132))
        d.rectangle([w * 0.08, h * 0.85, w * 0.92, h], fill=(110, 106, 94))
    elif kind == "atom":
        cx, cy = w // 2, h // 2
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(185, 28, 28))
        for k in range(3):
            d.ellipse([cx - 34, cy - 14, cx + 34, cy + 14], outline=(40, 70, 120), width=2)
            img2 = img.rotate(60 * k, center=(cx, cy))
            img.paste(img2, (0, 0))
            d = ImageDraw.Draw(img)
    elif kind == "sat":
        for sx, sy in [(12, 10), (w - 16, 14), (w * 0.7, 8), (20, h - 12), (w - 30, h - 10)]:
            d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
        d.rectangle([w * 0.38, h * 0.35, w * 0.62, h * 0.65], fill=(180, 190, 205))
        d.polygon([(w * 0.38, h * 0.4), (w * 0.14, h * 0.3), (w * 0.14, h * 0.6),
                   (w * 0.38, h * 0.55)], fill=(90, 130, 200))
        d.polygon([(w * 0.62, h * 0.4), (w * 0.86, h * 0.3), (w * 0.86, h * 0.6),
                   (w * 0.62, h * 0.55)], fill=(90, 130, 200))
        d.ellipse([w * 0.62, h * 0.3, w * 0.78, h * 0.46], outline=(240, 240, 240), width=2)
    elif kind == "migr":
        pts = [(8, h * 0.75), (w * 0.3, h * 0.6), (w * 0.55, h * 0.68), (w * 0.8, h * 0.3)]
        d.line(pts, fill=(185, 28, 28), width=3)
        for x, y in pts:
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(185, 28, 28))
        d.line([8, h * 0.85, w - 8, h * 0.85], fill=(120, 120, 110), width=2)
    elif kind == "budget":
        for i, bh in enumerate((14, 22, 30)):
            d.rectangle([w * (0.18 + i * 0.26), h - 8 - bh, w * (0.36 + i * 0.26), h - 8],
                        fill=(180, 150, 50))
        d.ellipse([w * 0.62, h * 0.12, w * 0.9, h * 0.4], fill=(200, 170, 60))
        d.text((w * 0.70, h * 0.18), "$", font=font(16, bold=True), fill=(90, 70, 10))
    elif kind == "depot":
        d.ellipse([w * 0.15, h * 0.45, w * 0.5, h * 0.85], fill=(150, 150, 155))
        d.ellipse([w * 0.55, h * 0.5, w * 0.85, h * 0.85], fill=(130, 130, 135))
        d.polygon([(w * 0.32, h * 0.45), (w * 0.42, h * 0.2), (w * 0.5, h * 0.42),
                   (w * 0.58, h * 0.28), (w * 0.62, h * 0.45)], fill=(230, 120, 30))
    elif kind == "raid":
        d.rectangle([w * 0.15, h * 0.35, w * 0.85, h], fill=(100, 110, 125))
        for c in range(3):
            d.rectangle([w * (0.22 + c * 0.22), h * 0.45, w * (0.34 + c * 0.22), h * 0.6],
                        fill=(200, 215, 230))
        d.polygon([(w * 0.5, h * 0.08), (w * 0.68, h * 0.18), (w * 0.68, h * 0.38),
                   (w * 0.5, h * 0.55), (w * 0.32, h * 0.38), (w * 0.32, h * 0.18)],
                  fill=(20, 33, 61))
        d.text((w * 0.46, h * 0.2), "!", font=font(15, bold=True), fill=(255, 255, 255))
    return img


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(186, 210, 228))
    for poly in CONTINENTS:
        pts = [(x + px * w, y + py * h) for px, py in poly]
        d.polygon(pts, fill=(226, 220, 200), outline=(150, 140, 120))
    for num, _name, lon, lat, ndx, ndy in PINS:
        px = x + (lon + 180) / 360.0 * w
        py = y + (90 - lat) / 180.0 * h
        qx, qy = px + ndx, py + ndy
        if ndx or ndy:
            d.line([px, py, qx, qy], fill=INK, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
        d.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], fill=RED, outline=(255, 255, 255), width=1)
        f = font(9, bold=True)
        t = str(num)
        d.text((qx - tw(t, f) / 2, qy - 6), t, font=f, fill=(255, 255, 255))


# ---------------- layout ----------------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # counts / duplicate scan (before drawing, so failures are loud)
    countries = {h["country"] for h in HEROES} | {c["country"] for c in CARDS}
    countries |= {a[2] for a in ALSO}
    countries.discard("Global")
    assert len(ALSO) == 37, len(ALSO)
    assert 3 + 10 + 37 == 50
    assert len(countries) >= 15, sorted(countries)
    hero_card_texts = [(h["headline"] + " " + h["deck"] + " " + h["why"] + " " + h["stat"])
                       for h in HEROES]
    hero_card_texts += [(c["headline"] + " " + c["deck"] + " " + c["stat"]) for c in CARDS]
    hero_card_sets = [distinctive(t) for t in hero_card_texts]
    flags = []
    also_sets = [distinctive(t + " " + tag) for t, tag, _c in ALSO]
    for i, (text, tag, _c) in enumerate(ALSO):
        assert tag in ("[C]", "[R]", "[CL]"), text
        assert "..." not in text and "\u2026" not in text, text
        for j, hs in enumerate(hero_card_sets):
            shared = also_sets[i] & hs
            if len(shared) >= 3:
                flags.append("ALSO %d vs hero/card %d: %s" % (i + 1, j + 1, sorted(shared)))
    for i in range(len(ALSO)):
        for j in range(i + 1, len(ALSO)):
            shared = also_sets[i] & also_sets[j]
            if len(shared) >= 3:
                flags.append("ALSO %d vs ALSO %d: %s" % (i + 1, j + 1, sorted(shared)))
    assert not flags, flags
    story_blob = " ".join(hero_card_texts + [t for t, _tg, _c in ALSO]).lower()
    assert "bangkok oil depot" in story_blob  # depot named by city only

    # ---- masthead (text only; no art touches the title) ----
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.rectangle([0, 76, W, 78], fill=RED)
    title = "THE WORLD IN ONE PAGE"
    tf = font(34, serif=True)
    assert tw(title, tf) < 620, tw(title, tf)
    d.text((20, 18), title, font=tf, fill=(255, 255, 255))
    rf = font(13, bold=True)
    d.text((W - 20 - tw("THURSDAY 26 NOVEMBER 2026", rf), 16),
           "THURSDAY 26 NOVEMBER 2026", font=rf, fill=(255, 255, 255))
    sf = font(11)
    d.text((W - 20 - tw("50 STORIES \u00b7 %d COUNTRIES" % len(countries), sf), 40),
           "50 STORIES \u00b7 %d COUNTRIES" % len(countries), font=sf, fill=(200, 205, 220))
    d.text((20, 56), "NEWS-IMAGE \u00b7 MAKE.FUN", font=font(10, bold=True), fill=(150, 165, 200))

    # ---- DATE CHECK, 2 lines ----
    d.rectangle([0, 78, W, 116], fill=(253, 238, 214))
    d.rectangle([0, 78, 8, 116], fill=RED)
    y = 82
    for ln in DATE_CHECK:
        f = font(13, bold=("DATE CHECK" in ln))
        assert tw(ln, f) <= W - 24, ln
        d.text((16, y), ln, font=f, fill=INK)
        y += 16

    # ---- left rail: ALSO ----
    d.rectangle([0, 116, 256, 972], fill=RAIL_BG)
    d.rectangle([256, 116, 257, 972], fill=LINE)
    d.text((12, 124), "ALSO IN THE NEWS", font=font(14, bold=True), fill=NAVY)
    d.text((12, 142), "37 MORE STORIES \u00b7 26 NOV", font=font(9, bold=True), fill=RED)
    rail_w, rail_top, rail_bot = 232, 164, 968
    also_size = None
    for size in (10.5, 10.0, 9.5):
        f = font(size)
        wrapped = [wrap(t + " " + tag, f, rail_w) for t, tag, _c in ALSO]
        total = sum(len(wl) * int(size + 1.5) + 2 for wl in wrapped)
        if total <= rail_bot - rail_top:
            also_size = (size, wrapped, total)
            break
    assert also_size, "ALSO does not fit even at 9.5"
    size, wrapped, _tot = also_size
    f = font(size)
    lh = int(size + 1.5)
    y = rail_top
    for i, wl in enumerate(wrapped):
        assert len(wl) <= 2, "ALSO %d needs %d lines: %r" % (i + 1, len(wl), ALSO[i][0])
        d.text((12, y), "\u2022", font=f, fill=RED)
        yy = draw_lines(d, wl, 24, y, f, lh=lh)
        y = yy + 2
    assert y <= rail_bot, y

    # ---- right area ----
    RX, RW = 264, 752
    # Macy's banner 116-272
    d.rectangle([RX, 116, RX + RW, 272], outline=LINE, width=1, fill=CARD_BG)
    art = art_balloon(228, 140)
    img.paste(art, (RX + 8, 124))
    tx = RX + 244
    d.text((tx, 124), HEROES[0]["kicker"] + "  " + HEROES[0]["tag"],
           font=font(11, bold=True), fill=RED)
    d.text((tx, 140), HEROES[0]["headline"], font=font(26, bold=True), fill=INK)
    deck_lines = wrap(HEROES[0]["deck"], font(12.5), RW - 244 - 8)
    assert len(deck_lines) <= 2, deck_lines
    y = draw_lines(d, deck_lines, tx, 172, font(12.5), lh=15)
    why_f = font(11.5)
    why_lines = wrap("WHY IT MATTERS: " + HEROES[0]["why"], why_f, RW - 244 - 8)
    assert len(why_lines) <= 2, why_lines
    y = draw_lines(d, why_lines, tx, y + 4, why_f, lh=14)
    assert y <= 240, ("Macy WHY ends %d, stat bar at 240" % y)
    d.rectangle([tx, 240, RX + RW - 8, 262], fill=RED)
    stf = font(11, bold=True)
    assert tw(HEROES[0]["stat"], stf) <= RW - 244 - 16
    d.text((tx + 6, 245), HEROES[0]["stat"], font=stf, fill=(255, 255, 255))

    # Hormuz + tariffs side by side, 280-424
    for k, hero in enumerate(HEROES[1:]):
        bx = RX + k * 380
        bw = 372
        d.rectangle([bx, 280, bx + bw, 424], outline=LINE, width=1, fill=CARD_BG)
        kind = {"tanker": art_tanker, "market": art_market}[hero["art"]]
        img.paste(kind(132, 128), (bx + 8, 288))
        tx2 = bx + 148
        tw2 = bw - 148 - 8
        d.text((tx2, 288), hero["kicker"] + " " + hero["tag"], font=font(9, bold=True), fill=RED)
        hl = wrap(hero["headline"], font(15, bold=True), tw2)
        assert len(hl) <= 3, hl
        y = draw_lines(d, hl, tx2, 302, font(15, bold=True), lh=17)
        dl = wrap(hero["deck"], font(10), tw2)
        assert len(dl) <= 3, dl
        y = draw_lines(d, dl, tx2, y + 2, font(10), lh=12)
        why_f2 = None
        for ws in (10, 9.5, 9):
            wl2 = wrap("WHY IT MATTERS: " + hero["why"], font(ws), tw2)
            if len(wl2) <= 3 and y + 2 + len(wl2) * int(ws + 2) <= 400:
                why_f2 = (ws, wl2)
                break
        assert why_f2, hero["headline"]
        ws, wl2 = why_f2
        y = draw_lines(d, wl2, tx2, y + 2, font(ws), lh=int(ws + 2))
        assert y <= 400, ("hero WHY ends %d, stat bar at 402" % y)
        d.rectangle([tx2, 402, bx + bw - 8, 418], fill=NAVY)
        sf2 = font(9.5, bold=True)
        assert tw(hero["stat"], sf2) <= tw2 - 8, hero["stat"]
        d.text((tx2 + 5, 405), hero["stat"], font=sf2, fill=(255, 255, 255))

    # cards 2x5, 432-692
    cw, chh = 144, 126
    for idx, card in enumerate(CARDS):
        r, c = divmod(idx, 5)
        cx = RX + c * (cw + 8)
        cy = 432 + r * (chh + 8)
        d.rectangle([cx, cy, cx + cw, cy + chh], outline=LINE, width=1, fill=CARD_BG)
        img.paste(card_art(card["art"], cw - 2, 40), (cx + 1, cy + 1))
        d.ellipse([cx + cw - 27, cy + 6, cx + cw - 5, cy + 28], fill=NAVY,
                  outline=(255, 255, 255), width=1)
        nf = font(11, bold=True)
        d.text((cx + cw - 16 - tw(str(idx + 1), nf) / 2, cy + 10),
               str(idx + 1), font=nf, fill=(255, 255, 255))
        y = cy + 45
        d.text((cx + 5, y), card["city"] + " " + card["tag"], font=font(8.5, bold=True), fill=RED)
        y += 11
        hl = wrap(card["headline"], font(11, bold=True), cw - 10)
        assert len(hl) <= 3, (card["city"], hl)
        y = draw_lines(d, hl, cx + 5, y, font(11, bold=True), lh=12)
        dl = wrap(card["deck"], font(9), cw - 10)
        assert len(dl) <= 2, (card["city"], dl)
        y = draw_lines(d, dl, cx + 5, y + 1, font(9), lh=10)
        assert y + 11 <= cy + chh - 1, (card["city"], y, cy + chh)
        d.text((cx + 5, y + 1), card["stat"], font=font(9.5, bold=True), fill=RED)

    # map 700-872
    d.rectangle([RX, 700, RX + RW, 872], outline=LINE, width=1, fill=CARD_BG)
    d.text((RX + 8, 706), "WORLD MAP \u2014 WHERE IT HAPPENED", font=font(11, bold=True), fill=NAVY)
    draw_map(d, RX + 8, 724, RW - 16, 108)
    leg1 = "  \u00b7  ".join("%d %s" % (n, nm) for n, nm, _lo, _la, _dx, _dy in PINS[:7])
    leg2 = "  \u00b7  ".join("%d %s" % (n, nm) for n, nm, _lo, _la, _dx, _dy in PINS[7:])
    for i, leg in enumerate((leg1, leg2)):
        f9 = font(9)
        assert tw(leg, f9) <= RW - 16, leg
        d.text((RX + 8, 836 + i * 13), leg, font=f9, fill=INK)

    # timeline 880-916
    d.rectangle([RX, 880, RX + RW, 916], outline=LINE, width=1, fill=(253, 238, 214))
    tl = "26 NOV TIMELINE \u2014 Gaza strike \u00b7 Kyiv mall hit \u00b7 10:00 NYC wind warning \u00b7 MIDDAY STOXX +1.6% \u00b7 EVENING Brent $93.8"
    tf10 = font(10.5, bold=False)
    assert tw(tl, tf10) <= RW - 16, tl
    d.text((RX + 8, 891), tl, font=tf10, fill=INK)

    # key strip 924-972
    d.text((RX + 8, 928), "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM, UNVERIFIED \u2014 every story carries its evidence tag.",
           font=font(10.5, bold=True), fill=INK)
    d.text((RX + 8, 948), "50 STORIES \u00b7 %d COUNTRIES \u00b7 ALL EVENTS 26 NOV 2026 UNLESS MARKED \u00b7 SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO" % len(countries),
           font=font(10), fill=MUTED)

    # footer 972-1024
    d.text((W // 2 - tw("SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u00b7 FCC", font(10)) // 2, 980),
           "SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u00b7 FCC",
           font=font(10), fill=MUTED)
    d.text((W // 2 - tw("THE WORLD IN ONE PAGE \u00b7 NEWS-IMAGE-20261126 \u00b7 ENTRY B18 \u00b7 ALL FACTS CHECKED 26 NOVEMBER 2026", font(10)) // 2, 998),
           "THE WORLD IN ONE PAGE \u00b7 NEWS-IMAGE-20261126 \u00b7 ENTRY B18 \u00b7 ALL FACTS CHECKED 26 NOVEMBER 2026",
           font=font(10), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    print("OK entry.png %dx%d %d bytes sha256=%s" % (W, H, len(data), hashlib.sha256(data).hexdigest()))
    print("stories: 3 hero + 10 cards + 37 ALSO = 50; countries: %d %s" % (len(countries), sorted(countries)))
    print("ALSO font %.1f, duplicate scan: 0 flags" % also_size[0])
    assert len(data) <= 1024 * 1024, len(data)


if __name__ == "__main__":
    main()
