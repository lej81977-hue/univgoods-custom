#!/usr/bin/env python3
"""Build the brand assets used by sanjinimall.com.

    python3 tools/make_assets.py

Outputs (assets/img/): logo lockups, favicons and the Open Graph card.
Source lockups: work/baksagaunsa/promo/v6/assets/logo_univgoods*.png
The page uses no photographs — the hero is a typographic layout with a summary
table — so this script only builds the marks and the social card.
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = "/workspace"
A = ROOT + "/work/baksagaunsa/promo/v6/assets/"
OUT = ROOT + "/work/univgoods-custom/assets/img"

FONT_R = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_S = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"

BG = (248, 247, 244)      # 오프화이트 바탕
WARM = (239, 236, 230)
INK = (27, 26, 24)        # 딥 차콜 글자
MUTED = (102, 99, 93)
LINE = (221, 217, 208)
GRID = (241, 238, 232)
ACCENT = (36, 48, 44)     # 딥 포레스트 (한 색만)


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
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # 1px hairline grid — 카탈로그 종이 느낌
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)

    logo = Image.open(OUT + "/logo-univgoods-header.png").convert("RGB")
    lw = 250
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    # 바탕과 같은 색은 투명하게 — 격자선이 로고 뒤로 이어지도록
    mask = ImageChops.difference(logo, Image.new("RGB", logo.size, BG)).convert("L")
    mask = mask.point(lambda v: 255 if v > 12 else 0)
    im.paste(logo, (70, 52), mask)

    max_w = W - 148
    d.rectangle([74, 254, 82, 262], fill=ACCENT)
    fk = ImageFont.truetype(FONT_R, 18)
    d.text((94, 247), "대학 굿즈 전문 기업 · 학과·행사 담당자 제작 파트너", font=fk, fill=MUTED)

    headline = "학위복 · 과잠 · 굿즈 각인"
    fs = fit(d, headline, FONT_S, 54, 34, max_w)
    d.text((72, 290), headline, font=fs, fill=INK)
    d.text((72, 290 + fs.size + 20), "행사 선물세트까지", font=fs, fill=INK)

    y = 290 + (fs.size + 20) * 2 + 26
    d.line([(72, y), (W - 72, y)], fill=LINE, width=1)

    fr = fit(d, "석·박사 학위복 · 학교 점퍼(과잠) · 굿즈 각인 · 행사 선물세트", FONT_R, 21, 16, max_w)
    d.text((72, y + 24), "석·박사 학위복 · 학교 점퍼(과잠) · 굿즈 각인 · 행사 선물세트", font=fr, fill=MUTED)

    fm = ImageFont.truetype(FONT_R, 18)
    d.text((72, H - 58), "sanjinmall.com", font=fm, fill=INK)
    d.text((330, H - 58), "1688-0147 · univgoods@naver.com", font=fm, fill=MUTED)

    im.save(OUT + "/og-image.jpg", "JPEG", quality=90, optimize=True)
    print("og-image.jpg", im.size)


def favicons():
    src = Image.open(A + "logo_univgoods.png").convert("RGB")
    # gift-box mark sits in the upper middle of the lockup
    box = src.crop((int(src.width * .34), 0, int(src.width * .66), int(src.height * .55)))
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
        canvas = Image.new("RGB", (size, size), INK)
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
    # 현재 헤더 바탕색(#F8F7F4)에 맞춘 잠금 이미지
    ImageChops.multiply(base, Image.new("RGB", base.size, BG))\
        .save(OUT + "/logo-univgoods-header.png", "PNG", optimize=True)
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
