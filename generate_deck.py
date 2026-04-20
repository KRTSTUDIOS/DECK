#!/usr/bin/env python
"""
KOHORT STUDIOS - Yale Innovation Summit 2026 Arts Pitch Deck
2560x1440 landscape PDF, 10 slides.
Layout: text LEFT, image RIGHT (always), consistent gradient.
Palette: #000000 + #990011. Fonts: Helvetica Bold/Regular + 911 Porscha.
"""

import os, sys, io
from pathlib import Path
from io import BytesIO

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageEnhance

# ── paths ──────────────────────────────────────────────────────────
BASE = Path(r"C:/Users/kmkim/desktop/OPUS/deck")
LINKS = BASE / "Links"
FONTS = BASE / "Document fonts"
OUT = BASE / "KOHORT_YIS_2026.pdf"

# ── page ───────────────────────────────────────────────────────────
W, H = 2560, 1440
ML = 160          # left margin
MT = 120          # top margin

# ── layout zones ───────────────────────────────────────────────────
TEXT_W   = 1100   # max text content width
IMG_W    = 1400   # right-side image width (with gradient)
IMG_X    = W - IMG_W  # where image zone starts (x=1160)
FADE_PCT = 0.42   # portion of image that fades to black

# ── fonts ──────────────────────────────────────────────────────────
pdfmetrics.registerFont(TTFont("Porscha", str(FONTS / "911porschav3.ttf")))
LOGO = "Porscha"
BOLD = "Helvetica-Bold"
REG  = "Helvetica"

# ── palette ────────────────────────────────────────────────────────
BG    = HexColor("#000000")
RED   = HexColor("#990011")
WHITE = HexColor("#FFFFFF")
LGRAY = HexColor("#BBBBBB")
GRAY  = HexColor("#555555")
DGRAY = HexColor("#1A1A1A")

# ── image helpers ──────────────────────────────────────────────────

def _find(name):
    for f in LINKS.iterdir():
        if name.lower() in f.name.lower():
            return f
    return None

def _open(name):
    p = _find(name)
    if not p:
        return None
    img = Image.open(p)
    if img.mode == "RGBA":
        bg = Image.new("RGB", img.size, (0, 0, 0))
        bg.paste(img, mask=img.split()[3])
        return bg
    return img.convert("RGB")

def _to_reader(img):
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    buf.seek(0)
    return ImageReader(buf)

def _apply_left_gradient(img, fade_pct=FADE_PCT):
    """Apply left-to-right gradient fade to black. Returns RGB image."""
    w, h = img.size
    rgba = img.convert("RGBA")
    grad = Image.new("L", (w, h), 255)
    draw = ImageDraw.Draw(grad)
    fw = int(w * fade_pct)
    for x in range(fw):
        a = int(255 * (x / fw))
        draw.line([(x, 0), (x, h)], fill=a)
    black = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    rgba.putalpha(grad)
    black.paste(rgba, (0, 0), rgba)
    return black.convert("RGB")

def right_img(c, name, crop_mode="cover"):
    """Load image, resize to fill right zone (IMG_W x H), apply gradient, draw.
    crop_mode: 'cover' fills the zone cropping excess, 'fit' fits without crop."""
    img = _open(name)
    if img is None:
        return
    ow, oh = img.size
    tw, th = IMG_W, H
    if crop_mode == "cover":
        # Scale to cover, then center-crop
        r = max(tw / ow, th / oh)
        img = img.resize((int(ow * r), int(oh * r)), Image.LANCZOS)
        nw, nh = img.size
        left = (nw - tw) // 2
        top = (nh - th) // 2
        img = img.crop((left, top, left + tw, top + th))
    else:
        r = min(tw / ow, th / oh)
        img = img.resize((int(ow * r), int(oh * r)), Image.LANCZOS)
        # Paste onto black canvas, right-aligned vertically centered
        canvas_img = Image.new("RGB", (tw, th), (0, 0, 0))
        nw, nh = img.size
        canvas_img.paste(img, (tw - nw, (th - nh) // 2))
        img = canvas_img

    img = _apply_left_gradient(img)
    reader = _to_reader(img)
    c.drawImage(reader, IMG_X, 0, IMG_W, H)

def right_img_grid(c, names, labels=None):
    """Composite 4 images into a 2x2 grid, apply gradient, draw on right."""
    cell_w, cell_h = IMG_W // 2, H // 2
    gap = 6
    composite = Image.new("RGB", (IMG_W, H), (0, 0, 0))

    for idx, name in enumerate(names):
        img = _open(name)
        if img is None:
            continue
        col, row = idx % 2, idx // 2
        # Target cell size (minus gap)
        tw = cell_w - gap
        th = cell_h - gap
        # Cover-crop into cell
        ow, oh = img.size
        r = max(tw / ow, th / oh)
        img = img.resize((int(ow * r), int(oh * r)), Image.LANCZOS)
        nw, nh = img.size
        left = (nw - tw) // 2
        top = (nh - th) // 2
        img = img.crop((left, top, left + tw, top + th))
        # Paste into composite
        px = col * cell_w + (gap if col else 0)
        py = row * cell_h + (gap if row else 0)
        composite.paste(img, (px, py))

    # Draw thin red border lines between cells
    draw = ImageDraw.Draw(composite)
    draw.line([(cell_w, 0), (cell_w, H)], fill=(153, 0, 17), width=2)
    draw.line([(0, cell_h), (IMG_W, cell_h)], fill=(153, 0, 17), width=2)

    composite = _apply_left_gradient(composite)
    reader = _to_reader(composite)
    c.drawImage(reader, IMG_X, 0, IMG_W, H)

# ── drawing helpers ────────────────────────────────────────────────

def bg(c):
    c.setFillColor(BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)

def hline(c, x, y, w, color=RED, t=2.5):
    c.setStrokeColor(color)
    c.setLineWidth(t)
    c.line(x, y, x + w, y)

def txt(c, s, x, y, font, size, color=WHITE):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, s)

def wtxt(c, s, x, y, font, size, color, mw, leading=None):
    """Word-wrapped text. Returns y after last line."""
    if leading is None:
        leading = size * 1.5
    c.setFont(font, size)
    c.setFillColor(color)
    words = s.split()
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if c.stringWidth(test, font, size) <= mw:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    for ln in lines:
        c.drawString(x, y, ln)
        y -= leading
    return y

def label(c, text):
    """Section label top-left."""
    txt(c, text, ML, H - MT, BOLD, 28, RED)
    w = c.stringWidth(text, BOLD, 28)
    hline(c, ML, H - MT - 16, w + 30, RED, 2.5)

def snum(c, n):
    c.setFont(REG, 18)
    c.setFillColor(HexColor("#1A1A1A"))
    c.drawRightString(W - 60, 45, str(n))

# ── SLIDES ─────────────────────────────────────────────────────────

def s01(c):
    """Title Slide"""
    bg(c)
    # Right image
    right_img(c, "head size approx", "cover")

    y = H // 2 + 100

    # Red accent line
    hline(c, ML, y, 420, RED, 3)
    y -= 50

    # Logo
    txt(c, "KOHORT STUDIOS", ML, y, LOGO, 108, WHITE)
    y -= 30

    hline(c, ML, y, 420, RED, 3)
    y -= 55

    # Tagline
    txt(c, "Bridging Performance and Aesthetics", ML, y, REG, 34, LGRAY)
    y -= 46
    txt(c, "through 3D Printing", ML, y, REG, 34, LGRAY)

    # Bottom
    txt(c, "Yale Innovation Summit 2026", ML, 100, REG, 22, GRAY)
    txt(c, "ARTS", ML, 70, BOLD, 22, RED)

def s02(c):
    """Problem / Opportunity"""
    bg(c)
    right_img(c, "untitled.138", "fit")
    label(c, "THE OPPORTUNITY")

    y = H - 280

    # Stat 1
    txt(c, "6.3M", ML, y, BOLD, 140, RED)
    y -= 65
    wtxt(c, "golfers aged 18\u201334 \u2014 the largest and fastest-growing player segment, driving demand for innovative, personalized equipment.",
         ML, y, REG, 32, LGRAY, TEXT_W, 46)
    y -= 170

    # Stat 2
    txt(c, "$15B+", ML, y, BOLD, 140, RED)
    y -= 65
    wtxt(c, "global golf equipment market projected by 2034, fueled by younger demographics and high-tech custom-fit adoption.",
         ML, y, REG, 32, LGRAY, TEXT_W, 46)
    y -= 150

    # Pain point
    hline(c, ML, y + 15, 60, RED, 3)
    y -= 20
    wtxt(c, "Yet golfers must choose: mass-market brands deliver performance but lack personalization. Boutique makers offer exclusivity at extreme prices with limited innovation. No one bridges the gap.",
         ML, y, BOLD, 30, WHITE, TEXT_W, 44)
    snum(c, 2)

def s03(c):
    """Value Proposition"""
    bg(c)
    right_img(c, "Kod (1)", "cover")
    label(c, "VALUE PROPOSITION")

    y = H - 300
    txt(c, "THE FIRST", ML, y, BOLD, 92, WHITE)
    y -= 100
    txt(c, "AND ONLY", ML, y, BOLD, 92, WHITE)
    y -= 80
    txt(c, "putter brand with a full", ML, y, REG, 38, LGRAY)
    y -= 52
    txt(c, "product family", ML, y, REG, 38, LGRAY)
    y -= 80
    txt(c, "FULLY 3D PRINTED", ML, y, BOLD, 72, RED)
    y -= 80
    txt(c, "in 316L Stainless Steel", ML, y, REG, 38, LGRAY)

    # Three pillars as text list
    y -= 90
    hline(c, ML, y + 10, TEXT_W, RED, 1.5)
    y -= 50
    pillars = [
        ("PERFORMANCE", "Full-range weight, loft, and lie customization"),
        ("AESTHETICS", "Geometries impossible with traditional CNC milling"),
        ("CUSTOMIZATION", "Every unit built to order \u2014 no two alike"),
    ]
    for title, desc in pillars:
        txt(c, title, ML, y, BOLD, 28, RED)
        txt(c, desc, ML + 310, y, REG, 26, LGRAY)
        y -= 44
    snum(c, 3)

def s04(c):
    """The Product"""
    bg(c)
    # 2x2 product grid on right, matching original page 3 layout
    right_img_grid(c, [
        "KakaoTalk_20260419_223204594",
        "KakaoTalk_20260419_223204594_01",
        "KakaoTalk_20260419_223204594_02",
        "KakaoTalk_20260419_223204594_03",
    ])
    label(c, "THE PRODUCT")

    y = H - 310

    txt(c, "ARYA", ML, y, BOLD, 56, WHITE)
    y -= 50
    txt(c, "375g  |  5\u00b0 loft  |  69\u00b0 lie", ML, y, REG, 28, LGRAY)

    y -= 100
    txt(c, "STUDIO RESERVE", ML, y, BOLD, 56, WHITE)
    y -= 50
    txt(c, "385g  |  5\u00b0 loft  |  70\u00b0 lie", ML, y, REG, 28, LGRAY)

    y -= 100
    hline(c, ML, y + 10, 500, RED, 2)
    y -= 50
    txt(c, "316L Stainless Steel", ML, y, BOLD, 32, RED)
    y -= 48
    txt(c, "USGA Conforming", ML, y, BOLD, 32, RED)
    y -= 48
    txt(c, "Built to Order", ML, y, BOLD, 32, RED)

    y -= 80
    wtxt(c, "Full-range performance and aesthetics customization enabled entirely by metal 3D printing.",
         ML, y, REG, 30, LGRAY, TEXT_W, 44)
    snum(c, 4)

def s05(c):
    """Business Model"""
    bg(c)
    right_img(c, "KakaoTalk_20260419_230722614", "cover")
    label(c, "BUSINESS MODEL")

    y = H - 290

    # Pricing tiers as text blocks
    tiers = [
        ("RETAIL", "$475", "Stock specs, shaft & grip included. Competitively priced with Scotty Cameron, Odyssey AI-One Milled, L.A.B GOLF stock models."),
        ("CUSTOM BUILT", "$575", "Full performance customization \u2014 weight, loft, lie, length, preferred shaft & grip. Over 70% of all orders."),
        ("TOURSPEC / RESERVE", "~$750", "Custom design collaboration, premium finish, one-of-one aesthetics with tour-grade build quality."),
    ]

    for name, price, desc in tiers:
        txt(c, name, ML, y, BOLD, 26, RED)
        txt(c, price, ML + 460, y, BOLD, 48, WHITE)
        y -= 50
        y = wtxt(c, desc, ML, y, REG, 26, LGRAY, TEXT_W, 38)
        y -= 20
        hline(c, ML, y + 10, TEXT_W, DGRAY, 1)
        y -= 40

    # Key stats
    y -= 20
    stats = [("65+", "putters sold worldwide"),
             ("70%+", "custom-built orders"),
             ("~65%", "gross margin at retail")]
    for num, lbl in stats:
        txt(c, num, ML, y, BOLD, 52, RED)
        txt(c, lbl, ML + 240, y + 10, REG, 26, LGRAY)
        y -= 68

    snum(c, 5)

def s06(c):
    """Go-to-Market Strategy"""
    bg(c)
    right_img(c, "IMG_7793", "cover")
    label(c, "GO-TO-MARKET STRATEGY")

    y = H - 290
    strategies = [
        ("DIRECT TO CONSUMER",
         "kohort.studio webstore \u2014 global shipping, direct relationship with every customer."),
        ("SOCIAL & DIGITAL",
         "@kohortstudios on Instagram \u2014 content-driven brand building, organic community growth."),
        ("OFFLINE PRESENCE",
         "Golf course partnerships for in-person merchandising, fittings, and demo days."),
        ("TOUR & TRADE",
         "PGA / LPGA Tour presence. 2027 PGA Show \u2014 own exhibitor booth at the industry\u2019s premier trade show."),
    ]
    for title, desc in strategies:
        # Red dot
        c.setFillColor(RED)
        c.circle(ML + 8, y + 10, 6, fill=1, stroke=0)
        txt(c, title, ML + 30, y, BOLD, 34, WHITE)
        y -= 10
        y = wtxt(c, desc, ML + 30, y, REG, 28, LGRAY, TEXT_W - 30, 40)
        y -= 40
    snum(c, 6)

def s07(c):
    """Competitive Analysis"""
    bg(c)
    right_img(c, "Generated with Kive", "cover")
    label(c, "COMPETITIVE LANDSCAPE")

    y = H - 290

    # KOHORT first (hero position)
    txt(c, "KOHORT", ML, y, BOLD, 56, RED)
    txt(c, "$475 \u2013 $750", ML + 400, y + 5, BOLD, 36, WHITE)
    y -= 50
    bullets = [
        "3D Printed 316L Stainless Steel",
        "Full performance + aesthetics customization",
        "Built to order, USGA Conforming",
    ]
    for b in bullets:
        c.setFillColor(RED)
        c.circle(ML + 8, y + 9, 4, fill=1, stroke=0)
        txt(c, b, ML + 26, y, REG, 28, WHITE)
        y -= 42

    y -= 40
    hline(c, ML, y + 10, TEXT_W, HexColor("#222222"), 1)
    y -= 30

    # Tech-Forward
    txt(c, "TECH-FORWARD", ML, y, BOLD, 32, LGRAY)
    txt(c, "$300 \u2013 $800", ML + 400, y, REG, 28, GRAY)
    y -= 42
    for comp in ["Cobra Golf (Puma)", "L.A.B GOLF", "LA GOLF"]:
        txt(c, comp, ML + 26, y, REG, 26, GRAY)
        y -= 34
    txt(c, "Limited aesthetics customization", ML + 26, y, REG, 22, HexColor("#444444"))
    y -= 60

    # Milled / Handcrafted
    txt(c, "MILLED / HANDCRAFTED", ML, y, BOLD, 32, LGRAY)
    txt(c, "$1,000 \u2013 $15,000", ML + 530, y, REG, 28, GRAY)
    y -= 42
    for comp in ["Scotty Cameron Circle T", "Toulon Small Batch", "Bettinardi Tour Dept."]:
        txt(c, comp, ML + 26, y, REG, 26, GRAY)
        y -= 34
    txt(c, "Limited availability & innovation", ML + 26, y, REG, 22, HexColor("#444444"))

    # Summary at bottom
    y -= 60
    wtxt(c, "KOHORT bridges the gap \u2014 exclusivity of high-end makers, innovation of tech-forward brands. Enabled by 3D printing.",
         ML, y, BOLD, 28, WHITE, TEXT_W, 40)
    snum(c, 7)

def s08(c):
    """Team"""
    bg(c)
    right_img(c, "head size approx", "cover")
    label(c, "THE TEAM")

    y = H - 290
    txt(c, "CHRIS KIM", ML, y, BOLD, 64, WHITE)
    y -= 55
    txt(c, "Founder & Designer", ML, y, REG, 34, RED)
    y -= 75

    creds = [
        "B.S. Industrial Design",
        "M.E.M. Yale School of the Environment (in progress)",
        "Expertise in metal 3D printing & stainless steel manufacturing",
        "Sole operator \u2014 design, production, sales, fulfillment",
    ]
    for cr in creds:
        c.setFillColor(RED)
        c.circle(ML + 7, y + 10, 5, fill=1, stroke=0)
        txt(c, cr, ML + 28, y, REG, 28, LGRAY)
        y -= 48

    y -= 50
    hline(c, ML, y + 10, 600, RED, 2)
    y -= 40
    txt(c, "MANUFACTURING PARTNERS", ML, y, BOLD, 32, WHITE)
    y -= 55
    txt(c, "Putter Heads", ML, y, BOLD, 28, RED)
    txt(c, "Hokkaido, Japan", ML + 280, y, REG, 28, LGRAY)
    y -= 48
    txt(c, "Headcovers", ML, y, BOLD, 28, RED)
    txt(c, "Guangdong, China", ML + 280, y, REG, 28, LGRAY)

    y -= 70
    txt(c, "GROWTH PLAN", ML, y, BOLD, 32, WHITE)
    y -= 50
    for item in ["Tour representatives for PGA / LPGA visibility",
                 "Finishing specialists for premium surface treatments"]:
        c.setFillColor(RED)
        c.circle(ML + 7, y + 10, 5, fill=1, stroke=0)
        txt(c, item, ML + 28, y, REG, 28, LGRAY)
        y -= 48
    snum(c, 8)

def s09(c):
    """Traction & Milestones"""
    bg(c)
    right_img(c, "Kod (1)", "cover")
    label(c, "TRACTION & MILESTONES")

    # Timeline
    y = H - 290
    milestones = [
        ("2025 Q1\u2013Q2", "Live Feedback Testing",
         "Harborside Intl GC & Five Iron Golf, Chicago", True),
        ("2025 Q4", "USGA Conforming Decision",
         "Official approval for tournament play", True),
        ("2025", "Tsai CITY Accelerator",
         "Fall Venture Accelerator program", True),
        ("2026 Q1", "PGA Show",
         "Independent sales rep engagement", True),
        ("2026", "Tsai CITY Summer Fellowship",
         "Additional capital for exhibitor booth", True),
        ("2027 Q1", "PGA Show \u2014 Exhibitor",
         "Own booth at the industry\u2019s premier trade show", False),
    ]

    lx = ML + 12  # vertical line x
    # Vertical line
    c.setStrokeColor(HexColor("#222222"))
    c.setLineWidth(2)
    c.line(lx, y + 15, lx, y - len(milestones) * 110 + 60)

    for date, title, desc, done in milestones:
        color = RED if done else LGRAY
        c.setFillColor(color)
        c.circle(lx, y + 6, 7, fill=1, stroke=0)
        txt(c, date, ML + 35, y + 5, BOLD, 22, color)
        txt(c, title, ML + 240, y + 5, BOLD, 28, WHITE)
        txt(c, desc, ML + 240, y - 26, REG, 22, GRAY)
        y -= 110

    # Key metrics below timeline
    y -= 30
    hline(c, ML, y + 10, 600, RED, 2)
    y -= 50

    for num, lbl in [("65+", "putters sold worldwide"),
                     ("70%+", "custom-built orders"),
                     ("5%+", "TOURSPEC / RESERVE tier")]:
        txt(c, num, ML, y, BOLD, 52, RED)
        txt(c, lbl, ML + 210, y + 10, REG, 26, LGRAY)
        y -= 62

    snum(c, 9)

def s10(c):
    """Impact & Ask"""
    bg(c)
    right_img(c, "untitled.138", "fit")
    label(c, "THE ASK")

    y = H - 280
    wtxt(c, "Additional funding will enable KOHORT Studios to:",
         ML, y, BOLD, 36, WHITE, TEXT_W, 50)
    y -= 80

    asks = [
        "Design and 3D print a new lineup of putters for the 2027 PGA Show",
        "Build a standout exhibitor booth at the industry\u2019s premier trade show",
        "Scale from sole operation to a team with tour reps and finishing specialists",
    ]
    for ask in asks:
        c.setFillColor(RED)
        c.circle(ML + 7, y + 10, 6, fill=1, stroke=0)
        y = wtxt(c, ask, ML + 30, y, REG, 30, LGRAY, TEXT_W - 30, 44)
        y -= 30

    # Divider
    y -= 30
    hline(c, ML, y + 15, 600, RED, 2.5)
    y -= 40

    # Logo & contact
    txt(c, "KOHORT STUDIOS", ML, y, LOGO, 54, WHITE)
    y -= 65
    txt(c, "kohort.studio", ML, y, BOLD, 32, RED)
    y -= 48
    txt(c, "@kohortstudios", ML, y, BOLD, 32, RED)
    y -= 60
    txt(c, "Chris Kim  |  Yale School of the Environment", ML, y, REG, 26, GRAY)
    snum(c, 10)

# ── MAIN ───────────────────────────────────────────────────────────

def main():
    c = canvas.Canvas(str(OUT), pagesize=(W, H))
    c.setTitle("KOHORT Studios \u2014 Yale Innovation Summit 2026")
    c.setAuthor("KOHORT Studios")

    slides = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]
    for i, fn in enumerate(slides):
        print(f"  Slide {i + 1}/10: {fn.__doc__}")
        fn(c)
        if i < len(slides) - 1:
            c.showPage()
    c.save()
    sz = os.path.getsize(OUT) / 1024 / 1024
    print(f"\n  Saved: {OUT}")
    print(f"  Size:  {sz:.1f} MB")

if __name__ == "__main__":
    main()
