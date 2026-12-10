/* ==========================================================================
   유니브굿즈 custom.univgoods.kr — language + interactions
   ========================================================================== */
(function () {
  "use strict";

  var I18N = {
    ko: {
      "a11y.skip": "본문으로 바로가기",
      "top.brand": "박사가운 공식대리점 · 부산대학교 후원의 집",
      "brand.line1": "박사가운 공식대리점",
      "brand.line2": "커스텀 주문제작 전용몰",
      "nav.custom": "주문제작",
      "nav.items": "품목",
      "nav.process": "제작 과정",
      "nav.gowns": "학위복 파트",
      "nav.facility": "시설·물류",
      "nav.qr": "QR 대여",
      "nav.contact": "견적 문의",

      "hero.kicker": "CUSTOM GOODS ATELIER · 부산대 앞 유니브굿즈",
      "hero.title": "대학·학과·기관·기업<br>커스텀 주문제작 <em>전용몰</em>",
      "hero.lead": "학위기 케이스부터 에코백·텀블러·키링·자수 타올·다식접시까지. 학과 행사, 졸업 기념, 기관·기업 판촉물을 <strong>시안부터 납품까지</strong> 한 곳에서 진행합니다.",
      "hero.cta1": "시안·견적 요청",
      "hero.cta2": "주문제작 품목 보기",
      "hero.chip1": "최소 수량 품목별 상담",
      "hero.chip2": "시안·샘플 확인 후 제작",
      "hero.chip3": "단체 납품·정산",
      "hero.cap1": "맞춤 제작",
      "hero.cap2": "로고·엠블럼 자수까지",
      "hero.badge": "담당자<br>직접 상담",

      "trust.1t": "박사가운 공식대리점", "trust.1s": "학위복 제작·대여·케어",
      "trust.2t": "3층 전용 보관·제습", "trust.2s": "온·습도 자동 제어",
      "trust.3t": "자체 물류 차량", "trust.3s": "1톤 윙바디 · 스타렉스 · 봉고 밴",
      "trust.4t": "학과 QR 대여 시스템", "trust.4s": "900명 규모 학과 대응",

      "custom.kicker": "CUSTOM PRODUCTION",
      "custom.title": "품목부터 수량, 납기까지<br>한 번에 정리해 드립니다",
      "custom.lead": "학과 행사·졸업 기념·기관 기념품·기업 판촉물까지 목적에 맞춰 품목과 인쇄 방식을 제안합니다. 로고 파일과 수량, 필요한 날짜만 알려 주세요.",
      "custom.p1t": "품목 제안",
      "custom.p1d": "예산과 수량에 맞는 품목·재질·인쇄 방식(실크·전사·각인·자수)을 함께 고릅니다.",
      "custom.p2t": "시안 · 샘플",
      "custom.p2d": "로고를 살린 시안을 먼저 보여 드리고, 필요한 품목은 샘플로 확인한 뒤 진행합니다.",
      "custom.p3t": "제작 · 검수",
      "custom.p3d": "인쇄·자수·각인 후 수량과 품질을 검수하고, 개별 포장으로 정리합니다.",
      "custom.p4t": "납품 · 정산",
      "custom.p4d": "매장 수령 또는 자체 차량 배송. 단체 주문은 일정에 맞춰 납품하고 정산합니다.",

      "items.kicker": "PRODUCT LINE-UP",
      "items.title": "주문제작 품목",
      "items.note": "품목을 누르면 아래 견적 요청서에 그대로 담깁니다.",
      "item1.n": "학위기 케이스", "item1.d": "학위기 보관용 케이스. 학교·학과 로고 인쇄·각인",
      "item2.n": "에코백", "item2.d": "캔버스·면 소재, 실크·전사 인쇄. 행사 배포용",
      "item3.n": "텀블러", "item3.d": "스테인리스 텀블러, 레이저 각인",
      "item4.n": "키링", "item4.d": "아크릴·메탈 키링, 학과 캐릭터·로고",
      "item5.n": "볼펜", "item5.d": "각인 볼펜, 기관·기업 판촉 세트",
      "item6.n": "스티커", "item6.d": "다이컷 스티커, 엠블럼·캐릭터 디자인",
      "item7.n": "자수 타올", "item7.d": "학과·단과대 로고 자수, 졸업·행사 답례품",
      "item8.n": "다식접시", "item8.d": "도자 다식접시, 기관 기념품·행사 답례",
      "item9.n": "그 외 품목", "item9.d": "원하는 품목을 알려 주시면 제작처를 확인해 견적드립니다",
      "tag.grad": "졸업", "tag.event": "행사", "tag.org": "기관", "tag.small": "소량", "tag.promo": "판촉", "tag.ask": "상담",

      "moq.t": "최소 수량 안내",
      "moq.d": "최소 수량과 단가는 품목·재질·인쇄 방식에 따라 다릅니다. 희망 수량과 납기를 알려 주시면 가능한 수량과 시안, 견적을 함께 안내드립니다. 소량 주문과 단체 납품 모두 상담받으실 수 있습니다.",
      "moq.cta": "수량 상담하기",

      "proc.kicker": "HOW IT WORKS",
      "proc.title": "제작 과정",
      "proc.lead": "상담에서 납품까지 네 단계. 각 단계에서 필요한 자료를 미리 알려 드립니다.",
      "proc.s1t": "상담 · 시안", "proc.s1d": "품목, 수량, 예산, 납기와 로고 파일을 확인하고 시안을 제안합니다.",
      "proc.s1n": "필요 자료 · 로고(AI·PDF·PNG), 희망 수량, 사용 날짜",
      "proc.s2t": "샘플 · 견적", "proc.s2d": "시안을 확인하신 뒤 샘플과 최종 견적을 확정합니다.",
      "proc.s2n": "확인 사항 · 인쇄 위치, 색상, 포장 방식",
      "proc.s3t": "제작 · 검수", "proc.s3d": "인쇄·자수·각인 후 수량과 품질을 검수합니다.",
      "proc.s3n": "확인 사항 · 검수 결과 공유",
      "proc.s4t": "납품 · 정산", "proc.s4d": "매장 수령 또는 자체 차량으로 배송하고 정산합니다.",
      "proc.s4n": "확인 사항 · 납품 장소, 일정",

      "gown.kicker": "GRADUATION PARTNER",
      "gown.title": "학위복 전문 파트<br><span class=\"h2__sub\">박사가운 공식대리점</span>",
      "gown.lead": "유니브굿즈는 박사가운 공식대리점으로 학사·석사·박사 학위복의 제작·대여·케어와 학위수여식 현장 운영을 맡습니다. 주문제작 전용몰 안에서 학위복까지 함께 준비하실 수 있습니다.",
      "gown.c1k": "01 · 제작 · 대여", "gown.c1t": "학사 · 석사 · 박사 학위복",
      "gown.c1d": "학위별·단과대별 학위복과 학위모. 학과·단과대 로고 자수까지 맞춤 제작하고, 학위수여식 단체 대여를 진행합니다.",
      "gown.c1l1": "학위복 · 학위모 · 숄", "gown.c1l2": "학과 · 단과대 자수", "gown.c1l3": "단체 대여 · 사이즈 배분",
      "gown.c2k": "02 · 케어", "gown.c2t": "세탁 · 살균 · 보관",
      "gown.c2d": "섬유 손상을 줄이는 세탁·건조와 개별 포장. 3층 전용 보관 공간에서 제습 설비를 상시 가동해 온·습도를 관리합니다.",
      "gown.c2l1": "세탁 · 건조 · 살균", "gown.c2l2": "개별 비닐 포장", "gown.c2l3": "제습 설비 상시 가동",
      "gown.c3k": "03 · 행사 운영", "gown.c3t": "학위수여식 현장",
      "gown.c3d": "대여 부스와 현장 접수·수령 동선, 포토존과 마스코트까지. 운영 인력이 행사 당일 처음부터 끝까지 함께합니다.",
      "gown.c3l1": "대여 · 반납 부스", "gown.c3l2": "포토존 · 산지니 마스코트", "gown.c3l3": "운영 인력 배치",

      "qr.kicker": "QR RENTAL SYSTEM",
      "qr.t": "학과 QR 대여 · 반납 시스템",
      "qr.d": "학과 단위로 900명 규모까지 QR로 대여·반납을 관리합니다. 종이 명단 없이 현장에서 바로 확인하고, 반납 여부까지 한눈에 정리됩니다.",
      "qr.cta": "QR 대여 시스템 열기",
      "qr.cta2": "학과 단체 문의",

      "shot.1": "3층 전용 보관 공간", "shot.2": "단과대 · 학위별 구분 보관",
      "shot.3": "제습 설비 상시 가동", "shot.4": "세탁 · 개별 포장",

      "film.kicker": "STORE FILM", "film.title": "2분 소개 영상",
      "film.note": "보관·제습·세탁·물류·학위수여식 현장을 한 편에 담았습니다.",
      "film.fallback": "영상을 재생할 수 없는 환경입니다. <a href=\"assets/video/univgoods-promo.mp4\">영상 파일 내려받기</a>",
      "film.play": "영상 재생",

      "fac.kicker": "FACILITY & LOGISTICS", "fac.title": "시설과 자체 물류",
      "fac.lead": "보관부터 배송까지 직접 관리합니다. 학위복과 제작 물품을 외부에 맡기지 않고 자체 시설과 차량으로 옮깁니다.",
      "fac.c1t": "3층 전용 보관", "fac.c1d": "학위복 전용 보관 공간에서 단과대·학위별로 구분해 관리합니다.",
      "fac.c2t": "제습 · 세탁 · 포장", "fac.c2d": "제습 설비를 상시 가동하고, 세탁·건조 후 개별 포장해 출고합니다.",
      "fac.c3t": "자체 물류 차량", "fac.c3d": "1톤 윙바디, 스타렉스, 봉고 밴으로 담당자가 직접 배송하고 회수합니다.",
      "veh.1": "1톤 윙바디 · 학위복 전용 운송", "veh.2": "스타렉스 · 봉고 밴 · 현장 밀착 배송",
      "ev.1": "학위수여식 대여 · 반납 부스", "ev.2": "포토존 운영", "ev.3": "학위복 입은 산지니",

      "ct.kicker": "REQUEST A QUOTE",
      "ct.title": "시안과 견적을<br>요청하세요",
      "ct.lead": "남겨 주신 내용은 담당자가 확인 후 연락드립니다. 품목·수량·납기를 함께 적어 주시면 더 빠르게 안내드릴 수 있습니다.",
      "ct.phone": "고객센터", "ct.email": "이메일", "ct.copy": "복사",
      "ct.addr": "주소", "ct.addrv": "부산광역시 금정구 금강로 194번길 7-3, 세원빌딩 2층 201호",
      "ct.hint": "전화가 어려우시면 이메일로 로고 파일과 함께 보내 주셔도 됩니다.",

      "f.kind": "문의 구분",
      "f.kind1": "커스텀 굿즈 제작", "f.kind2": "학위복 단체 대여·제작", "f.kind3": "학위복 케어·보관",
      "f.org": "학교 · 학과 · 기관명", "f.orgph": "예) ○○대학교 ○○학과",
      "f.name": "담당자명", "f.nameph": "성함",
      "f.tel": "연락처", "f.telph": "010-0000-0000",
      "f.email": "이메일", "f.emailph": "name@example.com",
      "f.items": "희망 품목 / 수량", "f.itemsph": "예) 에코백 300개, 학위기 케이스 250개",
      "f.due": "희망 납기", "f.dueph": "예) 2027년 2월 학위수여식 전",
      "f.memo": "상세 요청 사항", "f.memoph": "로고 유무, 인쇄 위치, 참고 이미지, 예산 범위 등을 적어 주세요.",
      "f.agree": "문의 응대를 위한 개인정보(담당자명·연락처·이메일) 수집·이용에 동의합니다. 수집한 정보는 문의 응대 목적으로만 사용하고, 목적을 달성하면 파기합니다.",
      "f.submit": "견적 요청 보내기", "f.mail": "이메일로 보내기", "f.call": "1688-0147 전화",

      "st.sending": "보내는 중입니다…",
      "st.ok": "요청이 접수되었습니다. 확인 후 담당자가 연락드리겠습니다.",
      "st.err": "전송이 완료되지 않았습니다. 아래 ‘이메일로 보내기’를 누르면 작성하신 내용이 그대로 담깁니다. 또는 1688-0147로 전화 주세요.",

      "foot.tag": "대학·학과·기관·기업 커스텀 주문제작 전용몰.<br>박사가운 공식대리점으로 학위복 제작·대여·케어와 학위수여식 현장 운영을 함께합니다.",
      "foot.store": "스마트스토어", "foot.qr": "QR 대여 시스템",
      "foot.company": "상호", "foot.ceo": "대표자", "foot.bizno": "사업자등록번호",
      "foot.mall": "통신판매업", "foot.addr": "주소", "foot.tel": "고객센터",
      "foot.note": "박사가운 공식대리점 · 부산대학교 후원의 집",
      "fab.label": "견적 문의", "fab.text": "견적 문의",
      "copy.done": "복사됨"
    },

    en: {
      "a11y.skip": "Skip to content",
      "top.brand": "Baksa Gown Official Reseller · PNU Sponsor House",
      "brand.line1": "Baksa Gown Official Reseller",
      "brand.line2": "Custom Order Studio",
      "nav.custom": "Custom orders",
      "nav.items": "Products",
      "nav.process": "Process",
      "nav.gowns": "Graduation",
      "nav.facility": "Facility",
      "nav.qr": "QR rental",
      "nav.contact": "Get a quote",

      "hero.kicker": "CUSTOM GOODS ATELIER · Univgoods, Pusan National University",
      "hero.title": "Custom order <em>studio</em><br>for universities &amp; organisations",
      "hero.lead": "From diploma cases to tote bags, tumblers, keyrings, embroidered towels and ceramic gift dishes. Campus events, graduation keepsakes and corporate giveaways — <strong>from design to delivery</strong> in one place.",
      "hero.cta1": "Request a design & quote",
      "hero.cta2": "See what we make",
      "hero.chip1": "Minimum quantity advised per item",
      "hero.chip2": "Sample checked before production",
      "hero.chip3": "Bulk delivery & settlement",
      "hero.cap1": "MADE TO ORDER",
      "hero.cap2": "Logo embroidery included",
      "hero.badge": "Talk to<br>our staff",

      "trust.1t": "Baksa Gown reseller", "trust.1s": "Production · rental · care",
      "trust.2t": "3F dedicated storage", "trust.2s": "Temperature & humidity control",
      "trust.3t": "Our own vehicles", "trust.3s": "1-ton wing truck · Starex · Bongo",
      "trust.4t": "QR rental system", "trust.4s": "Made for departments of 900",

      "custom.kicker": "CUSTOM PRODUCTION",
      "custom.title": "Item, quantity and deadline<br>settled in one conversation",
      "custom.lead": "For department events, graduation keepsakes, institutional gifts and corporate giveaways we propose the item and the print method that fits. Send us your logo file, the quantity and the date you need.",
      "custom.p1t": "Item proposal",
      "custom.p1d": "We choose items, materials and print methods — silk, transfer, engraving, embroidery — to fit your budget and quantity.",
      "custom.p2t": "Design & sample",
      "custom.p2d": "You see a design built around your logo first, and check a sample before the full run where it matters.",
      "custom.p3t": "Production & QC",
      "custom.p3d": "After printing, embroidery or engraving we check quantity and quality, then pack each piece individually.",
      "custom.p4t": "Delivery & settlement",
      "custom.p4d": "Collect at the store or receive by our own vehicles. Bulk orders are delivered and settled to your schedule.",

      "items.kicker": "PRODUCT LINE-UP",
      "items.title": "What you can order",
      "items.note": "Tap a product to add it to the quote request below.",
      "item1.n": "Diploma case", "item1.d": "Case for the diploma, printed or engraved with your school and department logo",
      "item2.n": "Tote bag", "item2.d": "Canvas or cotton, silk-screen or transfer print — great for events",
      "item3.n": "Tumbler", "item3.d": "Stainless steel tumbler with laser engraving",
      "item4.n": "Keyring", "item4.d": "Acrylic or metal keyring with your mascot or logo",
      "item5.n": "Ballpoint pen", "item5.d": "Engraved pens for institutional and corporate sets",
      "item6.n": "Sticker", "item6.d": "Die-cut stickers with emblem or mascot artwork",
      "item7.n": "Embroidered towel", "item7.d": "Department or college logo embroidery, graduation favours",
      "item8.n": "Ceramic dish", "item8.d": "Ceramic gift dish for institutional gifts and event favours",
      "item9.n": "Something else", "item9.d": "Tell us the item and we will check makers and quote it",
      "tag.grad": "Graduation", "tag.event": "Events", "tag.org": "Institution", "tag.small": "Small runs", "tag.promo": "Promotion", "tag.ask": "Ask us",

      "moq.t": "Minimum quantities",
      "moq.d": "Minimum quantity and unit price depend on the item, the material and the print method. Send the quantity you need and the date, and we reply with feasible quantities, a design and a quote together. Small runs and bulk orders are both welcome.",
      "moq.cta": "Ask about quantity",

      "proc.kicker": "HOW IT WORKS",
      "proc.title": "How an order runs",
      "proc.lead": "Four steps from first message to delivery, with the material we need at each step.",
      "proc.s1t": "Consult & design", "proc.s1d": "We review item, quantity, budget, date and your logo file, then propose a design.",
      "proc.s1n": "Bring · logo (AI, PDF, PNG), quantity, date needed",
      "proc.s2t": "Sample & quote", "proc.s2d": "Once you approve the design, the sample and the final quote are confirmed.",
      "proc.s2n": "Confirm · print position, colour, packaging",
      "proc.s3t": "Production & QC", "proc.s3d": "Printing, embroidery or engraving, then a check of quantity and quality.",
      "proc.s3n": "Confirm · QC result shared",
      "proc.s4t": "Delivery & settlement", "proc.s4d": "Collect at the store or receive by our own vehicles, then settle.",
      "proc.s4n": "Confirm · delivery address and date",

      "gown.kicker": "GRADUATION PARTNER",
      "gown.title": "Graduation gowns<br><span class=\"h2__sub\">Baksa Gown Official Reseller</span>",
      "gown.lead": "As an official reseller of Baksa Gown, Univgoods produces, rents and cares for bachelor's, master's and doctoral gowns and runs the ceremony site itself — all inside this custom order studio.",
      "gown.c1k": "01 · Production · Rental", "gown.c1t": "Bachelor's · Master's · Doctoral",
      "gown.c1d": "Gowns and caps by degree and college, with department and college logo embroidery, plus group rental for the ceremony.",
      "gown.c1l1": "Gown · cap · hood", "gown.c1l2": "Department and college embroidery", "gown.c1l3": "Group rental · size allocation",
      "gown.c2k": "02 · Care", "gown.c2t": "Laundry · sterilising · storage",
      "gown.c2d": "Gentle washing and drying with individual packing. On the dedicated third floor, dehumidifiers run continuously to hold temperature and humidity.",
      "gown.c2l1": "Wash · dry · sterilise", "gown.c2l2": "Individual vinyl packing", "gown.c2l3": "Dehumidifiers running continuously",
      "gown.c3k": "03 · Ceremony", "gown.c3t": "On site at the ceremony",
      "gown.c3d": "Rental booth, intake and collection flow, photo zone and mascot — our staff stay with you from start to finish on the day.",
      "gown.c3l1": "Rental and return booth", "gown.c3l2": "Photo zone · Sanjini mascot", "gown.c3l3": "On-site staff",

      "qr.kicker": "QR RENTAL SYSTEM",
      "qr.t": "Department QR rental & return",
      "qr.d": "Departments of up to 900 students manage rental and return by QR code. No paper lists — check on site and see returns at a glance.",
      "qr.cta": "Open the QR rental system",
      "qr.cta2": "Ask about a department",

      "shot.1": "3F dedicated storage", "shot.2": "Sorted by college and degree",
      "shot.3": "Dehumidifiers always on", "shot.4": "Laundry · individual packing",

      "film.kicker": "STORE FILM", "film.title": "Two-minute introduction",
      "film.note": "Storage, dehumidifying, laundry, logistics and the ceremony site in one film.",
      "film.fallback": "This browser cannot play the video. <a href=\"assets/video/univgoods-promo.mp4\">Download the file</a>",
      "film.play": "Play video",

      "fac.kicker": "FACILITY & LOGISTICS", "fac.title": "Our facility and our own logistics",
      "fac.lead": "From storage to delivery we keep it in-house: gowns and produced goods move through our own space and our own vehicles.",
      "fac.c1t": "3F dedicated storage", "fac.c1d": "Gowns kept on a dedicated storage floor, sorted by college and degree.",
      "fac.c2t": "Dehumidify · wash · pack", "fac.c2d": "Dehumidifiers run continuously; gowns are washed, dried and packed individually before they go out.",
      "fac.c3t": "Our own vehicles", "fac.c3d": "A 1-ton wing-body truck, a Starex and a Bongo van — our staff deliver and collect.",
      "veh.1": "1-ton wing-body · gown transport", "veh.2": "Starex · Bongo van · on-site delivery",
      "ev.1": "Rental and return booth at the ceremony", "ev.2": "Photo zone", "ev.3": "Sanjini in a gown",

      "ct.kicker": "REQUEST A QUOTE",
      "ct.title": "Send us a line<br>and we will quote it",
      "ct.lead": "Your message reaches our staff, who will contact you. Adding item, quantity and date helps us answer faster.",
      "ct.phone": "Customer centre", "ct.email": "Email", "ct.copy": "Copy",
      "ct.addr": "Address", "ct.addrv": "2F #201 Sewon Bldg., 7-3 Geumgang-ro 194beon-gil, Geumjeong-gu, Busan, Korea",
      "ct.hint": "If calling is difficult, email us with your logo file attached.",

      "f.kind": "Enquiry type",
      "f.kind1": "Custom goods", "f.kind2": "Gown group rental / production", "f.kind3": "Gown care & storage",
      "f.org": "School · department · organisation", "f.orgph": "e.g. ○○ University, Dept. of ○○",
      "f.name": "Contact name", "f.nameph": "Your name",
      "f.tel": "Phone", "f.telph": "010-0000-0000",
      "f.email": "Email", "f.emailph": "name@example.com",
      "f.items": "Items / quantity", "f.itemsph": "e.g. 300 tote bags, 250 diploma cases",
      "f.due": "Preferred delivery date", "f.dueph": "e.g. before the Feb 2027 ceremony",
      "f.memo": "Details", "f.memoph": "Logo files, print position, reference images, budget range.",
      "f.agree": "I agree to the collection and use of my name, phone number and email to answer this enquiry. They are used only for that purpose and deleted once it is answered.",
      "f.submit": "Send request", "f.mail": "Send by email", "f.call": "Call 1688-0147",

      "st.sending": "Sending…",
      "st.ok": "Your request has been received. Our staff will contact you shortly.",
      "st.err": "It did not go through. Use “Send by email” below and your message will be filled in, or call 1688-0147.",

      "foot.tag": "Custom order studio for universities, departments, institutions and companies.<br>As Baksa Gown's official reseller we also produce, rent and care for graduation gowns and run the ceremony site.",
      "foot.store": "Smart Store", "foot.qr": "QR rental system",
      "foot.company": "Company", "foot.ceo": "CEO", "foot.bizno": "Business no.",
      "foot.mall": "E-commerce reg.", "foot.addr": "Address", "foot.tel": "Customer centre",
      "foot.note": "Baksa Gown Official Reseller · PNU Sponsor House",
      "fab.label": "Request a quote", "fab.text": "Quote",
      "copy.done": "Copied"
    }
  };

  var TITLE = {
    ko: "유니브굿즈 × 박사가운 공식대리점 | 대학·학과·기관 커스텀 주문제작",
    en: "Univgoods × Baksa Gown | Custom order studio for universities & organisations"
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
  }

  /* ---------------------------------------------------------- header + nav */
  var header = document.getElementById("header");
  var burger = document.getElementById("burger");
  var nav = document.getElementById("nav");

  var fab = document.querySelector(".fab");
  var contactSection = document.getElementById("contact");

  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 8);
    if (fab && contactSection) {
      var nearContact = contactSection.getBoundingClientRect().top < window.innerHeight * 0.9;
      fab.classList.toggle("is-shown", window.scrollY > 560 && !nearContact);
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

  /* ---------------------------------------------------------- reveal */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------------------------------------------------------- film */
  var film = document.querySelector(".film");
  var video = document.getElementById("promoVideo");
  var playBtn = document.querySelector(".film__play");
  if (video && playBtn && film) {
    playBtn.addEventListener("click", function () {
      video.play();
    });
    video.addEventListener("play", function () { film.classList.add("is-playing"); });
    video.addEventListener("ended", function () { film.classList.remove("is-playing"); });
  }

  /* ---------------------------------------------------------- item -> form */
  var itemsField = document.getElementById("f-items");
  var memoField = document.getElementById("f-memo");
  var kindCustom = document.querySelector('input[name="kind"][value="커스텀 굿즈 제작"]');

  document.querySelectorAll(".item").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!itemsField) return;
      var name = lang === "en" ? btn.getAttribute("data-item-en") : btn.getAttribute("data-item");
      var cur = itemsField.value.trim();
      if (cur && cur.indexOf(name) !== -1) {
        goContact();
        return;
      }
      itemsField.value = cur ? cur.replace(/,\s*$/, "") + ", " + name : name;
      if (kindCustom) kindCustom.checked = true;
      goContact();
      window.setTimeout(function () { itemsField.focus({ preventScroll: true }); }, 620);
    });
  });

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
        var old = copyBtn.textContent;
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
  var form = document.getElementById("quoteForm");
  var status = document.getElementById("formStatus");
  var mailBtn = document.getElementById("mailtoBtn");

  function fieldVal(name) {
    var el = form.elements[name];
    return el && el.value ? el.value.trim() : "";
  }

  function buildMailto() {
    var kind = form.querySelector('input[name="kind"]:checked');
    var subject = "[custom.univgoods.kr] " + (kind ? kind.value : "") + " - " + (fieldVal("org") || "");
    var lines = [
      "문의 구분 / Type: " + (kind ? kind.value : ""),
      "학교·학과·기관 / Organisation: " + fieldVal("org"),
      "담당자 / Name: " + fieldVal("name"),
      "연락처 / Phone: " + fieldVal("phone"),
      "이메일 / Email: " + fieldVal("email"),
      "희망 품목·수량 / Items: " + fieldVal("items"),
      "희망 납기 / Date: " + fieldVal("due"),
      "",
      "상세 요청 / Details:",
      fieldVal("memo")
    ];
    return "mailto:univgoods@naver.com?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(lines.join("\n").slice(0, 1600));
  }

  function syncMailto() {
    if (mailBtn) mailBtn.setAttribute("href", buildMailto());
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
