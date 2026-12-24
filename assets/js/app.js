/* ==========================================================================
   유니브굿즈 univgoods — sanjinimall.com
   언어 전환 · 상품 구성 모달 · 유니머니 조회 · 문의 폼
   ========================================================================== */
(function () {
  "use strict";

  var I18N = {
    ko: {
      "a11y.skip": "본문으로 바로가기",
      "top.brand": "대학 굿즈 전문 기업 · 학과·행사 담당자를 위한 공간",
      "brand.name": "유니브굿즈",
      "nav.items": "상품 안내",
      "nav.process": "진행 절차",
      "nav.money": "정산 · 유니머니",
        "nav.contact": "상담 · 문의",
      "nav.dept": "학과 안내",

      "hero.title": "학위복 · 단체복 · 굿즈 각인<br>행사 선물세트까지",
      "hero.lead": "대학·학과·기관에 필요한 학위복 대여부터 단체복, 기념품, 행사 선물세트까지 예산에 맞게 유니브굿즈에서 준비해 드립니다. 일정과 수량만 알려 주시면 시안부터 납품·행정 서류까지 맞춰 드립니다.",
      "hero.cta1": "상담 · 견적 요청",
      "hero.cta2": "대표 상품 안내",
      "hero.chip1": "로고 파일만 주시면 시안까지",
      "hero.chip2": "시안 확인 후 제작",
      "hero.chip3": "납품 현장 카드 결제",
      "hero.scTitle": "상품 안내 바로가기",
      "hero.sc1": "오피스용품",
      "hero.sc2": "홍보물품",
      "hero.sc3": "학교몰 네이버스마트스토어",


      "show.title": "대표 상품 안내",

      "reel.pending": "촬영본 준비 중",
      "reel.open2": "구성 보기",
      "reel.live": "실제 제작 사례",
      "reel.live.photo": "실제 제작 사례 · 사진 2장",
      "reel.live.photo8": "실제 제작 사례 · 사진 8장",
      "reel.live.goodsclip": "실제 제작 사례 · 사진 2장 · 영상 1건",
      "reel.case": "실제 납품 사례 보기",
      "reel.close": "구성 닫기",
      "reel.open.gown": "학사 · 석사 · 박사 학위복 구성 열기",
      "reel.open.jacket": "학교 점퍼 실제 제작 사례 사진 8장 열기",
      "reel.open.goods": "굿즈 각인 실제 제작 사례 사진 2장 · 영상 1건 열기",
      "reel.open.cert": "상패 실제 제작 사례 사진 2장 열기",
      "reel.open.gift": "행사 선물세트 실제 제작 사례 영상 열기",
      "reel.open.sanjini": "산지니 탈인형 대여 안내 영상 열기",
      "reel.live.sanjini": "대여 안내 영상",
      "reel.rental": "대여 · 기부 안내 보기",
      "reel.open.welcome": "웰컴 기프트 제작 사례 영상 열기",

      "rd.kicker": "상품 구성",
      "rd.compose": "이렇게 구성됩니다",
      "rd.note": "지금 보시는 화면은 구성 안내입니다. 실제 납품·착용 촬영본이 준비되는 대로 이 자리에서 재생됩니다.",
      "um.state": "학과 코드를 조회하면 이곳에 잔여 유니머니와 출고·차감 내역이 표시됩니다.",
      "rd.note.actual": "실제 납품·제작 사례 영상입니다.",
      "rd.note.goods": "실제 납품한 구성입니다. 자수 타월 · 각인 텀블러 · 전용 패키지 박스로 보내드렸고, 아이리버 칫솔 살균기는 로고 각인본을 회전 영상으로 담았습니다.",
      "rd.note.jacket": "실제 제작·납품한 학교 점퍼 사례입니다. 간절기 야구복 점퍼로, 무지 착용 앞·뒷면에 등판 자수·가슴 와펜·소매 엠블럼·소매 자수·안감 마감까지 사진 8장으로 담았습니다.",
      "jacket.photoAlt": "학교 점퍼 실제 제작 사례 착용 앞면 — 네이비 몸판과 흰색 소매 배색, 앞여밈 스냅 단추",
      "jacket.photoAlt2": "학교 점퍼 실제 제작 사례 착용 뒷면 — 네이비 등판과 흰색 소매, 로고 자수 없는 무지 등판",
      "jacket.photoAlt3": "학교 점퍼 실제 제작 사례 등판 자수 — 네이비 등판에 흰색 실로 새긴 아치형 영문 문구와 엠블럼, 학과명 자수",
      "jacket.photoAlt4": "학교 점퍼 실제 제작 사례 앞면 상세 — 카라를 세운 앞여밈과 스냅 단추, 네이비 몸판과 흰색 소매, 안감까지 보이는 앞면",
      "jacket.photoAlt5": "학교 점퍼 실제 제작 사례 가슴 와펜 — 네이비 몸판 왼쪽 가슴의 흰색 자수 패치와 스냅 단추",
      "jacket.photoAlt6": "학교 점퍼 실제 제작 사례 소매 엠블럼 — 흰색 소매 가운데 원형 학교 문장 자수",
      "jacket.photoAlt7": "학교 점퍼 실제 제작 사례 소매 자수 — 흰색 소매에 남색 실로 새긴 영문 이니셜 자수",
      "jacket.photoAlt8": "학교 점퍼 실제 제작 사례 안감 마감 — 몸판 안쪽 어두운 안감과 봉제선 마감",
      "jacket.shot.front": "착용 앞면",
      "jacket.shot.back": "착용 뒷면",
      "jacket.shot.embroidery": "등판 자수",
      "jacket.shot.openFront": "앞면 상세",
      "jacket.shot.patch": "가슴 와펜",
      "jacket.shot.crest": "소매 엠블럼",
      "jacket.shot.sleeve": "소매 자수",
      "jacket.shot.lining": "안감 마감",
      "goods.photoAlt": "굿즈 각인 실제 제작 사례 구성 전체 — 자수 타월, 각인 텀블러, 전용 패키지 박스",
      "goods.photoAlt2": "굿즈 각인 실제 제작 사례 포장 완료 — 박스에 담아 포장을 마친 자수 타월과 각인 텀블러",
      "goods.shot.full": "구성 전체",
      "goods.shot.packed": "포장 완료",
      "goods.shot.sterilizer": "회전 영상",
      "cert.photoAlt": "상패 실제 제작 사례 크리스탈 감사패 — 붉은 벨벳을 깐 검정 케이스 안에서 원목 받침에 세운 투명 크리스탈 패, 판면에 감사 문구와 엠블럼 각인",
      "cert.photoAlt2": "상패 실제 제작 사례 원목 추대패 — 뚜껑을 연 원목 케이스 안 금색 내지에 추대 문구와 엠블럼을 새겨 넣은 추대패",
      "cert.shot.crystal": "크리스탈 상패",
      "cert.shot.wood": "원목 추대패",
      "rd.note.cert": "실제 제작·납품한 상패 사례입니다. 크리스탈 패·원목 추대패 외에도 일반 상장케이스·학위기·상장내지를 학교 양식에 맞춰 제작합니다.",
      "photo.shots": "사진 선택",
      "photo.shots8": "사진 8장 중 선택",
      "gal.products": "세부 제품",
      "gal.view": "보기",
      "gal.all": "전체",
      "gal.clip": "영상",
      "rd.caseKick": "실제 납품 사례",
      "rd.rentalKick": "탈인형 대여",
      "rd.rental": "대여 · 기부 안내",
      "rd.note.sanjini": "실제 대여 안내문과 포스터로 만든 영상입니다. 일정과 재고는 1688-0147로 문의해 주세요.",
      "rd.note.welcome": "실제 제작한 웰컴 기프트 세트 영상입니다. 실제 납품 시 색상과 구성은 달라질 수 있습니다.",

      "show.gown.t": "학사 · 석사 · 박사 학위복", "show.gown.tag": "제작 · 대여 · 케어",
      "show.gown.spec": "학위복 · 학위모 · 후드 · 숄 / 제작 · 대여 · 케어",
      "show.gown.lead": "사진에 그대로 남는 옷. 학교 규정과 사이즈를 먼저 맞춥니다.",
      "show.gown.flag": "박사가운 공식대리점",
      "show.gown.c1": "학위복 · 학위모 · 후드 · 숄 세트 구성",
      "show.gown.c2": "학교 규정 색상·기장에 맞춘 제작 또는 기간 대여",
      "show.gown.c3": "키·체형을 받아 사이즈 배분, 개별 포장",
      "show.gown.c4": "박사가운 공식대리점으로 진행",

      "show.jacket.t": "학교 점퍼", "show.jacket.tag": "단체 제작",
      "show.jacket.spec": "로고 자수 · 패치 / 사이즈 배분 · 개별 포장",
      "show.jacket.lead": "학교 행사에 함께 맞춰 입고 나서는 옷. 핏과 자수 마감을 먼저 봅니다.",
      "show.jacket.flag": "사이즈 실측 · 이름표 포장",
      "show.jacket.c1": "학교 행사 · 학과 · 단과대 단체 제작",
      "show.jacket.c2": "간절기 야구복 점퍼 — 네이비 몸판 · 흰색 소매 배색, 스냅 여밈",
      "show.jacket.c3": "가슴 와펜 · 소매 엠블럼 · 소매·등판 영문 자수",
      "show.jacket.c4": "탄탄한 겉감 · 부드러운 안감 마감, 밴딩 소매·밑단",
      "show.jacket.c5": "사이즈 실측 · 인원별 배분 · 이름표 개별 포장",

      "show.cert.t": "상장케이스 · 학위기 · 상장내지 · 상패", "show.cert.tag": "인쇄 · 맞춤 제작",
      "show.cert.spec": "일반 상장케이스 · 학위기 · 상장내지 · 상패",
      "show.cert.lead": "수여식과 학위수여식에 어울리는 품격 있는 맞춤 제작.",
      "show.cert.flag": "학교 로고 금박 · 내지 인쇄",
      "show.cert.c1": "일반 상장케이스 (벨벳 · 레자 · 맞춤 규격)",
      "show.cert.c2": "학위기 케이스 (학교 로고 금박 · 은박 인쇄)",
      "show.cert.c3": "상장내지 (규격 맞춤 인쇄 · 소량 및 대량 제작)",
      "show.cert.c4": "감사패 · 공로패 · 학위 기념 상패 (크리스탈 · 나무 · 금속 각인)",

      "show.goods.t": "굿즈 각인 · 소량 굿즈", "show.goods.tag": "각인 · 소량",
      "show.goods.spec": "텀블러 · 볼펜 · 키링 / 레이저 각인",
      "show.goods.lead": "받자마자 쓰는 물건. 손이 가는 품목부터 제안합니다.",
      "show.goods.flag": "유학생 안내 한국어 · English",
      "show.goods.c1": "텀블러 · 볼펜 · 키링 레이저 각인",
      "show.goods.c2": "에코백 · 스티커 · 자수 타올 · 다식접시 · 학위기 케이스",
      "show.goods.c3": "유학생 웰컴키트, 한국어·English 안내문",
      "show.goods.c4": "아이리버 휴대용 칫솔 살균기(UVC-LED) — 로고 각인 블루 · 화이트, 박스 · USB 케이블 구성",

      "show.gift.t": "행사 선물세트", "show.gift.tag": "주문제작",
      "show.gift.lead": "포장을 여는 순간의 격식. 내빈 앞에서 부끄럽지 않게.",
      "show.gift.flag": "포장 · 명찰 · 당일 배포",
      "show.gift.c1": "학회 · 세미나 · 동문 행사 답례품 구성",
      "show.gift.c2": "상자 · 완충 · 리본까지 포장 설계",
      "show.gift.c3": "수량 · 명찰 · 좌석 순서까지 정리해 당일 배포",

      "show.sanjini.t": "산지니 탈인형 대여", "show.sanjini.tag": "대여 · 발전재단 기부",
      "show.sanjini.lead": "대여 수익의 일부를 부산대학교 발전재단에 기부합니다. 교내 행사·축하 자리에 함께하세요.",
      "show.sanjini.flag": "수익 일부 발전재단 기부",
      "show.sanjini.c1": "대여 수익의 일부를 부산대학교 발전재단에 기부, 유니브굿즈는 부산대학교 후원의 집",
      "show.sanjini.c2": "대여비 1일 50,000원 · 연장 1일 +10,000원 · 연체 1일 +20,000원",
      "show.sanjini.c3": "평일·주말·공휴일 동일 적용, 주말·공휴일은 대여·반납 불가",
      "show.sanjini.c4": "평일 09:30~18:30 사전 협의한 교내 지정 장소에서 픽업·반납",
      "show.sanjini.c5": "대중교통 이동 불가, 화물·승합차 적재, 탈인형 최대 길이 약 85cm, 보조요원 배치 권장",
      "show.sanjini.c6": "스마트스토어 공지에서 신청 방법 보기",

      "show.welcome.t": "웰컴 기프트", "show.welcome.tag": "방문객 선물 · 주문제작",
      "show.welcome.lead": "방문객에게 건네는 첫인사. 박스를 여는 순간 학교가 먼저 반깁니다.",
      "show.welcome.flag": "캐릭터 인형 · Welcome 토퍼 · 학교 로고 스티커",
      "show.welcome.c1": "투명 아크릴 웰컴 박스 — 캐릭터 인형 · 조화 · 흰 랩핑",
      "show.welcome.c2": "Welcome 토퍼 — QR로 7개 언어 환영 페이지 연결",
      "show.welcome.c3": "학교 로고 스티커 · 교표 설명 카드",
      "show.welcome.c4": "기관 방문객 · 국제 교류 행사 선물로 주문제작",

      "moq.t": "수량과 견적 안내",
      "moq.d": "학위복·학교 점퍼·단체 굿즈는 수량과 재질, 인쇄·자수 방식에 따라 견적이 달라집니다. 소량 행사와 유학생 기념품은 적은 수량도 가능합니다. 희망 수량과 납기를 알려 주시면 시안과 견적을 함께 안내드립니다.",
      "moq.cta": "수량 상담하기",

      "proc.kicker": "진행 절차",
      "proc.title": "맡기시면 이렇게 진행됩니다",
      "proc.lead": "로고 파일만 주시면 나머지는 저희가 준비합니다. 각 단계마다 확인받고 진행하며, 납품 현장 결제와 행정 서류는 이어서 한눈에 확인하실 수 있습니다.",
      "proc.s1t": "상담 · 견적", "proc.s1d": "품목, 수량, 예산, 납기를 확인하고 견적서를 드립니다. 전화·이메일·방문 모두 가능합니다.",
      "proc.s1n": "필요 자료 · 로고(AI·PDF·PNG), 수량, 사용 날짜",
      "proc.s2t": "시안 · 샘플", "proc.s2d": "로고를 살린 시안을 먼저 보여 드리고, 확정되면 제작 진행됩니다.",
      "proc.s2n": "확인 사항 · 인쇄 위치, 색상, 재질",
      "proc.s3t": "제작 · 검수", "proc.s3d": "자수·각인·인쇄 후 수량과 품질을 검수하고, 개별 포장으로 정리합니다.",
      "proc.s3n": "확인 사항 · 검수 결과 공유",
      "proc.s4t": "납품 · 정산", "proc.s4d": "약속한 일정에 맞춰 납품하고, 납품 현장에서 카드 단말기로 결제하실 수 있습니다.",
      "proc.s4n": "지원 · 견적서 · 거래명세서 · 세금계산서 · 사업자등록증",

      "pay.kick": "납품 · 정산",
      "pay.t": "납품 시 현장 카드 결제, 학교 행정 서류 일체",
      "pay.d": "학과 법인카드로 납품 현장에서 카드 단말기로 바로 결제하실 수 있습니다. 학교 행정 집행에 맞춰 필요한 서류를 함께 준비해 드립니다. 계좌이체도 가능하며, 서류는 담당 선생님께 먼저 보내 드립니다.",
      "pay.cta": "정산 방식 상담",
      "pay.docsT": "행정 서류 6종",
      "pay.doc1": "견적서", "pay.doc2": "거래명세서", "pay.doc3": "전자세금계산서",
      "pay.doc4": "사업자등록증", "pay.doc5": "통장사본", "pay.doc6": "승낙사항",

      "um.secLabel": "기관 담당자 인증",
      "um.q": "이미 등록된 학과·기관 담당자이신가요?",
      "um.toggle": "기관 담당자 인증 열기",
      "um.toggleClose": "기관 담당자 인증 접기",
      "um.gateKick": "기관 담당자 인증",
      "um.gateTitle": "코드와 비밀번호로 열기",
      "um.gateNote": "부여받은 학과 코드와 비밀번호를 입력하시면 학과에서 이용 중인 항목만 열립니다.",
      "um.codeLabel": "학과 코드", "um.codeph": "예) DEMO-A101",
      "um.pwLabel": "비밀번호", "um.pwph": "예) 1234",
      "um.authOpen": "인증 후 열기",
      "um.authErr": "코드 또는 비밀번호가 일치하지 않습니다. 담당자에게 발급 정보를 다시 확인해 주세요.",
      "um.demoT": "체험용 예시", "um.demoA": "공학계열 A학과", "um.demoB": "인문계열 B학과", "um.demoC": "자연계열 C학과",
      "um.demoNote": "체험용 코드는 예시입니다. 실제 운영 시 학과별 전용 코드와 비밀번호가 발급됩니다.",
      "um.openKick": "담당자 인증 완료",
      "um.title": "유니머니 — 학과 선결제 한도",
      "um.titleBoth": "유니머니 · 학위복 — 학과 담당자 전용",
      "um.titleGown": "학위복 보유현황 — 학과 담당자 전용",
      "um.lock": "로그아웃 · 잠그기",
      "um.refresh": "새로고침",
      "um.refreshed": "최신 정보로 갱신했습니다",
      "um.refreshErr": "새로고침하지 못했습니다. 연결을 확인하고 다시 눌러 주세요.",
      "um.lead": "학과에서 예산을 먼저 집행하시면 학과 전용 코드와 함께 유니머니 한도가 부여됩니다. 주문·출고 때마다 자동으로 차감되고, 담당 선생님은 학과 코드와 비밀번호로 잔여 한도·사용 내역·학위복 보유현황을 확인하실 수 있습니다.",
      "um.leadUm": "학과에서 예산을 먼저 집행하시면 학과 전용 코드와 함께 유니머니 한도가 부여됩니다. 주문·출고 때마다 자동으로 차감되고, 담당 선생님은 학과 코드와 비밀번호로 잔여 한도와 사용 내역을 확인하실 수 있습니다.",
      "um.s1t": "한도 부여", "um.s1d": "선결제를 진행하시면 학과 전용 코드와 함께 유니머니 한도가 발급됩니다.",
      "um.s2t": "주문 시 자동 차감", "um.s2d": "학위복 대여, 행사 선물세트, 굿즈 각인 등 출고 때마다 해당 학과 유니머니에서 차감됩니다.",
      "um.s3t": "코드 · 비번으로 확인", "um.s3d": "금액이 그대로 노출되지 않습니다. 학과 코드와 비밀번호로만 잔여 유니머니와 사용 내역을 확인합니다.",
      "um.gt": "보안 · 관리 원칙",
      "um.g1": "학과별 고유 코드와 비밀번호를 발급하고, 다른 학과의 내역은 열람할 수 없도록 차단합니다.",
      "um.g2": "코드·비밀번호 분실이나 담당자 변경 시 즉시 재발급하고, 기존 정보는 폐기합니다.",
      "um.g3": "출고·차감 건마다 거래명세서와 차감 확인 내역을 증빙으로 드립니다. 담당자 확인 후 차감됩니다.",
      "um.codeIs": "학과 코드", "um.unit": "유니머니",
      "um.remainCap": "잔여 유니머니", "um.remain": "잔여", "um.granted": "부여", "um.used": "누적 차감",
      "um.histT": "출고 · 차감 내역",
      "um.th1": "일자", "um.th2": "출고 품목", "um.th3": "차감", "um.th4": "잔여", "um.th5": "확인",
      "um.ok": "확인 완료",
      "um.pending": "확인 대기",
      "um.note": "금액은 숫자로 표시되지 않습니다. 학과 코드와 비밀번호로만 확인할 수 있고, 출고·차감 건마다 거래명세서와 확인 내역으로 증빙됩니다. 차감은 담당자 확인 후 확정됩니다.",
      "um.gownT": "학위복 보유현황",
      "um.gownD": "배정된 학위복의 사이즈별 현재 보유 수량입니다.",
      "um.gownNote": "실제 운영 시 학과별 배정·반납에 따라 최신 보유 수량으로 업데이트됩니다.",
      "um.g.phd": "박사 학위복", "um.g.ms": "석사 학위복", "um.g.bs": "학사 학위복",
      "um.g.size": "사이즈", "um.g.have": "보유", "um.g.st": "상태",
      /* 보유 수량이 0이면 대여불가, 1벌 이상이면 대여 가능 — 그 두 가지만 씁니다. */
      "um.g.ok": "대여 가능", "um.g.out": "대여불가",
      /* 석사 학위복은 전공별 후드 색(주황·노랑)과 모자를 함께 씁니다 */
      "um.acc.label": "석사 후드 · 모자 수량",
      "um.acc.hoodOrange": "후드(주황)", "um.acc.hoodYellow": "후드(노랑)", "um.acc.cap": "모자",

      /* 학과별 납품 자료 — 관리자가 올린 사진·납품서·영상, 올린 날부터 7일만 공개 */
      "um.deliverT": "📦 납품 자료",
      "um.deliverD": "올린 날부터 7일 동안만 보이는 자료예요.",
      "um.deliverOrder": "주문일",
      "um.deliverPhoto": "사진",
      "um.deliverNote": "납품서",
      "um.deliverVideo": "영상",
      "um.deliverFail": "열람 시간이 지났어요. 새로고침해 주세요.",
      "um.deliverErr": "납품 자료를 불러오지 못했어요.",
      "um.deliverGuard": "본 납품 자료(사진·영상)는 해당 학과 확인용으로만 제공되며, 무단 복제·저장·외부 유포 및 상업적 도용을 금합니다.",
      "um.deliverWm": "확인용 · 무단 유포 금지",

      "ct.kicker": "상담 · 문의",
      "ct.title": "행사 준비,<br>편하게 문의하세요",
      "ct.lead": "학위복·학교 점퍼·굿즈 각인·행사 선물세트·상장케이스·상패 모두 아래로 문의하시면 담당자가 확인 후 연락드립니다. 로고 파일과 수량, 사용 날짜를 함께 적어 주시면 더 빠르게 안내드릴 수 있습니다. 결제와 행정 서류는 학교 절차에 맞춰 준비해 드립니다.",
      "ct.phone": "전화", "ct.email": "이메일", "ct.copy": "복사",
      "ct.addr": "주소", "ct.addrv": "부산광역시 금정구 금강로 194번길 7-3, 세원빌딩 2층 201호",
      "ct.pay": "결제 · 정산", "ct.payv": "납품 시 현장 카드 단말기 결제",
      "ct.docs": "행정 서류", "ct.docsv": "견적서 · 거래명세서 · 전자세금계산서 · 사업자등록증 · 통장사본 · 승낙사항",
      "ct.store": "온라인 주문", "ct.storev": "스마트스토어에서도 구매할 수 있습니다",
      "ct.hint": "방문 상담도 가능합니다. 오시기 전에 전화 주시면 준비해 두겠습니다.",

      "f.kind": "문의 구분",
      "f.kind1": "학사 · 석사 · 박사 학위복 제작·대여", "f.kind2": "학교 점퍼 제작",
      "f.kind3": "굿즈 각인 · 소량 구매", "f.kind4": "행사 선물세트 제작",
      "f.kind5": "산지니 탈인형 대여",
      "f.kind6": "상장케이스 · 학위기 · 상장내지 · 상패 제작",
      "f.kind7": "그 외 기타 문의",
      "f.name": "담당자 성함", "f.nameph": "성함",
      "f.org": "소속 (대학 · 학과 · 부서)", "f.orgph": "예) ○○대학교 ○○학과",
      "f.tel": "연락처", "f.telph": "010-0000-0000",
      "f.email": "이메일", "f.emailph": "name@example.com",
      "f.items": "희망 품목 / 수량", "f.itemsph": "예) 박사 학위복 5벌, 학교 점퍼 40벌",
      "f.due": "희망 납기", "f.dueph": "예) 2월 셋째 주까지",
      "f.size": "키 · 사이즈 (학위복 · 학교 점퍼)", "f.sizeph": "예) 평균 170cm / M·L 각 10벌",
      "f.memo": "상세 요청 사항", "f.memoph": "로고 유무, 인쇄·자수 위치, 참고 이미지, 예산 범위, 정산 방식 등을 적어 주세요.",
      "f.agree": "문의 응대를 위한 개인정보(이름·연락처·이메일) 수집·이용에 동의합니다. 수집한 정보는 문의 응대 목적으로만 사용하고, 목적을 달성하면 파기합니다.",
      "f.submit": "상담 문의 보내기", "f.mail": "이메일로 보내기", "f.call": "1688-0147 전화",

      "st.sending": "보내는 중입니다…",
      "st.ok": "문의가 정상 접수되었습니다. 확인 후 빠르게 연락드리겠습니다.",
      "st.err": "접수하지 못했습니다. 잠시 뒤 다시 보내 주시거나, 아래 ‘이메일로 보내기’를 누르면 작성하신 내용이 그대로 담깁니다. 또는 1688-0147로 전화 주세요.",

      "foot.tag": "대학 학과·행사 담당자를 위한 제작 파트너.<br>학사 · 석사 · 박사 학위복 · 학교 점퍼 · 굿즈 각인 · 행사 선물세트 · 박사가운 공식대리점.",
      "foot.store": "스마트스토어",
      "foot.company": "상호", "foot.ceo": "대표자", "foot.bizno": "사업자등록번호",
      "foot.mall": "통신판매업", "foot.addr": "주소", "foot.tel": "고객센터",
      "foot.note": "학위복 · 학교 점퍼 · 굿즈 각인 · 행사 선물세트 · 유학생 소량 굿즈",
      "fab.label": "상담 문의", "fab.text": "상담 문의",
      "copy.done": "복사됨"
    },

    en: {
      "a11y.skip": "Skip to content",
      "top.brand": "University Goods Specialist · Space for Departments & Event Staff",
      "brand.name": "Univgoods",
      "nav.items": "Product guide",
      "nav.process": "Process",
      "nav.money": "Settlement · UniMoney",
        "nav.contact": "Contact",
      "nav.dept": "Departments",

      "hero.title": "Gowns · groupwear · engraved goods<br>and event gift sets",
      "hero.lead": "From academic gown rentals to groupwear, custom souvenirs and event gift sets for universities, departments and institutions — Univgoods prepares everything to fit your budget. Send us your schedule and quantities, and we will handle design, delivery and paperwork.",
      "hero.cta1": "Request a quote",
      "hero.cta2": "See featured products",
      "hero.chip1": "Send a logo file, get a design",
      "hero.chip2": "Production after proof approval",
      "hero.chip3": "Card terminal payment on delivery",
      "hero.scTitle": "Product guide shortcuts",
      "hero.sc1": "Office supplies",
      "hero.sc2": "Promotional goods",
      "hero.sc3": "School Mall (Naver Smart Store)",


      "show.title": "Featured products",

      "reel.pending": "Footage in production",
      "reel.open2": "See what's in it",
      "reel.live": "Actual production footage",
      "reel.live.photo": "Actual set · 2 photos",
      "reel.live.photo8": "Actual set · 8 photos",
      "reel.live.goodsclip": "Actual set · 2 photos · 1 video",
      "reel.case": "See delivery cases",
      "reel.close": "Close",
      "reel.open.gown": "Open the gown details",
      "reel.open.jacket": "Open the eight class jacket delivery photos",
      "reel.open.cert": "Open the two plaque delivery case photos",
      "reel.open.goods": "Open the two engraved goods delivery case photos and the one video",
      "reel.open.gift": "Open the event gift set production video",
      "reel.open.sanjini": "Open the Sanjini mascot rental guide video",
      "reel.live.sanjini": "Rental guide video",
      "reel.rental": "See rental & donation details",
      "reel.open.welcome": "Open the welcome gift production video",

      "rd.kicker": "What goes in",
      "rd.compose": "What goes in",
      "rd.note": "This is the composition guide. Delivery and fitting footage will play here as soon as it is ready.",
      "um.state": "Enter a department code and the remaining UniMoney and deduction history appear here.",
      "rd.note.actual": "Actual production & delivery footage.",
      "rd.note.goods": "A set we actually delivered: an embroidered towel, an engraved tumbler and a custom package box. The IRIVER toothbrush sterilizer is shown as a 360° video of the logo-engraved unit.",
      "rd.note.jacket": "A class jacket we actually produced and delivered — a shoulder-season varsity jacket. Eight photos cover the plain worn front and back, the back embroidery, chest patch, sleeve crest, sleeve lettering and the inner lining finish.",
      "jacket.photoAlt": "Delivered class jacket, worn — front view with a navy body, white sleeves and snap buttons",
      "jacket.photoAlt2": "Delivered class jacket, worn — back view with a plain navy back panel and white sleeves, no logo",
      "jacket.photoAlt3": "Delivered class jacket — arched lettering, emblem and department name embroidered in white thread on the navy back",
      "jacket.photoAlt4": "Delivered class jacket — front detail with the stand collar, snap placket, navy body, white sleeves and visible lining",
      "jacket.photoAlt5": "Delivered class jacket — white embroidered patch on the left chest of the navy body, beside the snaps",
      "jacket.photoAlt6": "Delivered class jacket — round school crest embroidered in the middle of the white sleeve",
      "jacket.photoAlt7": "Delivered class jacket — navy initials embroidered on the white sleeve",
      "jacket.photoAlt8": "Delivered class jacket — dark inner lining and seam finish inside the body",
      "jacket.shot.front": "Front view",
      "jacket.shot.back": "Back view",
      "jacket.shot.embroidery": "Back embroidery",
      "jacket.shot.openFront": "Front detail",
      "jacket.shot.patch": "Chest patch",
      "jacket.shot.crest": "Sleeve crest",
      "jacket.shot.sleeve": "Sleeve lettering",
      "jacket.shot.lining": "Inner lining",
      "goods.photoAlt": "Delivered engraved goods, full set — embroidered towel, engraved tumbler and custom package box",
      "goods.photoAlt2": "Delivered engraved goods, packed — the embroidered towel and engraved tumbler packed into the custom box",
      "goods.shot.full": "Full set",
      "goods.shot.packed": "Packed box",
      "goods.shot.sterilizer": "360° video",
      "cert.photoAlt": "Delivered crystal appreciation plaque — a clear crystal plaque on a wooden base inside a black case lined with red velvet, engraved with a message and an emblem",
      "cert.photoAlt2": "Delivered wooden presentation plaque — a wooden case opened to show a gold plaque engraved with a presentation message and an emblem",
      "cert.shot.crystal": "Crystal plaque",
      "cert.shot.wood": "Wooden plaque",
      "rd.note.cert": "These are plaques we actually produced and delivered. Beyond crystal and wooden plaques, we also make certificate cases, diploma covers and certificate inserts to your school's format.",
      "photo.shots": "Choose a photo",
      "photo.shots8": "Choose one of 8 photos",
      "gal.products": "Products",
      "gal.view": "View",
      "gal.all": "All",
      "gal.clip": "Video",
      "rd.caseKick": "Delivered case",
      "rd.rentalKick": "Mascot rental",
      "rd.rental": "Rental & donation",
      "rd.note.sanjini": "Made from the actual rental notice and poster. For dates and availability, call 1688-0147.",
      "rd.note.welcome": "Footage of the welcome gift set we produced. Colours and contents may vary in actual deliveries.",

      "show.gown.t": "Bachelor's, master's & doctoral gowns", "show.gown.tag": "Made · rented · care",
      "show.gown.spec": "Gown · cap · hood · stole / made, rented & cared for",
      "show.gown.lead": "An outfit that stays in the photo. Regulations and sizing come first.",
      "show.gown.flag": "Baksa Gown official reseller",
      "show.gown.c1": "Gown, cap, hood and stole as one set",
      "show.gown.c2": "Made or rented to your school's colours and length",
      "show.gown.c3": "Sizes allocated from height and build, packed individually",
      "show.gown.c4": "Handled as Baksa Gown's official reseller",

      "show.jacket.t": "Class jacket", "show.jacket.tag": "Group order",
      "show.jacket.spec": "Logo embroidery · patches / size split · individual packing",
      "show.jacket.lead": "Worn together at university events — the group jacket you put on for the day. Fit and embroidery finish come first.",
      "show.jacket.flag": "Measured sizes · named packing",
      "show.jacket.c1": "University events, departments and colleges",
      "show.jacket.c2": "Shoulder-season varsity jacket — navy body, white sleeves, snap front",
      "show.jacket.c3": "Chest patch, sleeve crest, sleeve and back lettering",
      "show.jacket.c4": "Firm shell and soft lining, ribbed cuffs and hem",
      "show.jacket.c5": "Measured sizes · split per person · named individual packing",

      "show.cert.t": "Certificate case · diploma · inserts · plaques", "show.cert.tag": "Printing · made to order",
      "show.cert.spec": "Certificate case · diploma cover · inserts · plaques",
      "show.cert.lead": "A fitting, made-to-order finish for award ceremonies and commencement.",
      "show.cert.flag": "School logo in gold foil · printed inserts",
      "show.cert.c1": "Certificate case (velvet · leatherette · custom size)",
      "show.cert.c2": "Diploma cover (school logo in gold or silver foil)",
      "show.cert.c3": "Certificate inserts (printed to your size, small or large runs)",
      "show.cert.c4": "Appreciation, merit and graduation plaques (crystal · wood · metal engraving)",

      "show.goods.t": "Engraved goods · small runs", "show.goods.tag": "Engraving · small run",
      "show.goods.spec": "Tumblers · pens · keyrings / laser engraving",
      "show.goods.lead": "Something they use straight away. We start with the items hands reach for.",
      "show.goods.flag": "Guidance in Korean & English",
      "show.goods.c1": "Laser engraving on tumblers, pens and keyrings",
      "show.goods.c2": "Tote bags, stickers, embroidered towels, ceramic dishes and diploma cases",
      "show.goods.c3": "Welcome kits for international students, guidance in Korean and English",
      "show.goods.c4": "IRIVER portable toothbrush sterilizer (UVC-LED) — logo engraved, blue and white, with box and USB cable",

      "show.gift.t": "Event gift set", "show.gift.tag": "Made to order",
      "show.gift.lead": "The formality of opening the box. Nothing to be embarrassed about in front of guests.",
      "show.gift.flag": "Packing · name cards · same-day",
      "show.gift.c1": "Thank-you sets for conferences, seminars and alumni events",
      "show.gift.c2": "Box, padding and ribbon designed together",
      "show.gift.c3": "Quantities, name cards and seating order organised for the day",

      "show.sanjini.t": "Sanjini mascot costume rental", "show.sanjini.tag": "Rental · fund donation",
      "show.sanjini.lead": "Part of the rental fee goes to the Pusan National University Development Fund. Bring the mascot to your campus event.",
      "show.sanjini.flag": "Part of proceeds donated",
      "show.sanjini.c1": "Part of the rental fee is donated to the Pusan National University Development Fund; Univgoods is a Pusan National University sponsor house",
      "show.sanjini.c2": "Rental 50,000 won per day · extension +10,000 won per day · late return +20,000 won per day",
      "show.sanjini.c3": "Same rate on weekdays, weekends and holidays; no rental or return at weekends and on holidays",
      "show.sanjini.c4": "Pick-up and return at an agreed on-campus spot, weekdays 09:30–18:30",
      "show.sanjini.c5": "No public transport: carry it in a van or truck, costume length about 85 cm, an assistant is recommended",
      "show.sanjini.c6": "See how to apply in the Smart Store notice",

      "show.welcome.t": "Welcome gift", "show.welcome.tag": "Visitor gift · made to order",
      "show.welcome.lead": "A first hello for a visitor. Open the box and the university greets them first.",
      "show.welcome.flag": "Mascot plush · Welcome topper · university logo sticker",
      "show.welcome.c1": "Clear acrylic welcome box — mascot plush, flowers, white wrapping",
      "show.welcome.c2": "Welcome topper — QR to the 7-language welcome page",
      "show.welcome.c3": "University logo sticker · emblem guide card",
      "show.welcome.c4": "Made to order as gifts for visiting delegations and international exchange events",

      "moq.t": "Quantities and quotes",
      "moq.d": "Prices for gowns, jackets and group goods depend on quantity, material and the print or embroidery method. Small event orders and student favours are fine too. Send the quantity and the date you need, and we reply with a design and a quote together.",
      "moq.cta": "Ask about quantity",

      "proc.kicker": "Process",
      "proc.title": "How we handle your order",
      "proc.lead": "Send us the logo file and we prepare the rest. You approve each step; card payment on delivery and the paperwork are set out just below.",
      "proc.s1t": "Brief & quotation", "proc.s1d": "We confirm items, quantities, budget and deadline, then send a quotation. Phone, email or a visit all work.",
      "proc.s1n": "What we need · logo (AI, PDF, PNG), quantity, event date",
      "proc.s2t": "Design & sample", "proc.s2d": "We share a design mockup featuring your logo first, and production begins once confirmed.",
      "proc.s2n": "To confirm · print position, colour, material",
      "proc.s3t": "Production & QC", "proc.s3d": "Embroidery, engraving or printing, then a check of quantity and quality, packed individually.",
      "proc.s3n": "To confirm · QC result shared",
      "proc.s4t": "Delivery & settlement", "proc.s4d": "We deliver on the agreed date, and you can pay by card terminal on site.",
      "proc.s4n": "Provided · quotation · delivery note · tax invoice · business registration",

      "pay.kick": "Delivery · settlement",
      "pay.t": "Card payment on delivery, with the university's paperwork",
      "pay.d": "You can pay on site with the department's corporate card through our card terminal. We prepare the documents your university's finance office asks for, and can send them to the contact before delivery. Bank transfer is also available.",
      "pay.cta": "Ask about settlement",
      "pay.docsT": "Six documents",
      "pay.doc1": "Quotation", "pay.doc2": "Delivery note", "pay.doc3": "E-tax invoice",
      "pay.doc4": "Business registration", "pay.doc5": "Bank account copy", "pay.doc6": "Consent form (승낙사항)",

      "um.secLabel": "Institution contact sign-in",
      "um.q": "Already a registered department or institution contact?",
      "um.toggle": "Institution contact sign-in",
      "um.toggleClose": "Close contact sign-in",
      "um.gateKick": "Institution contact sign-in",
      "um.gateTitle": "Open with your code and password",
      "um.gateNote": "Enter the department code and password you were issued to see only the items your department uses.",
      "um.codeLabel": "Department code", "um.codeph": "e.g. DEMO-A101",
      "um.pwLabel": "Password", "um.pwph": "e.g. 1234",
      "um.authOpen": "Unlock",
      "um.authErr": "The code or password does not match. Please check the details issued to you with your contact.",
      "um.demoT": "Demo", "um.demoA": "Engineering Dept. A", "um.demoB": "Humanities Dept. B", "um.demoC": "Natural Sciences Dept. C",
      "um.demoNote": "Demo codes are examples; live departments receive their own code and password.",
      "um.openKick": "Verified contact",
      "um.title": "UniMoney — department prepaid limit",
      "um.titleBoth": "UniMoney · Gowns — department access",
      "um.titleGown": "Gown inventory — department access",
      "um.lock": "Log out · Lock",
      "um.refresh": "Refresh",
      "um.refreshed": "Updated with the latest data",
      "um.refreshErr": "Could not refresh. Check the connection and try again.",
      "um.lead": "When a department processes its budget in advance, we issue a department code together with a UniMoney limit. Every order and release is deducted automatically, and staff can check the remaining limit, history and gown inventory with the code and password.",
      "um.leadUm": "When a department processes its budget in advance, we issue a department code together with a UniMoney limit. Every order and release is deducted automatically, and staff can check the remaining limit and history with the code and password.",
      "um.s1t": "Limit issued", "um.s1d": "Once the prepayment goes through, the department code and its UniMoney limit are issued.",
      "um.s2t": "Deducted on order", "um.s2d": "Gown rental, event gift sets and engraving are deducted from that department's UniMoney at each release.",
      "um.s3t": "Checked by code & password", "um.s3d": "No currency figures are shown. Only the department code and password reveal the remaining UniMoney and history.",
      "um.gt": "Security & controls",
      "um.g1": "Every department gets its own code and password; other departments' records cannot be viewed.",
      "um.g2": "If a code or password is lost or the contact changes, we reissue it immediately and void the old details.",
      "um.g3": "Each release comes with a delivery note and a deduction record; the deduction is final once your contact confirms it.",
      "um.codeIs": "Department code", "um.unit": "UniMoney",
      "um.remainCap": "Remaining UniMoney", "um.remain": "Remaining", "um.granted": "Granted", "um.used": "Deducted",
      "um.histT": "Release & deduction history",
      "um.th1": "Date", "um.th2": "Item released", "um.th3": "Deducted", "um.th4": "Balance", "um.th5": "Status",
      "um.ok": "Confirmed",
      "um.pending": "Awaiting confirmation",
      "um.note": "No currency figures are shown; only the department code and password reveal them. Every release is backed by a delivery note and a confirmation record, and deductions are final once your contact confirms.",
      "um.gownT": "Gown inventory",
      "um.gownD": "Assigned gown counts by size currently in stock.",
      "um.gownNote": "Counts stay current as gowns are assigned to and returned from the department.",
      "um.g.phd": "Doctoral gown", "um.g.ms": "Master's gown", "um.g.bs": "Bachelor's gown",
      "um.g.size": "Size", "um.g.have": "In stock", "um.g.st": "Status",
      /* Only two states: in stock (1+) and unavailable (0). */
      "um.g.ok": "Available", "um.g.out": "Unavailable",
      "um.acc.label": "Master's hood and cap counts",
      "um.acc.hoodOrange": "Hood (Orange)", "um.acc.hoodYellow": "Hood (Yellow)", "um.acc.cap": "Cap",

      /* Delivery materials per department — photos, delivery note, video, visible for 7 days */
      "um.deliverT": "📦 Delivery materials",
      "um.deliverD": "These are visible for 7 days from the day they were posted.",
      "um.deliverOrder": "Order date",
      "um.deliverPhoto": "Photo",
      "um.deliverNote": "Delivery note",
      "um.deliverVideo": "Video",
      "um.deliverFail": "This file's viewing time has passed. Please refresh.",
      "um.deliverErr": "Could not load the delivery materials.",
      "um.deliverGuard": "These delivery materials (photos and videos) are provided only for this department's verification. Copying, saving, external sharing and commercial use are not permitted.",
      "um.deliverWm": "View only · Do not share",

      "ct.kicker": "Contact",
      "ct.title": "Planning an event?<br>Just ask us",
      "ct.lead": "Gowns, jackets, engraved goods, event gift sets, certificate cases and plaques — send your enquiry below and our staff will get back to you. Adding your logo file, quantity and date helps us answer faster. Payment and paperwork are handled to fit your university's procedures.",
      "ct.phone": "Phone", "ct.email": "Email", "ct.copy": "Copy",
      "ct.addr": "Address", "ct.addrv": "2F #201 Sewon Bldg., 7-3 Geumgang-ro 194beon-gil, Geumjeong-gu, Busan, Korea",
      "ct.pay": "Payment", "ct.payv": "Card terminal payment on delivery",
      "ct.docs": "Documents", "ct.docsv": "Quotation · delivery note · e-tax invoice · business registration · bank account copy · consent form (승낙사항)",
      "ct.store": "Online store", "ct.storev": "Also available on our Naver Smart Store",
      "ct.hint": "Visits are welcome — call ahead and we will have everything ready.",

      "f.kind": "Enquiry type",
      "f.kind1": "Bachelor's, master's & doctoral gown production / rental", "f.kind2": "Class jacket order",
      "f.kind3": "Engraving / small order", "f.kind4": "Event gift set",
      "f.kind5": "Sanjini mascot rental",
      "f.kind6": "Certificate case · diploma · inserts · plaque order",
      "f.kind7": "Other enquiries",
      "f.name": "Your name", "f.nameph": "Name",
      "f.org": "School · department · office", "f.orgph": "e.g. ○○ University, Dept. of ○○",
      "f.tel": "Phone", "f.telph": "010-0000-0000",
      "f.email": "Email", "f.emailph": "name@example.com",
      "f.items": "Items / quantity", "f.itemsph": "e.g. 5 doctoral gowns, 40 class jackets",
      "f.due": "Preferred delivery date", "f.dueph": "e.g. by the third week of February",
      "f.size": "Height · size (gowns · jackets)", "f.sizeph": "e.g. avg 170cm / 10 each of M and L",
      "f.memo": "Details", "f.memoph": "Logo files, print or embroidery position, reference images, budget range, settlement method.",
      "f.agree": "I agree to the collection and use of my name, phone number and email to answer this enquiry. They are used only for that purpose and deleted once it is answered.",
      "f.submit": "Send enquiry", "f.mail": "Send by email", "f.call": "Call 1688-0147",

      "st.sending": "Sending…",
      "st.ok": "Your enquiry has been received. We will contact you shortly.",
      "st.err": "It did not go through. Please try again in a moment, or use “Send by email” below and your message will be filled in, or call 1688-0147.",

      "foot.tag": "Production partner for university departments and event staff.<br>Bachelor's, master's & doctoral gowns · class jackets · engraved goods · event gift sets · Baksa Gown official reseller.",
      "foot.store": "Smart Store",
      "foot.company": "Company", "foot.ceo": "CEO", "foot.bizno": "Business no.",
      "foot.mall": "E-commerce reg.", "foot.addr": "Address", "foot.tel": "Customer centre",
      "foot.note": "Gowns · class jackets · engraved goods · event gift sets",
      "fab.label": "Contact us", "fab.text": "Contact",
      "copy.done": "Copied"
    }
  };

  var TITLE = {
    ko: "유니브굿즈 산지니몰 | 대학 학과·행사 담당 관리자 전용 제작 파트너",
    en: "Univgoods Sanjini Mall | Production partner for university department & event managers"
  };

  var lang = "ko";
  var dict = I18N.ko;

  function t(key) { return dict[key] !== undefined ? dict[key] : (I18N.ko[key] || key); }

  function apply(l) {
    lang = (l === "en") ? "en" : "ko";
    dict = I18N[lang];

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (dict[k] !== undefined) el.textContent = dict[k];
    });
    document.querySelectorAll("[data-i18n-html]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-html");
      if (dict[k] !== undefined) el.innerHTML = dict[k];
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-ph");
      if (dict[k] !== undefined) el.setAttribute("placeholder", dict[k]);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-aria");
      if (dict[k] !== undefined) el.setAttribute("aria-label", dict[k]);
    });
    document.querySelectorAll("[data-i18n-alt]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-alt");
      if (dict[k] !== undefined) el.setAttribute("alt", dict[k]);
    });

    document.documentElement.setAttribute("lang", lang);
    document.title = TITLE[lang];

    document.querySelectorAll(".lang__btn").forEach(function (b) {
      var on = b.getAttribute("data-lang") === lang;
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });

    try { localStorage.setItem("ug-lang", lang); } catch (e) {}
    syncMailto();
    if (lastUm) umRender(lastUm);
    if (modal && !modal.hidden && activeReel) renderReel(activeReel);
  }

  /* ---------------------------------------------------------- header + nav */
  var header = document.getElementById("header");
  var burger = document.getElementById("burger");
  var nav = document.getElementById("nav");
  var fab = document.querySelector(".fab");
  var contactSection = document.getElementById("contact");
  var footerEl = document.querySelector(".footer");

  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 8);
    if (fab && contactSection) {
      var nearContact = contactSection.getBoundingClientRect().top < window.innerHeight * 0.9;
      var nearFooter = footerEl && footerEl.getBoundingClientRect().top < window.innerHeight * 0.95;
      fab.classList.toggle("is-shown", window.scrollY > 560 && !nearContact && !nearFooter);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        nav.classList.remove("is-open");
        burger.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ---------------------------------------------------------- language */
  document.querySelectorAll(".lang__btn").forEach(function (b) {
    b.addEventListener("click", function () {
      apply(b.getAttribute("data-lang"));
    });
  });

  var saved = null;
  try { saved = localStorage.getItem("ug-lang"); } catch (e) {}
  var fromUrl = new URLSearchParams(location.search).get("lang");
  apply(fromUrl === "en" || fromUrl === "ko" ? fromUrl : (saved === "en" ? "en" : "ko"));

  /* 서버 모드(API_URL 설정됨)에서는 체험용 코드 칩을 감춥니다 — 실제 학과 코드만 통합니다. */
  if (window.SJStore && !window.SJStore.isLocal()) document.body.classList.add("is-server");

  /* ---------------------------------------------------------- unimoney (2-step gate) */
  /* 1단계: 코드 + 비밀번호 게이트 · 2단계: 인증 후 잔여 한도 · 학위복 보유현황 · 제도 안내 */
  /* 인증에 성공한 학과만 여기에 담깁니다.
     실제 데이터는 SJStore(assets/js/store.js)가 서버 또는 seed-data.js 에서 가져옵니다. */
  var UMDATA = {};
  var lastUm = null;

  /* '새로고침'용으로 마지막 인증에 쓴 코드·비밀번호를 메모리에만 잠깐 들고 있습니다.
     저장소(localStorage·쿠키·URL)에는 남기지 않고, 잠그면 바로 지웁니다. */
  var currentAuthCode = null;
  var currentAuthPw = null;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* 금액은 천 단위 콤마로 보여 줍니다(1,200). */
  function fm(n) {
    var v = Number(n || 0);
    return isFinite(v) ? v.toLocaleString("en-US") : "0";
  }

  /* 학과명 — 데이터는 {name:{ko,en}} 모양으로 옵니다. */
  function umDeptName(data) {
    var n = (data && data.name) || {};
    return n[lang] || n.ko || "";
  }

  function umRender(code) {
    var out = umOutNode || document.getElementById("umOut");
    if (!out) return;
    var data = UMDATA[code];
    if (!data) { out.innerHTML = ""; return; }
    var feats = data.features || { unimoney: true, gown: true };

    /* 유니머니(선결제)를 쓰지 않는 학과는 잔여 한도 카드를 그리지 않는다. */
    if (feats.unimoney === false) {
      out.innerHTML = "";
    } else {
      umRenderBalance(out, data, code);
    }

    /* 유니머니를 쓰지 않으면 잔여 한도 카드가 없으니, 보유현황 패널에 학과·코드를 밝힌다. */
    var who = document.getElementById("umGownWho");
    if (who) {
      if (feats.unimoney === false) {
        who.innerHTML = esc(umDeptName(data)) + " <b>" + esc(code) + "</b>";
        who.hidden = false;
      } else {
        who.innerHTML = "";
        who.hidden = true;
      }
    }

    /* 학위복을 취급하지 않는 학과는 보유현황 표를 그리지 않는다. */
    if (feats.gown === false) {
      var gownWrap = document.getElementById("umGownGrid");
      if (gownWrap) gownWrap.innerHTML = "";
    } else {
      umRenderGowns(data);
    }
  }

  function umRenderBalance(out, data, code) {
    var total = data.rows.reduce(function (s, r) { return s + r.amt; }, 0);
    var granted = data.granted || 0;
    var remain = Math.max(0, granted - total);
    var pct = granted > 0 ? Math.min(100, Math.max(2, Math.round((remain / granted) * 100))) : 0;
    var running = total;
    var rows = data.rows.map(function (r) {
      var bal = Math.max(0, granted - running);
      running -= r.amt;
      var done = r.ok !== false;
      return "<tr><td>" + esc(r.d) + "</td><td>" + esc(r[lang] || r.ko) + "</td><td>-" + fm(r.amt) +
        "</td><td>" + fm(bal) + '</td><td><span class="umok' + (done ? "" : " is-wait") + '">' +
        esc(t(done ? "um.ok" : "um.pending")) + "</span></td></tr>";
    }).join("");

    out.innerHTML =
      '<div class="umbal">' +
        '<div class="umbal__head"><div>' +
          '<p class="umbal__dept">' + esc(umDeptName(data)) + "</p>" +
          '<p class="umbal__code">' + esc(t("um.codeIs")) + " <b>" + esc(code) + "</b></p>" +
        "</div></div>" +
        '<div class="umbal__remain">' +
          '<span class="umbal__cap">' + esc(t("um.remainCap")) + "</span>" +
          '<span class="umbal__line"><b class="umbal__num">' + fm(remain) + "</b>" +
          '<span class="umbal__unit">' + esc(t("um.unit")) + "</span></span>" +
        "</div>" +
        '<div class="umbal__stats">' +
          "<div><span>" + esc(t("um.granted")) + "</span><b>" + fm(granted) + "</b></div>" +
          "<div><span>" + esc(t("um.used")) + "</span><b>" + fm(total) + "</b></div>" +
          "<div><span>" + esc(t("um.remain")) + "</span><b>" + fm(remain) + "</b></div>" +
        "</div>" +
        '<div class="umbal__bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="umbal__hist">' +
          '<p class="umbal__histT">' + esc(t("um.histT")) + "</p>" +
          '<div class="umtablewrap"><table class="umtable"><thead><tr>' +
            "<th>" + esc(t("um.th1")) + "</th><th>" + esc(t("um.th2")) + "</th>" +
            "<th>" + esc(t("um.th3")) + "</th><th>" + esc(t("um.th4")) + "</th>" +
            "<th>" + esc(t("um.th5")) + "</th></tr></thead><tbody>" + rows + "</tbody></table></div>" +
        "</div>" +
        '<p class="umbal__note">' + esc(t("um.note")) + "</p>" +
      "</div>";
  }

  /* 석사 학위복의 후드 색상(공학 주황 · 자연 노랑)과 모자 수량.
     학과가 후드·모자를 한 벌이라도 받았을 때만 배지 줄을 그립니다(모두 0이면 표만). */
  function umAccBar(data) {
    var a = data && data.accessories;
    if (!a || typeof a !== "object") return "";
    var orange = parseInt(a.hood_orange, 10); if (!isFinite(orange) || orange < 0) orange = 0;
    var yellow = parseInt(a.hood_yellow, 10); if (!isFinite(yellow) || yellow < 0) yellow = 0;
    var cap = parseInt(a.cap, 10); if (!isFinite(cap) || cap < 0) cap = 0;
    if (orange <= 0 && yellow <= 0 && cap <= 0) return "";
    var unit = lang === "ko" ? "개" : "";
    var tags = [];
    if (orange > 0) {
      tags.push('<span class="umg__acc-tag is-orange">' + esc(t("um.acc.hoodOrange")) + " " + orange + unit + "</span>");
    }
    if (yellow > 0) {
      tags.push('<span class="umg__acc-tag is-yellow">' + esc(t("um.acc.hoodYellow")) + " " + yellow + unit + "</span>");
    }
    if (cap > 0) {
      tags.push('<span class="umg__acc-tag is-cap">' + esc(t("um.acc.cap")) + " " + cap + unit + "</span>");
    }
    return '<div class="umg__acc" role="group" aria-label="' + esc(t("um.acc.label")) + '">' +
      tags.join("") + "</div>";
  }

  function umRenderGowns(data) {
    var wrap = umGownGridNode || document.getElementById("umGownGrid");
    if (!wrap || !data || !data.gowns) return;
    wrap.innerHTML = data.gowns.map(function (g) {
      var have = 0;
      g.sizes.forEach(function (s) { have += s.have; });
      var body = g.sizes.map(function (s) {
        /* 대여 중 수량은 화면에서 쓰지 않습니다 — 보유가 0인지만 봅니다. */
        var on = s.have > 0;
        return "<tr><td>" + esc(s.size) + "</td><td><b>" + s.have + "</b></td>" +
          '<td><span class="umg__st ' + (on ? "is-ok" : "is-out") + '">' +
          esc(t(on ? "um.g.ok" : "um.g.out")) + "</span></td></tr>";
      }).join("");
      /* 상단 합계도 현재 보유 수량만 — 한국어 ‘보유 10벌’, 영문 ‘In stock 10’ */
      var sum = t("um.g.have") + " " + have + (lang === "ko" ? "벌" : "");
      return '<div class="umg__card">' +
        '<div class="umg__head"><h4>' + esc(t(g.name || ("um.g." + g.kind))) + "</h4>" +
          '<p class="umg__sum"><span>' + esc(sum) + "</span></p></div>" +
        '<div class="umg__tablewrap"><table class="umg__table"><thead><tr>' +
          "<th>" + esc(t("um.g.size")) + "</th><th>" + esc(t("um.g.have")) + "</th>" +
          "<th>" + esc(t("um.g.st")) + "</th></tr></thead><tbody>" + body +
        "</tbody></table></div>" +
        (g.kind === "ms" ? umAccBar(data) : "") +
        "</div>";
    }).join("");
  }

  var umForm = document.getElementById("umForm");
  var umCode = document.getElementById("umCode");
  var umPw = document.getElementById("umPw");
  var umErr = document.getElementById("umErr");
  var umGate = document.getElementById("umGate");
  var umOpen = document.getElementById("umOpen");
  var umLockBtn = document.getElementById("umLock");

  /* 학과 이용 항목(features)에 따라 2단계 영역의 패널을 열고 닫는 기준 노드 */
  var umTop = document.querySelector("#umOpen .umopen__top");
  var umColNode = document.querySelector("#umOpen .umopen__col");
  var umGownNode = document.getElementById("umGown");
  var umTitleEl = document.querySelector("#umOpen .um__title");
  var umLeadEl = document.querySelector("#umOpen .um__lead");
  /* 패널을 DOM에서 빼 둔 동안에도 그릴 수 있도록 안쪽 노드는 참조로 잡아 둔다 */
  var umOutNode = document.getElementById("umOut");
  var umGownGridNode = document.getElementById("umGownGrid");

  /* 학과가 쓰지 않는 패널은 화면에서만 감추지 않고 DOM에서 빼 둔다.
     1단만 남으면 격자의 빈 칸도 남지 않는다. 잠글 때 원래 자리로 되돌린다. */
  function umSetFeatures(feats) {
    if (!umTop || !umColNode || !umGownNode) return;
    var um = !feats || feats.unimoney !== false;
    var gown = !feats || feats.gown !== false;
    if (!umColNode.isConnected) umTop.insertBefore(umColNode, umGownNode.isConnected ? umGownNode : null);
    if (!umGownNode.isConnected) umTop.appendChild(umGownNode);
    if (!gown) {
      if (umGownGridNode) umGownGridNode.innerHTML = "";
      umGownNode.remove();
    }
    if (!um) {
      if (umOutNode) umOutNode.innerHTML = "";
      umColNode.remove();
    }
    umTop.classList.toggle("um-open--single", !(um && gown));
    umTop.classList.toggle("um-open--no-um", !um);
    umTop.classList.toggle("um-open--no-gown", !gown);
  }

  /* 제목도 학과가 쓰는 항목에 맞춘다 (유니머니만 / 학위복만 / 둘 다) */
  function umSetTitle(feats) {
    if (!umTitleEl) return;
    var um = !feats || feats.unimoney !== false;
    var gown = !feats || feats.gown !== false;
    var key = um && gown ? "um.titleBoth" : (um ? "um.title" : "um.titleGown");
    if (umTitleEl.getAttribute("data-i18n") !== key) {
      umTitleEl.setAttribute("data-i18n", key);
      umTitleEl.textContent = t(key);
    }
    /* 학위복 보유현황을 쓰지 않는 학과에는 그 약속을 빼고 안내한다 */
    var leadKey = um && gown ? "um.lead" : "um.leadUm";
    if (umLeadEl && umLeadEl.getAttribute("data-i18n") !== leadKey) {
      umLeadEl.setAttribute("data-i18n", leadKey);
      umLeadEl.textContent = t(leadKey);
    }
  }

  function umShowError(on) {
    if (umErr) umErr.hidden = !on;
  }

  /* 인증 성공: 게이트를 닫고 잔여 한도 · 학위복 보유현황 · 제도 안내를 함께 연다 */
  function umUnlock(code, data) {
    data = data || UMDATA[code];
    if (!data) { umLock(true); umShowError(true); return false; }
    UMDATA[code] = data;
    var feats = data.features || { unimoney: true, gown: true };
    lastUm = code;
    if (umGate) umGate.hidden = true;
    if (umOpen) umOpen.hidden = false;
    umShowError(false);
    umSetFeatures(feats);
    umSetTitle(feats);
    umRender(code);
    return true;
  }

  /* 다시 잠그기: 게이트만 남기고 모든 내용을 지운다 */
  function umLock(reset) {
    lastUm = null;
    currentAuthCode = null;
    currentAuthPw = null;
    UMDATA = {};
    umMsg(null);
    umSetFeatures(null);
    umSetTitle(null);
    if (umOpen) umOpen.hidden = true;
    if (umGate) umGate.hidden = false;
    if (umOutNode) umOutNode.innerHTML = "";
    if (umGownGridNode) umGownGridNode.innerHTML = "";
    umDelClear();
    var who = document.getElementById("umGownWho");
    if (who) { who.innerHTML = ""; who.hidden = true; }
    if (reset) {
      if (umCode) umCode.value = "";
      if (umPw) umPw.value = "";
    } else if (umPw) {
      umPw.value = "";
    }
    umShowError(false);
  }

  /* 학과 인증은 SJStore 가 맡는다 — 로컬(시연) 모드에서는 seed-data.js·localStorage,
     서버 모드에서는 서버 API 가 해당 학과 데이터만 돌려준다. */
  var store = window.SJStore;

  function umAuthorize(code, pw, btn) {
    if (!store) { umShowError(true); return; }
    if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
    store.deptAuth(code, pw).then(function (data) {
      if (!data) {
        umLock(false);
        umShowError(true);
        if (umPw) umPw.focus();
        return;
      }
      umUnlock(code, data);
      /* 새로고침이 다시 인증을 요청할 수 있게 방금 통한 코드·비밀번호만 담아 둔다 */
      currentAuthCode = code;
      currentAuthPw = pw;
      umDeliveriesLoad(code, pw);
    }).catch(function () {
      umLock(false);
      umShowError(true);
    }).then(function () {
      if (btn) { btn.disabled = false; btn.removeAttribute("aria-busy"); }
    });
  }

  if (umForm && umCode && umPw) {
    umForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var code = store ? store.upperCode(umCode.value) : (umCode.value || "").trim().toUpperCase();
      umAuthorize(code, (umPw.value || "").trim(), document.getElementById("umSubmit"));
    });
    document.querySelectorAll(".umchip").forEach(function (b) {
      b.addEventListener("click", function () {
        var code = b.getAttribute("data-code");
        umCode.value = code;
        umPw.value = b.getAttribute("data-pw");
        umAuthorize(store ? store.upperCode(code) : code, umPw.value, null);
      });
    });
  }

  if (umLockBtn) {
    umLockBtn.addEventListener("click", function () {
      umLock(true);
      if (umCode) umCode.focus();
    });
  }

  /* ---- 새로고침: 다시 로그인하지 않고 서버에서 최신 수량·잔여 한도를 다시 받아 그린다 */
  var umRefreshBtn = document.getElementById("umRefresh");
  var umRefreshMsg = document.getElementById("umRefreshMsg");
  var umMsgTimer = null;
  var umRefreshing = false;

  /* 갱신 안내는 짧게 한 줄로만 — 성공은 잠시 뒤에 지우고, 실패는 남겨 둔다. */
  function umMsg(key, isErr, suffix) {
    if (!umRefreshMsg) return;
    if (umMsgTimer) { window.clearTimeout(umMsgTimer); umMsgTimer = null; }
    if (!key) {
      umRefreshMsg.hidden = true;
      umRefreshMsg.removeAttribute("data-i18n");
      umRefreshMsg.textContent = "";
      umRefreshMsg.classList.remove("is-err");
      return;
    }
    umRefreshMsg.setAttribute("data-i18n", key);
    umRefreshMsg.textContent = t(key) + (suffix || "");
    umRefreshMsg.classList.toggle("is-err", !!isErr);
    umRefreshMsg.hidden = false;
    if (!isErr) {
      umMsgTimer = window.setTimeout(function () { umMsg(null); }, 4000);
    }
  }

  function umBusy(on) {
    if (!umRefreshBtn) return;
    umRefreshBtn.disabled = !!on;
    umRefreshBtn.classList.toggle("is-busy", !!on);
    if (on) umRefreshBtn.setAttribute("aria-busy", "true");
    else umRefreshBtn.removeAttribute("aria-busy");
  }

  function umClock() {
    var d = new Date();
    var h = d.getHours(), m = d.getMinutes();
    return (h < 10 ? "0" : "") + h + ":" + (m < 10 ? "0" : "") + m;
  }

  function umRefresh() {
    if (umRefreshing) return;
    var code = currentAuthCode;
    var pw = currentAuthPw;
    /* 잠근契거나 아직 인증하지 않았으면 아무 일도 하지 않는다. */
    if (!code || code !== lastUm || !store) return;
    umRefreshing = true;
    umBusy(true);
    umMsg(null);

    store.deptAuth(code, pw).then(function (data) {
      if (!data) {
        /* 코드·비밀번호가 서버에서 더 이상 통해지 않으면(재발급·폐기) 게이트로 돌아간다 */
        umLock(true);
        umShowError(true);
        if (umCode) umCode.focus();
        return;
      }
      /* 관리자가 권한·수량을 바꿨을 수 있으니 패널 구성·제목도 최신값에 맞춘다 */
      UMDATA[code] = data;
      var feats = data.features || { unimoney: true, gown: true };
      umSetFeatures(feats);
      umSetTitle(feats);
      umRender(code);
      umDeliveriesLoad(code, pw);
      umMsg("um.refreshed", false, " · " + umClock());
    }).catch(function () {
      /* 연결이 잠깐 끊긴 경우에는 보던 내용을 지우지 않고 안내만 남긴다 */
      umMsg("um.refreshErr", true);
    }).then(function () {
      umRefreshing = false;
      umBusy(false);
    });
  }

  if (umRefreshBtn) umRefreshBtn.addEventListener("click", umRefresh);

  /* ------------------------------------ 납품 자료 (학과별 · 올린 날부터 7일)
     관리자가 올린 사진·납품서·영상은 서버가 공개 기간이 남은 것만 내려 줍니다.
     파일은 비공개 보관함에 있고, 1시간짜리 서명 주소로만 열립니다. */
  var umDelNode = document.getElementById("umDeliveries");
  var umDelList = document.getElementById("umDeliveriesList");
  var umDelSeq = 0;   /* 잠그거나 다시 불러올 때 이전 요청 결과를 버리는 번호 */
  var umDelCode = ""; /* 지금 보고 있는 학과 코드 — 사진·영상 워터마크에 씁니다 */

  /* 사진·영상은 담당자 확인용이라 길게 눌러 저장·끌어내기를 막습니다.
     납품서(.umdeliver__notes)는 담당자가 받아야 하므로 막지 않습니다. */
  function umDelGuarded(node) {
    return !!(node && node.closest && node.closest(".umdeliver__shots, .umdeliver__videos"));
  }
  if (umDelList) {
    umDelList.addEventListener("contextmenu", function (e) {
      if (umDelGuarded(e.target)) e.preventDefault();
    });
    umDelList.addEventListener("dragstart", function (e) {
      if (umDelGuarded(e.target)) e.preventDefault();
    });
  }

  /* 워터마크 — 학과 코드를 사진·영상 위에 옅게 올립니다. */
  function umDelWm(code, kind) {
    return '<span class="umdeliver__wm' + (kind === "video" ? " umdeliver__wm--video" : "") + '" aria-hidden="true">' +
      '<span class="umdeliver__wm__t">' + esc(code) + " · " + esc(t("um.deliverWm")) + "</span></span>";
  }

  function umDelClear() {
    umDelSeq++;
    umDelCode = "";
    if (umDelList) umDelList.innerHTML = "";
    if (umDelNode) umDelNode.hidden = true;
  }

  function umDelDate(v) {
    var d = new Date(String(v == null ? "" : v));
    if (isNaN(d.getTime())) return "";
    function p(n) { return n < 10 ? "0" + n : "" + n; }
    return d.getFullYear() + "." + p(d.getMonth() + 1) + "." + p(d.getDate());
  }

  /* 남은 기간 — 올린 때부터 7일이면 D-7 부터 내려갑니다. */
  function umDelDay(until) {
    var t = new Date(String(until == null ? "" : until)).getTime();
    if (!isFinite(t)) return "";
    var n = Math.ceil((t - Date.now()) / 86400000);
    return n <= 0 ? "오늘까지" : "D-" + n;
  }

  function umDelCard(d) {
    var photos = [], notes = [], videos = [];
    (d.files || []).forEach(function (f) {
      if (f.kind === "photo") photos.push(f);
      else if (f.kind === "note") notes.push(f);
      else videos.push(f);
    });
    var day = umDelDay(d.visible_until);
    var html = '<article class="umdeliver__card">' +
      '<div class="umdeliver__top">' +
        '<h4 class="umdeliver__t">' + esc(d.title || "(제목 없음)") + "</h4>" +
        '<span class="umdeliver__badge">' + esc(umDelDate(d.visible_until)) + "까지" +
          (day ? " · " + esc(day) : "") + "</span>" +
      "</div>" +
      (d.order_date ? '<p class="umdeliver__meta">' + esc(t("um.deliverOrder")) + " · " + esc(d.order_date) + "</p>" : "") +
      (d.memo ? '<p class="umdeliver__memo">' + esc(d.memo) + "</p>" : "");

    if (photos.length) {
      html += '<div class="umdeliver__shots">' + photos.map(function (f, i) {
        return '<a class="umdeliver__shot" data-path="' + esc(f.storage_path) + '" data-kind="photo" target="_blank" rel="noopener">' +
          '<img alt="' + esc(t("um.deliverPhoto") + " " + (i + 1)) + '">' + umDelWm(umDelCode, "photo") + '</a>';
      }).join("") + "</div>";
    }
    if (videos.length) {
      html += '<div class="umdeliver__videos">' + videos.map(function (f) {
        return '<div class="umdeliver__vwrap">' +
          '<video class="umdeliver__video" controls controlslist="nodownload" disablePictureInPicture playsinline preload="metadata" data-path="' +
            esc(f.storage_path) + '" data-kind="video"></video>' + umDelWm(umDelCode, "video") +
          (f.orig_name ? '<p class="umdeliver__vname">' + esc(t("um.deliverVideo")) + " · " + esc(f.orig_name) + "</p>" : "") +
          "</div>";
      }).join("") + "</div>";
    }
    if (notes.length) {
      html += '<ul class="umdeliver__notes">' + notes.map(function (f) {
        return '<li><a class="umdeliver__note" data-path="' + esc(f.storage_path) + '" data-kind="note" target="_blank" rel="noopener">' +
          esc(t("um.deliverNote")) + " · " + esc(f.orig_name || "") + "</a></li>";
      }).join("") + "</ul>";
    }
    return html + "</article>";
  }

  /* 서명 주소는 파일마다 따로 받아 오고, 실패한 파일만 안내 문구로 바꿉니다. */
  function umDelResolve(scope) {
    if (!scope || !store) return;
    Array.prototype.forEach.call(scope.querySelectorAll("[data-path]"), function (node) {
      var path = node.getAttribute("data-path");
      var kind = node.getAttribute("data-kind");
      store.deliverySignedUrl(path, 3600).then(function (url) {
        if (!node.isConnected) return;
        if (kind === "video") { node.src = url; return; }
        node.setAttribute("href", url);
        node.classList.add("is-on");
        if (kind === "photo") {
          var img = node.querySelector("img");
          if (img) img.src = url;
        }
      }).catch(function () {
        if (!node.isConnected) return;
        var fail = document.createElement("p");
        fail.className = "umdeliver__fail";
        fail.textContent = t("um.deliverFail");
        if (kind === "video") {
          if (node.parentNode) node.parentNode.insertBefore(fail, node);
          node.parentNode.removeChild(node);
        } else {
          node.removeAttribute("href");
          node.classList.add("is-x");
          var img = node.querySelector("img");
          if (img) img.parentNode.removeChild(img);
          node.textContent = t("um.deliverFail");
        }
      });
    });
  }

  function umDeliveriesLoad(code, pw) {
    if (!store || !umDelNode || !umDelList) return;
    var seq = ++umDelSeq;
    store.deptDeliveries(code, pw).then(function (list) {
      if (seq !== umDelSeq) return;
      var rows = list || [];
      if (!rows.length) { umDelList.innerHTML = ""; umDelNode.hidden = true; return; }
      umDelCode = code || "";
      umDelList.innerHTML = rows.map(umDelCard).join("");
      umDelNode.hidden = false;
      umDelResolve(umDelList);
    }).catch(function () {
      if (seq !== umDelSeq) return;
      umDelList.innerHTML = "";
      umDelNode.hidden = true;
      umMsg("um.deliverErr", true);
    });
  }

  /* ------------------------------------------- unimoney (quiet, folded by default) */
  var umSec = document.getElementById("unimoney");
  var umToggle = document.getElementById("umToggle");
  var umBody = document.getElementById("umBody");

  function setUm(open) {
    if (!umSec || !umToggle || !umBody) return;
    umSec.classList.toggle("is-open", open);
    umToggle.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) umBody.removeAttribute("inert");
    else umBody.setAttribute("inert", "");
  }

  if (umToggle) {
    setUm(false);
    umToggle.addEventListener("click", function () {
      setUm(!umSec.classList.contains("is-open"));
    });
  }

  /* #unimoney 로 들어오면 1단계(코드·비번 게이트)까지만 자동으로 펼쳐진다.
     이 영역은 페이지 맨 아래쪽이라, 접힌 높이 그대로 두고 스크롤하면
     문서 끝에서 멈춰 위치가 어중간해진다. 그래서 펼친 높이를 먼저 확보한 뒤
     부드럽게 내려간다 (펼침 전환은 잠깐 꺼서 중간 높이에 걸리지 않게). */
  function umJumpToSection() {
    if (!umSec) return;
    var body = umBody;
    if (body) body.style.transition = "none";
    setUm(true);
    if (body) void body.offsetHeight;          /* 전환 없이 높이를 먼저 반영 */
    umSec.scrollIntoView({ block: "start", behavior: "smooth" });
    if (body) requestAnimationFrame(function () { body.style.transition = ""; });
  }

  function umFromHash() {
    if (location.hash === "#unimoney") umJumpToSection();
  }
  umFromHash();
  window.addEventListener("hashchange", umFromHash);

  /* 상단 메뉴 '학과 안내' → 하부 등록 학과 영역으로 바로 내려간다 */
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href="#unimoney"]') : null;
    if (!a || !umSec) return;
    e.preventDefault();
    if (history.replaceState) history.replaceState(null, "", "#unimoney");
    umJumpToSection();
  });

  /* 카드 하단 CTA는 '실제 납품 사례 보기' — 해당 카드의 사례 모달을 엽니다 */
  document.querySelectorAll(".reel__cta").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var card = btn.closest(".reel");
      if (card) openReel(card);
    });
  });

  /* ------------------------------------------------- showcase (catalog modal) */
  var modal = document.getElementById("reelModal");
  var modalMedia = document.getElementById("reelMedia");
  var modalTitle = document.getElementById("reelTitle");
  var modalTag = document.getElementById("reelTag");
  var modalDetail = document.getElementById("reelDetail");
  var activeReel = null;
  var lastFocus = null;
  /* 사진이 여러 장인 카드에서 지금 크게 보는 사진 번호 */
  var photoIndex = 0;
  /* 세부 제품 탭에서 고른 제품 · 같은 제품 안에서 고른 묶음(보기 필터) */
  var prodIndex = 0;
  var groupKey = "";

  /* ------------------------------------------------- 세부 제품 탭 (모달 갤러리) */
  /* 카드의 미디어 항목은 .reel__photo(사진) 또는 .reel__clip(영상) 이고,
     각 항목에 data-product / data-product-en 으로 세부 제품을,
     data-group / data-group-en 으로 같은 제품 안의 묶음(착용샷 · 자수·디테일 등)을 적는다.
     제품이 하나라도 적힌 카드는 모달 위쪽에 제품 탭이 생기고, 탭을 고르면
     그 제품의 사진·영상만 크게 보이며 썸네일 · 화살표 · 설명이 함께 바뀐다. */
  function reelItems(card) {
    return Array.prototype.slice.call(card.querySelectorAll(".reel__photo, .reel__clip"))
      .map(function (el) {
        return {
          video: el.tagName === "VIDEO",
          src: el.getAttribute("src") || el.getAttribute("data-src") || "",
          poster: el.getAttribute("data-poster") || "",
          w: el.getAttribute("width") || "1024",
          h: el.getAttribute("height") || "1024",
          alt: el.getAttribute("alt") || "",
          labelKey: el.getAttribute("data-label") || "",
          product: el.getAttribute("data-product") || "",
          productEn: el.getAttribute("data-product-en") || "",
          group: el.getAttribute("data-group") || "",
          groupEn: el.getAttribute("data-group-en") || ""
        };
      })
      .filter(function (it) { return !!it.src; });
  }

  function reelName(ko, en) { return lang === "en" ? (en || ko) : ko; }

  /* 세부 제품 목록 (카드에 적힌 차례대로) — 제품 표기가 없는 사진은 첫 제품에 담는다 */
  function reelProducts(items) {
    var list = [];
    items.forEach(function (it) {
      if (!it.product) return;
      var found = null;
      list.forEach(function (p) { if (p.name === it.product) found = p; });
      if (!found) {
        found = { name: it.product, nameEn: it.productEn || it.product, items: [] };
        list.push(found);
      }
      found.items.push(it);
    });
    if (list.length) {
      items.forEach(function (it) { if (!it.product) list[0].items.push(it); });
    }
    return list;
  }

  /* 한 제품 안의 묶음 목록 (착용샷 · 자수·디테일 등) */
  function reelGroups(pool) {
    var list = [];
    pool.forEach(function (it) {
      if (!it.group) return;
      var found = null;
      list.forEach(function (g) { if (g.name === it.group) found = g; });
      if (!found) {
        found = { name: it.group, nameEn: it.groupEn || it.group, items: [] };
        list.push(found);
      }
      found.items.push(it);
    });
    return list;
  }

  function renderReel(card) {
    if (!card || !modal) return;
    var title = card.querySelector(".reel__h");
    var tag = card.querySelector(".reel__tag");
    var detail = card.querySelector(".reel__detail");
    var plate = card.querySelector(".reel__plateT");
    var plateNote = card.querySelector(".reel__plateS");
    var tTitle = title ? title.textContent : "";
    var videoSrc = card.getAttribute("data-video");
    var items = reelItems(card);
    var photoSrc = card.getAttribute("data-photo") || (items.length ? items[0].src : "");
    modal.classList.remove("modal--video", "modal--photo", "modal--photo-vert", "modal--has-tabs");

    if (photoSrc && items.length) {
      /* 사진 납품 사례: 세부 제품 탭 → 그 제품의 사진만 크게 보고, 아래 썸네일 · 좌우 화살표 · 설명으로 넘긴다.
         카드마다 제품·묶음·장수·라벨이 다르므로 카드에 적힌 값만 읽어 쓴다(하드코딩 없음). */
      var prods = reelProducts(items);
      if (prodIndex >= prods.length) prodIndex = 0;
      var pool = prods.length ? prods[prodIndex].items : items;
      var groups = reelGroups(pool);
      var keepGroup = false;
      groups.forEach(function (g) { if (g.name === groupKey) keepGroup = true; });
      if (groupKey && !keepGroup) groupKey = "";
      var view = pool;
      if (groupKey) {
        var only = pool.filter(function (it) { return it.group === groupKey; });
        if (only.length) view = only;
      }
      if (photoIndex >= view.length) photoIndex = 0;
      var cur = view[photoIndex];
      /* 세로 사진(인물 착용 등)은 모달 사진 칸을 조금 넓게 열어 작게 보이지 않게 한다 */
      if (card.getAttribute("data-photo-orient") === "portrait") modal.classList.add("modal--photo-vert");
      modal.classList.add("modal--photo");
      if (prods.length) modal.classList.add("modal--has-tabs");

      /* 제품 탭 — 제품이 하나라도 적혀 있으면 보인다(추후 제품을 더하면 옆에 붙는다) */
      var tabsHtml = "";
      if (prods.length) {
        tabsHtml = '<div class="mgallery__tabs" role="tablist" aria-label="' + esc(t("gal.products")) + '">' +
          prods.map(function (p, i) {
            return '<button class="mgtab" type="button" role="tab" data-prod="' + i + '"' +
              ' aria-selected="' + (i === prodIndex ? "true" : "false") + '">' +
              esc(reelName(p.name, p.nameEn)) + '</button>';
          }).join("") + "</div>";
      }

      /* 보기 필터 — 한 제품 안에 묶음이 둘 이상일 때만 (예: 전체 (8) · 착용샷 (2) · 자수·디테일 (6)) */
      var filtersHtml = "";
      if (groups.length > 1) {
        var chips = '<button class="mfilter" type="button" data-grp="0" aria-pressed="' +
          (groupKey === "" ? "true" : "false") + '">' + esc(t("gal.all")) + " (" + pool.length + ")</button>";
        groups.forEach(function (g, i) {
          chips += '<button class="mfilter" type="button" data-grp="' + (i + 1) + '" aria-pressed="' +
            (groupKey === g.name ? "true" : "false") + '">' +
            esc(reelName(g.name, g.nameEn)) + " (" + g.items.length + ")</button>";
        });
        filtersHtml = '<div class="mgallery__filters" role="group" aria-label="' + esc(t("gal.view")) + '">' + chips + "</div>";
      }

      /* 큰 사진(또는 영상)과 그 설명 — 설명은 지금 보는 항목의 라벨로 바뀐다 */
      var mainHtml = cur.video
        ? '<video class="mgallery__clip" src="' + esc(cur.src) + '"' +
          (cur.poster ? ' poster="' + esc(cur.poster) + '"' : "") +
          ' width="' + esc(String(cur.w)) + '" height="' + esc(String(cur.h)) + '"' +
          ' controls muted loop playsinline preload="auto"' +
          ' aria-label="' + esc(cur.labelKey ? t(cur.labelKey) : tTitle) + '"></video>'
        : '<img class="mmedia__photo" src="' + esc(cur.src) + '"' +
          ' width="' + esc(String(cur.w)) + '" height="' + esc(String(cur.h)) + '"' +
          ' alt="' + esc(cur.alt || tTitle) + '">';
      var capText = cur.labelKey ? t(cur.labelKey)
        : (prods.length ? reelName(prods[prodIndex].name, prods[prodIndex].nameEn) : "");

      var shotBtns = "";
      if (view.length > 1) {
        var shotsKey = card.getAttribute("data-shots-label") || "photo.shots";
        /* 묶음으로 걸러 보는 중에는 장수가 달라지므로 일반 문구를 쓴다 */
        var groupLabel = view.length === pool.length ? t(shotsKey) : t("photo.shots");
        shotBtns = '<div class="mgallery__thumbs' + (view.length > 4 ? ' mgallery__thumbs--many' : '') + '" role="group" aria-label="' + esc(groupLabel) + '">' +
          view.map(function (it, i) {
            var thumbSrc = it.video ? it.poster : it.src;
            return '<button class="mshot" type="button" data-shot="' + i + '"' +
              ' aria-pressed="' + (i === photoIndex ? "true" : "false") + '">' +
              (thumbSrc ? '<img src="' + esc(thumbSrc) + '" width="64" height="64" alt=""' +
                ' loading="lazy" decoding="async">' : "") +
              '<span>' + esc(it.labelKey ? t(it.labelKey) : "") + '</span>' +
              (it.video ? '<em class="mshot__kind">' + esc(t("gal.clip")) + "</em>" : "") +
              '</button>';
          }).join("") + "</div>";
      }

      modalMedia.innerHTML = '<div class="mmedia mmedia--photo">' + tabsHtml +
        '<div class="mgallery__main">' + mainHtml + "</div>" +
        (capText ? '<p class="mgallery__cap">' + esc(capText) + "</p>" : "") +
        filtersHtml + shotBtns + "</div>";

      /* 영상 항목이 크게 보이면 바로 재생 */
      var clip = modalMedia.querySelector(".mgallery__clip");
      if (clip) {
        var cp = clip.play();
        if (cp && cp.catch) cp.catch(function () {});
      }

      Array.prototype.forEach.call(modalMedia.querySelectorAll(".mgtab"), function (b) {
        b.addEventListener("click", function () {
          var i = parseInt(b.getAttribute("data-prod"), 10) || 0;
          if (i === prodIndex) return;
          prodIndex = i;
          groupKey = "";
          photoIndex = 0;
          renderReel(activeReel);
          var again = modalMedia.querySelector('.mgtab[data-prod="' + i + '"]');
          if (again) again.focus();
        });
      });
      Array.prototype.forEach.call(modalMedia.querySelectorAll(".mfilter"), function (b) {
        b.addEventListener("click", function () {
          var k = b.getAttribute("data-grp");
          var name = k === "0" ? "" : groups[parseInt(k, 10) - 1].name;
          if (name === groupKey) return;
          groupKey = name;
          photoIndex = 0;
          renderReel(activeReel);
          var again = modalMedia.querySelector('.mfilter[data-grp="' + k + '"]');
          if (again) again.focus();
        });
      });
      Array.prototype.forEach.call(modalMedia.querySelectorAll(".mshot"), function (b) {
        b.addEventListener("click", function () {
          var i = parseInt(b.getAttribute("data-shot"), 10) || 0;
          if (i === photoIndex) return;
          photoIndex = i;
          renderReel(activeReel);
          var again = modalMedia.querySelector('.mshot[data-shot="' + i + '"]');
          if (again) again.focus();
        });
      });
    } else if (videoSrc) {
      var poster = card.getAttribute("data-poster") || "";
      modal.classList.add("modal--video");
      modalMedia.innerHTML = '<div class="mmedia mmedia--video">' +
        '<video class="mmedia__video" src="' + esc(videoSrc) + '"' +
        (poster ? ' poster="' + esc(poster) + '"' : "") +
        ' controls muted loop playsinline preload="auto" aria-label="' + esc(tTitle) + '"></video>' +
        "</div>";
      var mv = modalMedia.querySelector("video");
      if (mv) {
        var pr = mv.play();
        if (pr && pr.catch) pr.catch(function () {});
      }
    } else {
      modalMedia.innerHTML = '<div class="mmedia"><span class="mmedia__plate">' +
        "<b>" + esc(plate ? plate.textContent : tTitle) + "</b>" +
        "<i>" + esc(plateNote ? plateNote.textContent : t("reel.pending")) + "</i>" +
        "</span></div>";
    }
    modalTitle.textContent = tTitle;
    modalTag.textContent = tag ? tag.textContent : "";
    /* 카드마다 모달 상단 분류 문구를 바꿀 수 있게 (기본값: 상품 구성) */
    var kick = modal.querySelector(".modal__kicker");
    if (kick) {
      var kickKey = card.getAttribute("data-kicker");
      kick.textContent = kickKey ? t(kickKey) : t("rd.kicker");
    }
    modalDetail.innerHTML = "";
    if (detail) {
      var clone = detail.cloneNode(true);
      clone.removeAttribute("hidden");
      clone.className = "rd";
      modalDetail.appendChild(clone);
    }
  }

  function openReel(card) {
    if (!modal || !card) return;
    lastFocus = document.activeElement;
    activeReel = card;
    photoIndex = 0;              /* 열 때는 늘 첫 장부터 */
    prodIndex = 0;               /* 세부 제품도 늘 첫 제품부터 */
    groupKey = "";
    renderReel(card);
    modal.hidden = false;
    document.body.classList.add("is-locked");
    var x = modal.querySelector(".modal__x");
    if (x) x.focus();
  }

  function closeReel() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    modal.classList.remove("modal--video", "modal--photo", "modal--photo-vert", "modal--has-tabs");
    document.body.classList.remove("is-locked");
    if (modalMedia) {
      Array.prototype.forEach.call(modalMedia.querySelectorAll("video"), function (v) { v.pause(); });
      modalMedia.innerHTML = "";
    }
    activeReel = null;
    if (lastFocus && lastFocus.focus && document.contains(lastFocus)) lastFocus.focus();
  }

  document.querySelectorAll(".reel").forEach(function (card) {
    var mediaBtn = card.querySelector(".reel__media");
    if (mediaBtn) mediaBtn.addEventListener("click", function () { openReel(card); });
  });

  /* 카드 영상: 화면에 들어올 때만 내려받아 재생하고, 벗어나면 멈춥니다 (모바일 데이터·배터리) */
  (function () {
    var vids = Array.prototype.slice.call(document.querySelectorAll("video[data-src]"));
    if (!vids.length) return;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function load(v) {
      if (!v.getAttribute("src")) {
        v.setAttribute("src", v.getAttribute("data-src"));
        v.load();
      }
    }
    function play(v) {
      load(v);
      var p = v.play();
      if (p && p.catch) p.catch(function () {});
    }

    if (reduce) return;

    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) play(e.target);
          else e.target.pause();
        });
      }, { rootMargin: "240px 0px", threshold: 0.2 });
      vids.forEach(function (v) { io.observe(v); });
    } else {
      vids.forEach(play);
    }
  })();

  /* 카드 사진 여러 장: 3장 이상이면 3초마다 다음 사진으로 넘어간다(두 장 카드는 위 CSS 전환이 맡는다).
     지금 보이는 사진·점에만 is-on 을 붙이고, 움직임 줄이기 설정이면 첫 장에 그대로 멈춘다. */
  (function () {
    var medias = Array.prototype.slice.call(document.querySelectorAll(".reel__media--cycle"));
    if (!medias.length) return;
    var mq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;

    medias.forEach(function (media) {
      var shots = Array.prototype.slice.call(media.querySelectorAll(".reel__photo"));
      var dots = Array.prototype.slice.call(media.querySelectorAll(".reel__dots i"));
      if (shots.length < 2) return;
      var at = 0;

      function show(n) {
        at = ((n % shots.length) + shots.length) % shots.length;
        shots.forEach(function (im, k) { im.classList.toggle("is-on", k === at); });
        dots.forEach(function (d, k) { d.classList.toggle("is-on", k === at); });
      }

      show(0);
      if (shots.length < 3) return;

      window.setInterval(function () {
        if (document.hidden) return;          /* 탭을 보지 않는 동안은 멈춰 둔다 */
        if (mq && mq.matches) { if (at !== 0) show(0); return; }
        show(at + 1);
      }, 3000);

      if (mq && mq.addEventListener) {
        mq.addEventListener("change", function () { if (mq.matches) show(0); });
      }
    });
  })();

  if (modal) {
    modal.querySelectorAll("[data-close]").forEach(function (el) {
      el.addEventListener("click", closeReel);
    });

    document.addEventListener("keydown", function (e) {
      if (modal.hidden) return;
      if (e.key === "Escape") { closeReel(); return; }
      /* 사진이 두 장 이상이면 좌우 화살표로도 사진을 바꿔 볼 수 있게 */
      if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && modal.classList.contains("modal--photo")) {
        var shots = modalMedia.querySelectorAll(".mshot");
        if (shots.length > 1) {
          e.preventDefault();
          photoIndex = (photoIndex + (e.key === "ArrowRight" ? 1 : shots.length - 1)) % shots.length;
          renderReel(activeReel);
          var on = modalMedia.querySelector('.mshot[data-shot="' + photoIndex + '"]');
          if (on) on.focus();
          return;
        }
      }
      if (e.key !== "Tab") return;
      var focusables = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if (!focusables.length) return;
      var first = focusables[0];
      var last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }

  function goContact() {
    var target = document.getElementById("contact");
    if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  /* ---------------------------------------------------------- copy email */
  var copyBtn = document.getElementById("copyEmail");
  if (copyBtn) {
    copyBtn.addEventListener("click", function () {
      var mail = "univgoods@naver.com";
      function done() {
        copyBtn.textContent = t("copy.done");
        window.setTimeout(function () { copyBtn.textContent = t("ct.copy"); }, 1600);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(mail).then(done, function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = mail; document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  }

  /* ---------------------------------------------------------- form */
  /* 이메일 사본에 담을 칸 — 화면의 문의 항목과 같은 이름 */
  var INQUIRY_MAIL_FIELDS = ["kind", "org", "name", "phone", "email", "items", "due", "size", "memo"];
  var form = document.getElementById("quoteForm");
  var status = document.getElementById("formStatus");
  var mailBtn = document.getElementById("mailtoBtn");

  function fieldVal(name) {
    var el = form.elements[name];
    return el && el.value ? el.value.trim() : "";
  }

  function buildMailto() {
    var kind = form.querySelector('input[name="kind"]:checked');
    var subject = "[sanjinimall.com] " + (kind ? kind.value : "") + " - " + (fieldVal("org") || "");
    var lines = [
      "문의 구분 / Type: " + (kind ? kind.value : ""),
      "소속 / Organisation: " + fieldVal("org"),
      "담당자 / Name: " + fieldVal("name"),
      "연락처 / Phone: " + fieldVal("phone"),
      "이메일 / Email: " + fieldVal("email"),
      "희망 품목·수량 / Items: " + fieldVal("items"),
      "희망 납기 / Date: " + fieldVal("due"),
      "키·사이즈 / Size: " + fieldVal("size"),
      "",
      "상세 요청 / Details:",
      fieldVal("memo")
    ];
    return "mailto:univgoods@naver.com?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(lines.join("\n").slice(0, 1800));
  }

  function syncMailto() {
    if (mailBtn && form) mailBtn.setAttribute("href", buildMailto());
  }
  if (form) {
    form.addEventListener("input", syncMailto);
    form.addEventListener("change", syncMailto);
    syncMailto();
  }

  function setStatus(kind, key) {
    if (!status) return;
    status.className = "form__status form__row--full " + (kind === "ok" ? "is-ok" : kind === "err" ? "is-err" : "");
    status.textContent = key ? t(key) : "";
  }

  if (form) {
    var Store = window.SJStore;

    /* 이메일 사본 — 접수 성공 뒤에 조용히 한 통 더 보냅니다.
       Supabase 저장과 무관하게(formsubmit 인증 전·CORS·외부 오류와 상관없이) 동작하도록
       fetch 대신 숨은 iframe 으로 폼을 그대로 POST 합니다. 이 요청이 실패해도 접수 결과에는 영향이 없습니다. */
    function mailCopy(payload) {
      try {
        var fields = {};
        INQUIRY_MAIL_FIELDS.forEach(function (k) { if (payload[k]) fields[k] = payload[k]; });
        fields._subject = payload._subject || "[sanjinimall.com] 새 제작 문의";
        fields._template = "table";
        fields._captcha = "false";
        fields.agree = payload.agree || "동의";

        var frame = document.createElement("iframe");
        frame.name = "sjMailFrame" + Date.now();
        frame.style.display = "none";
        frame.setAttribute("aria-hidden", "true");
        frame.tabIndex = -1;
        document.body.appendChild(frame);

        var f = document.createElement("form");
        f.action = "https://formsubmit.co/univgoods@naver.com";
        f.method = "POST";
        f.target = frame.name;
        f.style.display = "none";
        Object.keys(fields).forEach(function (k) {
          var i = document.createElement("input");
          i.type = "hidden"; i.name = k; i.value = fields[k];
          f.appendChild(i);
        });
        document.body.appendChild(f);
        f.submit();

        window.setTimeout(function () { try { f.parentNode.removeChild(f); } catch (e) {} }, 1500);
        window.setTimeout(function () { try { frame.parentNode.removeChild(frame); } catch (e) {} }, 20000);
      } catch (e) {}
    }

    /* 예전 방식(이메일만) — 데이터 연결 모듈이 없는 비상시에만 씁니다. */
    function submitByMail(payload, done) {
      fetch("https://formsubmit.co/ajax/univgoods@naver.com", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(payload)
      }).then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (json) {
          done(res.ok && (json.success === "true" || json.success === true));
        });
      }).catch(function () { done(false); });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.checkValidity()) {
        form.reportValidity();
        return;
      }
      syncMailto();

      var data = new FormData(form);
      var payload = {};
      data.forEach(function (v, k) { payload[k] = v; });
      payload._subject = payload._subject + " · " + (payload.kind || "") + " · " + (payload.org || "");

      /* 스팸 방지용 숨김칸(_honey)에 값이 있으면 접수하지 않고 성공한 척만 합니다. */
      if (payload._honey) { form.reset(); syncMailto(); return; }

      var btn = document.getElementById("submitBtn");
      if (btn) btn.disabled = true;
      setStatus("", "st.sending");

      function finish(ok) {
        if (btn) btn.disabled = false;
        if (ok) {
          setStatus("ok", "st.ok");
          form.reset();
          syncMailto();
          mailCopy(payload);   /* 이메일 사본은 뒤에서 조용히 */
        } else {
          setStatus("err", "st.err");
        }
      }

      if (!Store || !Store.submitInquiry) { submitByMail(payload, finish); return; }

      Store.submitInquiry(payload).then(function (res) {
        finish(!!(res && res.ok));
      }).catch(function () { finish(false); });
    });
  }
})();
