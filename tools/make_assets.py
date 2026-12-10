#!/usr/bin/env python3
"""Build web assets for custom.univgoods.kr from the store's own photo library.

Run from the repository root:  python3 tools/make_assets.py
Sources (not copied into the repo): the godown/facility photos used for the
promo film, and the cleaned site photos in work/baksagaunsa/promo/v6.
"""
import os
import subprocess
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = "/workspace"
SRC = ROOT + "/work/baksagaunsa/0.박사가운사/학위복_공장시스템/"
V6 = ROOT + "/work/baksagaunsa/promo/v6/"
A = ROOT + "/work/baksagaunsa/promo/v6/assets/"
OUT = ROOT + "/work/univgoods-custom/assets/img"
VIDEO_SRC = ROOT + "/downloads/univgoods-baksagaunsa-store-2min-web.mp4"

FONT_R = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_S = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"


def crop(src, dst, ratio, width, box_hint=None, quality=82):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    tw, th = ratio
    target = tw / th
    if W / H > target:                     # too wide -> crop width
        nw = int(H * target)
        x = box_hint[0] if box_hint else (W - nw) // 2
        x = max(0, min(W - nw, x))
        im = im.crop((x, 0, x + nw, H))
    else:                                  # too tall -> crop height
        nh = int(W / target)
        y = box_hint[1] if box_hint else (H - nh) // 2
        y = max(0, min(H - nh, y))
        im = im.crop((0, y, W, y + nh))
    h = int(width / target)
    im = im.resize((width, h), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
    print(os.path.basename(dst), im.size, f"{os.path.getsize(dst)//1024}KB")


def og_image():
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (12, 35, 55))
    d = ImageDraw.Draw(im)
    # gold glow + hairline grid
    for i in range(70):
        r = 560 - i * 8
        if r < 40:
            break
        a = 5 + i // 4
        d.ellipse([W - 190 - r, -r + 40, W - 190 + r, r + 40], fill=(12 + a, 35 + a, 55 + a))
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(16, 42, 65), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(16, 42, 65), width=1)

    logo = Image.open(A + "logo_univgoods_light.png").convert("RGBA")
    lw = 300
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (72, 58), logo)

    fs = ImageFont.truetype(FONT_S, 62)
    fr = ImageFont.truetype(FONT_R, 25)
    fm = ImageFont.truetype(FONT_R, 20)

    d.text((74, 268), "커스텀 주문제작 전용몰", font=fs, fill=(255, 255, 255))
    d.line([(76, 356), (188, 356)], fill=(198, 161, 91), width=3)
    d.text((74, 384), "학위기 케이스 · 에코백 · 텀블러 · 키링 · 자수 타올 · 다식접시",
           font=fr, fill=(223, 196, 140))
    d.text((74, 428), "박사가운 공식대리점 · 학위복 제작 · 대여 · 케어 · 학위수여식 운영",
           font=fr, fill=(214, 224, 233))
    d.text((74, 540), "custom.univgoods.kr", font=fm, fill=(198, 161, 91))
    d.text((430, 540), "고객센터 1688-0147", font=fm, fill=(214, 224, 233))
    im.save(OUT + "/og-image.jpg", "JPEG", quality=88, optimize=True)
    print("og-image.jpg", im.size)


def favicons():
    src = Image.open(A + "logo_univgoods.png").convert("RGB")
    # gift-box mark sits in the upper middle of the lockup
    box = src.crop((int(src.width * .34), 0, int(src.width * .66), int(src.height * .55)))
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
        canvas = Image.new("RGB", (size, size), (12, 35, 55))
        pad = int(size * .16)
        bw = size - pad * 2
        bh = int(box.height * bw / box.width)
        if bh > bw:
            bh = bw
            bw = int(box.width * bh / box.height)
        canvas.paste(box.resize((bw, bh), Image.LANCZOS), ((size - bw) // 2, (size - bh) // 2))
        canvas.save(OUT + "/" + name, "PNG", optimize=True)
        print(name, size)


def poster_and_video():
    os.makedirs(OUT + "/../video", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "25", "-i", VIDEO_SRC,
                    "-frames:v", "1", "-vf", "scale=1280:-2", OUT + "/video-poster.jpg"], check=True)
    print("video-poster.jpg", os.path.getsize(OUT + "/video-poster.jpg") // 1024, "KB")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VIDEO_SRC, "-c", "copy",
                    "-movflags", "+faststart",
                    ROOT + "/work/univgoods-custom/assets/video/univgoods-promo.mp4"], check=True)
    print("univgoods-promo.mp4",
          os.path.getsize(ROOT + "/work/univgoods-custom/assets/video/univgoods-promo.mp4") // 1024, "KB")


def logos():
    base = Image.open(A + "logo_univgoods.png").convert("RGB").resize((408, 182), Image.LANCZOS)
    base.save(OUT + "/logo-univgoods.png", "PNG", optimize=True)
    # the same lockup multiplied onto the page's paper colour, so the header needs no blend mode
    ImageChops.multiply(base, Image.new("RGB", base.size, (252, 250, 245)))\
        .save(OUT + "/logo-univgoods-paper.png", "PNG", optimize=True)
    light = Image.open(A + "logo_univgoods_light.png").convert("RGBA").resize((408, 182), Image.LANCZOS)
    light.save(OUT + "/logo-univgoods-light.png", "PNG", optimize=True)
    print("logos ok")


def main():
    os.makedirs(OUT, exist_ok=True)
    # hero — gown hall aisle (no readable labels), 5:4
    crop(SRC + "KakaoTalk_20261207_173220235.jpg", OUT + "/hero-gown.jpg", (5, 4), 1250)
    # facility mosaic
    crop(SRC + "KakaoTalk_20261207_173217886.jpg", OUT + "/facility-storage.jpg", (4, 3), 1100)
    crop(SRC + "KakaoTalk_20261207_173210567.jpg", OUT + "/facility-zone.jpg", (4, 3), 1100)
    crop(SRC + "KakaoTalk_20261207_173216861.jpg", OUT + "/facility-dehumidifier.jpg", (4, 3), 1100)
    crop(V6 + "../v2/motion/frameA_laundry.png", OUT + "/facility-packing.jpg", (4, 3), 1100)
    # ceremony
    crop(A + "p08_4_clean.jpg", OUT + "/event-booth.jpg", (21, 9), 1400)
    crop(A + "p17_photozone_orig.jpg", OUT + "/event-photozone.jpg", (4, 3), 900)
    crop(A + "s19_sanjini_clean.jpg", OUT + "/event-mascot.jpg", (4, 3), 900)
    # vehicles
    crop(V6 + "veh_wing_truck.png", OUT + "/veh-wing.jpg", (16, 9), 1200, quality=84)
    crop(V6 + "veh_vans.png", OUT + "/veh-vans.jpg", (16, 9), 1200, quality=84)
    logos()
    favicons()
    og_image()
    poster_and_video()


if __name__ == "__main__":
    main()
