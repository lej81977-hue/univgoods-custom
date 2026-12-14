#!/usr/bin/env python3
"""유니브굿즈 선물상자 로고의 리본 색만 바꾼 키캡용 이미지 3종 생성.

원본: work/baksagaunsa/promo/v6/assets/logo_univgoods.png (816x364, 흰 상자 + 빨강 리본)
결과: assets/img/box-blue.png, box-orange.png, box-yellow.png
      — 흰 포장상자는 그대로, 리본만 파랑 · 주황 · 노랑으로 바꾸고 배경은 투명.
사용: python3 tools/make_box_ribbons.py   (저장소 루트에서 실행)
"""
import colorsys
import os
from collections import deque

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "..", "baksagaunsa", "promo", "v6", "assets", "logo_univgoods.png")
OUT_DIR = os.path.join(ROOT, "assets", "img")

# 리본 목표 색 (H 0~1, S 0~1, V 0~1)
TARGETS = {
    "box-blue.png": (0.600, 0.90, 1.00),    # 파랑 약 216° · #1a6fe8 계열
    "box-orange.png": (0.067, 0.92, 1.00),  # 주황 약 24° · #fb6a12 계열
    "box-yellow.png": (0.133, 0.94, 1.00),  # 노랑 약 48° · #f7cc10 계열
}


def crop_box(src):
    """로고 위쪽의 선물상자만 잘라 흰 배경 여백을 없앤다."""
    w, h = src.size
    raw = src.crop((int(w * 0.30), 0, int(w * 0.72), int(h * 0.58))).convert("RGB")
    px = raw.load()
    xs, ys = [], []
    for y in range(raw.height):
        for x in range(raw.width):
            r, g, b = px[x, y]
            if r < 240 or g < 240 or b < 240:
                xs.append(x)
                ys.append(y)
    pad = 3
    box = raw.crop((max(0, min(xs) - pad), max(0, min(ys) - pad),
                    min(raw.width, max(xs) + pad + 1), min(raw.height, max(ys) + pad + 1)))
    return box.convert("RGBA")


def clear_background(img):
    """가장자리에서 번져 들어오는 흰 픽셀만 투명하게 (상자 안쪽 흰 면은 보존)."""
    w, h = img.size
    px = img.load()
    seen = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or seen[y][x]:
            continue
        seen[y][x] = True
        r, g, b, a = px[x, y]
        # 번져 나가는 대상은 '아주 밝은' 픽셀만 — 상자 윤곽에서 멈춘다
        if r > 236 and g > 236 and b > 236:
            px[x, y] = (r, g, b, 0)
            q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return img


def is_ribbon(r, g, b):
    """빨강 리본 픽셀 판별 — 빨강이 다른 채널보다 확실히 높고 채도가 있는 경우."""
    if r < 90:
        return False
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if s < 0.22:
        return False
    return h >= 0.93 or h <= 0.075


def recolor(img, hue, sat, val):
    """리본 픽셀만 색상(hue)을 바꾸되 원본의 명암(입체감)은 그대로 살린다."""
    out = img.copy()
    w, h = out.size
    src_px = img.load()
    px = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = src_px[x, y]
            if a == 0 or not is_ribbon(r, g, b):
                continue
            _, s0, v0 = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            # 하이라이트(밝고 채도 낮은 부분)는 흰색 쪽으로, 나머지는 목표 색 음영으로
            hl = max(0.0, min(1.0, (v0 - 0.72) / 0.28)) * max(0.0, min(1.0, (0.75 - s0) / 0.5))
            ns = min(1.0, sat * (0.55 + 0.45 * min(1.0, s0 / 0.7)))
            nv = min(1.0, val * (0.55 + 0.45 * v0))
            nr, ng, nb = colorsys.hsv_to_rgb(hue, ns, nv)
            nr = nr * 255 * (1 - hl) + 255 * hl
            ng = ng * 255 * (1 - hl) + 255 * hl
            nb = nb * 255 * (1 - hl) + 255 * hl
            px[x, y] = (int(nr + .5), int(ng + .5), int(nb + .5), a)
    return out


def main():
    src = Image.open(SRC).convert("RGB")
    box = clear_background(crop_box(src))
    # 키캡 34x31 CSS px — 고해상도(3x) 화면에서도 선명하도록 폭 110px 정도로 저장
    out_w = 110
    out_h = max(1, round(box.height * out_w / box.width))
    for name, (hue, sat, val) in TARGETS.items():
        out = recolor(box, hue, sat, val).resize((out_w, out_h), Image.LANCZOS)
        path = os.path.join(OUT_DIR, name)
        out.save(path, optimize=True)
        print(f"{name}: {out.size} -> {path}")


if __name__ == "__main__":
    main()
