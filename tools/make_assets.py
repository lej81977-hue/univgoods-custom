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
FONT_B = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf"
if not os.path.exists(FONT_B):
    FONT_B = FONT_R

BG = (255, 255, 255)        # 순백 바탕
MINT_50 = (242, 251, 249)   # 아주 맑은 연민트 서피스
MINT_100 = (230, 250, 246)  # 밝은 민트 틴트
MINT = (20, 184, 166)       # 메인 민트
MINT_INK = (13, 122, 110)   # 진한 민트
INK = (24, 24, 27)          # 차콜 글자
MUTED = (82, 82, 91)
MUTED_2 = (113, 113, 122)
LINE = (229, 231, 235)


def dtext(d, xy, text, font, fill, bold=1):
    """Noto Sans KR ships regular only here, so thicken the stem by a hair."""
    d.text(xy, text, font=font, fill=fill, stroke_width=bold, stroke_fill=fill)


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

    # 오른쪽 위의 아주 옅은 민트 원 — 순백을 해치지 않는 정도로만
    d.ellipse([860, -260, 1420, 300], fill=MINT_50)
    d.ellipse([1010, -140, 1300, 150], fill=MINT_100)

    logo = Image.open(OUT + "/logo-univgoods-header.png").convert("RGB")
    lw = 210
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (72, 46))

    max_w = W - 148

    # 킥커 — 민트 점 + 진한 민트 글자
    d.rounded_rectangle([74, 262, 84, 272], radius=2, fill=MINT)
    fk = ImageFont.truetype(FONT_B, 18)
    dtext(d, (96, 251), "대학 굿즈 전문 기업 · 학과·행사 담당자 제작 파트너", fk, MINT_INK, 1)

    headline = "학위복 · 과잠 · 굿즈 각인"
    fs = fit(d, headline, FONT_B, 58, 34, max_w)
    dtext(d, (72, 298), headline, fs, INK, 2)
    dtext(d, (72, 298 + int(fs.size * 1.3)), "행사 선물세트까지", fs, INK, 2)

    y = 298 + int(fs.size * 1.3) * 2 + 18
    d.rounded_rectangle([72, y, 128, y + 4], radius=2, fill=MINT)

    fr = fit(d, "석·박사 학위복 · 학교 점퍼(과잠) · 굿즈 각인 · 행사 선물세트", FONT_R, 21, 16, max_w)
    d.text((72, y + 26), "석·박사 학위복 · 학교 점퍼(과잠) · 굿즈 각인 · 행사 선물세트", font=fr, fill=MUTED)

    d.line([(72, H - 96), (W - 72, H - 96)], fill=LINE, width=1)
    fb = ImageFont.truetype(FONT_B, 19)
    dtext(d, (72, H - 70), "sanjinmall.com", fb, MINT_INK, 1)
    fm = ImageFont.truetype(FONT_R, 18)
    d.text((330, H - 69), "1688-0147 · univgoods@naver.com", font=fm, fill=MUTED_2)

    d.rectangle([0, H - 6, W, H], fill=MINT)

    im.save(OUT + "/og-image.jpg", "JPEG", quality=92, optimize=True)
    print("og-image.jpg", im.size)


def favicons():
    src = Image.open(A + "logo_univgoods.png").convert("RGB")
    # gift-box mark sits in the upper middle of the lockup
    box = src.crop((int(src.width * .34), 0, int(src.width * .66), int(src.height * .55)))
    # 흰 바탕을 투명하게 — 민트 타일 위에 상자만 얹는다
    key = ImageChops.difference(box, Image.new("RGB", box.size, (255, 255, 255))).convert("L")
    mask = key.point(lambda v: 255 if v > 14 else 0)
    rgba = box.convert("RGBA")
    rgba.putalpha(mask)
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
        canvas = Image.new("RGB", (size, size), MINT_INK)
        pad = int(size * .18)
        bw = size - pad * 2
        bh = int(box.height * bw / box.width)
        if bh > bw:
            bh = bw
            bw = int(box.width * bh / box.height)
        art = rgba.resize((bw, bh), Image.LANCZOS)
        canvas.paste(art, ((size - bw) // 2, (size - bh) // 2), art)
        canvas.save(OUT + "/" + name, "PNG", optimize=True)
        print(name, size)


def logos():
    # 순백 바탕 위에 그대로 놓이는 잠금 이미지 (원본 바탕이 흰색)
    base = Image.open(A + "logo_univgoods.png").convert("RGB").resize((408, 182), Image.LANCZOS)
    base.save(OUT + "/logo-univgoods.png", "PNG", optimize=True)
    base.save(OUT + "/logo-univgoods-paper.png", "PNG", optimize=True)
    base.save(OUT + "/logo-univgoods-header.png", "PNG", optimize=True)
    # 연민트 바닥(푸터)에 놓을 때 흰 사각형이 보이지 않도록 바탕색을 곱해 둔다
    ImageChops.multiply(base, Image.new("RGB", base.size, MINT_50))\
        .save(OUT + "/logo-univgoods-mint.png", "PNG", optimize=True)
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
