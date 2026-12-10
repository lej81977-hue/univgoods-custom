#!/usr/bin/env python3
"""Build the brand assets used by sanjinimall.com.

    python3 tools/make_assets.py

Outputs (assets/img/): logo lockups, favicons and the Open Graph card.
Source lockups: work/baksagaunsa/promo/v6/assets/logo_univgoods*.png
The page uses no photographs — the hero is a typographic / card layout — so
this script only builds the marks and the social card.
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = "/workspace"
A = ROOT + "/work/baksagaunsa/promo/v6/assets/"
OUT = ROOT + "/work/univgoods-custom/assets/img"

FONT_R = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_S = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"

NAVY = (12, 35, 55)
GOLD = (198, 161, 91)
GOLD_2 = (223, 196, 140)
WHITE = (255, 255, 255)
TEXT_2 = (214, 224, 233)


def fit(draw, text, font_path, start, min_size, max_width):
    """Largest size <= start whose rendered width fits max_width."""
    size = start
    while size > min_size:
        f = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(font_path, min_size)


def og_image():
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)

    # soft gold glow, right side
    for i in range(70):
        r = 560 - i * 8
        if r < 40:
            break
        a = 5 + i // 4
        d.ellipse([W - 190 - r, -r + 40, W - 190 + r, r + 40], fill=(12 + a, 35 + a, 55 + a))
    # hairline grid
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(16, 42, 65), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(16, 42, 65), width=1)

    logo = Image.open(A + "logo_univgoods_light.png").convert("RGBA")
    lw = 280
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (72, 52), logo)

    max_w = W - 148
    fk = ImageFont.truetype(FONT_R, 19)
    d.text((74, 236), "대학 굿즈 전문 기업 · 학과·행사 담당자 제작 파트너", font=fk, fill=GOLD)

    headline = "학위복 · 과잠 · 굿즈 각인"
    fs = fit(d, headline, FONT_S, 60, 40, max_w)
    d.text((72, 268), headline, font=fs, fill=WHITE)
    d.line([(76, 358), (188, 358)], fill=GOLD, width=3)

    l1 = "석·박사 학위복 제작·대여 · 학교 점퍼(과잠) 단체 제작"
    l2 = "굿즈 각인 · 행사 선물세트 · 유학생 소량 굿즈"
    fr = fit(d, l1, FONT_R, 25, 17, max_w)
    d.text((74, 388), l1, font=fr, fill=GOLD_2)
    d.text((74, 430), l2, font=fr, fill=TEXT_2)

    fm = ImageFont.truetype(FONT_R, 20)
    d.text((74, 540), "sanjinimall.com", font=fm, fill=GOLD)
    d.text((360, 540), "대학 굿즈 전문 기업", font=fm, fill=TEXT_2)
    d.text((650, 540), "1688-0147", font=fm, fill=TEXT_2)

    im.save(OUT + "/og-image.jpg", "JPEG", quality=88, optimize=True)
    print("og-image.jpg", im.size)


def favicons():
    src = Image.open(A + "logo_univgoods.png").convert("RGB")
    # gift-box mark sits in the upper middle of the lockup
    box = src.crop((int(src.width * .34), 0, int(src.width * .66), int(src.height * .55)))
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
        canvas = Image.new("RGB", (size, size), NAVY)
        pad = int(size * .16)
        bw = size - pad * 2
        bh = int(box.height * bw / box.width)
        if bh > bw:
            bh = bw
            bw = int(box.width * bh / box.height)
        canvas.paste(box.resize((bw, bh), Image.LANCZOS), ((size - bw) // 2, (size - bh) // 2))
        canvas.save(OUT + "/" + name, "PNG", optimize=True)
        print(name, size)


def logos():
    base = Image.open(A + "logo_univgoods.png").convert("RGB").resize((408, 182), Image.LANCZOS)
    base.save(OUT + "/logo-univgoods.png", "PNG", optimize=True)
    # same lockup multiplied onto the page's paper colour, so the header needs no blend mode
    ImageChops.multiply(base, Image.new("RGB", base.size, (252, 250, 245)))\
        .save(OUT + "/logo-univgoods-paper.png", "PNG", optimize=True)
    light = Image.open(A + "logo_univgoods_light.png").convert("RGBA").resize((408, 182), Image.LANCZOS)
    light.save(OUT + "/logo-univgoods-light.png", "PNG", optimize=True)
    print("logos ok")


def main():
    os.makedirs(OUT, exist_ok=True)
    logos()
    favicons()
    og_image()


if __name__ == "__main__":
    main()
