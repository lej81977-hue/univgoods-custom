# sanjinimall.com — 유니브굿즈 univgoods

대학 학과·행사 담당자를 위한 제작 파트너 사이트입니다.
**석·박사 학위복 제작·대여 · 학교 점퍼(과잠) 단체 제작 · 굿즈 각인·유학생 소량 굿즈 · 행사 선물세트** 네 가지 업무를
시안 → 샘플 → 제작·검수 → 납품·정산 흐름으로 안내합니다.
빌드 도구 없이 그대로 배포되는 순수 HTML/CSS/JS 사이트입니다.

## 구성

```
index.html                     단일 페이지 (KO/EN 전환, 앵커 섹션)
assets/css/style.css           디자인 시스템·레이아웃·반응형
assets/js/app.js               한/영 사전, 언어 전환, 영상 카드 미리보기, 품목→문의 자동 입력, 폼 전송
assets/img/                    로고 4종·파비콘·OG 카드 (사진 없음 — Hero는 타이포 + 요약 표)
robots.txt · sitemap.xml · CNAME · .nojekyll
tools/make_assets.py           로고·파비콘·OG 카드 재생성
tools/verify.py                headless Chromium 검증 스크립트
verify-*.png                   검증 스크린샷
```

## 섹션

디자인 방향: **순백 · 고딕 · 산뜻한 민트** — 순백(#FFFFFF) 바탕에 아주 맑은 연민트 서피스(#F4FDFC·#E8FBF9),
본문 차콜(#18181B)·보조 회색(#52525B), 포인트는 밝은 민트(#4FD1C5)와 진한 민트(#0F2926) 두 단계만 씁니다.
모든 글자는 Pretendard/Noto Sans KR 고딕체(세리프 없음), 선은 쿨그레이(#E5E7EB) 헤어라인,
카드·버튼·입력은 8~12px 라운드로 정리했습니다. 부산대 블루·노란/골드 바는 쓰지 않습니다.

1. Hero — 왼쪽 카탈로그 제목·소개와 CTA, 오른쪽 ‘한눈 요약’ 표(취급 영역·진행 범위·결제·행정 서류·소량·문의)
2. 정산 · 유니머니 `#unimoney` — 히어로 바로 아래(2번째 섹션). 연민트 바탕.
   · 왼쪽: 유니머니 제도 3단계·보안 원칙 3가지 / 오른쪽: 학과 코드 조회 카드와 차감 내역 표
     (데모 코드 `DEMO-A101`, `DEMO-B202` / 데이터는 `assets/js/app.js`의 `UMDATA`)
   · 아래: 납품 현장 카드 단말기 결제 안내 + 행정 서류 5종 체크리스트(정산을 한 섹션에 모음)
3. 상품 안내 `#items` — 4개 영역을 쇼케이스 하나로 통합(중복 섹션 없음)
   · 학위복 / 과잠 / 굿즈 각인은 연민트 카탈로그 플레이트(상품명·구성·‘촬영본 준비 중’)로 표기
   · 행사 선물세트는 실제 제작 영상(`assets/video/gift-set.mp4`)이 테두리 안에서 무음 반복 재생
   · 카드마다 핵심 배지(박사가운 공식대리점 / 유학생 안내 한국어·English 등)와 ‘전화 상담’ 바로가기
   · 프레임을 누르면 담백한 라이트박스 모달: 구성 · ‘받는 분이 먼저 보는 것’ · ‘이 상품으로 문의하기’
   · 그 아래 세부 품목은 4줄 표(영역·요약 + 품목 칩 12종)로 압축 — 칩을 누르면 문의 폼에 자동 입력 + 수량·견적 안내
4. 진행 절차 `#process` — 4단계 카드(상담·견적 → 시안·샘플 → 제작·검수 → 납품·정산)
5. 상담 · 문의 `#contact` — 왼쪽 연락처·주소·결제·행정 서류 표 + 오른쪽 FormSubmit 문의 폼

## 언어

- 헤더 `KO | EN` 버튼, `?lang=en` 쿼리, `localStorage('ug-lang')` 순으로 적용됩니다.
- `KO | EN` 바로 옆의 민트 `정산 안내` pill은 데스크톱·모바일 모두 헤더에 항상 노출되며 `#unimoney`로 이동합니다.
- 문구는 모두 `assets/js/app.js`의 `I18N` 사전에 있습니다. HTML의 `data-i18n*` 속성 키와 사전 키가 일치해야 합니다.

## 문의 폼 (FormSubmit)

- 수신 `univgoods@naver.com` (`https://formsubmit.co/univgoods@naver.com`), AJAX 전송 후 실패 시 `mailto:` + 전화(1688-0147) 대체 경로를 안내합니다.
- **최초 1회** FormSubmit이 보내는 활성화 메일에서 링크를 눌러야 실제 전달이 시작됩니다.

## 유니머니 (UniMoney)

- 금액(원) 대신 쓰는 학과 전용 예치 한도 단위입니다. 학과 코드 조회는 **데모 데이터**로만 동작하며 서버·API 호출이 없습니다.
- 실제 운영 시 코드별 한도·차감 내역은 별도 관리(스프레드시트·백엔드)가 필요합니다.
- 데모 코드: `DEMO-A101`(공학계열 A학과), `DEMO-B202`(인문계열 B학과). 데이터는 `assets/js/app.js`의 `UMDATA`.
- 코드 오입력·미등록 코드는 안내 문구만 보여 주고 조회하지 않습니다.

## 재생성 · 검증

```bash
python3 tools/make_assets.py                       # 로고·파비콘·OG 카드 재생성
python3 -m http.server 8099 --bind 127.0.0.1 &     # 저장소 루트에서 서버 실행
python3 tools/verify.py                            # 데스크톱/모바일 스크린샷 + 자동 점검
```

검증 항목: 콘솔 오류·404, 이미지 로딩, 가로 넘침(데스크톱 1440 / 모바일 390),
이전 배색(#C49B4B·#0F1F38·#F8F7F4·#24302C 등)과 폐기 클래스(core__no·reel__badge·reel__film·item__ico 등) 잔존 여부,
민트 토큰(#14B8A6·#0D7A6E·#F2FBF9·#E5E7EB) 사용과 세리프 잔존 여부, 버튼·카드 라운드 8~12px,
바탕색(순백·연민트)과 카드 그림자 미사용, KO↔EN 사전 누락, 상품 안내 4종과 라이트박스 모달(구성·반응 포인트·Escape 닫기·모달→문의 폼),
품목→폼 자동 입력(문의 구분 포함), 폼 검증·mailto 본문, 모바일 메뉴,
금지 표현('부산대'·'산지니'·'PNU'·'윙바디'·'QR 대여') 잔존 여부, 유니머니 데모 코드 조회(잔여·내역 표·미등록 코드 안내).

주요 검증 스크린샷: `verify-desktop*.png`, `verify-mobile*.png`, `verify-sec-items.png`(상품 안내 섹션),
`verify-showcase.png`(영상 카드 4종), `verify-showcase-modal.png`, `verify-showcase-mobile.png`.

## 배포

GitHub 저장소 `lej81977-hue/univgoods-custom`, `main` 브랜치 루트를 GitHub Pages로 배포하며
`CNAME`(sanjinimall.com)으로 커스텀 도메인이 연결되어 있습니다. `git push origin main` 후
Actions/Pages 빌드가 끝나면 https://sanjinimall.com 에 반영됩니다.
