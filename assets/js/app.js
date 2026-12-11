/* ==========================================================================
   유니브굿즈 univgoods — sanjinimall.com
   언어 전환 · 상품 구성 모달 · 유니머니 조회 · 문의 폼
   ========================================================================== */
(function () {
  "use strict";

  var I18N = {
    ko: {
      "a11y.skip": "본문으로 바로가기",
      "top.brand": "대학 굿즈 전문 기업 · 학과·행사 담당자를 위한 제작 파트너",
      "brand.line1": "학위복 · 과잠 · 굿즈 제작",
      "brand.line2": "대학 학과·행사 담당자 파트너",
      "nav.items": "상품 안내",
      "nav.process": "진행 절차",
      "nav.money": "정산 · 유니머니",
        "nav.contact": "상담 · 문의",

      "hero.kicker": "대학 학과 · 행사 담당자를 위한 제작 카탈로그",
      "hero.title": "학위복 · 과잠 · 굿즈 각인<br>행사 선물세트까지",
      "hero.lead": "유니브굿즈는 대학 학과·단과대·행사 담당 선생님의 제작을 맡는 회사입니다. 로고 파일과 수량, 사용 날짜를 주시면 시안과 견적으로 시작해 납품·정산까지 한 번에 진행합니다. 외국인 유학생을 위한 소량 굿즈와 한국어·English 안내도 함께 준비합니다.",
      "hero.cta1": "상담 · 견적 요청",
      "hero.cta2": "상품 안내 보기",
      "hero.chip1": "로고 파일만 주시면 시안까지",
      "hero.chip2": "샘플 확인 후 제작",
      "hero.chip3": "납품 현장 카드 결제",

      "hero.sum.cap": "한눈 요약",
      "hero.sum.k1": "취급 영역", "hero.sum.v1": "학위복 · 과잠 · 굿즈 각인 · 행사 선물세트",
      "hero.sum.k2": "진행 범위", "hero.sum.v2": "시안 → 샘플 → 제작 → 검수 → 납품 → 정산",
      "hero.sum.k3": "결제", "hero.sum.v3": "납품 현장 카드 단말기 · 계좌이체",
      "hero.sum.k4": "행정 서류", "hero.sum.v4": "견적서 · 거래명세서 · 전자세금계산서 · 사업자등록증 · 통장사본",
      "hero.sum.k5": "소량 · 유학생", "hero.sum.v5": "소량 제작 · 한국어·English 안내",
      "hero.sum.k6": "문의", "hero.sum.v6": "1688-0147 · univgoods@naver.com",

      "show.kicker": "상품 안내",
      "show.title": "네 가지 상품을 한 팀이 맡습니다",
      "show.note": "카드를 누르면 상품 구성과 ‘받는 분이 먼저 보는 것’이 열립니다.",

      "reel.pending": "촬영본 준비 중",
      "reel.open2": "구성 보기",
      "reel.live": "실제 제작 사례",
      "reel.call": "전화 상담",
      "reel.ask": "이 상품 문의",
      "reel.close": "구성 닫기",
      "reel.open.gown": "석·박사 학위복 구성 열기",
      "reel.open.jacket": "학교 점퍼(과잠) 구성 열기",
      "reel.open.goods": "굿즈 각인 구성 열기",
      "reel.open.gift": "행사 선물세트 실제 제작 사례 영상 열기",

      "rd.kicker": "상품 구성",
      "rd.compose": "이렇게 구성됩니다",
      "rd.react": "받는 분이 먼저 보는 것",
      "rd.ask": "이 상품으로 문의하기",
      "rd.note": "지금 보시는 화면은 구성 안내입니다. 실제 납품·착용 촬영본이 준비되는 대로 이 자리에서 재생됩니다.",
      "um.state": "학과 코드를 조회하면 이곳에 잔여 유니머니와 출고·차감 내역이 표시됩니다.",
      "rd.note.actual": "실제 납품·제작 사례 영상입니다.",

      "show.gown.t": "석·박사 학위복", "show.gown.tag": "제작 · 대여",
      "show.gown.spec": "학위복 · 학위모 · 후드 · 숄 / 제작 또는 대여",
      "show.gown.lead": "사진에 그대로 남는 옷. 학교 규정과 사이즈를 먼저 맞춥니다.",
      "show.gown.flag": "박사가운 공식대리점",
      "show.gown.c1": "학위복 · 학위모 · 후드 · 숄 세트 구성",
      "show.gown.c2": "학교 규정 색상·기장에 맞춘 제작 또는 기간 대여",
      "show.gown.c3": "키·체형을 받아 사이즈 배분, 개별 포장",
      "show.gown.c4": "박사가운 공식대리점으로 진행",
      "show.gown.r1": "어깨선과 기장. 원단과 기장을 학교 규정에 맞춰 확인합니다.",
      "show.gown.r2": "당일 헐렁하거나 짧지 않게, 키·체형으로 사이즈를 나눕니다.",
      "show.gown.r3": "대여로 드리는 경우 회수·세탁·정리 일정까지 함께 잡아 다음 행사에 차질이 없게 합니다.",

      "show.jacket.t": "학교 점퍼(과잠)", "show.jacket.tag": "단체 제작",
      "show.jacket.spec": "로고 자수 · 패치 / 사이즈 배분 · 개별 포장",
      "show.jacket.lead": "학생들이 매일 입는 옷. 핏과 자수 마감을 먼저 봅니다.",
      "show.jacket.flag": "사이즈 실측 · 이름표 포장",
      "show.jacket.c1": "학과 · 단과대 · 동아리 단체 제작",
      "show.jacket.c2": "로고 자수 · 패치, 등판·소매 배치 설계",
      "show.jacket.c3": "사이즈 실측 → 인원별 배분 → 이름표 개별 포장",
      "show.jacket.r1": "입었을 때의 핏과 무게. 원단과 안감을 먼저 확인합니다.",
      "show.jacket.r2": "자수 마감과 색. 로고가 뭉개지지 않도록 위치를 맞춥니다.",
      "show.jacket.r3": "사이즈가 안 맞아 남는 벌이 없도록, 실측을 받아 인원별로 나눕니다.",

      "show.goods.t": "굿즈 각인 · 소량 굿즈", "show.goods.tag": "각인 · 소량",
      "show.goods.spec": "텀블러 · 볼펜 · 키링 / 레이저 각인",
      "show.goods.lead": "받자마자 쓰는 물건. 손이 가는 품목부터 제안합니다.",
      "show.goods.flag": "유학생 안내 한국어 · English",
      "show.goods.c1": "텀블러 · 볼펜 · 키링 레이저 각인",
      "show.goods.c2": "에코백 · 스티커 · 자수 타올 · 다식접시 · 학위기 케이스",
      "show.goods.c3": "유학생 웰컴키트, 한국어·English 안내문",
      "show.goods.r1": "받자마자 바로 쓰는 물건인지. 매일 손이 가는 품목부터 제안합니다.",
      "show.goods.r2": "각인 위치와 마감. 로고가 작아도 읽히도록 맞춥니다.",
      "show.goods.r3": "유학생에게는 영문 이름과 안내문까지, 한국어·English로 함께 준비합니다.",

      "show.gift.t": "행사 선물세트", "show.gift.tag": "주문제작",
      "show.gift.lead": "포장을 여는 순간의 격식. 내빈 앞에서 부끄럽지 않게.",
      "show.gift.flag": "포장 · 명찰 · 당일 배포",
      "show.gift.c1": "학회 · 세미나 · 동문 행사 답례품 구성",
      "show.gift.c2": "상자 · 완충 · 리본까지 포장 설계",
      "show.gift.c3": "수량 · 명찰 · 좌석 순서까지 정리해 당일 배포",
      "show.gift.r1": "포장을 여는 순간. 상자와 완충, 리본까지 함께 준비합니다.",
      "show.gift.r2": "무엇을 왜 넣었는지 설명되는 구성으로 짭니다.",
      "show.gift.r3": "당일 배포가 엉키지 않게 수량·명찰·좌석 순서까지 맞춰 정리합니다.",

      "items.kicker": "세부 품목",
      "items.title": "취급 품목 한눈에",
      "items.note": "품목 이름을 누르면 아래 상담 문의에 그대로 담깁니다.",
      "cat.gown": "학위복", "cat.gown.d": "학위모 · 후드 · 숄 포함, 학교 규정에 맞춘 제작·대여",
      "cat.team": "과잠", "cat.team.d": "학과 · 단과대 단체, 로고 자수 · 패치",
      "cat.goods": "굿즈 각인", "cat.goods.d": "레이저 각인 · 소량 제작, 유학생 KO · EN 안내",
      "cat.gift": "선물세트", "cat.gift.d": "학회 · 세미나 답례품, 구성 · 포장 · 당일 배포",

      "item.gown.n": "석·박사 학위복", "item.gown.d": "학위복과 학위모·후드. 학교 규정에 맞춘 맞춤 제작·대여",
      "item.jacket.n": "학교 점퍼(과잠)", "item.jacket.d": "학과·단과대 단체 제작. 로고 자수·패치, 사이즈 배분까지",
      "item.gift.n": "행사 선물세트", "item.gift.d": "학회·세미나·동문 행사 답례품. 구성부터 포장·납품까지",
      "item.tumbler.n": "텀블러", "item.tumbler.d": "스테인리스 텀블러, 레이저 각인",
      "item.pen.n": "볼펜", "item.pen.d": "각인 볼펜, 기관·기업 판촉 세트",
      "item.keyring.n": "키링", "item.keyring.d": "아크릴·메탈 키링, 학과 캐릭터·로고",
      "item.tote.n": "에코백", "item.tote.d": "캔버스·면 소재, 실크·전사 인쇄. 행사 배포용",
      "item.sticker.n": "스티커", "item.sticker.d": "다이컷 스티커, 엠블럼·캐릭터 디자인",
      "item.towel.n": "자수 타올", "item.towel.d": "로고·캐릭터 자수, 행사·기념 답례품",
      "item.dish.n": "다식접시", "item.dish.d": "도자 다식접시, 기관 기념품·행사 답례",
      "item.diploma.n": "학위기 케이스", "item.diploma.d": "학위기 보관 케이스. 학교·학과 로고 인쇄·각인",
      "item.etc.n": "그 외 품목", "item.etc.d": "원하는 품목을 알려 주시면 제작처를 확인해 견적드립니다",

      "moq.t": "수량과 견적 안내",
      "moq.d": "학위복·과잠·단체 굿즈는 수량과 재질, 인쇄·자수 방식에 따라 견적이 달라집니다. 소량 행사와 유학생 기념품은 적은 수량도 가능합니다. 희망 수량과 납기를 알려 주시면 시안과 견적을 함께 안내드립니다.",
      "moq.cta": "수량 상담하기",

      "proc.kicker": "진행 절차",
      "proc.title": "맡기시면 이렇게 진행됩니다",
      "proc.lead": "로고 파일만 주시면 나머지는 저희가 준비합니다. 각 단계마다 확인받고 진행하며, 납품 현장 결제와 행정 서류는 이어서 한눈에 확인하실 수 있습니다.",
      "proc.s1t": "상담 · 견적", "proc.s1d": "품목, 수량, 예산, 납기를 확인하고 견적서를 드립니다. 전화·이메일·방문 모두 가능합니다.",
      "proc.s1n": "필요 자료 · 로고(AI·PDF·PNG), 수량, 사용 날짜",
      "proc.s2t": "시안 · 샘플", "proc.s2d": "로고를 살린 시안을 먼저 보여 드리고, 필요한 품목은 샘플로 확인한 뒤 진행합니다.",
      "proc.s2n": "확인 사항 · 인쇄 위치, 색상, 재질",
      "proc.s3t": "제작 · 검수", "proc.s3d": "자수·각인·인쇄 후 수량과 품질을 검수하고, 개별 포장으로 정리합니다.",
      "proc.s3n": "확인 사항 · 검수 결과 공유",
      "proc.s4t": "납품 · 정산", "proc.s4d": "약속한 일정에 맞춰 납품하고, 납품 현장에서 카드 단말기로 결제하실 수 있습니다.",
      "proc.s4n": "지원 · 견적서 · 거래명세서 · 세금계산서 · 사업자등록증",

      "pay.kick": "납품 · 정산",
      "pay.t": "납품 시 현장 카드 결제, 학교 행정 서류 일체",
      "pay.d": "학과 법인카드로 납품 현장에서 카드 단말기로 바로 결제하실 수 있습니다. 학교 행정 집행에 맞춰 필요한 서류를 함께 준비해 드립니다. 계좌이체도 가능하며, 서류는 담당 선생님께 먼저 보내 드립니다.",
      "pay.cta": "정산 방식 상담",
      "pay.docsT": "행정 서류 5종",
      "pay.doc1": "견적서", "pay.doc2": "거래명세서", "pay.doc3": "전자세금계산서",
      "pay.doc4": "사업자등록증", "pay.doc5": "통장사본",

      "um.secLabel": "유니머니 · 학과 담당자 전용",
      "um.q": "이미 등록된 학과·기관 담당자이신가요?",
      "um.toggle": "담당자 인증 · 유니머니 열기",
      "um.toggleClose": "담당자 인증 · 유니머니 접기",
      "um.gateKick": "학과 · 기관 담당자 인증",
      "um.gateTitle": "코드와 비밀번호로 열기",
      "um.gateNote": "부여받은 학과 코드와 비밀번호를 입력하시면 학과에서 이용 중인 항목만 열립니다. (유니머니 잔여 한도 · 학위복 보유현황)",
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
      "um.note": "금액은 숫자로 표시되지 않습니다. 학과 코드와 비밀번호로만 확인할 수 있고, 출고·차감 건마다 거래명세서와 확인 내역으로 증빙됩니다. 차감은 담당자 확인 후 확정됩니다.",
      "um.gownT": "학위복 보유현황",
      "um.gownD": "배정된 학위복의 사이즈별 보유·대여 중·잔여 수량입니다.",
      "um.gownNote": "실제 운영 시 학과별 배정·반납 현황에 따라 실시간 업데이트됩니다.",
      "um.g.phd": "박사 학위복", "um.g.ms": "석사 학위복", "um.g.bs": "학사 학위복",
      "um.g.size": "사이즈", "um.g.have": "보유", "um.g.rent": "대여 중", "um.g.free": "잔여", "um.g.st": "상태",
      "um.g.ok": "대여 가능", "um.g.part": "일부 대여 중", "um.g.out": "대여 마감",

      "ct.kicker": "상담 · 문의",
      "ct.title": "행사 준비,<br>편하게 문의하세요",
      "ct.lead": "학위복·과잠·굿즈 각인·행사 선물세트 모두 아래로 문의하시면 담당자가 확인 후 연락드립니다. 로고 파일과 수량, 사용 날짜를 함께 적어 주시면 더 빠르게 안내드릴 수 있습니다. 결제와 행정 서류는 학교 절차에 맞춰 준비해 드립니다.",
      "ct.phone": "전화", "ct.email": "이메일", "ct.copy": "복사",
      "ct.addr": "주소", "ct.addrv": "부산광역시 금정구 금강로 194번길 7-3, 세원빌딩 2층 201호",
      "ct.pay": "결제 · 정산", "ct.payv": "납품 시 현장 카드 단말기 결제",
      "ct.docs": "행정 서류", "ct.docsv": "견적서 · 거래명세서 · 전자세금계산서 · 사업자등록증 · 통장사본",
      "ct.store": "온라인 주문", "ct.storev": "스마트스토어에서도 구매할 수 있습니다",
      "ct.hint": "방문 상담도 가능합니다. 오시기 전에 전화 주시면 준비해 두겠습니다.",

      "f.kind": "문의 구분",
      "f.kind1": "석·박사 학위복 제작·대여", "f.kind2": "학교 점퍼(과잠) 제작",
      "f.kind3": "굿즈 각인 · 소량 구매", "f.kind4": "행사 선물세트 제작",
      "f.name": "담당자 성함", "f.nameph": "성함",
      "f.org": "소속 (대학 · 학과 · 부서)", "f.orgph": "예) ○○대학교 ○○학과",
      "f.tel": "연락처", "f.telph": "010-0000-0000",
      "f.email": "이메일", "f.emailph": "name@example.com",
      "f.items": "희망 품목 / 수량", "f.itemsph": "예) 박사 학위복 5벌, 과잠 40벌",
      "f.due": "희망 납기", "f.dueph": "예) 2월 셋째 주까지",
      "f.size": "키 · 사이즈 (학위복 · 과잠)", "f.sizeph": "예) 평균 170cm / M·L 각 10벌",
      "f.memo": "상세 요청 사항", "f.memoph": "로고 유무, 인쇄·자수 위치, 참고 이미지, 예산 범위, 정산 방식 등을 적어 주세요.",
      "f.agree": "문의 응대를 위한 개인정보(이름·연락처·이메일) 수집·이용에 동의합니다. 수집한 정보는 문의 응대 목적으로만 사용하고, 목적을 달성하면 파기합니다.",
      "f.submit": "상담 문의 보내기", "f.mail": "이메일로 보내기", "f.call": "1688-0147 전화",

      "st.sending": "보내는 중입니다…",
      "st.ok": "문의가 접수되었습니다. 확인 후 담당자가 연락드리겠습니다.",
      "st.err": "전송이 완료되지 않았습니다. 아래 ‘이메일로 보내기’를 누르면 작성하신 내용이 그대로 담깁니다. 또는 1688-0147로 전화 주세요.",

      "foot.tag": "대학 학과·행사 담당자를 위한 제작 파트너.<br>석·박사 학위복 · 과잠 · 굿즈 각인 · 행사 선물세트 · 박사가운 공식대리점.",
      "foot.store": "스마트스토어",
      "foot.company": "상호", "foot.ceo": "대표자", "foot.bizno": "사업자등록번호",
      "foot.mall": "통신판매업", "foot.addr": "주소", "foot.tel": "고객센터",
      "foot.note": "학위복 · 과잠 · 굿즈 각인 · 행사 선물세트 · 유학생 소량 굿즈",
      "fab.label": "상담 문의", "fab.text": "상담 문의",
      "copy.done": "복사됨"
    },

    en: {
      "a11y.skip": "Skip to content",
      "top.brand": "University Goods Specialist · Partner for Departments & Event Staff",
      "brand.line1": "Gowns · Jackets · Goods production",
      "brand.line2": "For university departments & events",
      "nav.items": "Product guide",
      "nav.process": "Process",
      "nav.money": "Settlement · UniMoney",
        "nav.contact": "Contact",

      "hero.kicker": "Production catalogue for university departments & event staff",
      "hero.title": "Gowns · class jackets · engraved goods<br>and event gift sets",
      "hero.lead": "Univgoods takes on production for university departments, colleges and event staff. Send a logo file, quantities and the date you need, and we start with a design and a quote, then carry the job through delivery and settlement. Small runs and welcome kits for international students come with guidance in Korean and English.",
      "hero.cta1": "Request a quote",
      "hero.cta2": "See the product guide",
      "hero.chip1": "Send a logo file, get a design",
      "hero.chip2": "Sample checked before production",
      "hero.chip3": "Card terminal payment on delivery",

      "hero.sum.cap": "At a glance",
      "hero.sum.k1": "What we make", "hero.sum.v1": "Gowns · class jackets · engraved goods · event gift sets",
      "hero.sum.k2": "How far we go", "hero.sum.v2": "Design → sample → production → QC → delivery → settlement",
      "hero.sum.k3": "Payment", "hero.sum.v3": "Card terminal on delivery · bank transfer",
      "hero.sum.k4": "Paperwork", "hero.sum.v4": "Quotation · delivery note · e-tax invoice · business registration · bank account copy",
      "hero.sum.k5": "Small runs", "hero.sum.v5": "Small quantities · guidance in Korean and English",
      "hero.sum.k6": "Contact", "hero.sum.v6": "1688-0147 · univgoods@naver.com",

      "show.kicker": "Product guide",
      "show.title": "Four products, handled by one team",
      "show.note": "Open a card for what goes into the product and what recipients notice first.",

      "reel.pending": "Footage in production",
      "reel.open2": "See what's in it",
      "reel.live": "Actual production footage",
      "reel.call": "Call us",
      "reel.ask": "Ask about this",
      "reel.close": "Close",
      "reel.open.gown": "Open the gown details",
      "reel.open.jacket": "Open the class jacket details",
      "reel.open.goods": "Open the engraved goods details",
      "reel.open.gift": "Open the event gift set production video",

      "rd.kicker": "What goes in",
      "rd.compose": "What goes in",
      "rd.react": "What recipients notice first",
      "rd.ask": "Enquire about this product",
      "rd.note": "This is the composition guide. Delivery and fitting footage will play here as soon as it is ready.",
      "um.state": "Enter a department code and the remaining UniMoney and deduction history appear here.",
      "rd.note.actual": "Actual production & delivery footage.",

      "show.gown.t": "Master's / doctoral gown", "show.gown.tag": "Made · rented",
      "show.gown.spec": "Gown · cap · hood · stole / made or rented",
      "show.gown.lead": "An outfit that stays in the photo. Regulations and sizing come first.",
      "show.gown.flag": "Baksa Gown official reseller",
      "show.gown.c1": "Gown, cap, hood and stole as one set",
      "show.gown.c2": "Made or rented to your school's colours and length",
      "show.gown.c3": "Sizes allocated from height and build, packed individually",
      "show.gown.c4": "Handled as Baksa Gown's official reseller",
      "show.gown.r1": "The shoulder line and length. Fabric and length are checked against your school's rules.",
      "show.gown.r2": "So no one wears a gown that is loose or short, we split sizes from heights and builds.",
      "show.gown.r3": "For rentals we book the return, cleaning and repacking so the next ceremony is not held up.",

      "show.jacket.t": "Class jacket", "show.jacket.tag": "Group order",
      "show.jacket.spec": "Logo embroidery · patches / size split · individual packing",
      "show.jacket.lead": "Worn every day. Fit and embroidery finish come first.",
      "show.jacket.flag": "Measured sizes · named packing",
      "show.jacket.c1": "Departments, colleges and clubs",
      "show.jacket.c2": "Logo embroidery and patches, placed on the back and sleeve",
      "show.jacket.c3": "Measured sizes → split per person → named individual packing",
      "show.jacket.r1": "How it fits and how heavy it feels. Fabric and lining are checked first.",
      "show.jacket.r2": "Embroidery finish and colour, with placement agreed so the logo stays sharp.",
      "show.jacket.r3": "So no one is left with the wrong size, we work from real measurements and split by person.",

      "show.goods.t": "Engraved goods · small runs", "show.goods.tag": "Engraving · small run",
      "show.goods.spec": "Tumblers · pens · keyrings / laser engraving",
      "show.goods.lead": "Something they use straight away. We start with the items hands reach for.",
      "show.goods.flag": "Guidance in Korean & English",
      "show.goods.c1": "Laser engraving on tumblers, pens and keyrings",
      "show.goods.c2": "Tote bags, stickers, embroidered towels, ceramic dishes and diploma cases",
      "show.goods.c3": "Welcome kits for international students, guidance in Korean and English",
      "show.goods.r1": "Whether it is used the moment it is handed over. We start with everyday items.",
      "show.goods.r2": "Engraving position and finish, sized and placed so a small logo still reads.",
      "show.goods.r3": "For international students we prepare English names and guidance in both languages.",

      "show.gift.t": "Event gift set", "show.gift.tag": "Made to order",
      "show.gift.lead": "The formality of opening the box. Nothing to be embarrassed about in front of guests.",
      "show.gift.flag": "Packing · name cards · same-day",
      "show.gift.c1": "Thank-you sets for conferences, seminars and alumni events",
      "show.gift.c2": "Box, padding and ribbon designed together",
      "show.gift.c3": "Quantities, name cards and seating order organised for the day",
      "show.gift.r1": "The moment the box opens. Box, padding and ribbon prepared together.",
      "show.gift.r2": "A set that can be explained, with items chosen for a reason.",
      "show.gift.r3": "Organised down to quantities, name cards and seating so distribution does not stall.",

      "items.kicker": "Item list",
      "items.title": "Everything we make, at a glance",
      "items.note": "Tap an item name and it is added to the enquiry below.",
      "cat.gown": "Gowns", "cat.gown.d": "Cap · hood · stole included, made or rented to school rules",
      "cat.team": "Class jackets", "cat.team.d": "Departments & colleges, logo embroidery · patches",
      "cat.goods": "Engraved goods", "cat.goods.d": "Laser engraving · small runs, KO & EN guidance",
      "cat.gift": "Gift sets", "cat.gift.d": "Conference & alumni gifts, packed and delivered",

      "item.gown.n": "Master's / doctoral gown", "item.gown.d": "Gowns, caps and hoods made or rented to your school's regulations",
      "item.jacket.n": "Class jacket", "item.jacket.d": "Group orders for departments and colleges, with embroidery, patches and sizes",
      "item.gift.n": "Event gift set", "item.gift.d": "Thank-you sets for conferences, seminars and alumni events, packed and delivered",
      "item.tumbler.n": "Tumbler", "item.tumbler.d": "Stainless steel tumbler with laser engraving",
      "item.pen.n": "Pen", "item.pen.d": "Engraved pens for institutional and corporate sets",
      "item.keyring.n": "Keyring", "item.keyring.d": "Acrylic or metal keyring with your department mascot or logo",
      "item.tote.n": "Tote bag", "item.tote.d": "Canvas or cotton, silk-screen or transfer print for events",
      "item.sticker.n": "Sticker", "item.sticker.d": "Die-cut stickers with emblem or mascot artwork",
      "item.towel.n": "Embroidered towel", "item.towel.d": "Logo or mascot embroidery, event and thank-you favours",
      "item.dish.n": "Ceramic dish", "item.dish.d": "Ceramic gift dish for institutional gifts and event favours",
      "item.diploma.n": "Diploma case", "item.diploma.d": "Case for the diploma, printed or engraved with your school logo",
      "item.etc.n": "Something else", "item.etc.d": "Tell us the item and we will check makers and quote it",

      "moq.t": "Quantities and quotes",
      "moq.d": "Prices for gowns, jackets and group goods depend on quantity, material and the print or embroidery method. Small event orders and student favours are fine too. Send the quantity and the date you need, and we reply with a design and a quote together.",
      "moq.cta": "Ask about quantity",

      "proc.kicker": "Process",
      "proc.title": "How we handle your order",
      "proc.lead": "Send us the logo file and we prepare the rest. You approve each step; card payment on delivery and the paperwork are set out just below.",
      "proc.s1t": "Brief & quotation", "proc.s1d": "We confirm items, quantities, budget and deadline, then send a quotation. Phone, email or a visit all work.",
      "proc.s1n": "What we need · logo (AI, PDF, PNG), quantity, event date",
      "proc.s2t": "Design & sample", "proc.s2d": "You see a design built around your logo first, then a sample where it matters before the full run.",
      "proc.s2n": "To confirm · print position, colour, material",
      "proc.s3t": "Production & QC", "proc.s3d": "Embroidery, engraving or printing, then a check of quantity and quality, packed individually.",
      "proc.s3n": "To confirm · QC result shared",
      "proc.s4t": "Delivery & settlement", "proc.s4d": "We deliver on the agreed date, and you can pay by card terminal on site.",
      "proc.s4n": "Provided · quotation · delivery note · tax invoice · business registration",

      "pay.kick": "Delivery · settlement",
      "pay.t": "Card payment on delivery, with the university's paperwork",
      "pay.d": "You can pay on site with the department's corporate card through our card terminal. We prepare the documents your university's finance office asks for, and can send them to the contact before delivery. Bank transfer is also available.",
      "pay.cta": "Ask about settlement",
      "pay.docsT": "Five documents",
      "pay.doc1": "Quotation", "pay.doc2": "Delivery note", "pay.doc3": "E-tax invoice",
      "pay.doc4": "Business registration", "pay.doc5": "Bank account copy",

      "um.secLabel": "UniMoney — for department contacts",
      "um.q": "Already a registered department or institution contact?",
      "um.toggle": "Contact sign-in · Open UniMoney",
      "um.toggleClose": "Contact sign-in · Close UniMoney",
      "um.gateKick": "Department & institution contact sign-in",
      "um.gateTitle": "Open with your code and password",
      "um.gateNote": "Enter the department code and password you were issued to see only the items your department uses — UniMoney limit, gown inventory, or both.",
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
      "um.note": "No currency figures are shown; only the department code and password reveal them. Every release is backed by a delivery note and a confirmation record, and deductions are final once your contact confirms.",
      "um.gownT": "Gown inventory",
      "um.gownD": "Assigned gowns by size — in stock, on loan and available.",
      "um.gownNote": "Live departments update in real time as gowns are assigned and returned.",
      "um.g.phd": "Doctoral gown", "um.g.ms": "Master's gown", "um.g.bs": "Bachelor's gown",
      "um.g.size": "Size", "um.g.have": "In stock", "um.g.rent": "On loan", "um.g.free": "Available", "um.g.st": "Status",
      "um.g.ok": "Available", "um.g.part": "Partly on loan", "um.g.out": "Fully on loan",

      "ct.kicker": "Contact",
      "ct.title": "Planning an event?<br>Just ask us",
      "ct.lead": "Gowns, jackets, engraved goods and gift sets — send your enquiry below and our staff will get back to you. Adding your logo file, quantity and date helps us answer faster. Payment and paperwork are handled to fit your university's procedures.",
      "ct.phone": "Phone", "ct.email": "Email", "ct.copy": "Copy",
      "ct.addr": "Address", "ct.addrv": "2F #201 Sewon Bldg., 7-3 Geumgang-ro 194beon-gil, Geumjeong-gu, Busan, Korea",
      "ct.pay": "Payment", "ct.payv": "Card terminal payment on delivery",
      "ct.docs": "Documents", "ct.docsv": "Quotation · delivery note · e-tax invoice · business registration · bank account copy",
      "ct.store": "Online store", "ct.storev": "Also available on our Naver Smart Store",
      "ct.hint": "Visits are welcome — call ahead and we will have everything ready.",

      "f.kind": "Enquiry type",
      "f.kind1": "Gown production / rental", "f.kind2": "Class jacket order",
      "f.kind3": "Engraving / small order", "f.kind4": "Event gift set",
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
      "st.ok": "Your enquiry has been received. Our staff will contact you shortly.",
      "st.err": "It did not go through. Use “Send by email” below and your message will be filled in, or call 1688-0147.",

      "foot.tag": "Production partner for university departments and event staff.<br>Gowns · class jackets · engraved goods · event gift sets · Baksa Gown official reseller.",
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

  /* ---------------------------------------------------------- unimoney (2-step gate) */
  /* 1단계: 코드 + 비밀번호 게이트 · 2단계: 인증 후 잔여 한도 · 학위복 보유현황 · 제도 안내 */
  var UMDATA = {
    "DEMO-A101": {
      pw: "1234",
      /* 학과별 이용 항목 — 이 학과는 유니머니(선결제)와 학위복 보유현황을 모두 씁니다. */
      features: { unimoney: true, gown: true },
      dept: { ko: "공학계열 A학과", en: "Engineering Dept. A" },
      granted: 480,
      rows: [
        { d: "2026.12.05", ko: "굿즈 각인 · 텀블러 30개", en: "Engraving · 30 tumblers", amt: 30 },
        { d: "2026.12.02", ko: "행사 선물세트 30세트", en: "Event gift sets × 30", amt: 90 },
        { d: "2026.11.28", ko: "석·박사 학위복 대여 5벌", en: "Gown rental × 5", amt: 45 }
      ],
      gowns: [
        { name: "um.g.phd", sizes: [
          { size: "S", have: 2, rent: 2 }, { size: "M", have: 4, rent: 1 },
          { size: "L", have: 3, rent: 1 }, { size: "XL", have: 1, rent: 0 }] },
        { name: "um.g.ms", sizes: [
          { size: "S", have: 6, rent: 1 }, { size: "M", have: 10, rent: 2 },
          { size: "L", have: 8, rent: 1 }, { size: "XL", have: 4, rent: 1 }] },
        { name: "um.g.bs", sizes: [
          { size: "S", have: 12, rent: 0 }, { size: "M", have: 18, rent: 2 },
          { size: "L", have: 14, rent: 1 }, { size: "XL", have: 6, rent: 0 }] }
      ]
    },
    "DEMO-B202": {
      pw: "5678",
      /* 유니머니는 쓰지만 학위복은 취급하지 않는 학과 — 학위복 보유현황은 열지 않는다. */
      features: { unimoney: true, gown: false },
      dept: { ko: "인문계열 B학과", en: "Humanities Dept. B" },
      granted: 300,
      rows: [
        { d: "2026.12.04", ko: "과잠 단체 제작 40벌", en: "Class jackets × 40", amt: 100 },
        { d: "2026.11.26", ko: "굿즈 각인 · 볼펜 100개", en: "Engraving · 100 pens", amt: 20 }
      ],
      gowns: [
        { name: "um.g.phd", sizes: [
          { size: "S", have: 1, rent: 0 }, { size: "M", have: 2, rent: 1 },
          { size: "L", have: 2, rent: 0 }, { size: "XL", have: 1, rent: 0 }] },
        { name: "um.g.ms", sizes: [
          { size: "S", have: 4, rent: 1 }, { size: "M", have: 6, rent: 1 },
          { size: "L", have: 5, rent: 0 }, { size: "XL", have: 2, rent: 0 }] },
        { name: "um.g.bs", sizes: [
          { size: "S", have: 10, rent: 1 }, { size: "M", have: 12, rent: 0 },
          { size: "L", have: 10, rent: 2 }, { size: "XL", have: 4, rent: 0 }] }
      ]
    },
    "DEMO-C303": {
      pw: "9012",
      /* 선결제(유니머니) 없이 학위복만 대여하는 학과 — 유니머니 영역은 열지 않는다. */
      features: { unimoney: false, gown: true },
      dept: { ko: "자연계열 C학과", en: "Natural Sciences Dept. C" },
      granted: 0,
      rows: [],
      gowns: [
        { name: "um.g.phd", sizes: [
          { size: "S", have: 1, rent: 0 }, { size: "M", have: 1, rent: 1 },
          { size: "L", have: 2, rent: 0 }, { size: "XL", have: 0, rent: 0 }] },
        { name: "um.g.ms", sizes: [
          { size: "S", have: 3, rent: 0 }, { size: "M", have: 5, rent: 2 },
          { size: "L", have: 4, rent: 1 }, { size: "XL", have: 2, rent: 0 }] },
        { name: "um.g.bs", sizes: [
          { size: "S", have: 8, rent: 2 }, { size: "M", have: 9, rent: 1 },
          { size: "L", have: 7, rent: 0 }, { size: "XL", have: 3, rent: 3 }] }
      ]
    }
  };
  var lastUm = null;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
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
        who.innerHTML = esc(data.dept[lang] || data.dept.ko) + " <b>" + esc(code) + "</b>";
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
    var remain = data.granted - total;
    var pct = Math.max(2, Math.round((remain / data.granted) * 100));
    var running = total;
    var rows = data.rows.map(function (r) {
      var bal = data.granted - running;
      running -= r.amt;
      return "<tr><td>" + r.d + "</td><td>" + esc(r[lang] || r.ko) + "</td><td>-" + r.amt +
        "</td><td>" + bal + '</td><td><span class="umok">' + esc(t("um.ok")) + "</span></td></tr>";
    }).join("");

    out.innerHTML =
      '<div class="umbal">' +
        '<div class="umbal__head"><div>' +
          '<p class="umbal__dept">' + esc(data.dept[lang] || data.dept.ko) + "</p>" +
          '<p class="umbal__code">' + esc(t("um.codeIs")) + " <b>" + esc(code) + "</b></p>" +
        "</div></div>" +
        '<div class="umbal__remain">' +
          '<span class="umbal__cap">' + esc(t("um.remainCap")) + "</span>" +
          '<span class="umbal__line"><b class="umbal__num">' + remain + "</b>" +
          '<span class="umbal__unit">' + esc(t("um.unit")) + "</span></span>" +
        "</div>" +
        '<div class="umbal__stats">' +
          "<div><span>" + esc(t("um.granted")) + "</span><b>" + data.granted + "</b></div>" +
          "<div><span>" + esc(t("um.used")) + "</span><b>" + total + "</b></div>" +
          "<div><span>" + esc(t("um.remain")) + "</span><b>" + remain + "</b></div>" +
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

  function umRenderGowns(data) {
    var wrap = umGownGridNode || document.getElementById("umGownGrid");
    if (!wrap || !data || !data.gowns) return;
    wrap.innerHTML = data.gowns.map(function (g) {
      var have = 0, rent = 0;
      g.sizes.forEach(function (s) { have += s.have; rent += s.rent; });
      var body = g.sizes.map(function (s) {
        var free = s.have - s.rent;
        var cls = free <= 0 ? "is-out" : (s.rent > 0 ? "is-part" : "is-ok");
        var word = free <= 0 ? t("um.g.out") : (s.rent > 0 ? t("um.g.part") : t("um.g.ok"));
        return "<tr><td>" + esc(s.size) + "</td><td>" + s.have + "</td><td>" + s.rent +
          "</td><td><b>" + free + "</b></td><td><span class=\"umg__st " + cls + "\">" +
          esc(word) + "</span></td></tr>";
      }).join("");
      return '<div class="umg__card">' +
        '<div class="umg__head"><h4>' + esc(t(g.name)) + "</h4>" +
          '<p class="umg__sum"><span>' + esc(t("um.g.have")) + " " + have + "</span>" +
          "<span>" + esc(t("um.g.rent")) + " " + rent + "</span>" +
          "<span>" + esc(t("um.g.free")) + " " + (have - rent) + "</span></p></div>" +
        '<div class="umg__tablewrap"><table class="umg__table"><thead><tr>' +
          "<th>" + esc(t("um.g.size")) + "</th><th>" + esc(t("um.g.have")) + "</th>" +
          "<th>" + esc(t("um.g.rent")) + "</th><th>" + esc(t("um.g.free")) + "</th>" +
          "<th>" + esc(t("um.g.st")) + "</th></tr></thead><tbody>" + body +
        "</tbody></table></div></div>";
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
  function umUnlock(code) {
    var data = UMDATA[code];
    if (!data) { umLock(true); umShowError(true); return false; }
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
    umSetFeatures(null);
    umSetTitle(null);
    if (umOpen) umOpen.hidden = true;
    if (umGate) umGate.hidden = false;
    if (umOutNode) umOutNode.innerHTML = "";
    if (umGownGridNode) umGownGridNode.innerHTML = "";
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

  if (umForm && umCode && umPw) {
    umForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var code = (umCode.value || "").trim().toUpperCase();
      var pw = (umPw.value || "").trim();
      var data = UMDATA[code];
      if (!data || data.pw !== pw) {
        umLock(false);
        umShowError(true);
        umPw.focus();
        return;
      }
      umUnlock(code);
    });
    document.querySelectorAll(".umchip").forEach(function (b) {
      b.addEventListener("click", function () {
        umCode.value = b.getAttribute("data-code");
        umPw.value = b.getAttribute("data-pw");
        umUnlock(umCode.value.trim().toUpperCase());
      });
    });
  }

  if (umLockBtn) {
    umLockBtn.addEventListener("click", function () {
      umLock(true);
      if (umCode) umCode.focus();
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

  /* #unimoney 로 들어오면 1단계(코드·비번 게이트)까지만 자동으로 펼쳐진다 */
  function umFromHash() {
    if (location.hash === "#unimoney") setUm(true);
  }
  umFromHash();
  window.addEventListener("hashchange", umFromHash);

  /* ---------------------------------------------------------- item -> form */
  var itemsField = document.getElementById("f-items");
  var form = document.getElementById("quoteForm");

  function selectKind(value) {
    if (!form || !value) return;
    var radios = form.querySelectorAll('input[name="kind"]');
    for (var i = 0; i < radios.length; i++) {
      if (radios[i].value === value) { radios[i].checked = true; return; }
    }
  }

  function addItemToForm(name, kind, doScroll) {
    if (!itemsField || !name) return;
    var cur = itemsField.value.trim();
    selectKind(kind);
    if (!(cur && cur.indexOf(name) !== -1)) {
      itemsField.value = cur ? cur.replace(/,\s*$/, "") + ", " + name : name;
    }
    syncMailto();
    if (doScroll) goContact();
  }

  document.querySelectorAll(".item").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var name = lang === "en" ? btn.getAttribute("data-item-en") : btn.getAttribute("data-item");
      addItemToForm(name, btn.getAttribute("data-kind"), true);
      window.setTimeout(function () { if (itemsField) itemsField.focus({ preventScroll: true }); }, 620);
    });
  });

  document.querySelectorAll(".reel__cta").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var name = lang === "en" ? btn.getAttribute("data-item-en") : btn.getAttribute("data-item");
      addItemToForm(name, btn.getAttribute("data-kind"), true);
    });
  });

  /* ------------------------------------------------- showcase (catalog modal) */
  var modal = document.getElementById("reelModal");
  var modalMedia = document.getElementById("reelMedia");
  var modalTitle = document.getElementById("reelTitle");
  var modalTag = document.getElementById("reelTag");
  var modalDetail = document.getElementById("reelDetail");
  var modalAsk = document.getElementById("reelAsk");
  var activeReel = null;
  var lastFocus = null;

  function renderReel(card) {
    if (!card || !modal) return;
    var title = card.querySelector(".reel__h");
    var tag = card.querySelector(".reel__tag");
    var detail = card.querySelector(".reel__detail");
    var plate = card.querySelector(".reel__plateT");
    var plateNote = card.querySelector(".reel__plateS");
    var tTitle = title ? title.textContent : "";
    var videoSrc = card.getAttribute("data-video");

    if (videoSrc) {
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
      modal.classList.remove("modal--video");
      modalMedia.innerHTML = '<div class="mmedia"><span class="mmedia__plate">' +
        "<b>" + esc(plate ? plate.textContent : tTitle) + "</b>" +
        "<i>" + esc(plateNote ? plateNote.textContent : t("reel.pending")) + "</i>" +
        "</span></div>";
    }
    modalTitle.textContent = tTitle;
    modalTag.textContent = tag ? tag.textContent : "";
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
    renderReel(card);
    modal.hidden = false;
    document.body.classList.add("is-locked");
    var x = modal.querySelector(".modal__x");
    if (x) x.focus();
  }

  function closeReel() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    modal.classList.remove("modal--video");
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

  if (modal) {
    modal.querySelectorAll("[data-close]").forEach(function (el) {
      el.addEventListener("click", closeReel);
    });

    document.addEventListener("keydown", function (e) {
      if (modal.hidden) return;
      if (e.key === "Escape") { closeReel(); return; }
      if (e.key !== "Tab") return;
      var focusables = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if (!focusables.length) return;
      var first = focusables[0];
      var last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });

    if (modalAsk) modalAsk.addEventListener("click", function () {
      var card = activeReel;
      if (!card) return;
      var name = lang === "en" ? card.getAttribute("data-item-en") : card.getAttribute("data-item");
      closeReel();
      addItemToForm(name, card.getAttribute("data-kind"), true);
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

      var btn = document.getElementById("submitBtn");
      if (btn) btn.disabled = true;
      setStatus("", "st.sending");

      fetch("https://formsubmit.co/ajax/univgoods@naver.com", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(payload)
      }).then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (json) {
          var ok = res.ok && (json.success === "true" || json.success === true);
          if (ok) {
            setStatus("ok", "st.ok");
            form.reset();
            syncMailto();
          } else {
            setStatus("err", "st.err");
          }
        });
      }).catch(function () {
        setStatus("err", "st.err");
      }).then(function () {
        if (btn) btn.disabled = false;
      });
    });
  }
})();
