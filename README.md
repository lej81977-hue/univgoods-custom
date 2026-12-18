# sanjinimall.com — 유니브굿즈 univgoods

대학 학과·행사 담당자를 위한 제작 파트너 사이트입니다.
**석·박사 학위복 제작·대여 · 학교 점퍼 단체 제작 · 굿즈 각인·유학생 소량 굿즈 · 행사 선물세트** 네 가지 업무를
시안 → 샘플 → 제작·검수 → 납품·정산 흐름으로 안내합니다.
빌드 도구 없이 그대로 배포되는 순수 HTML/CSS/JS 사이트입니다.

## 구성

```
index.html                     단일 페이지 (KO/EN 전환, 앵커 섹션)
admin.html                     관리자 화면 (학과·유니머니·학위복·납품 자료 관리, 비밀번호 잠금)
assets/css/style.css           디자인 시스템·레이아웃·반응형
assets/css/admin.css           관리자 화면 전용 스타일
assets/js/config.js            설정 — API_URL 을 채우면 실서버 모드 (docs/admin-backend.md)
assets/js/store.js             데이터 연결층 (로컬 localStorage ↔ Supabase/Apps Script)
assets/js/seed-data.js         시연용 기본 학과 3곳
assets/js/admin.js             관리자 화면 동작
assets/js/app.js               한/영 사전, 언어 전환, 영상 카드 미리보기, 품목→문의 자동 입력, 폼 전송, 담당자 인증
assets/img/                    로고 4종·파비콘·OG 카드 (사진 없음 — Hero는 타이포 + 요약 표)
robots.txt · sitemap.xml · CNAME · .nojekyll
docs/admin-backend.md          관리자 화면 · DB 연결 안내 (Supabase SQL / Apps Script 전체)
tools/make_assets.py           로고·파비콘·OG 카드 재생성
tools/verify.py                headless Chromium 검증 스크립트 (로컬)
tools/verify_admin.py          관리자 화면 검증 (모의 API 포함)
tools/verify_live.py           배포된 https://sanjinimall.com 라이브 검증
verify-*.png                   검증 스크린샷
```

## 섹션

디자인 방향: **순백 · 고딕 · 산뜻한 민트** — 순백(#FFFFFF) 바탕에 아주 맑은 연민트 서피스(#F4FDFC·#E8FBF9),
본문 차콜(#18181B)·보조 회색(#52525B), 포인트는 밝은 민트(#4FD1C5)와 진한 민트(#0F2926) 두 단계만 씁니다.
모든 글자는 Pretendard/Noto Sans KR 고딕체(세리프 없음), 선은 쿨그레이(#E5E7EB) 헤어라인,
카드·버튼·입력은 8~12px 라운드로 정리했습니다. 부산대 블루·노란/골드 바는 쓰지 않습니다.

페이지 순서: **소개 → 상품 안내 → 진행 절차(납품 결제·행정 서류) → 상담·문의 → 유니머니(조용히 접힌 한 줄)**.

1. Hero `#top` — 왼쪽 카탈로그 제목·소개와 CTA, 오른쪽 ‘상품 안내 바로가기’ 3줄(키캡에 유니브굿즈 포장상자 로고를 흰 상자 · 리본만 파랑/주황/노랑)
2. 상품 안내 `#items` — 첫 화면 바로 다음. 6개 상품을 쇼케이스 하나로(중복 섹션 없음) — 데스크톱 3열 × 2줄, 태블릿 2열, 모바일 1열
   · 학위복은 연민트 카탈로그 플레이트(상품명·구성·‘촬영본 준비 중’)로 표기
   · 상장케이스·학위기·상장내지·상패는 실제 제작·납품한 상패 사례 사진 두 장(`assets/img/plaque-crystal.jpg` 크리스탈 상패 · `assets/img/plaque-wood.jpg` 원목 추대패, 판면 문구는 ‘부산대학교 ○○○○’)을 같은 구조(3초 교차 전환 · 점 표시 · ‘실제 제작 사례 · 사진 2장’, 모달에서는 ‘전체’ 탭 없이 **크리스탈 감사패 / 원목 추대패** 제품 탭으로 나눠 각각 크게 봅니다
   · 학교 점퍼는 실제 제작·납품 사례 사진 8장(`assets/img/jacket-front.jpg` 착용 앞면 · `jacket-back.jpg` 착용 뒷면 · `jacket-embroidery.jpg` 등판 자수 · `jacket-open-front.jpg` 앞면 상세 · `jacket-patch-p.jpg` 가슴 와펜 · `jacket-sleeve-crest.jpg` 소매 엠블럼 · `jacket-sleeve-pnu.jpg` 소매 자수 · `jacket-lining.jpg` 안감 마감)을 `.reel__media--cycle` 로 묶어 app.js 가 3초마다 다음 사진으로 넘기고 점 8개가 따라가는 구조(‘실제 제작 사례 · 사진 8장’). 두 장짜리 카드의 CSS 교차 전환(`reelPhotoSwap`)과 달리 장수가 늘어도 같은 코드로 돈다. 모달 구성 항목은 ‘간절기 야구복 점퍼 — 네이비 몸판 · 흰색 소매 배색, 스냅 여밈’·‘가슴 와펜 · 소매 엠블럼 · 소매·등판 영문 자수’·‘탄탄한 겉감 · 부드러운 안감 마감, 밴딩 소매·밑단’ 등 5줄로 정리(KO/EN)
   · 굿즈 각인·소량 굿즈는 실제 제작 사례 사진 두 장(`assets/img/goods-engraving-case.jpg` 구성 전체 · `assets/img/goods-engraving-packed.jpg` 포장 완료)을 카드에 꽉 차게 깔고 3초씩 교차 전환 · ‘실제 제작 사례 · 사진 2장 · 영상 1건’ 배지(움직임 줄이기 설정이면 첫 장만 고정). 모달에서는 사진 두 장(`자수 타월 · 텀블러 세트`) 옆에 `아이리버 칫솔 살균기` 탭이 붙어 그 제품 회전 영상(`assets/video/goods-iriver-sterilizer.mp4`, 1:1 · 8.5초 · 무음)을 보여 줍니다
   · 행사 선물세트는 실제 제작 영상(`assets/video/gift-set.mp4`)이 테두리 안에서 무음 반복 재생
   · 산지니 탈인형 대여는 실제 안내문·포스터로 만든 세로 영상(`assets/video/sanjini-mascot.mp4`)과 발전재단 기부·요금 안내
   · 카드마다 핵심 배지(박사가운 공식대리점 / 유학생 안내 한국어·English 등)와 ‘실제 납품 사례 보기’(구성 모달)
   · 프레임을 누르면 담백한 라이트박스 모달: 구성 안내 + 1688-0147 전화 버튼 (굿즈 각인·학교 점퍼·상장/상패는 사진을 비율 그대로 크게 보여 주고, 아래 썸네일 버튼으로 바꿔 보는 모달 — 세로 사진은 사진 칸을 넓게 여는 `modal--photo-vert`). 학교 점퍼는 사진 8장이라 썸네일을 `mgallery__thumbs--many` 로 4열 두 줄(그림 위·라벨 아래)로 접고 390px 에서는 그림과 라벨을 한 줄에 붙여 3열로 접는다. 좌우 화살표로도 넘어간다
3. 진행 절차 `#process` — 4단계 카드(상담·견적 → 시안·샘플 → 제작·검수 → 납품·정산)
   · 그 아래: 납품 현장 카드 단말기 결제 안내 + 행정 서류 5종 체크리스트(정산 실무를 진행 절차와 한 자리에)
4. 상담 · 문의 `#contact` — 왼쪽 연락처·주소·결제·행정 서류 표 + 오른쪽 FormSubmit 문의 폼
5. 유니머니 `#unimoney` — 푸터 바로 위. **기본은 접힌 한 줄 바**(“이미 등록된 학과·기관 담당자이신가요? / 기관 담당자 인증 열기” — 2026-12-15 사용자 요청으로 접힌 바·인증 게이트에서 ‘유니머니’ 글자를 뺐습니다)
   · 토글을 누르거나 `#unimoney` 해시로 들어오면 스르르 펼쳐집니다: 왼쪽 유니머니 제도 3단계·보안 원칙 3가지, 오른쪽 학과 코드 조회 카드와 차감 내역 표
     (데모 코드 `DEMO-A101`, `DEMO-B202`, `DEMO-C303` / 데이터는 `assets/js/seed-data.js`, 관리자 화면에서 고친 값은 `store.js`가 localStorage에 보관)
   · 상단 내비게이션에는 ‘학과 안내’로 바로 걸어 두었습니다(클릭하면 이 영역으로 내려가며 자동으로 펼쳐짐). 푸터 메뉴에는 넣지 않습니다.

## 모달 갤러리 · 세부 제품 탭 (2026-12-16)

한 상품 안에 사진이 계속 쌓이지 않도록, 대표 상품 모달(`#reelModal`)은 **세부 제품 탭** 안에서 미디어를 봅니다.
카드 HTML에 적어 둔 값만 읽어 그리므로, 제품·사진·영상을 더할 때는 `index.html`만 고치면 됩니다(스크립트 수정 없음).

```html
<article class="reel reel--photo" ...>
  <button class="reel__media reel__media--photo" ...>
    <img class="reel__photo" src="assets/img/goods-engraving-case.jpg" data-label="goods.shot.full"
         data-product="자수 타월 · 텀블러 세트" data-product-en="Embroidered towel &amp; tumbler set"
         alt="…" data-i18n-alt="goods.photoAlt">
  </button>
  <!-- 영상은 모달에서만 쓰므로 숨김 상자에 적는다 -->
  <div class="reel__clips" hidden>
    <video class="reel__clip" data-src="assets/video/ceramic-cup.mp4" data-poster="assets/img/ceramic-cup.jpg"
           data-label="cup.shot.spin" data-product="도자기 잔" data-product-en="Ceramic cup"></video>
  </div>
</article>
```

| 속성 | 뜻 |
|---|---|
| `data-product` / `data-product-en` | 세부 제품 이름. 같은 이름을 단 항목이 한 탭으로 묶이고, 적힌 차례대로 탭 줄(`.mgallery__tabs`)이 생긴다(‘전체’ 탭은 두지 않는다) |
| `data-group` / `data-group-en` | 같은 제품 안의 묶음(예: 착용샷 · 자수·디테일). 한 제품에 묶음이 둘 이상이면 사진 아래에 보기 필터(`전체 (8) · 착용샷 (2) · 자수·디테일 (6)`)가 생긴다 |
| `data-label` | 썸네일 이름이자 큰 사진 아래 설명(`.mgallery__cap`). `app.js` I18N 사전 키 |
| `data-shots-label` (카드) | 썸네일 묶음의 aria-label 키(필터로 걸러 보는 중에는 일반 문구 `photo.shots`를 쓴다) |

- 탭을 고르면 그 제품의 사진·영상만 크게 보이고, 썸네일 · 좌우 화살표 · 설명이 함께 바뀝니다. 필터로 걸러 본 상태에서도 화살표는 그 묶음 안에서만 돕니다.
- 영상(`.reel__clip`, mp4)도 같은 탭의 미디어가 됩니다 — 큰 칸에서는 `controls`·무음·반복으로 바로 재생되고, 썸네일에 포스터와 `영상` 표시가 붙습니다.
- 제품 표기가 없는 사진은 첫 제품 탭에 담기므로 화면에서 사라지지 않습니다.
- 적용 현황: 굿즈 각인 = `자수 타월 · 텀블러 세트`(구성 전체 · 포장 완료 2장) · `아이리버 칫솔 살균기`(회전 영상 1건) 2탭 / 학교 점퍼 = `간절기 야구복 점퍼` 1탭 안에서 전체 (8) · 착용샷 (2) · 자수·디테일 (6) / 상장·상패 = `크리스탈 감사패` · `원목 추대패` 2탭(탭마다 한 장). 학위복 · 행사 선물세트 · 산지니 탈인형은 영상 하나짜리라 탭 없이 그대로입니다.
- KO/EN은 탭·필터·설명 모두 함께 바뀝니다(제품·묶음 이름은 `data-*-en`, 나머지는 I18N 사전). 모달을 연 채로 언어를 바꿔도 그 자리에서 다시 그려집니다.

## 언어

- 헤더 `KO | EN` 버튼, `?lang=en` 쿼리, `localStorage('ug-lang')` 순으로 적용됩니다.
- 헤더 메뉴는 `학과 안내 · 상담 · 문의` 두 가지입니다(진행 절차·상품 안내 링크는 헤더에서 빼고 푸터 메뉴에만 남김). 유니머니 토글 문구도 KO/EN 모두 번역됩니다.
- 문구는 모두 `assets/js/app.js`의 `I18N` 사전에 있습니다. HTML의 `data-i18n*` 속성 키와 사전 키가 일치해야 합니다.

## 문의 폼 (Supabase 저장 + FormSubmit 메일)

- 접수는 **Supabase `public.sj_inquiries`** 에 먼저 저장됩니다(`submit_inquiry`). 저장이 성공해야 `문의가 정상 접수되었습니다. 확인 후 빠르게 연락드리겠습니다.` 가 뜨고 폼이 비워집니다.
- 수신 `univgoods@naver.com` (`https://formsubmit.co/univgoods@naver.com`) 메일 사본은 **저장 성공 뒤 숨은 iframe 으로 조용히** 나갑니다(POST). 그 요청이 실패해도 접수 결과에는 영향이 없습니다.
  · FormSubmit은 아직 활성화 전이거나 외부 페이지 호출을 막는 경우(CORS·X-Frame-Options) 메일이 오지 않을 수 있습니다. **접수는 항상 DB에 남으니 관리자 문의 내역을 기준으로 보십시오.**
- 저장이 실패하면 `mailto:` + 전화(1688-0147) 대체 경로를 안내합니다.
- 접수된 문의는 `admin.html` → **`📩 문의 내역`** 탭에서 보고, `확인 완료` 표시나 `삭제`를 할 수 있습니다(미확인 건수는 탭 옆 배지).
- 서버 없이(로컬 모드) 열면 문의는 그 브라우저의 `localStorage('sanjinimall.inquiries.v1')` 에만 쌓입니다.
- **메일 사본**은 FormSubmit이 보내는 활성화 메일에서 **최초 1회** 링크를 눌러야 실제 전달됩니다(저장은 그와 무관).

## 학과별 납품 자료 (2026-12-17)

- 관리자가 학과별 **납품 사진 · 납품서 · 영상**을 올리고, 그 학과 담당자가 코드·비밀번호로 들어왔을 때만 보입니다.
- **올린 때부터 7일**(기본값, 1~365일로 바꿀 수 있음)이 지나면 담당자 화면에서는 자동으로 사라지고 관리자 화면에만 남습니다.
- 관리자 `admin.html` → **`📦 납품 자료`** 탭: 목록(공개 중 · `D-n` / 기간 만료) · `+ 납품 자료 추가` · `수정` · `송출 중지` · `기간 연장 +7일` · `관리자 미리보기`(10분) · `삭제`.
- **`송출 중지`**: 공개 중인 카드에만 보입니다. 누르면 확인 한 번 뒤 지금 바로 담당자 화면에서 내려갑니다(기간 만료로 전환, `admin_delivery_hide` — `visible_until` 을 1초 전으로). 파일은 지우지 않으므로 같은 카드의 `기간 연장 +7일` 로 언제든 다시 송출할 수 있습니다.
- **`수정`**: 카드의 `수정`을 누르면 같은 추가 폼이 "납품 자료 수정" 모드로 열리고 학과·제목·메모·주문일이 채워집니다. 공개 기간은 수정으로 바뀌지 않아 그 칸은 숨습니다. 파일은 새로 고른 것만 기존 파일 **뒤에 더해지고**(기존 파일 빼기·교체는 아직 없음), 저장하면 담당자 화면에도 바로 반영됩니다. `admin_delivery_save({id, ..., files})` 한 번으로 저장합니다.
- 담당자 화면은 `index.html` → `#unimoney` 인증 후 `📦 납품 자료` 블록: 사진 그리드(누르면 원본) · 영상 재생 · 납품서 링크. `새로고침` 때 함께 갱신됩니다.
- **도용 방지(2026-12-18)**: 블록 위에 "확인용으로만 제공 · 무단 복제·저장·유포·상업적 도용 금지" 안내 배너를 두고, 사진·영상에는 **접속한 학과 코드 워터마크**(`UNIV-23 · 확인용 · 무단 유포 금지`)를 옅게 깔았습니다. 사진·영상 영역은 우클릭·끌기·길게 눌러 저장이 막히고(`user-select:none`, `-webkit-touch-callout:none`, `img { pointer-events:none }`), 영상은 `controlsList="nodownload" disablePictureInPicture` 입니다. **납품서(PDF·문서) 링크는 담당자가 받아야 하므로 막지 않습니다.**
- 파일은 **비공개 버킷 `sj-deliveries`** 에 올리고 볼 때만 1시간짜리 서명 주소를 받습니다. 한 파일 100MB 까지.
- 서버 자원·API 계약·SQL: [`docs/admin-backend.md` 11장](docs/admin-backend.md), [`docs/sql/deliveries_setup.sql`](docs/sql/deliveries_setup.sql).

## 유니머니 (UniMoney)

- 금액(원) 대신 쓰는 학과 전용 예치 한도 단위입니다. 학과 코드 조회는 **데모 데이터**로만 동작하며 서버·API 호출이 없습니다.
- 실제 운영 시 코드별 한도·차감 내역은 별도 관리(스프레드시트·백엔드)가 필요합니다.
- 데모 코드는 학과별 이용 항목(`features: { unimoney, gown }`)에 따라 열리는 패널이 다릅니다.

  | 코드 / 비밀번호 | 학과 | 유니머니 | 학위복 보유현황 | 화면 |
  |---|---|---|---|---|
  | `DEMO-A101` / `1234` | 공학계열 A학과 | O | O | 2단(잔여 한도·제도 안내 + 보유현황) |
  | `DEMO-B202` / `5678` | 인문계열 B학과 | O | X | 1단(잔여 한도·제도 안내만) |
  | `DEMO-C303` / `9012` | 자연계열 C학과 | X | O | 1단(보유현황만) |

  쓰지 않는 패널은 DOM에서 빼 두므로 빈 칸이 남지 않고, 격자는 `.um-open--single`로 1단(최대 820px 중앙)이 됩니다.
  인증을 풀면(`잠그기`) 원래 2단 구성으로 돌아갑니다. 데이터는 `assets/js/seed-data.js`(시연) 또는 서버(`store.js`).
- 코드 오입력·미등록 코드는 안내 문구만 보여 주고 조회하지 않습니다.
- `assets/js/config.js` 의 `API_URL` 을 채우면 서버 모드로 전환되고, 그때는 체험용 칩이 숨겨지며 서버가 학과 인증을 검증합니다.

## 관리자 화면 (admin.html)

- 주소: `https://sanjinimall.com/admin.html` — `noindex` + `robots.txt` 차단, 잠금 전에는 학과 자료가 DOM에도 없습니다.
- `assets/js/config.js` 는 지금 **실서버(Supabase) 모드**입니다: `API_URL` = `https://yuihxgpbsfyqvfsuqcms.supabase.co/rest/v1`, `API_MODE` = `supabase`, `API_KEY` = anon 키. 관리자 비밀번호는 서버(`sj_settings`)에만 있고 클라이언트 파일에는 없습니다(`ADMIN_PASSWORD: ""`).
- 시연(로컬) 모드가 필요하면 `config.js` 의 `API_URL` 을 비우거나, 검증 스크립트처럼 `window.SJ_CONFIG_OVERRIDE = { API_URL: "", ADMIN_PASSWORD: "..." }` 를 페이지 앞에 주입합니다. 시연 모드 기본 비밀번호는 공개 파일이므로 시연 전용입니다.
- 학과 추가(코드·비밀번호·사용 항목 체크박스: 유니머니 · 학위복) · 유니머니 부여 한도와 차감 내역(금액은 천 단위 콤마) · 학위복 보유 수량(대여 가능·대여불가 자동 판정) · 담당자 안내 문구 원클릭 복사 · JSON 백업/불러오기.
- **석사 후드 · 모자**: 학위복 패널 표 아래에 `후드 (공학 주황)` · `후드 (자연 노랑)` · `모자 (학사모)` 수량을 넣습니다. 담당자 화면에서는 석사 학위복 카드 안에 `후드(주황) 35개 · 후드(노랑) 9개 · 모자 44개` 배지로 보이고(모두 0이면 배지 없음, 영문은 `Hood (Orange) 35` …), 저장은 `sj_dept_json`/`admin_save` 의 `accessories: { hood_orange, hood_yellow, cap }` 로 오갑니다.
- **담당자 정보**는 기본 정보(비밀번호 아래)에 담당자명·연락처·이메일 세 칸, **회계담당자 정보 + 메모/비고**는 사용 항목(유니머니·학위복) 패널을 모두 지난 **제일 끝 섹션**에 있습니다. 두 묶음 모두 담당자 화면에는 나오지 않고 관리자만 봅니다. 저장은 `sj_dept_json`/`admin_save` 의 `contact: {name, phone, email}` · `acct: {name, phone, email}` · `memo` 로 오갑니다.
- 왼쪽 목록 검색(`#admSearch`)은 학과명·코드뿐 아니라 담당자·회계담당자의 이름·연락처·이메일로도 찾습니다.
- 사용 항목은 라디오 3종이 아니라 **항목별 체크박스**로 켜고 끕니다(켜진 항목만 담당자 화면·상단 태그·목록 배지에 나옵니다). 둘 다 끄면 경고가 뜨고 저장이 막힙니다. 항목을 늘리려면 `admin.js` 의 `FEAT_LABEL`·`FEAT_ORDER` 에 한 줄만 더합니다.
- 학과 삭제는 상단 고정 액션 바(`학과 삭제`, 빨간 테두리)에서 스크롤 없이 바로 합니다 — 확인창을 거쳐 `admin_delete` 로 목록·DB에서 함께 지우고, 새로 추가 중인 학과에는 버튼이 나오지 않습니다.
- 중복 방지: 학과 코드가 겹치면 입력칸 아래 빨간 경고가 뜨고 저장이 막힙니다. 학과명이 같으면(공백 무시) 경고 + 저장 시 확인창, 비밀번호가 같으면 주황 경고(저장은 허용)가 뜹니다. `새로 발급`은 다른 학과와 겹치지 않는 비밀번호를 만듭니다. 학과 코드를 바꿔 저장하면 서버에서도 옛 코드를 지워(`admin_delete`) 같은 학과가 두 개로 남지 않습니다.
- 저장 위치: 시연 모드는 이 브라우저의 localStorage, 서버 모드는 Supabase/Apps Script. 자세한 연결 방법과 서버 코드는 [docs/admin-backend.md](docs/admin-backend.md).

## 재생성 · 검증

```bash
python3 tools/make_assets.py                       # 로고·파비콘·OG 카드 재생성
python3 -m http.server 8099 --bind 127.0.0.1 &     # 저장소 루트에서 서버 실행
python3 tools/verify.py                            # 데스크톱/모바일 스크린샷 + 자동 점검
LD_LIBRARY_PATH=/workspace/tools-libs python3 tools/verify_admin.py   # 관리자 화면 + 서버 모드(모의 API) 점검
LD_LIBRARY_PATH=/workspace/.libs2 python3 tools/verify_live.py   # 라이브(배포본) 점검 + verify-live-um-*.png
SJ_DEPT_CODE=... SJ_DEPT_PW=... LD_LIBRARY_PATH=/workspace/.libs2 python3 tools/verify_live.py   # 실제 학과 코드로 인증까지
```

로컬 검증은 `python3 -m http.server 8099 --bind 127.0.0.1`을 /workspace에서 띄운 뒤 실행합니다.
`tools/verify.py` · `tools/verify_admin.py` 의 시연 모드 구간은 `SJ_CONFIG_OVERRIDE` 로 브라우저에만 로컬 모드를 주입해 검사합니다(라이브 설정과 무관).
라이브 검증은 캐시 버전(`?v=`)·서버 모드 표시·체험용 칩 숨김·없는 코드 거절, 학과 코드를 넘기면 실제 인증(학위복만 학과의 유니머니·안내 비표시,
1단 배치)까지 확인하고 `verify-live-um-gate.png`(와 필요 시 `verify-live-um-dept.png`)를 남깁니다.

검증 항목: 콘솔 오류·404, 이미지 로딩, 가로 넘침(데스크톱 1440 / 모바일 390),
이전 배색(#C49B4B·#0F1F38·#F8F7F4·#24302C 등)과 폐기 클래스(core__no·reel__badge·reel__film·item__ico 등) 잔존 여부,
민트 토큰(#14B8A6·#0D7A6E·#F2FBF9·#E5E7EB) 사용과 세리프 잔존 여부, 버튼·카드 라운드 8~12px,
바탕색(순백·연민트)과 카드 그림자 미사용, KO↔EN 사전 누락, 상품 안내 4종과 라이트박스 모달(구성·반응 포인트·Escape 닫기·모달→문의 폼),
품목→폼 자동 입력(문의 구분 포함), 폼 검증·mailto 본문, 모바일 메뉴,
금지 표현('부산대'·'산지니'·'PNU'·'윙바디'·'QR 대여') 잔존 여부, 유니머니 데모 코드 조회(잔여·내역 표·미등록 코드 안내),
섹션 순서(`top → items → process → contact → unimoney`), 유니머니 기본 접힘 → 토글로 펼침 → 다시 접힘, `#unimoney` 해시 자동 펼침,
납품 결제·행정 서류가 진행 절차 안에 있는지, 상단 메뉴가 `학과 안내 · 상담 · 문의` 둘뿐이고 `학과 안내`를 누르면
`#unimoney` 로 내려가 펼쳐지는지, 키캡 세 장이 파랑·주황·노랑 리본 박스(흰 상자)인지.
모달 갤러리의 세부 제품 탭(제품 탭·보기 필터·설명·썸네일·화살표가 함께 바뀌는지, 새 제품 탭과 mp4 항목이 같은 구조로 붙는지)도 함께 봅니다.
`check()`로 표시되는 항목 중 하나라도 실패하면 스크립트가 종료 코드 1로 끝납니다.

주요 검증 스크린샷: `verify-desktop*.png`, `verify-mobile*.png`, `verify-sec-items.png`(상품 안내),
`verify-sec-process.png`(진행 절차 + 납품 결제·서류), `verify-sec-unimoney.png`(접힌 한 줄) · `verify-sec-unimoney-open.png`(펼침) ·
`verify-unimoney-hash.png`(`#unimoney` 자동 펼침), `verify-mobile-unimoney*.png`,
`verify-showcase.png`(영상 카드 4종), `verify-showcase-modal.png`, `verify-showcase-mobile.png`.

## 배포

GitHub 저장소 `lej81977-hue/univgoods-custom`, `main` 브랜치 루트를 GitHub Pages로 배포하며
`CNAME`(sanjinimall.com)으로 커스텀 도메인이 연결되어 있습니다. `git push origin main` 후
Actions/Pages 빌드가 끝나면 https://sanjinimall.com 에 반영됩니다.
