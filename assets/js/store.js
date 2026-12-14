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
