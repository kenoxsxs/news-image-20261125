#!/usr/bin/env python3
"""draw.py — renders entry.png for news-image-20261125 (Wed 25 Nov 2026).
Draws OFFLINE at 3x (3072x3072) with PIL + Liberation fonts, downsamples to 1024x1024.
Written from scratch in this session for the locked 40-story list (daftar-40-cerita.md).
Layout: compact masthead + region chips, UTC strip, 3 big + 10 medium cards,
23 list lines in 3 columns, map + fields legend, DATE CHECK, footer.
Numbering is SINGLE and sequential: cards 1-13, list 14-36. No number is reused.
HARD RULE (judge-penalty addendum): NO text below 11px anywhere; if content
does not fit, cut/shorten text, never shrink the font.
Output goes to MAKEFUN_OUTPUT_DIR when set (grader), else the current directory.
"""
import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

S = 3
W, H = 1024, 1024
CW, CH = W * S, H * S

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size * S)))


INK = (17, 24, 39)
MUTED = (75, 85, 99)
LINE = (209, 213, 219)
PAPER = (255, 255, 255)
BAND_BG = (243, 244, 246)
REGION = {
    "Europe": (30, 64, 175),
    "North America": (153, 27, 27),
    "Latin America": (180, 120, 10),
    "Africa": (107, 33, 168),
    "East Asia": (22, 101, 52),
    "Southeast Asia": (22, 101, 52),
    "Middle East": (146, 64, 14),
    "Oceania": (8, 145, 178),
    "South Asia": (190, 24, 93),
    "Global": (71, 85, 105),
}
BADGE_BG = {
    "OFFICIAL": (22, 101, 52),
    "CONFIRMED": (30, 64, 175),
    "REPORTED": (146, 64, 14),
    "CLAIM": (153, 27, 27),
}

N_STORIES = 40
REGION_COUNTS = [("North America", 11), ("Europe", 9), ("Middle East", 5),
                 ("Africa", 5), ("Oceania", 2), ("East Asia", 2),
                 ("South Asia", 2), ("Southeast Asia", 2),
                 ("Latin America", 1), ("Global", 1)]
FIELD_COUNTS = [("War & conflict", 6), ("Economy", 4), ("Technology", 4),
                ("Markets", 3), ("Energy & business", 3),
                ("Weather & disaster", 3), ("Crime", 3),
                ("Politics", 2), ("Diplomacy & security", 2),
                ("Space & science", 2), ("Culture", 2), ("Health", 2),
                ("Society & rights", 2), ("Labour", 1), ("Sport", 1)]

BIG = [
    dict(n=1, region="North America", field="Economy", time="25 Nov",
         src="Reuters, CNN", badge="OFFICIAL", banner="14 PARTNERS", icon="scale",
         head="US hits 14 trade partners with new tariffs",
         body="Headline rates 20\u201340%, capped at 10\u201320% by deals; China 20%, "
              "rising to 40% if the truce fails on 10 Jan. India 17%. USTR Greer "
              "announced it in Washington."),
    dict(n=2, region="Middle East", field="War & conflict", time="08:00 UTC",
         src="Reuters", badge="CLAIM", banner="GULF", icon="ship",
         metric="BRENT $93.60", metric_size=15,
         head="Tanker mined in Hormuz; refinery attack claimed",
         body="IRGC: 2 tankers hit by a mine in Hormuz. Houthis claim a strike on "
              "Ras Tanura (550,000 bpd); satellite images show smoke. "
              "Brent $93.60, +2.41%."),
    dict(n=3, region="North America", field="Markets", time="21:00 UTC",
         src="AP, Reuters", badge="REPORTED", banner="S&P -0.25%", icon="chartdown",
         metric="NVDA -3.9%", metric_size=11,
         head="Wall Street slides; Nvidia on downgrade watch",
         body="S&P -0.25%, Nasdaq -0.62%, Dow +0.33% at the close; Nvidia -3.9%. "
              "S&P put Nvidia's AA rating on CreditWatch Negative; VP Vance: "
              "Huang \u2018needs no pardon\u2019."),
]

MEDIUM = [
    dict(n=4, region="East Asia", field="Space & science", time="00:18 UTC",
         src="NASA Spaceflight", badge="OFFICIAL", banner="SHENZHOU-24", icon="rocket",
         head="First Pakistani reaches orbit",
         body="Shenzhou-24 launched 00:18 UTC; docked 03:56 UTC."),
    dict(n=5, region="Middle East", field="War & conflict", time="13:51 UTC",
         src="Reuters, UN News", badge="CONFIRMED", banner="GAZA", icon="blast",
         head="Hamas colonel killed; UN warns",
         body="Abuelouf and family killed in Shati; UN warns of atrocities."),
    dict(n=6, region="North America", field="Space & science", time="20:17 UTC",
         src="Reuters, Gizmodo", badge="REPORTED", banner="1,000,000", icon="sat",
         head="SpaceX cleared for 1m satellites",
         body="AI data centres in orbit; ~17,000 satellites now."),
    dict(n=7, region="North America", field="Culture", time="25 Nov",
         src="Reuters, AP", badge="REPORTED", banner="PARADE OFF", icon="cloud",
         head="Storm postpones Macy\u2019s 100th parade",
         body="Nor\u2019easter, gusts 50\u201360 mph; parade to Sat 28 Nov."),
    dict(n=8, region="North America", field="Economy", time="25 Nov",
         src="Reuters, WSJ", badge="OFFICIAL", banner="GDP 4.3%", icon="chart",
         head="US economy grew 4.3%, fastest in 3 years",
         body="PCE inflation 3.8% in Oct; core PCE 3.3%."),
    dict(n=9, region="Europe", field="Crime", time="25 Nov",
         src="AP, Fox News", badge="OFFICIAL", banner="CHARGED", icon="gavel",
         head="Two charged over break-in at royal home",
         body="Doku, Ndoci in court; watch, 6 cufflink pairs taken."),
    dict(n=10, region="Oceania", field="Diplomacy & security", time="06:29 UTC",
         src="AP", badge="OFFICIAL", banner="NO BASES", icon="flag",
         head="Solomons sign pact: no foreign bases",
         body="Australia \u2018primary security partner\u2019; A$740m/10 years."),
    dict(n=11, region="Europe", field="Culture", time="25 Nov",
         src="Reuters, CNN", badge="OFFICIAL", banner="DURAN DURAN", icon="note",
         head="Duran Duran guitarist Andy Taylor dies",
         body="Announced Wed; died Mon, aged 65, prostate cancer."),
    dict(n=12, region="North America", field="Technology", time="21:33 UTC",
         src="BleepingComputer", badge="REPORTED", banner="1PASSWORD", icon="lock",
         head="1Password discloses data breach",
         body="Employee GitHub account hacked 19 Nov; vaults untouched."),
    dict(n=13, region="Europe", field="Energy & business", time="16:00 UTC",
         src="Reuters, WSJ", badge="OFFICIAL", banner="$10BN SWAP", icon="gem",
         head="Boehly group agrees $10bn Lukoil swap",
         body="Share swap, no cash to Russia; EU escrow, 5-year block."),
]

# LIST: (n, place, region, sentence, src, time, tag) — tag: "" | "CLAIM" | "REPORTED"
# Numbers are sequential display numbers 14-36 (single numbering with the cards).
LIST = [
    (14, "Sudan", "Africa", "RSF drone kills 19", "Reuters", "25 Nov", "REPORTED"),
    (15, "Vatican", "Europe", "Pope: COP31 failure \u2018worrying\u2019", "Reuters", "10:41", ""),
    (16, "Bangladesh", "South Asia", "Wage up 36% to Tk17,000", "Reuters", "25 Nov", ""),
    (17, "Bitcoin", "Global", "Below $58,000", "CoinDesk", "17:38", "REPORTED"),
    (18, "Iowa", "North America", "9,500 lb lead azide detonated", "AP", "15:00", "REPORTED"),
    (19, "UK", "Europe", "Ofgem lifts price cap 26% to \u00a32,166", "Ofgem", "10:59", ""),
    (20, "EU", "Europe", "EU proposes \u20ac50bn Quantum Act", "Reuters", "11:00", ""),
    (21, "ECB", "Europe", "Delays raising banks\u2019 reserves to 2%", "Handelsblatt", "25 Nov", ""),
    (22, "Malaysia", "Southeast Asia", "MAS orders 10 Boeing 787-10s", "Boeing", "05:48", ""),
    (23, "Flipkart", "South Asia", "CEO Krishnamurthy steps down", "Reuters", "12:44", ""),
    (24, "Yemen", "Middle East", "Saudi-led coalition strikes Hodeidah", "SPA", "25 Nov", ""),
    (25, "Spain", "Europe", "Abrego Garcia lands in Spain", "Reuters", "09:19", ""),
    (26, "US", "North America", "CDC: 9 measles deaths, 6,039 cases", "Reuters", "25 Nov", ""),
    (27, "Hong Kong", "East Asia", "1 year since Wang Fuk Court fire", "Reuters", "25 Nov", ""),
    (28, "Washington", "North America", "FCC review of ABC licences blocked", "Reuters", "25 Nov", ""),
    (29, "Myanmar", "Southeast Asia", "Prosthetic-leg rebel vows to fight", "Reuters", "01:02", ""),
    (30, "Australia", "Oceania", "Duty of Care Act passed", "Reuters", "25 Nov", ""),
    (31, "Zambia", "Africa", "First generic lenacapavir arrives", "Global Fund", "25 Nov", ""),
    (32, "Egypt", "Africa", "Fuel tanker fire kills 31, injures 17", "Reuters", "25 Nov", ""),
    (33, "Peru", "Latin America", "Cybersecurity strategy approved", "Telecompaper", "09:53", ""),
    (34, "Europe", "Europe", "Arsenal 3-0 Bayern, PSG 5-3 Spurs", "UEFA.com", "25 Nov", ""),
    (35, "Nigeria", "Africa", "1.4t meth seized, $227m", "Reuters", "25 Nov", "REPORTED"),
    (36, "Kenya", "Africa", "Shakahola cult leader convicted", "Reuters", "25 Nov", ""),
]

UTC_POINTS = [("00:18", "Shenzhou-24"), ("01:02", "Myanmar"),
              ("05:48", "MAS order"), ("06:29", "Solomons"),
              ("12:44", "Flipkart"), ("15:00", "Iowa blast"),
              ("21:00", "Wall St")]

LEFT_OUT = ("Huawei verdict (Mon 24) \u00b7 Odesa/Kyiv strikes (Mon 24) \u00b7 "
            "Katz chemical-weapons claim (Mon 24) \u00b7 Kim nuclear inspection "
            "(reported Thu 26) \u00b7 Turkey pardon story (2025 sources only) \u00b7 "
            "Ebola evacuation announced (Mon 24).")
BACKGROUND = "COP31 collapse (Sun 22); Huang\u2019s apology (Mon 24)."
NOT_YET = ("Macy\u2019s parade (Sat 28 Nov); tariff hearing (25 Jan).")

PINS = {1: (-77.0, 38.9), 2: (56.5, 26.5), 3: (-74.0, 40.7),
        4: (100.3, 40.9), 5: (34.5, 31.4), 6: (-77.0, 38.9),
        7: (-74.0, 40.7), 8: (-77.0, 38.9), 9: (0.55, 52.83),
        10: (149.1, -35.3), 11: (-0.1, 51.5), 12: (-79.4, 43.7),
        13: (27.5, 42.5)}
PIN_DXDY = {1: (-24, -14), 3: (24, -14), 6: (-24, 14), 7: (24, 14),
            8: (0, -20), 12: (0, 24), 11: (-16, -10), 9: (14, 10),
            13: (0, -10)}
LIST_DOTS = [(30.0, 15.0), (12.45, 41.9), (90.4, 23.8), (-74.0, 40.7),
             (-93.1, 41.9), (-2.0, 52.0), (4.35, 50.85), (8.65, 50.1),
             (101.7, 3.1), (77.6, 13.0), (42.8, 14.8), (-3.7, 40.4),
             (-84.4, 33.7), (114.2, 22.3), (-77.0, 38.9), (96.0, 21.0),
             (149.1, -35.3), (28.3, -15.4), (29.9, 31.2), (-77.0, -12.0),
             (11.6, 48.1), (3.4, 6.5), (39.7, -4.0)]
LIST_DOT_REGIONS = ["Africa", "Europe", "South Asia", "Global",
                    "North America", "Europe", "Europe", "Europe",
                    "Southeast Asia", "South Asia", "Middle East", "Europe",
                    "North America", "East Asia", "North America",
                    "Southeast Asia", "Oceania", "Africa", "Africa",
                    "Latin America", "Europe", "Africa", "Africa"]


def px(v):
    return int(round(v * S))


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= px(max_w):
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


img = Image.new("RGB", (CW, CH), PAPER)
d = ImageDraw.Draw(img)
M, G = 12, 8
CWID = W - 2 * M

# ================= top strip (11px floor) =================
y = 12
f_strip = font(SANS_B, 11)
left_t = "THE WORLD IN ONE DAY \u00b7 ONE PAGE"
right_t = "40 STORIES \u00b7 10 REGIONS \u00b7 15 FIELDS \u00b7 ALL FROM WEDNESDAY 25 NOVEMBER 2026"
d.text((px(M), px(y)), left_t, font=f_strip, fill=INK)
rw = d.textlength(right_t, font=f_strip)
d.text((px(W - M) - rw, px(y)), right_t, font=f_strip, fill=INK)
d.line([(px(M), px(y + 16)), (px(W - M), px(y + 16))], fill=INK, width=px(1.5))

# ================= date (largest text, 54px) =================
y = 30
f_date = font(SERIF_B, 54)
date_t = "Wednesday 25 November 2026"
dw = d.textlength(date_t, font=f_date)
d.text((px(W / 2) - dw / 2, px(y)), date_t, font=f_date, fill=INK)

# ================= TODAY summary line (max 2 lines, 15px sans) =================
TODAY_TEXT = ("US tariffs hit 14 partners \u00b7 Gulf escalation in Hormuz \u00b7 Wall Street "
              "slides, Nvidia on downgrade watch \u00b7 Australia passes world-first "
              "Duty of Care law \u00b7 Arsenal thrash Bayern 3-0")
y = 88
f_today_b = font(SANS_B, 15)
f_today = font(SANS_R, 15)
tag = "TODAY: "
tag_w = d.textlength(tag, font=f_today_b) / S
tlines = wrap(d, TODAY_TEXT, f_today, CWID - tag_w)
assert len(tlines) <= 2, f"TODAY line too long: {len(tlines)} lines"
d.text((px(M), px(y)), tag, font=f_today_b, fill=INK)
d.text((px(M + tag_w), px(y)), tlines[0], font=f_today, fill=INK)
if len(tlines) > 1:
    d.text((px(M), px(y + 16)), tlines[1], font=f_today, fill=INK)

# ================= region chips row (11px) =================
y = 124
f_chip = font(SANS_B, 11)
chip_x = M
for name, cnt in REGION_COUNTS:
    label = f"{name.upper()} {cnt}"
    tw = d.textlength(label, font=f_chip) / S
    cw = tw + 12
    d.rounded_rectangle([px(chip_x), px(y), px(chip_x + cw), px(y + 16)],
                        radius=px(3), fill=REGION[name])
    d.text((px(chip_x + 6), px(y + 2.5)), label, font=f_chip, fill=(255, 255, 255))
    chip_x += cw + 6
assert chip_x <= W - M, f"chips overflow: {chip_x:.0f}px"

# ================= UTC strip (11px) =================
y = 144
f_utc_lab = font(SANS_B, 11)
f_utc = font(SANS_R, 11)
d.rectangle([px(M), px(y), px(W - M), px(y + 24)], fill=BAND_BG)
d.text((px(M + 8), px(y + 6)), "THE DAY IN UTC", font=f_utc_lab, fill=MUTED)
x0 = M + 128
span = CWID - 128 - 6
for i, (t, lab) in enumerate(UTC_POINTS):
    cx = x0 + span * (i + 0.5) / len(UTC_POINTS)
    s = t + "  " + lab
    w = d.textlength(s, font=f_utc)
    assert w <= px(span / len(UTC_POINTS)), f"UTC strip item too wide: {s}"
    d.text((px(cx) - w / 2, px(y + 6)), s, font=f_utc, fill=INK)


# ================= icons (multi-element vector scenes, multi-accent) =================
# Accent colours for the white banner icons. Banners are dark region colours,
# so white + gold + light cyan + pale grey all read clearly on them.
GOLD = (250, 204, 21)
CYAN = (165, 243, 252)
PALE = (226, 232, 240)


def dash_line(pts, fill, width, dash=4, gap=3):
    """Dashed polyline through pts (3x coords); dash/gap given in final px."""
    dsh, gp = px(dash), px(gap)
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L == 0:
            continue
        ux, uy = dx / L, dy / L
        s = 0.0
        while s < L:
            e = min(s + dsh, L)
            d.line([(a[0] + ux * s, a[1] + uy * s),
                    (a[0] + ux * e, a[1] + uy * e)], fill=fill, width=width)
            s = e + gp


def draw_icon(kind, box, colour, hole=None):
    if hole is None:
        hole = colour
    x0, y0, x1, y1 = [px(v) for v in box]
    w = max(2, px(2))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = min(x1 - x0, y1 - y0) / 2
    if kind == "scale":
        # (1) gold finial + (2) white scale + (3) multi-colour cargo + gold coins
        d.ellipse([cx - px(2), y0 + px(1), cx + px(2), y0 + px(5)], fill=GOLD)
        d.line([(cx, y0 + px(4)), (cx, y1 - px(8))], fill=colour, width=w)
        d.line([(x0 + px(2), y0 + px(9)), (x1 - px(2), y0 + px(9))],
               fill=colour, width=w)
        for sx in (x0 + px(5), x0 + px(11), x1 - px(11), x1 - px(5)):
            d.line([(sx, y0 + px(9)), (sx, y0 + px(20))], fill=colour, width=w)
        d.chord([x0 + px(1), y0 + px(18), x0 + px(15), y0 + px(28)], 0, 180, fill=colour)
        d.chord([x1 - px(15), y0 + px(18), x1 - px(1), y0 + px(28)], 0, 180, fill=colour)
        # cargo: left gold-filled, right cyan-outline
        d.rectangle([x0 + px(4), y0 + px(12), x0 + px(12), y0 + px(19)], fill=GOLD)
        d.rectangle([x1 - px(12), y0 + px(12), x1 - px(4), y0 + px(19)],
                    outline=CYAN, width=w)
        # stacked cargo: divider lines split each block into two tiers
        d.line([(x0 + px(4), y0 + px(15.5)), (x0 + px(12), y0 + px(15.5))],
               fill=colour, width=px(1))
        d.line([(x1 - px(12), y0 + px(15.5)), (x1 - px(4), y0 + px(15.5))],
               fill=CYAN, width=px(1))
        # gold coins flowing down toward the right pan
        for dx, dy in ((-20, 3), (-14, 5), (-8, 7)):
            d.ellipse([x1 + px(dx) - px(1.5), y0 + px(dy) - px(1.5),
                       x1 + px(dx) + px(1.5), y0 + px(dy) + px(1.5)], fill=GOLD)
        d.line([(x0 + px(10), y1 - px(6)), (x1 - px(10), y1 - px(6))],
               fill=colour, width=w)
        d.line([(x0 + px(6), y1 - px(2)), (x1 - px(6), y1 - px(2))],
               fill=GOLD, width=w)
        # gold coin resting in the left pan + flow arrowhead on the base
        d.ellipse([x0 + px(6.5), y0 + px(20), x0 + px(9.5), y0 + px(23)],
                  fill=GOLD)
        d.polygon([(x1 - px(7), y1 - px(4)), (x1 - px(7), y1),
                   (x1 - px(2), y1 - px(2))], fill=GOLD)
    elif kind == "ship":
        # (1) refinery + gold flare + pale smoke, (2) tanker + cargo,
        # (3) cyan waves, (4) gold mine + warning triangle + signal line
        d.rectangle([x0 + px(2), y0 + px(18), x0 + px(7), cy + px(4)],
                    outline=colour, width=w)
        d.rectangle([x0 + px(9), y0 + px(24), x0 + px(13), cy + px(4)],
                    outline=colour, width=w)
        d.polygon([(x0 + px(2), y0 + px(18)), (x0 + px(7), y0 + px(18)),
                   (x0 + px(4), y0 + px(12))], fill=colour)
        d.ellipse([x0 + px(3), y0 + px(9), x0 + px(6), y0 + px(12)], fill=GOLD)
        d.ellipse([x0 + px(2), y0 + px(4), x0 + px(7), y0 + px(9)], outline=PALE,
                  width=px(1))
        d.ellipse([x0 + px(5), y0 + px(1), x0 + px(9), y0 + px(5)], outline=PALE,
                  width=px(1))
        # warning triangle (gold) in the sky between refinery and mast
        tx, ty = x0 + px(22), y0 + px(4)
        d.polygon([(tx, ty), (tx + px(8), ty), (tx + px(4), ty + px(7))],
                  outline=GOLD, width=w)
        d.ellipse([tx + px(3), ty + px(3), tx + px(5), ty + px(5)], fill=GOLD)
        # dashed gold signal line from triangle toward the mast
        dash_line([(tx + px(9), ty + px(3)), (cx + px(8), ty + px(3))],
                  GOLD, px(1))
        # tanker hull (white outline) + deck containers + bridge
        d.polygon([(x0 + px(14), cy + px(2)), (x1 - px(2), cy + px(2)),
                   (x1 - px(10), y1 - px(12)), (x0 + px(22), y1 - px(12))],
                  outline=colour, width=w)
        d.rectangle([x0 + px(18), cy - px(6), x0 + px(26), cy + px(2)], fill=GOLD)
        d.rectangle([x0 + px(28), cy - px(6), x0 + px(36), cy + px(2)],
                    outline=colour, width=w)
        d.rectangle([x1 - px(12), cy - px(10), x1 - px(4), cy + px(2)],
                    outline=colour, width=w)
        # mast + gold flag
        d.line([(cx + px(10), y0 + px(8)), (cx + px(10), cy + px(2))],
               fill=colour, width=w)
        d.polygon([(cx + px(10), y0 + px(8)), (cx + px(20), y0 + px(12)),
                   (cx + px(10), y0 + px(16))], fill=GOLD)
        # mine (gold spiked circle) floating left of the hull
        mx, my = x0 + px(7), y1 - px(12)
        d.ellipse([mx - px(2), my - px(2), mx + px(2), my + px(2)],
                  outline=GOLD, width=w)
        for ang in (0, 90, 180, 270):
            a = math.radians(ang)
            d.line([(mx + px(2) * math.cos(a), my + px(2) * math.sin(a)),
                    (mx + px(4) * math.cos(a), my + px(4) * math.sin(a))],
                   fill=GOLD, width=px(1))
        # waves (cyan)
        d.line([(x0 + px(2), y1 - px(8)), (x0 + px(10), y1 - px(11)),
                (x0 + px(18), y1 - px(8)), (x0 + px(26), y1 - px(11)),
                (x0 + px(34), y1 - px(8)), (x0 + px(42), y1 - px(11)),
                (x1 - px(2), y1 - px(8))], fill=CYAN, width=w)
        d.line([(x0 + px(6), y1 - px(3)), (x0 + px(14), y1 - px(6)),
                (x0 + px(22), y1 - px(3)), (x0 + px(30), y1 - px(6)),
                (x0 + px(38), y1 - px(3)), (x0 + px(46), y1 - px(6)),
                (x1 - px(6), y1 - px(3))], fill=CYAN, width=w)
        # third smoke ring drifting right + gold flame tick above the flare
        d.ellipse([x0 + px(8), y0 + px(7), x0 + px(12), y0 + px(11)],
                  outline=PALE, width=px(1))
        d.polygon([(x0 + px(4), y0 + px(9)), (x0 + px(6), y0 + px(5)),
                   (x0 + px(8), y0 + px(9))], fill=GOLD)
        # dashed gold trajectory arc from the warning triangle to the mast
        dash_line([(tx + px(4), ty), (cx + px(2), y0 + px(1)),
                   (cx + px(10), y0 + px(8))], GOLD, px(1))
        # two white birds in the sky
        d.line([(x0 + px(12), y0 + px(3)), (x0 + px(14), y0 + px(1)),
                (x0 + px(16), y0 + px(3))], fill=colour, width=px(1))
        d.line([(x1 - px(10), y0 + px(4)), (x1 - px(8), y0 + px(2)),
                (x1 - px(6), y0 + px(4))], fill=colour, width=px(1))
    elif kind == "chart":
        # (1) pale grid + (2) ascending bars (gold/cyan/white)
        # + (3) white trend line + (4) gold peak arrow
        d.line([(x0 + px(1), y0 + px(8)), (x1 - px(1), y0 + px(8))],
               fill=PALE, width=px(1))
        d.line([(x0 + px(1), y0 + px(14)), (x1 - px(1), y0 + px(14))],
               fill=PALE, width=px(1))
        d.line([(x0 + px(1), y1 - px(4)), (x1 - px(1), y1 - px(4))],
               fill=colour, width=px(1))
        d.rectangle([x0 + px(3), y0 + px(15), x0 + px(7), y1 - px(4)], fill=GOLD)
        d.rectangle([x0 + px(10), y0 + px(11), x0 + px(14), y1 - px(4)], fill=CYAN)
        d.rectangle([x0 + px(17), y0 + px(7), x0 + px(21), y1 - px(4)], fill=colour)
        pts = [(x0 + px(3), y0 + px(13)), (x0 + px(10), y0 + px(9)),
               (x0 + px(17), y0 + px(5)), (x1 - px(2), y0 + px(2))]
        d.line(pts, fill=colour, width=w)
        for px_, py_ in pts[:-1]:
            d.ellipse([px_ - px(1.5), py_ - px(1.5), px_ + px(1.5), py_ + px(1.5)],
                      fill=colour)
        d.polygon([(x1 - px(2), y0 + px(2)), (x1 - px(7), y0 + px(2)),
                   (x1 - px(2), y0 + px(7))], fill=GOLD)
    elif kind == "chartdown":
        # (1) pale grid + (2) cyan dashed support + (3) gold falling line
        # + white dots + (4) gold arrow + cyan break marker
        d.line([(x0 + px(1), y0 + px(14)), (x1 - px(1), y0 + px(14))],
               fill=PALE, width=px(1))
        d.line([(x0 + px(1), y0 + px(48)), (x1 - px(1), y0 + px(48))],
               fill=PALE, width=px(1))
        d.line([(x0 + px(14), y0 + px(2)), (x0 + px(14), y1 - px(2))],
               fill=PALE, width=px(1))
        d.line([(x0 + px(30), y0 + px(2)), (x0 + px(30), y1 - px(2))],
               fill=PALE, width=px(1))
        dash_line([(x0 + px(1), y0 + px(32)), (x1 - px(1), y0 + px(32))],
                  CYAN, px(1))
        pts = [(x0 + px(2), y0 + px(6)), (x0 + px(12), y0 + px(12)),
               (x0 + px(20), y0 + px(10)), (x0 + px(30), y0 + px(24)),
               (x0 + px(40), y0 + px(30)), (x1 - px(3), y1 - px(6))]
        d.line(pts, fill=GOLD, width=w)
        for px_, py_ in pts:
            d.ellipse([px_ - px(2), py_ - px(2), px_ + px(2), py_ + px(2)],
                      fill=colour)
        # cyan ring where the falling line breaks through the support line
        d.ellipse([x0 + px(38), y0 + px(29), x0 + px(44), y0 + px(35)],
                  outline=CYAN, width=w)
        d.polygon([(x1 - px(3), y1 - px(6)), (x1 - px(10), y1 - px(10)),
                   (x1 - px(10), y1 - px(2))], fill=GOLD)
        # second falling series (cyan) — a steeper parallel descent
        pts2 = [(x0 + px(4), y0 + px(16)), (x0 + px(16), y0 + px(21)),
                (x0 + px(30), y0 + px(30)), (x0 + px(42), y0 + px(38)),
                (x1 - px(8), y1 - px(12))]
        d.line(pts2, fill=CYAN, width=w)
        for px_, py_ in pts2[1:-1]:
            d.ellipse([px_ - px(1.5), py_ - px(1.5), px_ + px(1.5), py_ + px(1.5)],
                      fill=CYAN)
    elif kind == "rocket":
        # (1) gold stars + (2) cyan orbit arc + (3) white rocket + gold flame
        d.ellipse([x0 + px(2), y0 + px(2), x0 + px(4), y0 + px(4)], fill=GOLD)
        d.ellipse([x1 - px(4), y0 + px(4), x1 - px(2), y0 + px(6)], fill=GOLD)
        d.arc([x0 + px(1), y0 + px(3), x1 - px(1), y1 - px(3)], 160, 250,
              fill=CYAN, width=px(1))
        d.polygon([(cx, y0), (cx + r * 0.5, cy), (cx, y1 - px(5)), (cx - r * 0.5, cy)],
                  outline=colour, width=w)
        d.ellipse([cx - px(2), cy - px(4), cx + px(2), cy], fill=GOLD)
        d.polygon([(cx - r * 0.5, y1 - px(9)), (cx - r * 0.5 - px(3), y1 - px(2)),
                   (cx - r * 0.5, y1 - px(2))], fill=colour)
        d.polygon([(cx + r * 0.5, y1 - px(9)), (cx + r * 0.5 + px(3), y1 - px(2)),
                   (cx + r * 0.5, y1 - px(2))], fill=colour)
        d.polygon([(cx - px(2), y1 - px(5)), (cx + px(2), y1 - px(5)), (cx, y1)],
                  fill=GOLD)
    elif kind == "blast":
        # (1) white rays + ring, (2) gold location pin centre, (3) cyan dots
        for k in range(8):
            ang = k * math.pi / 4
            L = r if k % 2 == 0 else r * 0.7
            x_a = cx + r * 0.35 * math.cos(ang)
            y_a = cy + r * 0.35 * math.sin(ang)
            x_b = cx + L * math.cos(ang)
            y_b = cy + L * math.sin(ang)
            d.line([(x_a, y_a), (x_b, y_b)], fill=colour, width=w)
        d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35],
                  outline=colour, width=w)
        # gold location pin at the centre
        d.ellipse([cx - px(3), cy - px(5), cx + px(3), cy + px(1)], fill=GOLD)
        d.polygon([(cx - px(3), cy), (cx + px(3), cy), (cx, cy + px(5))], fill=GOLD)
        d.ellipse([cx - px(1), cy - px(3), cx + px(1), cy - px(1)], fill=hole)
        # cyan dots at the ends of two opposite rays
        d.ellipse([cx + r * 0.9 - px(1), cy - r * 0.9 - px(1),
                   cx + r * 0.9 + px(1), cy - r * 0.9 + px(1)], fill=CYAN)
        d.ellipse([cx - r * 0.9 - px(1), cy + r * 0.9 - px(1),
                   cx - r * 0.9 + px(1), cy + r * 0.9 + px(1)], fill=CYAN)
    elif kind == "sat":
        # (1) cyan orbit arc + (2) white satellite
        # + (3) gold mini-sats on the arc + (4) cyan signal
        d.arc([x0 + px(1), y0 + px(1), x1 - px(1), y1 - px(1)], 200, 340,
              fill=CYAN, width=px(1))
        d.rectangle([x0 + px(1), cy - px(3), cx - px(4), cy + px(3)],
                    outline=colour, width=w)
        d.line([(x0 + px(6), cy - px(3)), (x0 + px(6), cy + px(3))],
               fill=colour, width=px(1))
        d.rectangle([cx + px(4), cy - px(3), x1 - px(1), cy + px(3)],
                    outline=colour, width=w)
        d.line([(cx + px(9), cy - px(3)), (cx + px(9), cy + px(3))],
               fill=colour, width=px(1))
        d.rectangle([cx - px(3), cy - px(3), cx + px(3), cy + px(3)], fill=colour)
        # gold mini-satellites sitting on the orbit arc
        d.rectangle([x0 + px(3), y0 + px(2), x0 + px(5), y0 + px(4)], fill=GOLD)
        d.rectangle([x1 - px(5), y0 + px(2), x1 - px(3), y0 + px(4)], fill=GOLD)
        # cyan signal from the antenna
        d.line([(cx, cy + px(3)), (cx, y1 - px(2))], fill=CYAN, width=w)
        d.ellipse([cx - px(1), y1 - px(3), cx + px(1), y1 - px(1)], fill=CYAN)
    elif kind == "cloud":
        # (1) white storm cloud + (2) gold lightning + (3) cyan rain
        # + (4) gold parade balloon
        d.ellipse([x0 + px(2), y0 + px(4), x0 + px(16), y0 + px(14)], fill=colour)
        d.ellipse([x0 + px(10), y0 + px(2), x0 + px(24), y0 + px(14)], fill=colour)
        d.rectangle([x0 + px(2), y0 + px(10), x1 - px(2), y0 + px(14)], fill=colour)
        # gold balloon (parade) riding on the cloud, top-right
        d.ellipse([x1 - px(6), y0 + px(1), x1 - px(1), y0 + px(6)], fill=GOLD)
        d.line([(x1 - px(3), y0 + px(6)), (x1 - px(3), y0 + px(10))],
               fill=GOLD, width=px(1))
        # gold lightning
        d.line([(x0 + px(9), y0 + px(16)), (x0 + px(12), y0 + px(20)),
                (x0 + px(9), y0 + px(20)), (x0 + px(12), y0 + px(24))],
               fill=GOLD, width=w)
        # cyan rain
        d.line([(x0 + px(18), y0 + px(17)), (x0 + px(18), y0 + px(22))],
               fill=CYAN, width=w)
        d.line([(x0 + px(22), y0 + px(17)), (x0 + px(22), y0 + px(22))],
               fill=CYAN, width=w)
    elif kind == "gavel":
        # (1) gold-headed gavel + white handle + (2) sound block
        # + (3) gold clock (case marker)
        d.line([(x0 + px(4), y0 + px(7)), (x1 - px(4), y1 - px(9))],
               fill=colour, width=w)
        d.rectangle([x0 + px(2), y0 + px(2), x0 + px(12), y0 + px(9)], fill=GOLD)
        d.rectangle([x0 + px(8), y0 + px(6), x0 + px(15), y0 + px(12)], fill=GOLD)
        d.ellipse([x1 - px(9), y1 - px(7), x1 - px(2), y1 - px(1)],
                  outline=colour, width=w)
        d.line([(x0 + px(3), y1 - px(2)), (x1 - px(3), y1 - px(2))],
               fill=colour, width=w)
        # gold clock (case marker) top-right
        ccx, ccy = x1 - px(5), y0 + px(5)
        d.ellipse([ccx - px(3), ccy - px(3), ccx + px(3), ccy + px(3)],
                  outline=GOLD, width=w)
        d.line([(ccx, ccy), (ccx, ccy - px(2))], fill=CYAN, width=px(1))
        d.line([(ccx, ccy), (ccx + px(2), ccy)], fill=CYAN, width=px(1))
    elif kind == "flag":
        # (1) white shield + (2) gold flag + (3) prohibition
        # + (4) cyan agreement dots
        d.polygon([(x0 + px(4), y0 + px(1)), (x1 - px(4), y0 + px(1)),
                   (x1 - px(4), y0 + px(14)), (cx, y1 - px(1)),
                   (x0 + px(4), y0 + px(14))], outline=colour, width=w)
        # gold flag inside the shield, top
        d.line([(cx, y0 + px(3)), (cx, y0 + px(9))], fill=GOLD, width=px(1))
        d.polygon([(cx, y0 + px(3)), (cx + px(5), y0 + px(5)),
                   (cx, y0 + px(7))], fill=GOLD)
        # prohibition circle + gold slash
        d.ellipse([cx - px(5), y0 + px(10), cx + px(5), y0 + px(20)],
                  outline=colour, width=w)
        d.line([(cx - px(4), y0 + px(11)), (cx + px(4), y0 + px(19))],
               fill=GOLD, width=w)
        # cyan agreement dots flanking the shield base
        d.ellipse([x0 + px(1), y1 - px(4), x0 + px(3), y1 - px(2)], fill=CYAN)
        d.ellipse([x1 - px(3), y1 - px(4), x1 - px(1), y1 - px(2)], fill=CYAN)
    elif kind == "note":
        # (1) white + gold notes + (2) cyan sound waves + (3) gold sparkle
        d.ellipse([x0 + px(2), y1 - px(8), x0 + px(10), y1 - px(1)], fill=colour)
        d.line([(x0 + px(9), y1 - px(4)), (x0 + px(9), y0 + px(2))],
               fill=colour, width=w)
        d.line([(x0 + px(9), y0 + px(2)), (x1 - px(2), y0 + px(6))],
               fill=colour, width=w)
        d.ellipse([x1 - px(9), y1 - px(6), x1 - px(2), y1 - px(1)], fill=GOLD)
        d.line([(x1 - px(3), y1 - px(3)), (x1 - px(3), y0 + px(6))],
               fill=GOLD, width=w)
        # cyan sound waves, left of the stems
        d.line([(x0 + px(1), y0 + px(9)), (x0 + px(3), y0 + px(11))],
               fill=CYAN, width=px(1))
        d.line([(x0 + px(1), y0 + px(12)), (x0 + px(3), y0 + px(14))],
               fill=CYAN, width=px(1))
        # gold sparkle, top-right
        sx, sy = x1 - px(5), y0 + px(2)
        d.line([(sx, sy - px(1.5)), (sx, sy + px(1.5))], fill=GOLD, width=px(1))
        d.line([(sx - px(1.5), sy), (sx + px(1.5), sy)], fill=GOLD, width=px(1))
    elif kind == "lock":
        # (1) white lock body + (2) gold broken shackle
        # + (3) cyan network dots + (4) gold warning triangle
        d.rectangle([x0 + px(3), cy, x1 - px(3), y1 - px(2)], fill=colour)
        d.arc([cx - px(6), y0 + px(2), cx + px(6), cy + px(4)], 180, 320,
              fill=GOLD, width=w)
        d.line([(cx + px(5), y0 + px(6)), (cx + px(7), y0 + px(2))],
               fill=GOLD, width=w)
        d.ellipse([cx - px(2), cy + px(3), cx + px(2), cy + px(7)], fill=hole)
        d.rectangle([cx - px(1), cy + px(6), cx + px(1), cy + px(10)], fill=hole)
        # cyan network dots on the body, above the keyhole
        d.ellipse([x0 + px(6), cy + px(1), x0 + px(8), cy + px(3)], fill=CYAN)
        d.ellipse([x1 - px(8), cy + px(1), x1 - px(6), cy + px(3)], fill=CYAN)
        d.line([(x0 + px(7), cy + px(2)), (x1 - px(7), cy + px(2))],
               fill=CYAN, width=px(1))
        # gold warning triangle, top-left
        wx, wy = x0 + px(1), y0 + px(2)
        d.polygon([(wx, wy + px(5)), (wx + px(5), wy + px(5)),
                   (wx + px(2.5), wy)], outline=GOLD, width=px(1))
        d.ellipse([wx + px(2), wy + px(3), wx + px(3), wy + px(4)], fill=GOLD)
    elif kind == "gem":
        # (1) white gem + cyan facets + (2) swap arrows + (3) gold sparkle
        d.polygon([(cx, y0 + px(6)), (x1 - px(6), cy), (cx, y1 - px(6)),
                   (x0 + px(6), cy)], outline=colour, width=w)
        d.line([(x0 + px(6), cy), (x1 - px(6), cy)], fill=CYAN, width=px(1))
        d.line([(cx, y0 + px(6)), (cx, y1 - px(6))], fill=CYAN, width=px(1))
        # gold swap arrow over the top (left -> right)
        d.line([(x0 + px(4), y0 + px(5)), (x0 + px(9), y0 + px(2)),
                (x0 + px(15), y0 + px(2)), (x0 + px(20), y0 + px(5))],
               fill=GOLD, width=px(1))
        d.polygon([(x0 + px(20), y0 + px(5)), (x0 + px(16), y0 + px(3)),
                   (x0 + px(16), y0 + px(7))], fill=GOLD)
        # cyan swap arrow under the bottom (right -> left)
        d.line([(x1 - px(4), y1 - px(5)), (x1 - px(9), y1 - px(2)),
                (x1 - px(15), y1 - px(2)), (x1 - px(20), y1 - px(5))],
               fill=CYAN, width=px(1))
        d.polygon([(x0 + px(4), y1 - px(5)), (x0 + px(8), y1 - px(3)),
                   (x0 + px(8), y1 - px(7))], fill=CYAN)
        # gold sparkle, top-left corner
        sx, sy = x0 + px(3), y0 + px(3)
        d.line([(sx, sy - px(1.5)), (sx, sy + px(1.5))], fill=GOLD, width=px(1))
        d.line([(sx - px(1.5), sy), (sx + px(1.5), sy)], fill=GOLD, width=px(1))


def badge(x, y, label):
    f = font(SANS_B, 11)
    tw = d.textlength(label, font=f)
    pad = 5
    w = tw + px(pad * 2)
    d.rounded_rectangle([px(x), px(y), px(x) + w, px(y + 15)],
                        radius=px(2), fill=BADGE_BG[label])
    d.text((px(x + pad), px(y + 2)), label, font=f, fill=(255, 255, 255))
    return w / S


def draw_card(x, y, w, h, banner_h, c, f_head, head_lh, f_body, body_lh,
              f_src, icon=None, banner_font=None, short_tag=False,
              max_body_lines=2):
    """Card with top-anchored headline and bottom-anchored body + source line.
    Asserts headline bottom stays above body top (no overlap)."""
    col = REGION[c["region"]]
    d.rounded_rectangle([px(x), px(y), px(x + w), px(y + h)],
                        radius=px(3), outline=LINE, width=px(1))
    d.rectangle([px(x + 1), px(y + 1), px(x + w - 1), px(y + banner_h)], fill=col)
    lab = c["banner"]
    if icon is not None:
        side = banner_h - 12
        draw_icon(icon, (x + w - 6 - side, y + 6, x + w - 6, y + 6 + side),
                  (255, 255, 255), hole=col)
        lab_h = banner_font.size / S
        d.text((px(x + 12), px(y + banner_h / 2 - lab_h / 2)), lab,
               font=banner_font, fill=(255, 255, 255))
        # metric panel (big cards only): gold-outlined pill in the gap
        # between the banner text and the icon; only when it fits cleanly.
        metric = c.get("metric")
        if metric is not None:
            msize = c.get("metric_size", 12)
            f_met = font(SANS_B, msize)
            mtw = d.textlength(metric, font=f_met) / S
            mpad = 5
            mpw, mph = mtw + mpad * 2, 24
            lab_w = d.textlength(lab, font=banner_font) / S
            icon_x0 = x + w - 6 - side
            mpx1 = icon_x0 - 8
            mpx0 = mpx1 - mpw
            assert mpx0 >= x + 12 + lab_w + 4, \
                f"metric panel too wide in card {c['n']}: left={mpx0:.0f} text_end={x + 12 + lab_w:.0f}"
            mpy0 = y + (banner_h - mph) / 2
            d.rounded_rectangle([px(mpx0), px(mpy0), px(mpx1), px(mpy0 + mph)],
                                radius=px(3), outline=GOLD, width=px(1.5))
            d.text((px(mpx0 + mpad), px(mpy0 + (mph - msize) / 2 - 1)),
                   metric, font=f_met, fill=GOLD)
    else:
        lw = d.textlength(lab, font=banner_font)
        d.text((px(x + w / 2) - lw / 2, px(y + 9)), lab, font=banner_font,
               fill=(255, 255, 255))
    f_tag = font(SANS_B, 11)
    ty = y + banner_h + 6
    # numbered badge: region-coloured circle (16px) with white number.
    # Tag text shifts to x+28; tightest case (2-digit + NORTH AMERICA)
    # leaves 2.5px before the status badge -- measured, no overlap.
    num_txt = str(c["n"])
    nb_r = px(8)
    nb_cx, nb_cy = px(x + 18), px(ty + 5.5)
    d.ellipse([nb_cx - nb_r, nb_cy - nb_r, nb_cx + nb_r, nb_cy + nb_r], fill=col)
    num_w = d.textlength(num_txt, font=f_tag)
    d.text((nb_cx - num_w / 2, nb_cy - px(5.5)), num_txt, font=f_tag,
           fill=(255, 255, 255))
    tag_txt = c["region"].upper() if short_tag else \
        c["region"].upper() + " \u00b7 " + c["field"].upper()
    d.text((px(x + 28), px(ty)), tag_txt, font=f_tag, fill=MUTED)
    badge(x + w - 70, ty - 1, c["badge"])
    hy = ty + 16
    lines = wrap(d, c["head"], f_head, w - 20)
    assert len(lines) <= 2, f"headline too long: {c['head']}"
    for ln in lines:
        d.text((px(x + 10), px(hy)), ln, font=f_head, fill=INK)
        hy += head_lh
    head_bottom = hy
    src_y = y + h - 16
    src_txt = c["src"] + "  \u00b7  " + c["time"]
    src_w = d.textlength(src_txt, font=f_src)
    assert src_w <= px(w - 20), \
        f"source line too wide in card {c['n']}: {src_w / S:.0f}px > {w - 20:.0f}px"
    d.text((px(x + 10), px(src_y)), src_txt, font=f_src, fill=MUTED)
    full_blines = wrap(d, c["body"], f_body, w - 20)
    if len(full_blines) > max_body_lines:
        print(f"WARNING body truncated card {c['n']}: {len(full_blines)} lines > {max_body_lines}")
    blines = full_blines[:max_body_lines]
    body_top = src_y - 5 - len(blines) * body_lh
    assert head_bottom <= body_top + 2, \
        f"headline/body overlap in card {c['n']}: head_bottom={head_bottom:.0f} body_top={body_top:.0f}"
    by = body_top
    for ln in blines:
        d.text((px(x + 10), px(by)), ln, font=f_body, fill=INK)
        by += body_lh


# ================= big cards =================
BIG_Y, BIG_H, BIG_BANNER = 174, 205, 70
bw = (CWID - 2 * G) / 3
f_big_head = font(SERIF_B, 25)
f_big_body = font(SANS_R, 11)
f_src = font(SANS_R, 11)
f_banner_big = font(SANS_B, 30)
for i, c in enumerate(BIG):
    x = M + i * (bw + G)
    draw_card(x, BIG_Y, bw, BIG_H, BIG_BANNER, c, f_big_head, 26,
              f_big_body, 13, f_src, icon=c["icon"], banner_font=f_banner_big,
              max_body_lines=3)

# ================= medium cards =================
MED_Y = BIG_Y + BIG_H + G
MED_H, MED_BANNER = 150, 36
mw = (CWID - 4 * G) / 5
f_med_head = font(SERIF_B, 17)
f_med_body = font(SANS_R, 11)
f_banner_med = font(SANS_B, 19)
for i, c in enumerate(MEDIUM):
    row, col_i = divmod(i, 5)
    x = M + col_i * (mw + G)
    y = MED_Y + row * (MED_H + G)
    draw_card(x, y, mw, MED_H, MED_BANNER, c, f_med_head, 21,
              f_med_body, 13, f_src, icon=c["icon"], banner_font=f_banner_med,
              short_tag=True, max_body_lines=2)


# ================= list (3 columns x 8 rows) =================
LIST_Y = MED_Y + 2 * MED_H + G + G + 2
f_list_head = font(SANS_B, 11)
f_list = font(SANS_R, 11)
f_list_b = font(SANS_B, 11)
d.text((px(M), px(LIST_Y)), "THE REST OF THE DAY", font=f_list_head, fill=INK)
d.line([(px(M), px(LIST_Y + 16)), (px(W - M), px(LIST_Y + 16))], fill=LINE, width=px(1))
list_col_w = (CWID - 2 * G) / 3
ly = LIST_Y + 22
row_h = 12
for i, (n, place, region, sent, src, t, tag) in enumerate(LIST):
    col_i, row_i = divmod(i, 8)
    x = M + col_i * (list_col_w + G)
    y = ly + row_i * row_h
    col = REGION[region]
    pre = f"{n} {place}: "
    d.text((px(x), px(y)), pre, font=f_list_b, fill=col)
    pre_w = d.textlength(pre, font=f_list_b) / S
    rest = sent + " \u2014 " + src
    if t != "25 Nov":
        rest += ", " + t
    if tag:
        rest += f" [{tag}]"
    d.text((px(x + pre_w), px(y)), rest, font=f_list, fill=INK)
    total_w = d.textlength(pre, font=f_list_b) + d.textlength(rest, font=f_list)
    if total_w > px(list_col_w):
        print(f"OVERFLOW list {n}: {total_w / S:.0f}px > {list_col_w:.0f}px")

# ================= bottom band: map + fields legend =================
MAP_Y = LIST_Y + 22 + 8 * row_h + 12
MAP_H = 74
map_x0, map_y0 = M, MAP_Y
map_w, map_h = 500, MAP_H
leg_x = M + map_w + 16
leg_w = W - M - leg_x
d.text((px(M), px(MAP_Y - 2)), "WHERE IT HAPPENED", font=f_list_head, fill=INK)
land = (208, 213, 219)
outline = (156, 163, 175)


def mxy(lon, lat):
    return (map_x0 + (lon + 180) / 360 * map_w,
            map_y0 + (90 - lat) / 150 * map_h)


def poly_ll(pts):
    d.polygon([(px(x), px(y)) for x, y in (mxy(lo, la) for lo, la in pts)],
              fill=land, outline=outline)


poly_ll([(-168, 66), (-140, 70), (-120, 71), (-95, 68), (-80, 62), (-75, 45),
         (-80, 32), (-90, 21), (-97, 26), (-105, 30), (-117, 33), (-125, 40),
         (-130, 55), (-155, 58), (-168, 66)])
poly_ll([(-80, 10), (-60, 8), (-50, 0), (-40, -8), (-35, -20), (-48, -28),
         (-58, -38), (-70, -52), (-73, -40), (-70, -18), (-80, 0), (-80, 10)])
poly_ll([(-10, 36), (-9, 43), (-2, 48), (0, 51), (8, 57), (18, 56), (28, 60),
         (30, 70), (40, 68), (45, 60), (40, 50), (28, 45), (22, 40), (12, 44),
         (3, 43), (-10, 36)])
poly_ll([(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
         (43, 12), (51, 11), (48, 0), (40, -12), (35, -26), (28, -33), (18, -35),
         (12, -18), (9, 0), (-8, 4), (-17, 15)])
poly_ll([(40, 68), (60, 70), (80, 73), (110, 74), (140, 72), (160, 70),
         (178, 66), (162, 60), (140, 40), (127, 35), (120, 30), (105, 10),
         (100, 8), (90, 22), (80, 8), (70, 20), (60, 25), (50, 29), (40, 60),
         (40, 68)])
poly_ll([(114, -22), (124, -15), (132, -12), (142, -11), (150, -22), (153, -27),
         (146, -39), (140, -38), (130, -32), (115, -35), (114, -22)])

for (lo, la), reg in zip(LIST_DOTS, LIST_DOT_REGIONS):
    cx, cy = mxy(lo, la)
    r = px(2.5)
    d.ellipse([px(cx) - r, px(cy) - r, px(cx) + r, px(cy) + r], fill=REGION[reg])
f_pin = font(SANS_B, 11)
for n, (lo, la) in PINS.items():
    cx, cy = mxy(lo, la)
    dx, dy = PIN_DXDY.get(n, (0, 0))
    cx, cy = cx + dx, cy + dy
    reg = (BIG + MEDIUM)[n - 1]["region"]
    col = REGION[reg]
    r = px(7)
    d.ellipse([px(cx) - r, px(cy) - r, px(cx) + r, px(cy) + r], fill=col,
              outline=(255, 255, 255), width=px(1))
    tw = d.textlength(str(n), font=f_pin)
    d.text((px(cx) - tw / 2, px(cy - 5.5)), str(n), font=f_pin, fill=(255, 255, 255))

d.text((px(leg_x), px(MAP_Y - 2)), "FIELDS (15)", font=f_list_head, fill=INK)
f_leg = font(SANS_R, 11)
fyy = MAP_Y + 16
fields_txt = " \u00b7 ".join(f"{n} {c}" for n, c in FIELD_COUNTS)
flines = wrap(d, fields_txt, f_leg, leg_w)
for ln in flines:
    d.text((px(leg_x), px(fyy)), ln, font=f_leg, fill=INK)
    fyy += 13
assert fyy <= MAP_Y + MAP_H + 2, f"fields legend overflows map band: {fyy:.0f}"


# ================= date check =================
DC_Y = MAP_Y + MAP_H + 8
DC_H = 78
f_dc_head = font(SANS_B, 11)
f_dc = font(SANS_R, 11)
d.rectangle([px(M), px(DC_Y), px(W - M), px(DC_Y + DC_H)], fill=BAND_BG)
d.text((px(M + 8), px(DC_Y + 5)), "DATE CHECK", font=f_dc_head, fill=INK)
lines = [
    "Every story on this page happened or was first reported on Wednesday "
    "25 November 2026, in any time zone (times in UTC).",
    "Left out, before Wednesday: " + LEFT_OUT,
    "Shown only as background: " + BACKGROUND,
    "Not yet: " + NOT_YET,
]
yy = DC_Y + 16
for ln in lines:
    wl = wrap(d, ln, f_dc, CWID - 16)
    for part in wl:
        d.text((px(M + 8), px(yy)), part, font=f_dc, fill=INK)
        yy += 11.5
assert yy <= DC_Y + DC_H - 2, f"date check overflows box: yy={yy:.0f} box bottom={DC_Y + DC_H}"

# ================= footer =================
F_Y = DC_Y + DC_H + 5
f_foot = font(SANS_R, 11)
foot = ("Badges: CONFIRMED 2+ outlets \u00b7 OFFICIAL on the record \u00b7 "
        "REPORTED not confirmed \u00b7 CLAIM one side says.  Sources: Reuters, AP, BBC, UN.  "
        "Drawn scenes, not photos.")
fl = wrap(d, foot, f_foot, CWID)
for ln in fl:
    d.text((px(M), px(F_Y)), ln, font=f_foot, fill=MUTED)
    F_Y += 12

# ================= save =================
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
out_path = os.path.join(out_dir, "entry.png")
out = img.resize((W, H), Image.LANCZOS)
out.save(out_path, optimize=True)
data = open(out_path, "rb").read()
print(f"entry.png: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}")
print(f"footer ends ~{F_Y:.0f}px of 1024")
