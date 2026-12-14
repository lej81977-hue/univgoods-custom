/* ==========================================================================
   시연용 기본 데이터 — 로컬(시연) 모드에서 처음 열었을 때 보이는 학과 3곳입니다.
   관리자 화면에서 고친 내용은 localStorage 에 따로 저장되므로 이 파일은 건드리지 않습니다.
   (서버 모드에서는 이 파일을 읽지 않습니다.)
   ========================================================================== */
window.SJ_SEED = {
  version: 1,
  departments: [
    {
      code: "DEMO-A101",
      pw: "1234",
      /* 유니머니(선결제)와 학위복을 모두 쓰는 학과 */
      features: { unimoney: true, gown: true },
      name: { ko: "공학계열 A학과", en: "Engineering Dept. A" },
      granted: 480,
      rows: [
        { id: "a1", d: "2026.12.05", ko: "굿즈 각인 · 텀블러 30개", en: "Engraving · 30 tumblers", amt: 30, ok: true },
        { id: "a2", d: "2026.12.02", ko: "행사 선물세트 30세트", en: "Event gift sets × 30", amt: 90, ok: true },
        { id: "a3", d: "2026.11.28", ko: "학사 · 석사 · 박사 학위복 대여 5벌", en: "Gown rental × 5", amt: 45, ok: true }
      ],
      gowns: [
        { kind: "phd", sizes: [
          { size: "S", have: 2, rent: 2 }, { size: "M", have: 4, rent: 1 },
          { size: "L", have: 3, rent: 1 }, { size: "XL", have: 1, rent: 0 }] },
        { kind: "ms", sizes: [
          { size: "S", have: 6, rent: 1 }, { size: "M", have: 10, rent: 2 },
          { size: "L", have: 8, rent: 1 }, { size: "XL", have: 4, rent: 1 }] },
        { kind: "bs", sizes: [
          { size: "S", have: 12, rent: 0 }, { size: "M", have: 18, rent: 2 },
          { size: "L", have: 14, rent: 1 }, { size: "XL", have: 6, rent: 0 }] }
      ],
      /* 석사 학위복 후드 색(공학 주황 · 자연 노랑)과 모자 수량 */
      accessories: { hood_orange: 22, hood_yellow: 8, cap: 30 }
    },
    {
      code: "DEMO-B202",
      pw: "5678",
      /* 유니머니는 쓰지만 학위복은 취급하지 않는 학과 */
      features: { unimoney: true, gown: false },
      name: { ko: "인문계열 B학과", en: "Humanities Dept. B" },
      granted: 300,
      rows: [
        { id: "b1", d: "2026.12.04", ko: "학교 점퍼 단체 제작 40벌", en: "Class jackets × 40", amt: 100, ok: true },
        { id: "b2", d: "2026.11.26", ko: "굿즈 각인 · 볼펜 100개", en: "Engraving · 100 pens", amt: 20, ok: true }
      ],
      gowns: [
        { kind: "phd", sizes: [
          { size: "S", have: 1, rent: 0 }, { size: "M", have: 2, rent: 1 },
          { size: "L", have: 2, rent: 0 }, { size: "XL", have: 1, rent: 0 }] },
        { kind: "ms", sizes: [
          { size: "S", have: 4, rent: 1 }, { size: "M", have: 6, rent: 1 },
          { size: "L", have: 5, rent: 0 }, { size: "XL", have: 2, rent: 0 }] },
        { kind: "bs", sizes: [
          { size: "S", have: 10, rent: 1 }, { size: "M", have: 12, rent: 0 },
          { size: "L", have: 10, rent: 2 }, { size: "XL", have: 4, rent: 0 }] }
      ]
    },
    {
      code: "DEMO-C303",
      pw: "9012",
      /* 선결제(유니머니) 없이 학위복만 대여하는 학과 — 기술창업대학원과 같은 방식 */
      features: { unimoney: false, gown: true },
      name: { ko: "자연계열 C학과", en: "Natural Sciences Dept. C" },
      granted: 0,
      rows: [],
      gowns: [
        { kind: "phd", sizes: [
          { size: "S", have: 1, rent: 0 }, { size: "M", have: 1, rent: 1 },
          { size: "L", have: 2, rent: 0 }, { size: "XL", have: 0, rent: 0 }] },
        { kind: "ms", sizes: [
          { size: "S", have: 3, rent: 0 }, { size: "M", have: 5, rent: 2 },
          { size: "L", have: 4, rent: 1 }, { size: "XL", have: 2, rent: 0 }] },
        { kind: "bs", sizes: [
          { size: "S", have: 8, rent: 2 }, { size: "M", have: 9, rent: 1 },
          { size: "L", have: 7, rent: 0 }, { size: "XL", have: 3, rent: 3 }] }
      ]
    }
  ]
};
