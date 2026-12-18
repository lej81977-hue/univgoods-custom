/* ==========================================================================
   산지니몰 데이터 연결층 (store.js)
   --------------------------------------------------------------------------
   화면(app.js · admin.js)은 이 파일만 통해 데이터를 읽고 씁니다.
   config.js 의 API_URL 이 비어 있으면 로컬(시연) 모드, 채워져 있으면 서버 모드.

   [로컬 모드]  브라우저 localStorage  ← 기본 데이터는 seed-data.js
   [서버 모드]  Supabase RPC  또는  Google Apps Script 웹앱
                · 주소가 supabase.co 이거나 API_MODE="supabase" → RPC 방식
                · 그 밖 → Apps Script 방식 (POST 한 곳에 action 으로 구분)

   [서버 API 계약]  — docs/admin-backend.md 의 SQL·Apps Script 가 이 모양 그대로입니다.
     POST {API_URL}                       (Apps Script: body {action, ...})
     POST {API_URL}/rpc/<함수>            (Supabase: body {p_...})
     · dept_auth     {code, pw}            → {ok, dept}          학과 담당자 인증
     · admin_login   {pw}                  → {ok, token}         관리자 인증
     · admin_list    {token}               → {ok, departments[]} 관리자: 전체 학과
     · admin_save    {token, dept}         → {ok, dept}          관리자: 추가·수정
     · admin_delete  {token, code}         → {ok}                관리자: 삭제

   [상담 문의]  — 서버 모드(Supabase)에서는 아래 세 함수로 표(public.sj_inquiries)에 넣고 읽습니다.
     · submit_inquiry        {data}                 → {ok, id}          누구나(익명) 접수
     · admin_inquiries       {token}                → {ok, inquiries[]} 관리자: 문의 목록
     · admin_inquiry_status  {token, id, status}    → {ok}              관리자: 확인 완료/대기/삭제

   [납품 자료]  — 학과별 사진·납품서·영상을 관리자가 올리고, 담당자는 올린 날부터 7일만 봅니다.
     · admin_delivery_list    {token}               → {ok, deliveries[]} 관리자: 전체(기간 지난 것 포함)
     · admin_delivery_save    {token, delivery}     → {ok, delivery}     관리자: 새로 만들기/고치기(files 교체)
     · admin_delivery_delete  {token, id}           → {ok}               관리자: 삭제
     · admin_delivery_extend  {token, id, days}     → {ok, delivery}     관리자: 공개 기간 연장
     · admin_delivery_hide    {token, id}           → {ok, delivery}     관리자: 송출 중지(지금 바로 비공개)
     · admin_delivery_preview {token, id}           → {ok, delivery}     관리자: 10분 열람 허가(기간 지난 자료)
     · admin_upload_ticket    {token, path}         → {ok}               관리자: 30분 업로드 허가
     · dept_deliveries        {code, pw}            → {ok, deliveries[]} 담당자: 공개 기간 남은 것만
     파일은 비공개 버킷(sj-deliveries)에 올리고, 볼 때만 서명 URL(1시간)을 받습니다.
   ========================================================================== */
(function () {
  "use strict";

  var CFG = window.SJ_CONFIG || {};
  var SEED = (window.SJ_SEED && window.SJ_SEED.departments) || [];
  var KINDS = ["phd", "ms", "bs"];
  var SIZES = ["S", "M", "L", "XL"];

  /* ------------------------------------------------------------- utilities */
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function num(v, def) {
    var n = parseInt(v, 10);
    return isFinite(n) && n >= 0 ? n : (def || 0);
  }
  function str(v) { return v == null ? "" : String(v); }
  function upperCode(v) { return str(v).trim().toUpperCase().replace(/\s+/g, ""); }

  /* 상담 문의 — 로컬(시연) 모드에서 쓰는 저장 키와 문의 칸 이름 */
  var INQUIRY_FIELDS = ["kind", "org", "name", "phone", "email", "items", "due", "size", "memo"];
  function inquiryKey() { return str(CFG.INQUIRY_KEY) || "sanjinimall.inquiries.v1"; }

  function mode() { return str(CFG.API_URL).trim() ? "server" : "local"; }
  function isLocal() { return mode() === "local"; }
  function protocol() {
    if (CFG.API_MODE === "supabase" || CFG.API_MODE === "apps-script") return CFG.API_MODE;
    return /supabase\.(co|in)/.test(str(CFG.API_URL)) ? "supabase" : "apps-script";
  }

  /* --------------------------------------------------------- normalization */
  /* 어디서 온 데이터든 화면이 기대하는 모양으로 맞춥니다. */
  function normalizeGowns(gowns) {
    var byKind = {};
    (Array.isArray(gowns) ? gowns : []).forEach(function (g) {
      if (g && g.kind) byKind[g.kind] = g;
    });
    return KINDS.map(function (kind) {
      var src = byKind[kind] || {};
      var srcSizes = Array.isArray(src.sizes) ? src.sizes : [];
      var bySize = {};
      srcSizes.forEach(function (s) { if (s && s.size) bySize[str(s.size).toUpperCase()] = s; });
      return {
        kind: kind,
        sizes: SIZES.map(function (size) {
          var s = bySize[size] || {};
          var have = num(s.have, 0);
          var rent = Math.min(num(s.rent, 0), have);
          return { size: size, have: have, rent: rent };
        })
      };
    });
  }

  function normalizeRow(r, i) {
    if (!r) return null;
    var amt = num(r.amt, 0);
    return {
      id: str(r.id) || ("r" + (i + 1)),
      d: str(r.d).slice(0, 12),
      ko: str(r.ko || r.name || r.item),
      en: str(r.en || r.ko || r.name || r.item),
      amt: amt,
      ok: r.ok === undefined ? true : !!r.ok
    };
  }

  /* 담당자 · 회계담당자 정보는 세 칸(이름·연락처·이메일)짜리 묶음입니다.
     서버에서 일부만 오거나 예전 자료처럼 아예 없어도 빈 칸으로 채워 둡니다. */
  function normalizePerson(p) {
    var s = p && typeof p === "object" ? p : {};
    return { name: str(s.name), phone: str(s.phone), email: str(s.email) };
  }

  /* 석사 학위복의 후드 색상(공학 주황 · 자연 노랑)과 모자 수량입니다.
     예전 자료처럼 값이 없거나 일부만 와도 0으로 채워 화면이 숫자를 기대하게 둡니다. */
  function normalizeAccessories(a) {
    var s = a && typeof a === "object" ? a : {};
    return {
      hood_orange: num(s.hood_orange, 0),
      hood_yellow: num(s.hood_yellow, 0),
      cap: num(s.cap, 0)
    };
  }

  function normalizeDept(d) {
    if (!d) return null;
    var code = upperCode(d.code);
    if (!code) return null;
    var f = d.features || {};
    var name = d.name && typeof d.name === "object"
      ? { ko: str(d.name.ko), en: str(d.name.en || d.name.ko) }
      : { ko: str(d.name || d.ko || ""), en: str(d.name || d.ko || "") };
    return {
      code: code,
      pw: str(d.pw),
      features: {
        unimoney: f.unimoney === undefined ? true : !!f.unimoney,
        gown: f.gown === undefined ? true : !!f.gown
      },
      name: name,
      contact: normalizePerson(d.contact),
      acct: normalizePerson(d.acct),
      memo: str(d.memo),
      granted: num(d.granted, 0),
      rows: (Array.isArray(d.rows) ? d.rows : []).map(normalizeRow).filter(Boolean),
      gowns: normalizeGowns(d.gowns),
      accessories: normalizeAccessories(d.accessories)
    };
  }

  function emptyDept() {
    return {
      code: "", pw: "",
      name: { ko: "", en: "" },
      contact: { name: "", phone: "", email: "" },
      acct: { name: "", phone: "", email: "" },
      memo: "",
      features: { unimoney: false, gown: true },
      granted: 0,
      rows: [],
      gowns: normalizeGowns([]),
      accessories: { hood_orange: 0, hood_yellow: 0, cap: 0 }
    };
  }

  /* 상담 문의 한 건 — 화면(관리자 문의 내역)이 기대하는 모양으로 맞춥니다. */
  function normalizeInquiry(q, i) {
    if (!q) return null;
    var out = { id: str(q.id) || ("q" + (i + 1)) };
    INQUIRY_FIELDS.forEach(function (k) { out[k] = str(q[k]).trim(); });
    out.status = str(q.status) === "done" ? "done" : "new";
    out.created_at = str(q.created_at || q.createdAt);
    return out;
  }

  /* 계산 도우미 — 화면과 관리자 화면이 같은 규칙을 씁니다. */
  function usedAmount(dept) {
    return (dept.rows || []).reduce(function (sum, r) { return sum + num(r.amt, 0); }, 0);
  }
  function remaining(dept) {
    return Math.max(0, num(dept.granted, 0) - usedAmount(dept));
  }
  /* 학위복은 보유 수량만 씁니다 — 대여 가능 여부도 보유가 1벌 이상인지로만 봅니다. */
  function gownAvailable(s) {
    return num(s.have, 0) > 0;
  }

  /* ------------------------------------------------------- local (시연) 모드 */
  /* ------------------------------------------------ local (시연) · 상담 문의 */
  function readLocalInquiries() {
    try {
      var raw = window.localStorage.getItem(inquiryKey());
      if (!raw) return [];
      var arr = JSON.parse(raw);
      if (!Array.isArray(arr)) return [];
      return arr.map(normalizeInquiry).filter(Boolean);
    } catch (e) { return []; }
  }

  function writeLocalInquiries(list) {
    try { window.localStorage.setItem(inquiryKey(), JSON.stringify(list.map(normalizeInquiry))); }
    catch (e) {}
  }

  function readLocal() {
    try {
      var raw = window.localStorage.getItem(CFG.STORAGE_KEY);
      if (!raw) return null;
      var arr = JSON.parse(raw);
      if (!Array.isArray(arr)) return null;
      return arr.map(normalizeDept).filter(Boolean);
    } catch (e) { return null; }
  }

  function writeLocal(list) {
    window.localStorage.setItem(CFG.STORAGE_KEY, JSON.stringify(list.map(normalizeDept)));
  }

  function hasLocal() { return readLocal() !== null; }

  function localList() {
    var saved = readLocal();
    if (saved) return saved;
    return clone(SEED).map(normalizeDept).filter(Boolean);
  }

  function localFind(code) {
    var list = localList(), c = upperCode(code);
    for (var i = 0; i < list.length; i++) if (list[i].code === c) return list[i];
    return null;
  }

  /* ------------------------------------------------ server (실서버) 모드 */
  function apiUrl(fn) {
    var base = str(CFG.API_URL).replace(/\/+$/, "");
    if (protocol() === "supabase") return base + "/rpc/" + fn;
    return base;
  }

  function headersFor() {
    var h = { "Content-Type": "application/json" };
    if (protocol() === "supabase") {
      if (CFG.API_KEY) {
        h["apikey"] = CFG.API_KEY;
        h["Authorization"] = "Bearer " + CFG.API_KEY;
      }
    } else {
      /* Apps Script: text/plain 으로 보내면 사전요청(CORS preflight)이 없습니다. */
      h["Content-Type"] = "text/plain;charset=utf-8";
    }
    return h;
  }

  function call(fn, payload) {
    var body = payload;
    var url = apiUrl(fn);
    if (protocol() === "supabase") {
      /* Supabase RPC 는 p_ 접두사 인자를 받습니다. */
      body = {};
      Object.keys(payload || {}).forEach(function (k) { body["p_" + k] = payload[k]; });
    } else {
      body = {};
      Object.keys(payload || {}).forEach(function (k) { body[k] = payload[k]; });
      body.action = fn;
    }

    var init = { method: "POST", headers: headersFor(), body: JSON.stringify(body), redirect: "follow" };
    var timer = null;
    var ac = null;
    if (typeof AbortController === "function") {
      ac = new AbortController();
      init.signal = ac.signal;
      timer = window.setTimeout(function () { try { ac.abort(); } catch (e) {} }, CFG.TIMEOUT || 12000);
    }

    return fetch(url, init).then(function (res) {
      return res.text().then(function (text) {
        var data = null;
        try { data = text ? JSON.parse(text) : null; } catch (e) { data = null; }
        if (!res.ok) {
          var err = new Error("HTTP " + res.status);
          err.code = res.status === 401 || res.status === 403 ? "AUTH" : "HTTP";
          err.status = res.status;
          err.detail = text && text.slice(0, 200);
          throw err;
        }
        if (data === null) {
          var e2 = new Error("서버 응답을 읽을 수 없습니다.");
          e2.code = "BAD_RESPONSE";
          throw e2;
        }
        return data;
      });
    }).catch(function (e) {
      if (e && (e.code === "AUTH" || e.code === "HTTP" || e.code === "BAD_RESPONSE")) throw e;
      var err = new Error(e && e.name === "AbortError" ? "서버 응답이 없습니다(시간 초과)." : "서버에 연결하지 못했습니다.");
      err.code = "NETWORK";
      throw err;
    }).then(function (out) {
      if (timer) window.clearTimeout(timer);
      return out;
    }, function (e) {
      if (timer) window.clearTimeout(timer);
      throw e;
    });
  }

  /* Supabase 는 jsonb/행 배열 어느 쪽으로 와도 첫 값으로 풀어 줍니다. */
  function unwrap(data) {
    if (Array.isArray(data)) return data.length ? data[0] : null;
    return data;
  }

  function serverDeptAuth(code, pw) {
    return call("dept_auth", { code: upperCode(code), pw: str(pw) }).then(function (res) {
      var out = unwrap(res);
      if (!out || out.ok !== true || !out.dept) return null;
      return normalizeDept(out.dept);
    });
  }

  /* ------------------------------------------------------------- admin */
  function adminToken() {
    try { return window.sessionStorage.getItem(CFG.SESSION_KEY) || ""; } catch (e) { return ""; }
  }
  function setToken(tok) {
    try {
      if (tok) window.sessionStorage.setItem(CFG.SESSION_KEY, tok);
      else window.sessionStorage.removeItem(CFG.SESSION_KEY);
    } catch (e) {}
  }
  function adminLogout() { setToken(""); }

  function adminLogin(pw) {
    pw = str(pw);
    if (!pw) return Promise.resolve({ ok: false, code: "EMPTY" });

    if (isLocal()) {
      if (pw !== str(CFG.ADMIN_PASSWORD)) return Promise.resolve({ ok: false, code: "AUTH" });
      setToken("local-demo");
      return Promise.resolve({ ok: true, token: "local-demo" });
    }

    return call("admin_login", { pw: pw }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true || !out.token) return { ok: false, code: "AUTH" };
      setToken(out.token);
      return { ok: true, token: out.token };
    }).catch(function (e) {
      return { ok: false, code: e.code || "NETWORK", error: e };
    });
  }

  function listDepartments() {
    if (isLocal()) return Promise.resolve(clone(localList()));
    return call("admin_list", { token: adminToken() }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true || !Array.isArray(out.departments)) {
        var e = new Error("관리자 인증이 만료되었습니다.");
        e.code = "AUTH";
        throw e;
      }
      return out.departments.map(normalizeDept).filter(Boolean);
    });
  }

  function saveDepartment(dept) {
    var d = normalizeDept(dept);
    if (!d) return Promise.reject(new Error("학과 코드가 필요합니다."));

    if (isLocal()) {
      var list = localList();
      var idx = -1;
      for (var i = 0; i < list.length; i++) if (list[i].code === d.code) { idx = i; break; }
      if (idx >= 0) list[idx] = d; else list.push(d);
      writeLocal(list);
      return Promise.resolve(clone(d));
    }

    return call("admin_save", { token: adminToken(), dept: d }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error("저장하지 못했습니다.");
        e.code = out.code === "AUTH" ? "AUTH" : "SAVE";
        throw e;
      }
      return normalizeDept(out.dept || d);
    });
  }

  function deleteDepartment(code) {
    var c = upperCode(code);
    if (isLocal()) {
      var next = localList().filter(function (d) { return d.code !== c; });
      writeLocal(next);
      return Promise.resolve(true);
    }
    return call("admin_delete", { token: adminToken(), code: c }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error("삭제하지 못했습니다.");
        e.code = out.code === "AUTH" ? "AUTH" : "SAVE";
        throw e;
      }
      return true;
    });
  }

  /* 로컬 데이터를 통째로 바꿉니다(백업 불러오기·시험용). */
  function replaceAll(list) {
    var clean = (list || []).map(normalizeDept).filter(Boolean);
    if (isLocal()) {
      writeLocal(clean);
      return Promise.resolve(clean);
    }
    return clean.reduce(function (p, d) {
      return p.then(function () { return saveDepartment(d); });
    }, Promise.resolve()).then(function () { return clean; });
  }

  function resetLocal() {
    try { window.localStorage.removeItem(CFG.STORAGE_KEY); } catch (e) {}
    return Promise.resolve(clone(localList()));
  }

  function exportData() {
    return {
      kind: "sanjinimall-departments",
      version: 1,
      exportedAt: new Date().toISOString(),
      departments: clone(isLocal() ? localList() : [])
    };
  }

  /* ------------------------------------------------------- 상담 문의 (접수·조회) */
  /* 접수: 서버 모드면 Supabase submit_inquiry, 로컬 모드면 localStorage.
     이름·연락처가 없으면 서버도 거절하므로 여기서 먼저 막습니다. */
  function submitInquiry(data) {
    var p = {};
    INQUIRY_FIELDS.forEach(function (k) { p[k] = str(data && data[k]).trim(); });
    if (!p.name || !p.phone) return Promise.resolve({ ok: false, code: "REQUIRED" });

    if (isLocal()) {
      var list = readLocalInquiries();
      var rec = normalizeInquiry({
        id: "q" + Date.now(), kind: p.kind, org: p.org, name: p.name, phone: p.phone,
        email: p.email, items: p.items, due: p.due, size: p.size, memo: p.memo,
        status: "new", created_at: new Date().toISOString()
      });
      list.unshift(rec);
      writeLocalInquiries(list);
      return Promise.resolve({ ok: true, id: rec.id, inquiry: clone(rec) });
    }

    return call("submit_inquiry", { data: p }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error("문의를 접수하지 못했습니다.");
        e.code = out.code === "REQUIRED" ? "REQUIRED" : "SUBMIT";
        throw e;
      }
      return { ok: true, id: str(out.id) };
    }).catch(function (e) {
      return { ok: false, code: (e && e.code) || "NETWORK", error: e };
    });
  }

  /* 관리자: 접수된 문의 목록 (최신순). 서버 모드는 관리자 토큰이 필요합니다. */
  function listInquiries() {
    if (isLocal()) return Promise.resolve(clone(readLocalInquiries()));
    return call("admin_inquiries", { token: adminToken() }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true || !Array.isArray(out.inquiries)) {
        var e = new Error("문의 내역을 불러오지 못했습니다.");
        e.code = out.code === "AUTH" ? "AUTH" : "LOAD";
        throw e;
      }
      return out.inquiries.map(normalizeInquiry).filter(Boolean);
    });
  }

  /* 관리자: 확인 완료(done) / 확인 대기(new) / 삭제(delete) */
  function setInquiryStatus(id, status) {
    var s = status === "delete" ? "delete" : (status === "done" ? "done" : "new");
    if (!str(id)) return Promise.reject(new Error("문의 번호가 없습니다."));

    if (isLocal()) {
      var list = readLocalInquiries();
      var next = [];
      list.forEach(function (q) {
        if (str(q.id) !== str(id)) { next.push(q); return; }
        if (s !== "delete") { q.status = s; next.push(q); }
      });
      writeLocalInquiries(next);
      return Promise.resolve(true);
    }

    return call("admin_inquiry_status", { token: adminToken(), id: id, status: s }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error("문의 상태를 바꾸지 못했습니다.");
        e.code = out.code === "AUTH" ? "AUTH" : "SAVE";
        throw e;
      }
      return true;
    });
  }

  /* ------------------------------------------------ 납품 자료 (학과 · 7일 공개) */
  /* 서버가 주는 모양을 화면이 기대하는 모양으로 맞춥니다.
     파일 종류는 photo(사진) · note(납품서) · video(영상) 셋뿐입니다. */
  function normalizeDeliveryFile(f) {
    if (!f || !str(f.storage_path)) return null;
    var kind = str(f.kind);
    if (kind !== "photo" && kind !== "note" && kind !== "video") kind = "photo";
    return {
      id: str(f.id),
      kind: kind,
      storage_path: str(f.storage_path),
      orig_name: str(f.orig_name),
      mime: str(f.mime),
      size: num(f.size, 0),
      sort: num(f.sort, 0)
    };
  }

  function normalizeDelivery(d) {
    if (!d) return null;
    return {
      id: str(d.id),
      dept_code: upperCode(d.dept_code),
      title: str(d.title),
      memo: str(d.memo),
      order_date: str(d.order_date),
      created_at: str(d.created_at),
      visible_from: str(d.visible_from),
      visible_until: str(d.visible_until),
      expired: !!d.expired,
      files: (Array.isArray(d.files) ? d.files : []).map(normalizeDeliveryFile).filter(Boolean)
    };
  }

  function deliveryListOf(out) {
    return (out && Array.isArray(out.deliveries) ? out.deliveries : []).map(normalizeDelivery).filter(Boolean);
  }

  /* 담당자: 학과 코드·비밀번호가 맞을 때만, 공개 기간이 남은 자료만 옵니다. */
  function deptDeliveries(code, pw) {
    if (isLocal()) return Promise.resolve([]);
    return call("dept_deliveries", { code: upperCode(code), pw: str(pw) }).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error("납품 자료를 불러오지 못했습니다.");
        e.code = "LOAD";
        throw e;
      }
      return deliveryListOf(out);
    });
  }

  /* 관리자 토큰으로 부르는 함수들의 공통 처리 — AUTH 면 그대로 throw 합니다. */
  function adminCall(fn, payload, failMsg) {
    if (isLocal()) {
      var e0 = new Error("시연 모드에서는 납품 자료를 쓰지 않습니다.");
      e0.code = "LOCAL";
      return Promise.reject(e0);
    }
    var p = payload || {};
    p.token = adminToken();
    return call(fn, p).then(function (res) {
      var out = unwrap(res) || {};
      if (out.ok !== true) {
        var e = new Error(failMsg || "처리하지 못했습니다.");
        e.code = out.code === "AUTH" ? "AUTH" : (out.code || "SAVE");
        throw e;
      }
      return out;
    });
  }

  function adminDeliveryList() {
    if (isLocal()) return Promise.resolve([]);
    return adminCall("admin_delivery_list", {}, "납품 자료를 불러오지 못했습니다.").then(deliveryListOf);
  }

  /* 새로 만들기: {dept_code, title, memo, order_date, visible_days}
     고치기: {id, ...}. files 키를 넣으면 파일 목록을 통째로 바꿉니다. */
  function adminDeliverySave(delivery) {
    return adminCall("admin_delivery_save", { delivery: delivery || {} }, "납품 자료를 저장하지 못했습니다.")
      .then(function (out) { return normalizeDelivery(out.delivery); });
  }

  function adminDeliveryDelete(id) {
    if (!str(id)) return Promise.reject(new Error("납품 자료 번호가 없습니다."));
    return adminCall("admin_delivery_delete", { id: str(id) }, "납품 자료를 삭제하지 못했습니다.")
      .then(function () { return true; });
  }

  function adminDeliveryExtend(id, days) {
    if (!str(id)) return Promise.reject(new Error("납품 자료 번호가 없습니다."));
    return adminCall("admin_delivery_extend", { id: str(id), days: num(days, 7) || 7 }, "기간을 늘리지 못했습니다.")
      .then(function (out) { return normalizeDelivery(out.delivery); });
  }

  /* 송출 중지 — 지금 바로 담당자 화면에서 내립니다(visible_until 을 지난 시각으로).
     파일은 그대로 남아 있어서 '기간 연장 +7일'로 다시 송출할 수 있습니다. */
  function adminDeliveryHide(id) {
    if (!str(id)) return Promise.reject(new Error("납품 자료 번호가 없습니다."));
    return adminCall("admin_delivery_hide", { id: str(id) }, "송출을 중지하지 못했습니다.")
      .then(function (out) { return normalizeDelivery(out.delivery); });
  }

  /* 기간이 지난 자료를 관리자가 10분 동안만 열람 — 이때만 서명 URL 이 나옵니다. */
  function adminDeliveryPreview(id) {
    return adminCall("admin_delivery_preview", { id: str(id) }, "미리보기를 열지 못했습니다.")
      .then(function (out) { return normalizeDelivery(out.delivery); });
  }

  function adminUploadTicket(path) {
    return adminCall("admin_upload_ticket", { path: str(path) }, "업로드 허가를 받지 못했습니다.")
      .then(function () { return true; });
  }

  /* Storage 주소 — API_URL 이 .../rest/v1 이므로 앞부분만 씁니다. */
  function storageHost() {
    return str(CFG.API_URL).replace(/\/+$/, "").replace(/\/rest\/v1$/, "");
  }
  function storagePathUrl(head, path) {
    return head + "/storage/v1" + path.split("/").map(encodeURIComponent).join("/");
  }

  /* 큰 영상도 있어서 call() 의 12초 제한을 쓰지 않고 따로 올립니다.
     업로드 전에 admin_upload_ticket(path) 로 30분짜리 허가를 먼저 받아야 합니다. */
  function uploadDeliveryFile(path, file) {
    if (isLocal()) {
      var e0 = new Error("시연 모드에서는 파일을 올리지 않습니다.");
      e0.code = "LOCAL";
      return Promise.reject(e0);
    }
    var head = storageHost();
    var url = storagePathUrl(head, "/object/sj-deliveries/" + str(path));
    var h = { "Content-Type": (file && file.type) || "application/octet-stream" };
    if (CFG.API_KEY) {
      h["apikey"] = CFG.API_KEY;
      h["Authorization"] = "Bearer " + CFG.API_KEY;
    }
    return fetch(url, { method: "POST", headers: h, body: file, redirect: "follow" }).then(function (res) {
      if (res.ok) return true;
      return res.text().then(function (text) {
        var err = new Error("HTTP " + res.status);
        err.code = res.status === 401 || res.status === 403 ? "AUTH" : "UPLOAD";
        err.status = res.status;
        err.detail = text && text.slice(0, 200);
        throw err;
      });
    }).catch(function (e) {
      if (e && (e.code === "AUTH" || e.code === "UPLOAD")) throw e;
      var err = new Error("파일을 올리지 못했습니다.");
      err.code = "NETWORK";
      throw err;
    });
  }

  /* 읽기용 서명 URL — 공개 기간 중이거나 관리자 미리보기 중일 때만 발급됩니다. */
  function deliverySignedUrl(path, expiresIn) {
    if (isLocal()) return Promise.reject(new Error("시연 모드에서는 파일을 열지 않습니다."));
    var head = storageHost();
    var url = storagePathUrl(head, "/object/sign/sj-deliveries/" + str(path));
    var h = { "Content-Type": "application/json" };
    if (CFG.API_KEY) {
      h["apikey"] = CFG.API_KEY;
      h["Authorization"] = "Bearer " + CFG.API_KEY;
    }
    return fetch(url, {
      method: "POST", headers: h, redirect: "follow",
      body: JSON.stringify({ expiresIn: num(expiresIn, 3600) || 3600 })
    }).then(function (res) {
      if (!res.ok) {
        var err = new Error("HTTP " + res.status);
        err.code = res.status === 400 ? "EXPIRED" : "SIGN";
        err.status = res.status;
        throw err;
      }
      return res.json();
    }).then(function (data) {
      var signed = data && data.signedURL ? str(data.signedURL) : "";
      if (!signed) {
        var err = new Error("서명 주소를 받지 못했습니다.");
        err.code = "SIGN";
        throw err;
      }
      /* 서명 주소는 /object/sign/... 이므로 /storage/v1 을 붙입니다. */
      return signed.indexOf("http") === 0 ? signed : head + "/storage/v1" + signed;
    });
  }

  /* --------------------------------------------------------------- public */
  function deptAuth(code, pw) {
    if (isLocal()) {
      var d = localFind(code);
      if (!d || str(d.pw) !== str(pw)) return Promise.resolve(null);
      return Promise.resolve(clone(d));
    }
    return serverDeptAuth(code, pw);
  }

  window.SJStore = {
    mode: mode,
    isLocal: isLocal,
    protocol: protocol,
    hasLocalData: hasLocal,

    deptAuth: deptAuth,

    adminLogin: adminLogin,
    adminLogout: adminLogout,
    adminToken: adminToken,
    listDepartments: listDepartments,
    saveDepartment: saveDepartment,
    deleteDepartment: deleteDepartment,
    replaceAll: replaceAll,
    resetLocal: resetLocal,
    exportData: exportData,

    /* 상담 문의 */
    submitInquiry: submitInquiry,
    listInquiries: listInquiries,
    setInquiryStatus: setInquiryStatus,
    localInquiries: readLocalInquiries,
    normalizeInquiry: normalizeInquiry,
    INQUIRY_FIELDS: INQUIRY_FIELDS,

    /* 납품 자료 (학과별 · 올린 날부터 7일) */
    deptDeliveries: deptDeliveries,
    adminDeliveryList: adminDeliveryList,
    adminDeliverySave: adminDeliverySave,
    adminDeliveryDelete: adminDeliveryDelete,
    adminDeliveryExtend: adminDeliveryExtend,
    adminDeliveryHide: adminDeliveryHide,
    adminDeliveryPreview: adminDeliveryPreview,
    adminUploadTicket: adminUploadTicket,
    uploadDeliveryFile: uploadDeliveryFile,
    deliverySignedUrl: deliverySignedUrl,
    normalizeDelivery: normalizeDelivery,

    /* 화면 공용 계산 */
    emptyDept: emptyDept,
    normalizeDept: normalizeDept,
    normalizePerson: normalizePerson,
    normalizeAccessories: normalizeAccessories,
    usedAmount: usedAmount,
    remaining: remaining,
    gownAvailable: gownAvailable,
    upperCode: upperCode,
    KINDS: KINDS,
    SIZES: SIZES
  };
})();
