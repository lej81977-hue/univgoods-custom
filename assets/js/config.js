/* ==========================================================================
   산지니몰 설정 (sanjinimall.com) — 이 파일 한 곳만 고치면 실서버로 바뀝니다.
   --------------------------------------------------------------------------
   ▸ API_URL 이 비어 있으면  "로컬(시연) 모드"
       - 학과·유니머니·학위복 데이터가 지금 쓰는 브라우저(localStorage)에만 저장됩니다.
       - 관리자 화면에서 입력한 내용은 같은 브라우저로 index.html 을 열면 그대로 보입니다.
       - 다른 사람 컴퓨터·휴대폰에는 저장되지 않습니다.
   ▸ API_URL 을 채우면        "서버 모드"
       - 학과 인증과 관리자 저장이 모두 서버에서 검증·보관됩니다.
       - Supabase:  https://<프로젝트>.supabase.co/rest/v1     (API_MODE "supabase")
       - Apps Script: https://script.google.com/macros/s/<ID>/exec (API_MODE "apps-script")
       연결 방법과 서버 코드(SQL·Apps Script)는 docs/admin-backend.md 에 있습니다.
   ========================================================================== */
(function () {
  "use strict";

  var BASE = {
    /* 비워 두면 로컬(시연) 모드 */
    API_URL: "",

    /* "supabase" | "apps-script" | "auto"(주소를 보고 판단) */
    API_MODE: "auto",

    /* Supabase anon(public) 키 — 화면에 드러나도 되는 키입니다. 실제 보호는 RLS 가 합니다.
       Apps Script 모드에서는 비워 둡니다. */
    API_KEY: "",

    /* 시연(로컬) 모드에서 관리자 화면을 여는 비밀번호.
       ※ 이 파일은 누구나 볼 수 있습니다. 실제 운영에서는 서버 모드로 바꾸고
          관리자 비밀번호는 서버(Supabase RPC / Apps Script 속성)에만 두세요. */
    ADMIN_PASSWORD: "sanjini2026",

    /* 저장 키 — 바꾸면 기존 로컬 데이터가 보이지 않습니다. */
    STORAGE_KEY: "sanjinimall.departments.v1",
    SESSION_KEY: "sanjinimall.admin.token",

    /* 요청 제한 시간(ms) */
    TIMEOUT: 12000
  };

  /* 시험(자동 검증)에서만 쓰는 덮어쓰기 값. 일반 방문자에게는 영향이 없습니다. */
  var OVERRIDE = (typeof window !== "undefined" && window.SJ_CONFIG_OVERRIDE) || {};

  var CFG = {};
  for (var k in BASE) if (Object.prototype.hasOwnProperty.call(BASE, k)) CFG[k] = BASE[k];
  for (var j in OVERRIDE) if (Object.prototype.hasOwnProperty.call(OVERRIDE, j)) CFG[j] = OVERRIDE[j];

  window.SJ_CONFIG = CFG;
})();
