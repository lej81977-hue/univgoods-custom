# custom.univgoods.kr — 유니브굿즈 커스텀 주문제작 전용몰

유니브굿즈 × 박사가운 공식대리점의 커스텀 주문제작 전용 정적 홈페이지입니다.
빌드 도구 없이 그대로 배포되는 순수 HTML/CSS/JS 사이트입니다.

## 구성

```
index.html                     단일 페이지 (KO/EN 전환, 앵커 섹션)
assets/css/style.css           디자인 시스템·레이아웃·반응형
assets/js/app.js               한/영 사전, 언어 전환, 폼 전송, 인터랙션
assets/fonts/                  제목용 세리프 서브셋 woff2 (55KB)
assets/img/                    사진(압축본), 로고, OG 이미지, 파비콘
assets/video/univgoods-promo.mp4   매장 2분 소개 영상 (115초 / 18MB, faststart)
robots.txt · sitemap.xml · CNAME · .nojekyll
tools/make_assets.py           사진·영상·OG 이미지 생성 스크립트 (재생성용)
tools/verify.py                headless Chromium 검증 스크립트
verify-*.png                   검증 스크린샷
```

## 섹션

1. Hero — 커스텀 주문제작 전용몰 (CTA: 시안·견적 요청 / 품목 보기)
2. 주문제작 소개 4원칙 → 품목 9종(카드 클릭 시 견적서로 이동) + 최소 수량 안내
3. 제작 과정 4단계 (상담·시안 → 샘플·견적 → 제작·검수 → 납품·정산)
4. 학위복 파트 — 제작·대여 / 케어 / 행사 운영 + 학과 QR 대여·반납 시스템 링크
5. 2분 소개 영상
6. 시설·자체 물류 + 학위수여식 현장 사진
7. 견적 문의 폼 (FormSubmit + mailto/전화 대체 경로)

## 배포

1. GitHub에서 공개 저장소 생성 (예: `univgoods-custom`).
2. 이 폴더를 그대로 push.
3. Settings → Pages → Source: `Deploy from a branch` / Branch: `main` (root).
4. Custom domain에 `custom.univgoods.kr` 입력 (CNAME 파일이 이미 포함되어 있음).
5. 도메인 DNS에 CNAME 레코드 추가:
   `custom` → `lej81977-hue.github.io`
6. DNS 전파 후 Pages의 `Enforce HTTPS`를 켭니다.

## 배포 전 확인 3가지

1. **저장소 생성** — GitHub 계정에 공개 저장소 `univgoods-custom`을 만든 뒤 push.
2. **QR 대여 시스템 링크** — 사이트의 `QR 대여 시스템 열기` 버튼은
   `https://lej81977-hue.github.io/univgoods-gone/` 를 가리킵니다.
   현재 이 주소는 **404**입니다(저장소 `lej81977-hue/univgoods-gone`에 GitHub Pages가 꺼져 있음).
   해당 저장소 Settings → Pages → Source: `Deploy from a branch` / `main` / `root` 로 켜면 살아납니다.
   주소가 달라지면 `index.html`의 링크 2곳(gown 섹션 버튼, 푸터)만 바꾸면 됩니다.
3. **FormSubmit 활성화** — 아래 항목 참고(첫 제출 때 수신 주소로 오는 활성화 메일 1회 확인).

## 견적 폼 (FormSubmit)

- 기본 수신 주소: `univgoods@naver.com` (`https://formsubmit.co/univgoods@naver.com`)
- JS가 `https://formsubmit.co/ajax/...`로 전송하고, 실패하면 `mailto:` + 전화(1688-0147) 안내로 대체합니다.
- **최초 1회**: FormSubmit이 수신 주소로 보내는 활성화 메일에서 링크를 눌러야 실제 전달이 시작됩니다.
  (활성화 전에는 전송이 실패로 처리되어 사이트가 이메일/전화 대체 안내를 보여 줍니다.)

## 재생성 · 검증

```bash
python3 tools/make_assets.py                       # 사진·영상·OG·파비콘 재생성
python3 -m http.server 8099 --bind 127.0.0.1 &     # 저장소 루트(또는 이 폴더)에서 서버 실행
python3 tools/verify.py                            # 데스크톱/모바일 스크린샷 + 자동 점검
```

검증 항목: 콘솔 오류·404, 이미지 로딩, 가로 넘침(데스크톱 1440 / 모바일 390), KO↔EN 사전 누락,
품목→폼 자동 입력, 폼 검증·mailto 본문 생성, 모바일 메뉴 동작.
