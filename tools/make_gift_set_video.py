#!/usr/bin/env python3
"""행사 선물세트 실제 제작 사례 영상(9:16)을 ffmpeg으로 만든다.

실제 촬영 사진 5장을 그대로 사용한다(AI 재생성·변형 없음).
- 프레임 720x1280, 사진은 잘라내지 않고 중앙에 배치
- 배경: 같은 사진을 크게 흐린 색면 + 딥 네이비 블렌드 (사진이 프레임에 묻히지 않게)
- 은은한 켄번즈 줌/패닝 + 0.5초 크로스페이드, 오디오 없음
- 결과: assets/video/gift-set.mp4, assets/img/gift-set-poster.jpg

    python3 tools/make_gift_set_video.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATT = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "attachments", "2026-12-10")
TMP = os.path.join(ROOT, ".tmp", "gift")
OUT_VIDEO = os.path.join(ROOT, "assets", "video", "gift-set.mp4")
OUT_POSTER = os.path.join(ROOT, "assets", "img", "gift-set-poster.jpg")

W, H = 720, 1280            # 출력 프레임
SS = 2                      # zoompan 지터 방지용 슈퍼샘플 배율
CW, CH = W * SS, H * SS
PHOTO = 1320                # 사진 한 변 (1440x2560 캔버스 기준)
PHOTO_X = 60
PHOTO_Y = 620               # 상하 여백을 고르게
NAVY = "0x0b1d2e"
GOLD = "0xE3C892"

FPS = 30
CLIP = 2.8                  # 슬라이드 한 장 길이(초)
FADE = 0.5                  # 크로스페이드 길이(초)
N = int(round(CLIP * FPS))  # 슬라이드 프레임 수

# (파일, z 시작, z 끝, 팬 x 시작, 팬 x 끝, 팬 y 시작, 팬 y 끝)
SLIDES = [
    ("1000087612-d819b09e75ea4361a84f1171d60d3c6d.jpg", 1.000, 1.055, 0.00, 0.15, 0.00, -0.10),
    ("1000087614-df5f43a1f14a451db470b04ed3e724f2.jpg", 1.055, 1.000, 0.10, -0.10, 0.00, 0.00),
    ("1000087687-229e5ac6103e4da88ed07e0dff089b0a.jpg", 1.000, 1.050, -0.20, 0.20, 0.05, 0.00),
    ("1000087613-373d6c91463549739edd90dee04b9b8f.jpg", 1.040, 1.000, 0.20, -0.20, 0.00, 0.00),
    ("20261127_164847-868dd815b8d44c48a444b69b7eddb3bc.jpg", 1.000, 1.060, 0.00, 0.00, 0.10, -0.15),
]


def p(t):
    return f"(in/{N - 1})"


def slide_filter(z0, z1, px0, px1, py0, py1):
    """한 장의 사진을 720x1280 켄번즈 클립으로 만드는 필터 체인."""
    z = f"{z0}+({z1 - z0})*{p('')}"
    sx = f"(iw-iw/zoom)*({0.5 + 0.5 * px0}+({0.5 * (px1 - px0)})*{p('')})"
    sy = f"(ih-ih/zoom)*({0.5 + 0.5 * py0}+({0.5 * (py1 - py0)})*{p('')})"
    return (
        # 배경: 같은 사진을 아주 작게 줄여 흐린 뒤 다시 키워 매끈한 색면으로
        f"[0:v]scale=1440:2560:force_original_aspect_ratio=increase,crop=1440:2560,setsar=1,"
        f"scale=72:128:flags=area,gblur=sigma=10,scale=1440:2560:flags=bicubic,"
        f"eq=brightness=-0.10:contrast=1.0:saturation=0.8[bg];"
        # 딥 네이비 블렌드
        f"[bg][1:v]blend=all_expr='A*0.60+B*0.40'[tone];"
        # 사진(원본 그대로, 크롭 없음) + 금색 헤어라인 + 부드러운 그림자
        f"[0:v]scale={PHOTO}:{PHOTO}:force_original_aspect_ratio=decrease,setsar=1,format=rgba,"
        f"split=2[ph][shadow_src];"
        f"[shadow_src]colorchannelmixer=rr=0:gg=0:bb=0,"
        f"pad={PHOTO + 120}:{PHOTO + 120}:60:60:color=black@0,boxblur=26:2[shadow];"
        f"[tone][shadow]overlay={PHOTO_X - 60}:{PHOTO_Y - 60}:format=auto[base];"
        f"[ph]drawbox=x=0:y=0:w=iw:h=ih:color={GOLD}@0.7:t=3[frame];"
        f"[base][frame]overlay={PHOTO_X}:{PHOTO_Y}:format=auto,"
        # 켄번즈
        f"scale={CW}:{CH}:flags=lanczos,"
        f"zoompan=z='{z}':x='{sx}':y='{sy}':d=1:s={W}x{H}:fps={FPS},"
        f"format=yuv420p[v]"
    )


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_VIDEO), exist_ok=True)

    clips = []
    for i, (name, z0, z1, px0, px1, py0, py1) in enumerate(SLIDES, start=1):
        src = os.path.join(ATT, name)
        if not os.path.exists(src):
            sys.exit(f"missing photo: {src}")
        out = os.path.join(TMP, f"slide{i}.mp4")
        run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-framerate", str(FPS), "-t", str(CLIP), "-i", src,
            "-f", "lavfi", "-i", f"color=c={NAVY}:s=1440x2560:d={CLIP}",
            "-filter_complex", slide_filter(z0, z1, px0, px1, py0, py1),
            "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "14",
            "-preset", "veryfast", "-pix_fmt", "yuv420p", out,
        ])
        clips.append(out)

    # 크로스페이드로 이어 붙이기
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    chain, prev = [], "[0:v]"
    offset = CLIP - FADE
    for idx in range(1, len(clips)):
        out = f"[x{idx}]"
        chain.append(f"{prev}[{idx}:v]xfade=transition=fade:duration={FADE}:offset={offset:.2f}{out}")
        prev = out
        offset += CLIP - FADE
    filt = ";".join(chain)

    # 사진(JPEG, full range)을 웹 표준 BT.709 limited range로 정규화해 어디서나 같은 밝기로 보이게
    norm = (f"{prev}scale=in_range=full:out_range=limited:out_color_matrix=bt709,"
            "format=yuv420p[vo]")
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs,
        "-filter_complex", filt + ";" + norm, "-map", "[vo]", "-an",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-crf", "24", "-preset", "slow", "-g", "60",
        "-movflags", "+faststart", OUT_VIDEO,
    ])

    # 포스터(첫 장면, 사진이 다 들어온 시점)
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", "0.6", "-i", OUT_VIDEO, "-frames:v", "1",
        "-vf", f"scale={W}:{H}", "-q:v", "3", OUT_POSTER,
    ])

    size = os.path.getsize(OUT_VIDEO)
    print(f"video  {OUT_VIDEO}  {size / 1024 / 1024:.2f} MB")
    print(f"poster {OUT_POSTER}  {os.path.getsize(OUT_POSTER) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
