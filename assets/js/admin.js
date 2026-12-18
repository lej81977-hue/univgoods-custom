/* ==========================================================================
   산지니몰 관리자 화면 (admin.html)
   --------------------------------------------------------------------------
   · 관리자 비밀번호로 잠금 해제 → 학과 만들기 · 유니머니 · 학위복 수량 관리
   · 데이터는 SJStore(assets/js/store.js)만 통해 읽고 씁니다.
       - 시연 모드: 이 브라우저(localStorage)에만 저장
       - 서버 모드: 서버(Supabase/Apps Script)에 저장
   · 잠금 해제 전에는 학과 이름·수량 같은 자료를 화면에 만들지 않습니다.
   ========================================================================== */
(function () {
  "use strict";

  var Store = window.SJStore;
  var CFG = window.SJ_CONFIG || {};
  var KIND_LABEL = { phd: "박사 학위복", ms: "석사 학위복", bs: "학사 학위복" };
  var SIZE_LABEL = { S: "S", M: "M", L: "L", XL: "XL" };
  /* 사용 항목 — 라디오 3종 대신 항목별 체크박스. 항목이 늘면 FEAT_LABEL 에 한 줄만 더한다. */
  var FEAT_ORDER = ["unimoney", "gown"];
  var FEAT_LABEL = { unimoney: "유니머니", gown: "학위복" };

  var el = {};
  var S = {
    list: [],
    orig: null,      // 지금 편집 중인 학과의 저장된 값 (새 학과면 null)
    draft: null,     // 편집 중인 사본
    isNew: false,
    filter: "",
    view: "dept",      // "dept" | "inquiry" | "del"
    inquiries: [],      // 접수된 상담 문의 (관리자만)
    deliveries: [],     // 납품 자료 (관리자만)
    delEdit: null,      // 지금 수정 중인 납품 자료 id (추가 모드면 null)
    delLoaded: false    // 납품 자료 탭을 한 번이라도 불러왔는지
  };

  /* ------------------------------------------------------------- helpers */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function $(id) { return document.getElementById(id); }
  function today() {
    var d = new Date();
    function p(n) { return n < 10 ? "0" + n : "" + n; }
    return d.getFullYear() + "." + p(d.getMonth() + 1) + "." + p(d.getDate());
  }
  function intVal(v) { var n = parseInt(v, 10); return isFinite(n) && n >= 0 ? n : 0; }

  /* 금액은 천 단위 콤마로 보여 줍니다(1,200). 모델에는 숫자만 답습니다. */
  function money(n) {
    var v = Number(n || 0);
    return isFinite(v) ? v.toLocaleString("en-US") : "0";
  }
  /* 입력칸에 섞여 들어온 콤마·공백을 걷어내고 숫자만 남깁니다. */
  function digits(v) { return String(v == null ? "" : v).replace(/[^\d]/g, ""); }

  function toast(msg, ms) {
    if (!el.toast) return;
    el.toast.textContent = msg;
    el.toast.classList.add("is-on");
    window.clearTimeout(toast._t);
    toast._t = window.setTimeout(function () { el.toast.classList.remove("is-on"); }, ms || 2400);
  }

  /* 켜진 사용 항목 키만 — 이 순서(FEAT_ORDER)대로 화면에 나옵니다. */
  function featKeys(d) {
    var f = (d && d.features) || {};
    return FEAT_ORDER.filter(function (k) { return !!f[k]; });
  }
  function featText(d) {
    var ks = featKeys(d);
    return ks.length ? ks.map(function (k) { return FEAT_LABEL[k]; }).join(" · ") : "사용 항목 없음";
  }
  function featTags(d) {
    var ks = featKeys(d);
    if (!ks.length) return '<span class="adm-tag adm-tag--warn">사용 항목 없음</span>';
    return ks.map(function (k) {
      return '<span class="adm-tag adm-tag--feat">' + esc(FEAT_LABEL[k]) + "</span>";
    }).join("");
  }

  /* 석사 학위복의 후드 색상(공학 주황 · 자연 노랑)과 모자 수량.
     종류(gowns)와 달리 학과당 한 벌씩이라 단순한 값 세 개입니다. */
  function accOf(d) {
    var a = (d && d.accessories) || {};
    return { hood_orange: intVal(a.hood_orange), hood_yellow: intVal(a.hood_yellow), cap: intVal(a.cap) };
  }

  function isDirty() {
    if (!S.draft) return false;
    var a = clean(S.draft), b = S.isNew ? null : clean(S.orig);
    return JSON.stringify(a) !== JSON.stringify(b);
  }
  function clean(d) {
    return {
      code: d.code, pw: d.pw, name: d.name,
      contact: d.contact, acct: d.acct, memo: d.memo,
      features: d.features, granted: d.granted, rows: d.rows, gowns: d.gowns,
      accessories: accOf(d)
    };
  }

  function confirmLeave() {
    if (!isDirty()) return true;
    return window.confirm("저장하지 않은 변경이 있습니다.\n저장하지 않고 이동할까요?");
  }

  /* ------------------------------------------ 중복 확인 (학과 코드·이름·비밀번호)
     지금 편집 중인 학과 자신(S.orig)은 빼고, 다른 학과와 겹치는지 봅니다. */
  function otherDepts() {
    var me = S.orig ? S.orig.code : null;
    return S.list.filter(function (x) { return x.code !== me; });
  }
  function nameKey(v) { return String(v == null ? "" : v).replace(/\s+/g, ""); }
  function deptLabel(x) { return x ? (x.name.ko || x.code || "다른 학과") : ""; }

  function dupCode(code) {
    var c = Store ? Store.upperCode(code) : String(code || "");
    if (!c) return null;
    var hit = null;
    otherDepts().forEach(function (x) { if (x.code === c) hit = x; });
    return hit;
  }
  function dupName(ko) {
    var key = nameKey(ko);
    if (!key) return null;
    var hit = null;
    otherDepts().forEach(function (x) { if (nameKey(x.name && x.name.ko) === key) hit = x; });
    return hit;
  }
  function dupPw(pw) {
    var v = String(pw == null ? "" : pw).trim();
    if (!v) return null;
    var hit = null;
    otherDepts().forEach(function (x) { if (String(x.pw == null ? "" : x.pw).trim() === v) hit = x; });
    return hit;
  }

  /* --------------------------------------------------------------- 잠금 */
  function showGate(focus) {
    if (el.app) el.app.hidden = true;
    if (el.gate) el.gate.hidden = false;
    if (el.lock) el.lock.hidden = true;
    if (el.tabs) el.tabs.hidden = true;
    if (el.inq) el.inq.hidden = true;
    if (el.del) el.del.hidden = true;
    document.body.classList.remove("is-unlocked");
    /* 잠그면 화면에 만들어진 자료를 모두 지웁니다. */
    if (el.list) el.list.innerHTML = "";
    if (el.edit) el.edit.innerHTML = "";
    if (el.count) el.count.textContent = "";
    /* 문의 내역도 이름·연락처가 들어 있으므로 흔적을 남기지 않습니다. */
    if (el.inqList) el.inqList.innerHTML = "";
    if (el.inqCount) el.inqCount.textContent = "";
    if (el.inqBadge) { el.inqBadge.hidden = true; el.inqBadge.textContent = "0"; }
    /* 납품 자료도 지웁니다 — 파일 썸네일·제목이 흔적으로 남지 않게. */
    if (el.delList) el.delList.innerHTML = "";
    if (el.delCount) el.delCount.textContent = "";
    if (el.delForm) el.delForm.hidden = true;
    delFormMode(false);
    S.list = []; S.orig = null; S.draft = null; S.isNew = false;
    S.inquiries = []; S.deliveries = []; S.delLoaded = false; S.view = "dept";
    markTabs("dept");
    if (el.pw) { el.pw.value = ""; if (focus) el.pw.focus(); }
  }

  function showApp() {
    if (el.gate) el.gate.hidden = true;
    if (el.app) el.app.hidden = false;
    if (el.lock) el.lock.hidden = false;
    if (el.tabs) el.tabs.hidden = false;
    document.body.classList.add("is-unlocked");
  }

  function lock() {
    if (!confirmLeave()) return;
    Store.adminLogout();
    showGate(true);
    toast("잠갔습니다.");
  }

  function unlock(pw) {
    if (!Store) { gateError("데이터 연결 모듈을 찾지 못했습니다. 새로고침해 주세요."); return; }
    if (el.gateBtn) { el.gateBtn.disabled = true; el.gateBtn.setAttribute("aria-busy", "true"); }
    Store.adminLogin(pw).then(function (res) {
      if (!res.ok) {
        gateError(res.code === "NETWORK"
          ? "서버에 연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요."
          : "비밀번호가 맞지 않습니다. 다시 확인해 주세요.");
        if (el.pw) { el.pw.select(); el.pw.focus(); }
        return;
      }
      if (el.gateErr) el.gateErr.hidden = true;
      showApp();
      setView("dept");
      return load().then(function (ok) {
        /* 문의 내역은 잠금을 풀었을 때만 불러옵니다(옆의 건수 배지). */
        loadInquiries();
        return ok;
      });
    }).catch(function () {
      gateError("서버에 연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.");
    }).then(function () {
      if (el.gateBtn) { el.gateBtn.disabled = false; el.gateBtn.removeAttribute("aria-busy"); }
    });
  }

  function gateError(msg) {
    if (el.gateErr) { el.gateErr.textContent = msg; el.gateErr.hidden = false; }
  }

  /* --------------------------------------------------------------- 목록 */
  function load() {
    if (el.count) el.count.textContent = "불러오는 중…";
    return Store.listDepartments().then(function (list) {
      S.list = list;
      renderList();
      var pick = S.orig ? S.orig.code : (S.list[0] && S.list[0].code);
      var found = null;
      S.list.forEach(function (d) { if (d.code === pick) found = d; });
      if (found) openDept(found, false); else renderEmpty();
      return true;
    }).catch(function (e) {
      S.list = [];
      renderList();
      if (el.count) el.count.textContent = "목록을 불러오지 못했습니다.";
      gateError(e && e.code === "AUTH"
        ? "관리자 인증이 만료되었습니다. 잠갔다가 다시 열어 주세요."
        : "목록을 불러오지 못했습니다.");
      if (el.edit) {
        el.edit.innerHTML = '<div class="adm-empty"><b>목록을 불러오지 못했습니다</b>' +
          (e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 오른쪽 위 <strong>잠그기</strong>를 누르고 다시 열어 주세요."
            : "서버 또는 브라우저 저장소에 연결하지 못했습니다. 새로고침해 주세요.") + "</div>";
      }
      return false;
    });
  }

  function renderList() {
    if (!el.list) return;
    var q = S.filter.trim().toLowerCase();
    /* 학과명·코드뿐 아니라 담당자·회계담당자 이름과 연락처로도 찾습니다. */
    function haystack(d) {
      var c = d.contact || {}, a = d.acct || {};
      return [d.name.ko, d.name.en, d.code,
        c.name, c.phone, c.email, a.name, a.phone, a.email].join(" ").toLowerCase();
    }
    var rows = S.list.filter(function (d) {
      if (!q) return true;
      return haystack(d).indexOf(q) >= 0;
    });

    if (!rows.length) {
      el.list.innerHTML = '<p class="adm-item__empty">' +
        (q ? "검색 결과가 없습니다." : "아직 등록된 학과가 없습니다.<br>+ 학과 추가로 첫 학과를 만들어 주세요.") + "</p>";
    } else {
      el.list.innerHTML = rows.map(function (d) {
        var on = S.orig && S.orig.code === d.code;
        return '<button type="button" class="adm-item' + (on ? " is-on" : "") + '" data-code="' + esc(d.code) + '">' +
          '<span class="adm-item__name">' + esc(d.name.ko || "(이름 없음)") + "</span>" +
          '<span class="adm-item__meta"><span class="adm-item__code">' + esc(d.code) + "</span> · " +
          esc(featText(d)) + "</span></button>";
      }).join("");
    }

    if (el.count) {
      el.count.textContent = S.list.length
        ? "학과 " + S.list.length + "곳 · " + (Store.isLocal() ? "이 브라우저에만 저장됩니다" : "서버에 저장됩니다")
        : "등록된 학과가 없습니다";
    }
    if (el.listFoot) {
      el.listFoot.innerHTML = Store.isLocal()
        ? '시연 모드 · 이 브라우저에만 저장됩니다.<br><button type="button" class="adm-link" data-act="reset-local" style="padding:4px 0;color:var(--muted-2)">시연 데이터로 되돌리기</button>'
        : "서버 모드 · 저장한 내용이 담당자 화면에 바로 반영됩니다.";
    }
  }

  function renderEmpty() {
    if (!el.edit) return;
    el.edit.innerHTML = '<div class="adm-empty"><b>학과를 선택해 주세요</b>' +
      "왼쪽 목록에서 학과를 고르면 선결제 한도와 학위복 수량을 고칠 수 있습니다.<br>" +
      "새 학과는 위의 <strong>+ 학과 추가</strong>로 만듭니다.</div>";
  }

  /* --------------------------------------------------- 화면 전환 · 문의 내역 */
  /* 학과 관리 ↔ 문의 내역. 두 화면은 같은 잠금 안에서만 오갑니다. */
  function markTabs(view) {
    S.view = view === "inquiry" ? "inquiry" : (view === "del" ? "del" : "dept");
    [[el.tabDept, "dept"], [el.tabInq, "inquiry"], [el.tabDel, "del"]].forEach(function (pair) {
      var b = pair[0];
      if (!b) return;
      var on = pair[1] === S.view;
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
  }

  function setView(view) {
    var v = view === "inquiry" ? "inquiry" : (view === "del" ? "del" : "dept");
    /* 납품 자료 탭을 떠나면 수정 상태를 깨끗이 정리 — 다시 들어오면 추가 모드로 시작합니다. */
    if (v !== "del" && S.delEdit) delFormClose(true);
    markTabs(v);
    if (el.app) el.app.hidden = v !== "dept";
    if (el.inq) el.inq.hidden = v !== "inquiry";
    if (el.del) el.del.hidden = v !== "del";
    if (v === "inquiry") loadInquiries();
    /* 납품 자료는 탭을 처음 열 때 불러옵니다(로그인 직후에는 숨어 있음). */
    if (v === "del" && !S.delLoaded) loadDeliveries();
  }

  /* 접수일시 — 서버는 ISO(UTC), 로컬은 ISO 문자열입니다. 이 브라우저 시간대로 보여 줍니다. */
  function stamp(v) {
    var s = String(v == null ? "" : v).trim();
    if (!s) return "";
    var d = new Date(s);
    if (isNaN(d.getTime())) return s;
    function p(n) { return n < 10 ? "0" + n : "" + n; }
    return d.getFullYear() + "." + p(d.getMonth() + 1) + "." + p(d.getDate()) +
      " " + p(d.getHours()) + ":" + p(d.getMinutes());
  }

  function newCount(list) {
    return (list || []).filter(function (q) { return q.status !== "done"; }).length;
  }

  function refreshBadge() {
    if (!el.inqBadge) return;
    var n = newCount(S.inquiries);
    el.inqBadge.textContent = String(n);
    el.inqBadge.hidden = n === 0;
  }

  function loadInquiries() {
    if (!Store) return Promise.resolve(false);
    if (el.inqCount) el.inqCount.textContent = "불러오는 중…";
    return Store.listInquiries().then(function (list) {
      S.inquiries = list || [];
      renderInquiries();
      refreshBadge();
      return true;
    }).catch(function (e) {
      S.inquiries = [];
      refreshBadge();
      if (el.inqCount) el.inqCount.textContent = "문의 내역을 불러오지 못했습니다.";
      if (el.inqList) {
        el.inqList.innerHTML = '<div class="adm-empty"><b>문의 내역을 불러오지 못했습니다</b>' +
          (e && e.code === "AUTH"
            ? "관리자 인증이 만료되었습니다. 오른쪽 위 <strong>잠그기</strong>를 누르고 다시 열어 주세요."
            : "서버 또는 브라우저 저장소에 연결하지 못했습니다. <strong>새로고침</strong>을 눌러 주세요.") +
          "</div>";
      }
      return false;
    });
  }

  function inquiryCard(q) {
    var done = q.status === "done";
    var who = q.org ? esc(q.org) : "<span class=\"admi-card__norg\">소속 미기재</span>";
    var name = q.name ? esc(q.name) : "(성함 없음)";
    function row(label, value) {
      if (!value) return "";
      return '<div class="admi-meta__row"><dt>' + label + "</dt><dd>" + value + "</dd></div>";
    }
    var phone = q.phone ? '<a href="tel:' + esc(q.phone.replace(/[^0-9+]/g, "")) + '">' + esc(q.phone) + "</a>" : "";
    var email = q.email ? '<a href="mailto:' + esc(q.email) + '">' + esc(q.email) + "</a>" : "";
    return '<article class="admi-card' + (done ? " is-done" : " is-new") + '" data-id="' + esc(q.id) + '">' +
      '<div class="admi-card__top">' +
        '<span class="admi-card__kind">' + esc(q.kind || "문의") + "</span>" +
        '<span class="admi-card__st">' + (done ? "확인 완료" : "확인 대기") + "</span>" +
        '<time class="admi-card__date">' + esc(stamp(q.created_at)) + "</time>" +
      "</div>" +
      '<h3 class="admi-card__h"><span class="admi-card__org">' + who + "</span>" +
        '<span class="admi-card__who">' + name + "</span></h3>" +
      '<dl class="admi-meta">' +
        row("연락처", phone) + row("이메일", email) +
        row("품목 · 수량", esc(q.items)) + row("필요 날짜", esc(q.due)) + row("사이즈", esc(q.size)) +
      "</dl>" +
      (q.memo ? '<p class="admi-card__memo">' + esc(q.memo) + "</p>" : "") +
      '<div class="admi-card__acts">' +
        '<button type="button" class="btn btn--line admi-act" data-act="inq-toggle" data-id="' + esc(q.id) +
          '" data-status="' + (done ? "new" : "done") + '" aria-pressed="' + (done ? "true" : "false") + '">' +
          (done ? "✓ 확인 완료" : "확인 완료로 표시") + "</button>" +
        '<button type="button" class="btn btn--line admi-act admi-act--del" data-act="inq-del" data-id="' +
          esc(q.id) + '">삭제</button>' +
      "</div></article>";
  }

  function renderInquiries() {
    if (!el.inqList) return;
    var list = S.inquiries || [];
    if (!list.length) {
      el.inqList.innerHTML = '<div class="adm-empty"><b>아직 접수된 문의가 없습니다</b>' +
        "사이트의 <strong>상담 · 문의</strong> 폼으로 들어온 내용이 이곳에 쌓입니다.<br>" +
        "새 문의가 오면 위 <strong>📩 문의 내역</strong> 옆에 건수가 표시됩니다.</div>";
    } else {
      el.inqList.innerHTML = list.map(inquiryCard).join("");
    }
    if (el.inqCount) {
      var n = newCount(list);
      el.inqCount.textContent = list.length
        ? "문의 " + list.length + "건 · 확인 대기 " + n + "건" + (Store.isLocal() ? " · 이 브라우저에만 저장됩니다" : "")
        : "접수된 문의가 없습니다";
    }
  }

  /* 확인 완료 ↔ 확인 대기 */
  function setInqStatus(id, status) {
    if (!Store) return;
    Store.setInquiryStatus(id, status).then(function () {
      var hit = null;
      S.inquiries.forEach(function (q) { if (String(q.id) === String(id)) hit = q; });
      if (hit) hit.status = status === "done" ? "done" : "new";
      renderInquiries();
      refreshBadge();
      toast(status === "done" ? "확인 완료로 표시했습니다." : "확인 대기로 되돌렸습니다.", 1800);
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "상태를 바꾸지 못했습니다.", 2600);
    });
  }

  function deleteInquiry(id) {
    var hit = null;
    S.inquiries.forEach(function (q) { if (String(q.id) === String(id)) hit = q; });
    var label = hit ? ((hit.org || "") + " " + (hit.name || "")).trim() : "이 문의";
    if (!window.confirm("‘" + label + "’ 문의를 지울까요? 지운 문의는 되살릴 수 없습니다.")) return;
    Store.setInquiryStatus(id, "delete").then(function () {
      S.inquiries = S.inquiries.filter(function (q) { return String(q.id) !== String(id); });
      renderInquiries();
      refreshBadge();
      toast("문의를 삭제했습니다.", 2000);
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "삭제하지 못했습니다.", 2600);
    });
  }

  /* ------------------------------------------------ 납품 자료 (학과별 · 7일)
     관리자는 전체(기간 지난 것까지) 보고, 담당자는 올린 날부터 공개 기간이 남은 것만 봅니다.
     파일은 비공개 버킷에 있고, 볼 때만 1시간짜리 서명 주소를 받습니다. */
  var DEL_KIND = { photo: "사진", note: "납품서", video: "영상" };
  var DEL_MAX = 100 * 1024 * 1024;   /* 버킷 한도 100MB */

  function delDeptName(code) {
    var hit = null;
    S.list.forEach(function (d) { if (d.code === code) hit = d; });
    return hit ? (hit.name.ko || hit.code) : "";
  }

  /* 남은 날 — 올린 때부터 7일이면 D-7 부터 내려갑니다. */
  function delDays(until) {
    var t = new Date(String(until == null ? "" : until)).getTime();
    if (!isFinite(t)) return null;
    return Math.ceil((t - Date.now()) / 86400000);
  }
  function delDayLabel(n) {
    if (n === null) return "";
    return n <= 0 ? "오늘까지" : "D-" + n;
  }
  function delExpired(d) {
    if (!d) return true;
    if (d.expired) return true;
    var t = new Date(String(d.visible_until)).getTime();
    return isFinite(t) && t <= Date.now();
  }

  function delChips(d) {
    var n = { photo: 0, note: 0, video: 0 };
    (d.files || []).forEach(function (f) { if (n[f.kind] !== undefined) n[f.kind]++; });
    var out = [];
    ["photo", "note", "video"].forEach(function (k) {
      if (n[k]) out.push('<span class="admd-chip">' + DEL_KIND[k] + " " + n[k] + "</span>");
    });
    return out.length ? out.join("") : '<span class="admd-chip is-off">파일 없음</span>';
  }

  /* 카드 안의 파일 영역 — 사진은 작은 썸네일, 영상·납품서는 링크.
     서명 주소는 renderDeliveries 뒤에 resolveMedia 가 목록마다 병렬로 받아 옵니다. */
  function delMediaHtml(d) {
    var photos = [], others = [];
    (d.files || []).forEach(function (f) {
      if (f.kind === "photo") photos.push(f); else others.push(f);
    });
    var html = "";
    if (photos.length) {
      html += '<div class="admd-thumbs">' + photos.slice(0, 12).map(function (f, i) {
        return '<a class="admd-thumb" data-path="' + esc(f.storage_path) + '" data-kind="photo" target="_blank" rel="noopener">' +
          '<img alt="사진 ' + (i + 1) + '"></a>';
      }).join("") +
        (photos.length > 12 ? '<span class="admd-thumbs__more">외 ' + (photos.length - 12) + "장</span>" : "") + "</div>";
    }
    if (others.length) {
      html += '<div class="admd-files">' + others.map(function (f) {
        var label = f.kind === "video" ? "▶ " : "📄 ";
        return '<a class="admd-filelink" data-path="' + esc(f.storage_path) + '" data-kind="' + esc(f.kind) + '" target="_blank" rel="noopener">' +
          label + esc(DEL_KIND[f.kind] || "파일") + " · " + esc(f.orig_name || "이름 없음") + "</a>";
      }).join("") + "</div>";
    }
    return html || '<p class="admd-media__none">올린 파일이 없습니다.</p>';
  }

  function delCard(d) {
    var off = delExpired(d);
    var days = delDays(d.visible_until);
    var name = delDeptName(d.dept_code);
    var when = off
      ? '<span class="admd-st is-off">기간 만료</span>'
      : '<span class="admd-st is-live">공개 중 · ' + esc(stamp(d.visible_until)) + "까지" +
        (days === null ? "" : " (" + esc(delDayLabel(days)) + ")") + "</span>";
    return '<article class="admd-card' + (off ? " is-off" : "") + '" data-del="' + esc(d.id) + '">' +
      '<div class="admd-card__top">' +
        '<span class="admd-card__dept">' + esc(name || d.dept_code) +
          ' <code>' + esc(d.dept_code) + "</code></span>" + when +
        '<time class="admd-card__date">올림 ' + esc(stamp(d.created_at)) + "</time>" +
      "</div>" +
      '<h3 class="admd-card__h">' + esc(d.title || "(제목 없음)") + "</h3>" +
      (d.memo ? '<p class="admd-card__memo">' + esc(d.memo) + "</p>" : "") +
      '<dl class="admd-meta">' +
        (d.order_date ? '<div class="admd-meta__row"><dt>주문일</dt><dd>' + esc(d.order_date) + "</dd></div>" : "") +
        '<div class="admd-meta__row"><dt>파일</dt><dd>' + delChips(d) + "</dd></div>" +
      "</dl>" +
      '<div class="admd-media" hidden>' + delMediaHtml(d) + "</div>" +
      '<p class="admd-media__hint" hidden>관리자 미리보기로 열었습니다. 10분 뒤에는 새로 열어야 합니다.</p>' +
      '<div class="admd-card__acts">' +
        '<button class="btn btn--line" type="button" data-act="del-edit" data-id="' + esc(d.id) + '">수정</button>' +
        (off
          ? '<button class="btn btn--line" type="button" data-act="del-preview" data-id="' + esc(d.id) + '">관리자 미리보기</button>'
          : '<button class="btn btn--line" type="button" data-act="del-view" data-id="' + esc(d.id) + '">파일 보기</button>') +
        (off
          ? ""
          : '<button class="btn btn--line" type="button" data-act="del-hide" data-id="' + esc(d.id) + '">송출 중지</button>') +
        '<button class="btn btn--line" type="button" data-act="del-extend" data-id="' + esc(d.id) + '">기간 연장 +7일</button>' +
        '<button class="btn btn--line btn--danger-line" type="button" data-act="del-del" data-id="' + esc(d.id) + '">삭제</button>' +
      "</div></article>";
  }

  function renderDeliveries() {
    if (!el.delList) return;
    var list = S.deliveries || [];
    if (!list.length) {
      el.delList.innerHTML = '<div class="adm-empty"><b>아직 올린 납품 자료가 없습니다</b>' +
        (Store && Store.isLocal()
          ? "시연 모드에서는 납품 자료를 서버에 올리지 않습니다. 실서버(sanjinimall.com)에서 올려 주세요."
          : "위 <strong>+ 납품 자료 추가</strong>로 첫 자료를 올리면, 그 학과 담당자 화면에 바로 나타납니다.<br>" +
            "학과 담당자에게는 올린 때부터 정한 기간(기본 7일) 동안만 보입니다.") + "</div>";
    } else {
      el.delList.innerHTML = list.map(delCard).join("");
      /* 공개 중인 자료는 카드를 그리자마자 썸네일·링크를 채웁니다. */
      Array.prototype.forEach.call(el.delList.querySelectorAll(".admd-card"), function (card) {
        var id = card.getAttribute("data-del");
        var d = null;
        list.forEach(function (x) { if (x.id === id) d = x; });
        if (!d || delExpired(d)) return;
        var media = card.querySelector(".admd-media");
        if (media) media.hidden = false;
        resolveMedia(card);
      });
    }
    if (el.delCount) {
      var live = list.filter(function (d) { return !delExpired(d); }).length;
      el.delCount.textContent = list.length
        ? "납품 자료 " + list.length + "건 · 공개 중 " + live + "건" + (Store && Store.isLocal() ? " · 시연 모드" : "")
        : "올린 납품 자료가 없습니다";
    }
  }

  /* 서명 주소를 받아 파일을 채웁니다. 실패한 파일은 “열람 시간이 지났어요” 로 남깁니다. */
  function resolveMedia(scope) {
    if (!scope || !Store) return;
    Array.prototype.forEach.call(scope.querySelectorAll("[data-path]"), function (node) {
      if (node.getAttribute("data-loaded") === "1") return;
      node.setAttribute("data-loaded", "1");
      var path = node.getAttribute("data-path");
      var kind = node.getAttribute("data-kind");
      Store.deliverySignedUrl(path, 3600).then(function (url) {
        if (!node.isConnected) return;
        node.setAttribute("href", url);
        node.classList.add("is-on");
        if (kind === "photo") {
          var img = node.querySelector("img");
          if (img) img.src = url;
        }
      }).catch(function () {
        if (!node.isConnected) return;
        node.classList.add("is-x");
        node.removeAttribute("href");
        var img = node.querySelector("img");
        if (img) img.parentNode.removeChild(img);
        node.textContent = "열람 시간이 지났어요. 새로고침해 주세요.";
      });
    });
  }

  function loadDeliveries() {
    if (!Store) return Promise.resolve(false);
    if (el.delCount) el.delCount.textContent = "불러오는 중…";
    return Store.adminDeliveryList().then(function (list) {
      S.deliveries = list || [];
      S.delLoaded = true;
      renderDeliveries();
      return true;
    }).catch(function (e) {
      S.deliveries = [];
      S.delLoaded = true;
      renderDeliveries();
      if (el.delCount) el.delCount.textContent = "납품 자료를 불러오지 못했습니다.";
      if (el.delList) {
        el.delList.innerHTML = '<div class="adm-empty"><b>납품 자료를 불러오지 못했습니다</b>' +
          (e && e.code === "AUTH"
            ? "관리자 인증이 만료되었습니다. 오른쪽 위 <strong>잠그기</strong>를 누르고 다시 열어 주세요."
            : "서버에 연결하지 못했습니다. <strong>새로고침</strong>을 눌러 주세요.") + "</div>";
      }
      return false;
    });
  }

  /* ---------------------------------------------------- 납품 자료 추가 폼 */
  function fillDeptOptions() {
    if (!el.dDept) return;
    var keep = el.dDept.value || "";
    var list = S.list || [];
    if (!list.length) {
      el.dDept.innerHTML = '<option value="">학과를 불러오는 중…</option>';
      return;
    }
    el.dDept.innerHTML = '<option value="">학과를 고르세요</option>' + list.map(function (d) {
      return '<option value="' + esc(d.code) + '">' + esc(d.name.ko || "(이름 없음)") + " (" + esc(d.code) + ")</option>";
    }).join("");
    if (keep) el.dDept.value = keep;
  }

  function delFormError(msg) {
    if (!el.delErr) return;
    el.delErr.textContent = msg;
    el.delErr.hidden = false;
  }
  function delProgress(msg) {
    if (!el.delProg) return;
    if (!msg) { el.delProg.hidden = true; el.delProg.textContent = ""; return; }
    el.delProg.textContent = msg;
    el.delProg.hidden = false;
  }
  /* 저장 버튼 글자 — 추가 모드면 "올리기", 수정 모드면 "수정 저장". */
  function delSaveLabel() { return S.delEdit ? "수정 저장" : "올리기"; }

  /* 폼을 추가용으로 쓸지, 카드의 한 자료를 고치는 데 쓸지 정합니다.
     수정 모드에서는 공개 기간 칸을 숨기고(수정으로는 안 바뀜), 고치는 자료를 폼 위에 밝힙니다. */
  function delFormMode(editing, d) {
    S.delEdit = editing && d && d.id ? d.id : null;
    var isEdit = !!S.delEdit;
    if (el.delFormH) el.delFormH.textContent = isEdit ? "납품 자료 수정" : "납품 자료 올리기";
    if (el.delFormD) {
      el.delFormD.textContent = isEdit
        ? "제목·메모·주문일·학과를 고칩니다. 새로 고른 파일은 기존 파일 뒤에 더해집니다(기존 파일 빼기는 아직 안 됩니다). 공개 기간은 그대로 남습니다."
        : "학과 담당자가 코드·비밀번호로 들어왔을 때만 보입니다. 올린 때부터 정한 기간이 지나면 담당자 화면에서는 자동으로 사라지고, 이 관리자 화면에만 남습니다.";
    }
    if (el.delTarget) {
      if (isEdit) {
        el.delTarget.textContent = "수정 중 · " + (d.title || "(제목 없음)") + " (" + d.dept_code + ")";
        el.delTarget.hidden = false;
      } else {
        el.delTarget.textContent = "";
        el.delTarget.hidden = true;
      }
    }
    if (el.delDaysField) el.delDaysField.hidden = isEdit;
    if (el.delForm) el.delForm.classList.toggle("is-edit", isEdit);
    if (el.dPhotosH) el.dPhotosH.textContent = isEdit ? "사진 (새로 더할 때만 고르기 · 여러 장)" : "사진 (여러 장)";
    if (el.dNotesH) el.dNotesH.textContent = isEdit ? "납품서 (새로 더할 때만 고르기 · 사진 또는 PDF)" : "납품서 (사진 또는 PDF · 여러 개)";
    if (el.dVideosH) el.dVideosH.textContent = isEdit ? "영상 (새로 더할 때만 고르기 · 여러 개)" : "영상 (여러 개)";
    if (el.delSave && !el.delSave.disabled) el.delSave.textContent = delSaveLabel();
  }

  function delBusy(on) {
    if (el.delSave) {
      el.delSave.disabled = !!on;
      el.delSave.textContent = on ? (S.delEdit ? "저장 중…" : "올리는 중…") : delSaveLabel();
      if (on) el.delSave.setAttribute("aria-busy", "true");
      else el.delSave.removeAttribute("aria-busy");
    }
    if (el.delCancel) el.delCancel.disabled = !!on;
    [el.dDept, el.dTitle, el.dMemo, el.dOrderDate, el.dDays, el.dPhotos, el.dNotes, el.dVideos].forEach(function (n) {
      if (n) n.disabled = !!on;
    });
  }

  function delFormOpen() {
    if (!el.delForm) return;
    fillDeptOptions();
    delFormMode(false);
    el.delForm.hidden = false;
    if (el.delErr) el.delErr.hidden = true;
    delProgress(null);
    if (el.delPicked) { el.delPicked.hidden = true; el.delPicked.textContent = ""; }
    if (el.dDept && !el.dDept.value) el.dDept.focus();
    else if (el.dTitle) el.dTitle.focus();
  }

  function delFormClose(clear) {
    if (!el.delForm) return;
    el.delForm.hidden = true;
    delProgress(null);
    if (el.delErr) el.delErr.hidden = true;
    delFormMode(false);
    if (!clear) return;
    [el.dTitle, el.dMemo, el.dOrderDate, el.dPhotos, el.dNotes, el.dVideos].forEach(function (n) {
      if (n) n.value = "";
    });
    if (el.dDays) el.dDays.value = "7";
    if (el.dDept) el.dDept.value = "";
    if (el.delPicked) { el.delPicked.hidden = true; el.delPicked.textContent = ""; }
  }

  /* 카드의 `수정` — 같은 폼을 수정 모드로 열고 그 자료 값을 채웁니다. */
  function delEditStart(id) {
    if (!el.delForm) return;
    var hit = null;
    (S.deliveries || []).forEach(function (d) { if (String(d.id) === String(id)) hit = d; });
    if (!hit) { toast("수정할 자료를 찾지 못했습니다. 새로고침해 주세요.", 2800); return; }
    fillDeptOptions();
    delFormMode(true, hit);
    if (el.dDept) el.dDept.value = hit.dept_code || "";
    if (el.dTitle) el.dTitle.value = hit.title || "";
    if (el.dMemo) el.dMemo.value = hit.memo || "";
    if (el.dOrderDate) el.dOrderDate.value = hit.order_date || "";
    [el.dPhotos, el.dNotes, el.dVideos].forEach(function (n) { if (n) n.value = ""; });
    if (el.delErr) el.delErr.hidden = true;
    if (el.delPicked) { el.delPicked.hidden = true; el.delPicked.textContent = ""; }
    delProgress(null);
    el.delForm.hidden = false;
    if (el.delForm.scrollIntoView) el.delForm.scrollIntoView({ block: "start", behavior: "auto" });
    if (el.dTitle) el.dTitle.focus();
  }

  function filesOf(input) {
    var out = [];
    if (!input || !input.files) return out;
    for (var i = 0; i < input.files.length; i++) out.push(input.files[i]);
    return out;
  }

  /* 고른 파일을 폼 아래에 한 줄로 보여 줍니다 — 올리기 전에 무엇이 들어가는지 확인. */
  function delPicked() {
    if (!el.delPicked) return;
    var photos = filesOf(el.dPhotos), notes = filesOf(el.dNotes), videos = filesOf(el.dVideos);
    var parts = [];
    if (photos.length) parts.push("사진 " + photos.length + "장");
    if (notes.length) parts.push("납품서 " + notes.length + "개");
    if (videos.length) parts.push("영상 " + videos.length + "개");
    if (!parts.length) { el.delPicked.hidden = true; el.delPicked.textContent = ""; return; }
    el.delPicked.textContent = "올릴 파일 · " + parts.join(" · ");
    el.delPicked.hidden = false;
  }

  function delExt(f) {
    var n = String((f && f.name) || "");
    var m = /\.([A-Za-z0-9]{1,6})$/.exec(n);
    if (m) return m[1].toLowerCase();
    var t = String((f && f.type) || "");
    if (t === "image/jpeg") return "jpg";
    if (t === "image/png") return "png";
    if (t === "application/pdf") return "pdf";
    if (t.indexOf("video/") === 0) return "mp4";
    return "bin";
  }
  /* Storage 경로 — 영문·숫자만. 원본 파일명은 orig_name 에만 담니다. */
  function delPath(dept, id, file) {
    var chars = "abcdefghijklmnopqrstuvwxyz0123456789", s = "";
    var arr = new Uint32Array(8);
    if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(arr);
    else for (var k = 0; k < 8; k++) arr[k] = Math.floor(Math.random() * 1e6);
    for (var i = 0; i < 8; i++) s += chars.charAt(arr[i] % chars.length);
    return Store.upperCode(dept) + "/" + id + "/" + s + Date.now().toString(36) + "." + delExt(file);
  }

  /* 파일을 한 개씩 올립니다(큰 영상이 있어 동시에 올리지 않음). 진행 문구도 여기서 넘깁니다. */
  function delUpload(id, dept, groups) {
    var tasks = [];
    groups.forEach(function (g) {
      g.list.forEach(function (file) { tasks.push({ kind: g.kind, file: file }); });
    });
    if (!tasks.length) return Promise.resolve([]);
    var totals = { photo: 0, note: 0, video: 0 }, seen = { photo: 0, note: 0, video: 0 };
    tasks.forEach(function (t) { totals[t.kind]++; });
    var metas = [];
    return tasks.reduce(function (p, t, i) {
      return p.then(function () {
        var path = delPath(dept, id, t.file);
        seen[t.kind]++;
        delProgress((DEL_KIND[t.kind] || "파일") + " " + seen[t.kind] + "/" + totals[t.kind] + " 올리는 중…");
        return Store.adminUploadTicket(path).then(function () {
          return Store.uploadDeliveryFile(path, t.file);
        }).then(function () {
          metas.push({
            kind: t.kind, storage_path: path, orig_name: String(t.file.name || ""),
            mime: String(t.file.type || ""), size: t.file.size || 0, sort: i
          });
        });
      });
    }, Promise.resolve()).then(function () { return metas; });
  }

  function delSave() {
    if (!Store || !el.dDept) return;
    if (S.delEdit) return delSaveEdit();
    var dept = (el.dDept.value || "").trim();
    var title = (el.dTitle && el.dTitle.value || "").trim();
    var memo = (el.dMemo && el.dMemo.value || "").trim();
    var orderDate = (el.dOrderDate && el.dOrderDate.value || "").trim();
    var days = intVal(el.dDays && el.dDays.value) || 7;
    if (days < 1) days = 1;
    if (days > 365) days = 365;
    if (!dept) { delFormError("학과를 골라 주세요."); return; }
    if (!title) { delFormError("제목을 적어 주세요."); if (el.dTitle) el.dTitle.focus(); return; }

    var photos = filesOf(el.dPhotos), notes = filesOf(el.dNotes), videos = filesOf(el.dVideos);
    var all = photos.concat(notes, videos);
    for (var i = 0; i < all.length; i++) {
      if ((all[i].size || 0) > DEL_MAX) {
        delFormError("‘" + (all[i].name || "파일") + "’이 100MB를 넘어 올릴 수 없습니다. 파일을 줄여 주세요.");
        return;
      }
    }

    if (el.delErr) el.delErr.hidden = true;
    delBusy(true);
    delProgress("자료를 만드는 중…");
    var made = null;
    var filesSaved = false;

    Store.adminDeliverySave({
      dept_code: dept, title: title, memo: memo, order_date: orderDate, visible_days: days
    }).then(function (d) {
      made = d;
      if (!made || !made.id) {
        var e = new Error("자료 번호를 받지 못했습니다.");
        e.code = "SAVE";
        throw e;
      }
      return delUpload(made.id, dept, [
        { kind: "photo", list: photos },
        { kind: "note", list: notes },
        { kind: "video", list: videos }
      ]);
    }).then(function (metas) {
      if (!metas.length) { filesSaved = true; return made; }
      delProgress("파일 목록을 저장하는 중…");
      return Store.adminDeliverySave({ id: made.id, files: metas }).then(function () {
        filesSaved = true;
        return made;
      });
    }).then(function () {
      delBusy(false);
      delProgress(null);
      delFormClose(true);
      toast("납품 자료를 올렸어요.", 2600);
      return loadDeliveries();
    }).catch(function (e) {
      delBusy(false);
      delProgress(null);
      var msg = e && e.code === "AUTH"
        ? "관리자 인증이 만료되었습니다. 잠갔다가 다시 열어 주세요."
        : (e && e.code === "NETWORK"
          ? "올리는 중에 연결이 끊겼습니다. 인터넷 연결을 확인하고 다시 시도해 주세요."
          : (e && e.code === "UPLOAD" ? "파일을 올리지 못했습니다(서버가 거절했습니다). 다시 시도해 주세요."
            : "납품 자료를 저장하지 못했습니다. 다시 시도해 주세요."));
      /* 자료만 만들어지고 파일이 비었으면 지워 둡니다 — 다시 올릴 때 겹치지 않게. */
      if (made && made.id && !filesSaved) {
        Store.adminDeliveryDelete(made.id).catch(function () {});
        msg += " (만들어지던 자료는 지웠습니다.)";
      }
      delFormError(msg);
    });
  }

  /* 수정 저장 — 제목·메모·주문일·학과. 새로 고른 파일이 있으면 기존 파일 뒤에 더해서 한 번에 저장합니다.
     실패해도 자료를 지우지 않습니다(추가 모드의 롤백은 여기서 타지 않음). */
  function delSaveEdit() {
    var id = S.delEdit;
    var hit = null;
    (S.deliveries || []).forEach(function (d) { if (String(d.id) === String(id)) hit = d; });
    if (!hit) { delFormError("수정할 자료를 찾지 못했습니다. 폼을 닫고 새로고침해 주세요."); return; }
    var dept = (el.dDept.value || "").trim();
    var title = (el.dTitle && el.dTitle.value || "").trim();
    var memo = (el.dMemo && el.dMemo.value || "").trim();
    var orderDate = (el.dOrderDate && el.dOrderDate.value || "").trim();
    if (!dept) { delFormError("학과를 골라 주세요."); return; }
    if (!title) { delFormError("제목을 적어 주세요."); if (el.dTitle) el.dTitle.focus(); return; }

    var photos = filesOf(el.dPhotos), notes = filesOf(el.dNotes), videos = filesOf(el.dVideos);
    var all = photos.concat(notes, videos);
    for (var i = 0; i < all.length; i++) {
      if ((all[i].size || 0) > DEL_MAX) {
        delFormError("‘" + (all[i].name || "파일") + "’이 100MB를 넘어 올릴 수 없습니다. 파일을 줄여 주세요.");
        return;
      }
    }
    /* 지금 달린 파일 — 서버에 그대로 넘겨 목록이 유지되게 합니다. */
    var old = (hit.files || []).map(function (f, k) {
      return { kind: f.kind, storage_path: f.storage_path, orig_name: f.orig_name, mime: f.mime, size: f.size, sort: k };
    });

    if (el.delErr) el.delErr.hidden = true;
    delBusy(true);
    delProgress("수정 내용을 저장하는 중…");

    (all.length
      ? delUpload(hit.id, dept, [
          { kind: "photo", list: photos },
          { kind: "note", list: notes },
          { kind: "video", list: videos }
        ]).then(function (metas) {
          metas.forEach(function (m, j) { m.sort = old.length + j; });
          delProgress("수정 내용을 저장하는 중…");
          return Store.adminDeliverySave({
            id: hit.id, dept_code: dept, title: title, memo: memo, order_date: orderDate,
            files: old.concat(metas)
          });
        })
      : Store.adminDeliverySave({
          id: hit.id, dept_code: dept, title: title, memo: memo, order_date: orderDate
        })
    ).then(function () {
      delBusy(false);
      delProgress(null);
      delFormClose(true);
      toast("납품 자료를 수정했어요.", 2600);
      return loadDeliveries();
    }).catch(function (e) {
      delBusy(false);
      delProgress(null);
      delFormError(e && e.code === "AUTH"
        ? "관리자 인증이 만료되었습니다. 잠갔다가 다시 열어 주세요."
        : (e && e.code === "NETWORK"
          ? "저장하는 중에 연결이 끊겼습니다. 인터넷 연결을 확인하고 다시 시도해 주세요."
          : (e && e.code === "UPLOAD" ? "파일을 올리지 못했습니다(서버가 거절했습니다). 다시 시도해 주세요."
            : "수정 내용을 저장하지 못했습니다. 다시 시도해 주세요.")));
    });
  }

  function delExtend(id) {
    return Store.adminDeliveryExtend(id, 7).then(function () {
      toast("공개 기간을 7일 늘렸습니다.", 2400);
      return loadDeliveries();
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "기간을 늘리지 못했습니다.", 2800);
    });
  }

  /* 송출 중지 — 지금 바로 담당자 화면에서 내립니다. 파일은 지우지 않으므로 '기간 연장 +7일'로 되살릴 수 있습니다. */
  function delHide(id) {
    var hit = null;
    S.deliveries.forEach(function (d) { if (d.id === id) hit = d; });
    var label = hit ? ((hit.title || "납품 자료") + " (" + hit.dept_code + ")") : "이 납품 자료";
    if (!window.confirm("‘" + label + "’의 송출을 지금 멈출까요?\n담당자 화면에서 바로 내립니다. 파일은 지워지지 않고, 다시 보내려면 '기간 연장 +7일'을 누르면 됩니다.")) return;
    Store.adminDeliveryHide(id).then(function () {
      toast("송출을 멈췄습니다. 담당자 화면에서 내렸어요.", 2600);
      return loadDeliveries();
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "송출을 중지하지 못했습니다.", 2800);
    });
  }

  function delDelete(id) {
    var hit = null;
    S.deliveries.forEach(function (d) { if (d.id === id) hit = d; });
    var label = hit ? ((hit.title || "납품 자료") + " (" + hit.dept_code + ")") : "이 납품 자료";
    if (!window.confirm("‘" + label + "’를 지울까요?\n지운 자료는 담당자 화면에서도 바로 사라지고 되살릴 수 없습니다.")) return;
    Store.adminDeliveryDelete(id).then(function () {
      S.deliveries = S.deliveries.filter(function (d) { return d.id !== id; });
      renderDeliveries();
      toast("납품 자료를 삭제했습니다.", 2200);
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "삭제하지 못했습니다.", 2800);
    });
  }

  /* 기간이 지난 자료: 10분짜리 관리자 열람 허가를 받고 그때만 서명 주소를 받습니다. */
  function delPreview(id, btn) {
    if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
    Store.adminDeliveryPreview(id).then(function () {
      var card = el.delList && el.delList.querySelector('[data-del="' + id + '"]');
      if (card) {
        var media = card.querySelector(".admd-media");
        if (media) media.hidden = false;
        var hint = card.querySelector(".admd-media__hint");
        if (hint) hint.hidden = false;
        resolveMedia(card);
      }
      toast("10분 동안만 열람할 수 있습니다.", 2800);
    }).catch(function (e) {
      toast(e && e.code === "AUTH" ? "관리자 인증이 만료되었습니다. 다시 열어 주세요." : "미리보기를 열지 못했습니다.", 2800);
    }).then(function () {
      if (btn) { btn.disabled = false; btn.removeAttribute("aria-busy"); }
    });
  }

  /* 공개 중인 자료의 파일 보기 — 카드 안의 파일 영역을 펼칩니다. */
  function delView(id) {
    var card = el.delList && el.delList.querySelector('[data-del="' + id + '"]');
    if (!card) return;
    var media = card.querySelector(".admd-media");
    if (!media) return;
    media.hidden = !media.hidden;
    if (!media.hidden) resolveMedia(card);
  }

  /* ------------------------------------------------------------- 편집기 */
  function openDept(dept, isNew) {
    S.orig = isNew ? null : clone(dept);
    S.draft = clone(dept);
    S.isNew = !!isNew;
    renderList();
    renderEditor();
  }

  function selectCode(code) {
    if (code === (S.orig && S.orig.code)) return;
    if (!confirmLeave()) return;
    var found = null;
    S.list.forEach(function (d) { if (d.code === code) found = d; });
    if (found) openDept(found, false);
  }

  function addDept() {
    if (!confirmLeave()) return;
    var d = Store.emptyDept();
    d.name.ko = "";
    openDept(d, true);
    var f = $("fNameKo");
    if (f) f.focus();
  }

  function editorHTML(d) {
    var title = S.isNew ? "새 학과" : (d.name.ko || "(이름 없음)");
    var body = "";

    /* 기본 정보 ---------------------------------------------------------- */
    body +=
      '<section class="adm-sec">' +
        '<div class="adm-sec__head"><h3 class="adm-sec__t">기본 정보</h3>' +
          '<p class="adm-sec__d">학과 코드와 비밀번호가 담당자의 인증 정보입니다. 담당자 연락처도 여기서 관리합니다.</p></div>' +
        '<div class="adm-grid" id="admGridBasic">' +

          '<div class="adm-field"><label class="adm-field__label" for="fNameKo">학과명 (한글)</label>' +
            '<input id="fNameKo" class="adm-in" data-bind="name.ko" value="' + esc(d.name.ko) + '" placeholder="예) 기술창업대학원" autocomplete="off" aria-describedby="warnName">' +
            '<p class="adm-field__warn" id="warnName" hidden></p></div>' +

          '<div class="adm-field"><label class="adm-field__label" for="fNameEn">학과명 (영문)</label>' +
            '<input id="fNameEn" class="adm-in" data-bind="name.en" value="' + esc(d.name.en) + '" placeholder="예) Graduate School" autocomplete="off">' +
            '<span class="adm-field__hint">영문 화면(EN)에 쓰입니다. 비우면 한글 이름이 나옵니다.</span></div>' +

          '<div class="adm-field"><label class="adm-field__label" for="fCode">학과 코드</label>' +
            '<input id="fCode" class="adm-in adm-in--code" data-bind="code" value="' + esc(d.code) + '" placeholder="예) GTECH-01" autocomplete="off" spellcheck="false" aria-describedby="warnCode">' +
            '<p class="adm-field__warn" id="warnCode" hidden></p>' +
            '<span class="adm-field__hint">영문·숫자·- 로 4자 이상. 담당자가 이 코드로 인증합니다.</span></div>' +

          '<div class="adm-field"><label class="adm-field__label" for="fPw">비밀번호</label>' +
            '<div class="adm-withbtn"><input id="fPw" class="adm-in adm-in--pw" data-bind="pw" value="' + esc(d.pw) + '" autocomplete="off" spellcheck="false" aria-describedby="warnPw">' +
            '<button class="btn btn--line" type="button" data-act="genpw">새로 발급</button></div>' +
            '<p class="adm-field__warn" id="warnPw" hidden></p>' +
            '<span class="adm-field__hint">담당자에게 그대로 알려 주는 비밀번호입니다.</span></div>' +

          '<p class="adm-sub">담당자 정보</p>' +

          '<div class="adm-field"><label class="adm-field__label" for="fContactName">담당자명</label>' +
            '<input id="fContactName" class="adm-in" data-bind="contact.name" value="' + esc(d.contact.name) + '" placeholder="예) 이경선" autocomplete="off"></div>' +

          '<div class="adm-field"><label class="adm-field__label" for="fContactPhone">연락처</label>' +
            '<input id="fContactPhone" class="adm-in" type="tel" data-bind="contact.phone" value="' + esc(d.contact.phone) + '" placeholder="예) 051-510-1421" autocomplete="off"></div>' +

          '<div class="adm-field adm-field--wide"><label class="adm-field__label" for="fContactEmail">이메일 주소</label>' +
            '<input id="fContactEmail" class="adm-in" type="email" data-bind="contact.email" value="' + esc(d.contact.email) + '" placeholder="예) name@pusan.ac.kr" autocomplete="off" spellcheck="false">' +
            '<span class="adm-field__hint">학과 담당자에게 연락할 때 쓰는 정보입니다. 담당자 화면에는 나오지 않습니다.</span></div>' +

          '<div class="adm-field adm-field--wide"><span class="adm-field__label">사용 항목</span>' +
            '<div class="adm-feats">' +
              featOption("unimoney", d, "유니머니(선결제)", "담당자 화면에 선결제 한도와 차감 내역을 표시합니다.") +
              featOption("gown", d, "학위복", "담당자 화면에 학위복 보유 수량과 대여 가능 상태를 표시합니다.") +
            "</div>" +
            '<p class="adm-feat__warn" id="warnFeat" role="alert" hidden>⚠️ 최소 1개 이상의 사용 항목을 선택해 주세요.</p>' +
            '<span class="adm-field__hint">켜 둔 항목만 담당자 화면에 나옵니다. 나중에 관리할 항목이 늘어도 체크만 하면 됩니다.</span></div>' +

        "</div>" +
      "</section>";

    /* 담당자 안내 -------------------------------------------------------- */
    body +=
      '<section class="adm-sec">' +
        '<div class="adm-sec__head"><h3 class="adm-sec__t">담당자에게 보낼 안내</h3>' +
          '<p class="adm-sec__d">복사해서 문자·카톡으로 그대로 보내시면 됩니다.</p></div>' +
        '<div class="adm-copy">' +
          '<div class="adm-copy__row"><span class="adm-copy__k">학과 코드</span>' +
            '<b class="adm-copy__v" id="cpCode">' + esc(d.code || "—") + "</b>" +
            '<button class="btn btn--line" type="button" data-act="copy" data-copy="code" style="padding:5px 10px;font-size:11.5px">복사</button></div>' +
          '<div class="adm-copy__row"><span class="adm-copy__k">비밀번호</span>' +
            '<b class="adm-copy__v" id="cpPw">' + esc(d.pw || "—") + "</b>" +
            '<button class="btn btn--line" type="button" data-act="copy" data-copy="pw" style="padding:5px 10px;font-size:11.5px">복사</button></div>' +
          '<label class="adm-sr" for="cpMsg">담당자에게 보낼 안내 문구</label>' +
          '<textarea class="adm-copy__msg" id="cpMsg" readonly></textarea>' +
        "</div>" +
        '<div class="adm-sec__right" style="margin-top:9px">' +
          '<button class="btn btn--primary" type="button" data-act="copy" data-copy="msg">안내 문구 전체 복사</button></div>' +
      "</section>";

    /* 유니머니 ------------------------------------------------------------ */
    if (d.features.unimoney) {
      body +=
        '<section class="adm-sec" data-panel="um">' +
          '<div class="adm-sec__head"><h3 class="adm-sec__t">유니머니 (선결제)</h3>' +
            '<p class="adm-sec__d">부여 한도에서 출고·차감을 빼서 잔여가 계산됩니다.</p></div>' +
          '<div class="adm-money">' +
            '<div class="adm-money__sum">' +
              '<span class="adm-money__cap">잔여 유니머니</span>' +
              '<div><b class="adm-money__num" id="mRemain">0</b><span class="adm-money__unit">유니머니</span></div>' +
              '<div class="adm-bar"><i id="mBar"></i></div>' +
              '<div class="adm-money__stats">' +
                "<div>부여 <b id=\"mGranted\">0</b></div>" +
                "<div>차감 <b id=\"mUsed\">0</b></div>" +
                "<div>잔여 <b id=\"mRemain2\">0</b></div>" +
              "</div>" +
            "</div>" +
            "<div>" +
              '<div class="adm-field" style="max-width:230px"><label class="adm-field__label" for="fGranted">부여 한도 (선결제 금액)</label>' +
                '<input id="fGranted" class="adm-in adm-in--num" type="text" inputmode="numeric" autocomplete="off" data-money data-bind="granted" value="' + esc(money(d.granted)) + '"></div>' +
              '<div class="adm-tablewrap" style="margin-top:12px">' +
                '<table class="adm-table"><thead><tr><th>일자</th><th>출고 품목</th>' +
                  '<th class="is-num">차감</th><th class="is-mid">확인</th><th></th></tr></thead>' +
                  '<tbody id="mRows">' + rowsHTML(d) + "</tbody></table>" +
              "</div>" +
              '<div class="adm-rowadd">' +
                '<input id="addDate" class="adm-in" placeholder="' + today() + '" aria-label="일자">' +
                '<input id="addItem" class="adm-in" placeholder="품목명 (예) 박사 학위복 5벌" aria-label="출고 품목">' +
                '<input id="addAmt" class="adm-in adm-in--num" type="text" inputmode="numeric" autocomplete="off" data-money placeholder="차감" aria-label="차감액">' +
                '<label><input type="checkbox" id="addOk" checked> 확인</label>' +
                '<button class="btn btn--line" type="button" data-act="addrow">추가</button>' +
              "</div>" +
              '<p class="adm-note">담당자 확인 전이면 ‘확인’을 풀어 두세요. 담당자 화면에는 <b>확인 대기</b>로 표시됩니다.</p>' +
            "</div>" +
          "</div>" +
        "</section>";
    }

    /* 학위복 -------------------------------------------------------------- */
    if (d.features.gown) {
      var acc = accOf(d);
      body +=
        '<section class="adm-sec" data-panel="gown">' +
          '<div class="adm-sec__head"><h3 class="adm-sec__t">학위복 보유 수량</h3>' +
            '<p class="adm-sec__d">사이즈별 현재 보유 수량을 넣으면 상태(대여 가능 · 대여불가)가 바로 바뀝니다.</p></div>' +
          '<div class="adm-tablewrap"><table class="adm-table adm-table--gown"><thead><tr>' +
            "<th>사이즈</th><th class=\"is-num\">보유 수량</th><th>상태</th></tr></thead><tbody>" +
            gownsHTML(d) +
          "</tbody></table></div>" +
          '<div class="adm-gownacc">' +
            '<p class="adm-gownacc__t">석사 후드 · 모자</p>' +
            '<div class="adm-gownacc__grid">' +
              accField("fAccHoodOrange", "후드 (공학 주황)", "accessories.hood_orange", acc.hood_orange) +
              accField("fAccHoodYellow", "후드 (자연 노랑)", "accessories.hood_yellow", acc.hood_yellow) +
              accField("fAccCap", "모자 (학사모)", "accessories.cap", acc.cap, "adm-gownacc__field--cap") +
            "</div>" +
            '<p class="adm-gownacc__d">석사 학위복은 전공별 후드 색상(주황/노랑)과 모자를 함께 관리합니다.</p>' +
          "</div>" +
          '<p class="adm-note">담당자 화면에는 사이즈별 <b>보유 수량</b>과 <b>대여 가능 · 대여불가</b>만 나옵니다. 보유가 0이면 <b>대여불가</b>로 표시됩니다.</p>' +
        "</section>";
    }

    /* 회계담당자 · 메모 — 사용 항목 패널을 모두 지난 제일 끝 --------------- */
    body +=
      '<section class="adm-sec" data-panel="acct">' +
        '<div class="adm-sec__head"><h3 class="adm-sec__t">회계담당자 정보</h3>' +
          '<p class="adm-sec__d">정산·세금계산서를 맞출 담당자입니다. 메모는 관리자만 봅니다.</p></div>' +
        '<div class="adm-grid">' +

          '<div class="adm-field"><label class="adm-field__label" for="fAcctName">회계담당자명</label>' +
            '<input id="fAcctName" class="adm-in" data-bind="acct.name" value="' + esc(d.acct.name) + '" placeholder="예) 박미숙" autocomplete="off"></div>' +

          '<div class="adm-field"><label class="adm-field__label" for="fAcctPhone">연락처</label>' +
            '<input id="fAcctPhone" class="adm-in" type="tel" data-bind="acct.phone" value="' + esc(d.acct.phone) + '" placeholder="예) 051-510-1461" autocomplete="off"></div>' +

          '<div class="adm-field adm-field--wide"><label class="adm-field__label" for="fAcctEmail">이메일 주소</label>' +
            '<input id="fAcctEmail" class="adm-in" type="email" data-bind="acct.email" value="' + esc(d.acct.email) + '" placeholder="예) name@pusan.ac.kr" autocomplete="off" spellcheck="false">' +
            '<span class="adm-field__hint">세금계산서·정산 서류를 주고받는 곳입니다.</span></div>' +

          '<div class="adm-field adm-field--wide"><label class="adm-field__label" for="fMemo">메모 / 비고</label>' +
            '<textarea id="fMemo" class="adm-in adm-in--area" data-bind="memo" rows="3" placeholder="예) 부재중 / 학위복 케어서비스 안내 / 연락완료 (8/7)">' + esc(d.memo) + "</textarea>" +
            '<span class="adm-field__hint">통화 기록·요청 사항처럼 다음에 참고할 내용을 적어 둡니다. 담당자 화면에는 나오지 않습니다.</span></div>' +

        "</div>" +
      "</section>";

    return '<article class="adm-doc" data-code="' + esc(d.code) + '">' +
      '<header class="adm-doc__head">' +
        "<div>" +
          '<h2 class="adm-doc__title" id="admDocTitle">' + esc(title) + "</h2>" +
          '<div class="adm-doc__tags">' +
            '<span class="adm-tag adm-tag--code">' + esc(d.code || "코드 없음") + "</span>" +
            featTags(d) +
            '<span class="adm-dirty" id="admDirty" hidden>저장 안 됨</span>' +
          "</div>" +
        "</div>" +
        '<div class="adm-doc__acts">' +
          (S.isNew ? "" : '<button class="btn btn--danger-line" type="button" data-act="deldept">학과 삭제</button>') +
          '<button class="btn btn--line" type="button" data-act="revert">되돌리기</button>' +
          '<button class="btn btn--primary" type="button" data-act="save">저장</button>' +
        "</div>" +
      "</header>" + body + "</article>";
  }

  /* 사용 항목 체크박스 한 칸 — 켜면 아래 입력 패널과 배지가 함께 따라옵니다. */
  function featOption(key, d, title, desc) {
    var on = !!(d.features && d.features[key]);
    return '<label class="adm-feat' + (on ? " is-on" : "") + '">' +
      '<input type="checkbox" data-feat="' + key + '"' + (on ? " checked" : "") + ">" +
      "<span><span class=\"adm-feat__t\">" + esc(title) + "</span>" +
      '<span class="adm-feat__d">' + esc(desc) + "</span></span></label>";
  }

  function rowsHTML(d) {
    if (!d.rows.length) {
      return '<tr><td colspan="5" style="color:var(--muted-2);padding:10px 6px">아직 차감 내역이 없습니다.</td></tr>';
    }
    return d.rows.map(function (r, i) {
      return "<tr>" +
        '<td style="width:110px"><input class="adm-in" data-bind="rows.' + i + '.d" value="' + esc(r.d) + '" aria-label="일자"></td>' +
        '<td><input class="adm-in" data-bind="rows.' + i + '.ko" value="' + esc(r.ko) + '" aria-label="출고 품목"></td>' +
        '<td class="is-num" style="width:96px"><input class="adm-in adm-in--num" type="text" inputmode="numeric" autocomplete="off" data-money data-bind="rows.' + i + '.amt" value="' + esc(money(r.amt)) + '" aria-label="차감액"></td>' +
        '<td class="is-mid" style="width:56px"><input type="checkbox" data-bind="rows.' + i + '.ok"' + (r.ok ? " checked" : "") + ' aria-label="확인"></td>' +
        '<td class="is-num" style="width:56px"><button class="adm-table__del" type="button" data-act="delrow" data-i="' + i + '">삭제</button></td>' +
        "</tr>";
    }).join("");
  }

  /* 석사 후드·모자 입력칸 한 칸 — 학위복 표 아래에 나란히 놓입니다. */
  function accField(id, label, bind, value, mod) {
    return '<div class="adm-field adm-gownacc__field' + (mod ? " " + mod : "") + '">' +
      '<label class="adm-field__label" for="' + id + '">' + esc(label) + "</label>" +
      '<input id="' + id + '" class="adm-in adm-in--num" type="number" min="0" inputmode="numeric" data-bind="' + bind + '" value="' + esc(intVal(value)) + '">' +
      "</div>";
  }

  function gownsHTML(d) {
    return d.gowns.map(function (g) {
      var rows = g.sizes.map(function (s) {
        return "<tr>" +
          '<td style="width:64px"><b>' + esc(SIZE_LABEL[s.size] || s.size) + "</b></td>" +
          '<td class="is-num" style="width:96px"><input class="adm-in adm-in--num" type="number" min="0" inputmode="numeric" data-bind="gowns.' + g.kind + "." + s.size + '.have" value="' + esc(s.have) + '" aria-label="' + esc((KIND_LABEL[g.kind] || g.kind) + " " + s.size + " 보유 수량") + '"></td>' +
          '<td data-state="' + g.kind + ":" + s.size + '">' + gownStateTag(s) + "</td>" +
          "</tr>";
      }).join("");

      return '<tr class="adm-gowngroup"><td colspan="3">' +
        '<span class="adm-gowngroup__t">' + esc(KIND_LABEL[g.kind] || g.kind) + "</span>" +
        '<span class="adm-gowngroup__sum" data-sum="' + g.kind + '">보유 ' + gownTotal(g) + "벌</span>" +
        "</td></tr>" + rows;
    }).join("");
  }

  /* 학위복 상태는 보유 수량만으로 정합니다 — 1벌 이상 대여 가능, 0이면 대여불가. */
  function gownStateTag(s) {
    var on = Store.gownAvailable(s);
    return '<span class="adm-st ' + (on ? "is-ok" : "is-out") + '">' +
      (on ? "대여 가능" : "대여불가") + "</span>";
  }

  function gownTotal(g) {
    return (g.sizes || []).reduce(function (n, s) { return n + intVal(s.have); }, 0);
  }

  function renderEditor() {
    if (!el.edit || !S.draft) return;
    el.edit.innerHTML = editorHTML(S.draft);
    recalc();
  }

  /* --------------------------------------------------- 값 넣기 · 다시 계산 */
  function setPath(draft, path, value) {
    var parts = path.split(".");

    /* 학위복은 종류(phd/ms/bs)와 사이즈로 찾아 들어간다 — 배열이라 키로 바로 넣을 수 없다. */
    if (parts[0] === "gowns" && parts.length >= 4) {
      var g = null;
      draft.gowns.forEach(function (x) { if (x.kind === parts[1]) g = x; });
      if (!g) return;
      var s = null;
      g.sizes.forEach(function (x) { if (x.size === parts[2]) s = x; });
      if (s) s[parts[3]] = value;
      return;
    }

    var node = draft;
    for (var i = 0; i < parts.length - 1; i++) {
      var key = parts[i];
      if (node[key] === undefined) node[key] = /^\d+$/.test(parts[i + 1]) ? [] : {};
      node = node[key];
    }
    node[parts[parts.length - 1]] = value;
  }

  function onInput(e) {
    var t = e.target;
    if (!t || !t.getAttribute) return;
    if (!S.draft) return;

    /* 사용 항목 체크 — 값이 바뀌면 입력 패널·배지를 다시 그린다 */
    if (t.type === "checkbox" && t.hasAttribute("data-feat")) {
      var fk = t.getAttribute("data-feat");
      if (!S.draft.features) S.draft.features = {};
      if (!!S.draft.features[fk] === t.checked) return;   /* input·change 두 번 와도 한 번만 */
      S.draft.features[fk] = t.checked;
      renderEditor();
      return;
    }

    var path = t.getAttribute("data-bind");
    if (!path) return;

    var v = t.value;
    if (t.type === "checkbox") v = t.checked;
    else if (t.getAttribute("data-money") !== null) v = intVal(digits(t.value));
    else if (t.type === "number") v = intVal(v);
    if (path === "code") v = Store.upperCode(v);

    setPath(S.draft, path, v);

    recalc();
    if (path === "code") {
      t.value = S.draft.code;              /* 소문자로 입력해도 대문자로 보이게 */
      var tag = document.querySelector(".adm-tag--code");
      if (tag) tag.textContent = S.draft.code || "코드 없음";
    }
    if (path === "name.ko") {
      var h = $("admDocTitle");
      if (h) h.textContent = S.draft.name.ko || (S.isNew ? "새 학과" : "(이름 없음)");
    }
  }

  function messageText(d) {
    var perm = d.features.unimoney && d.features.gown
      ? "유니머니(선결제) 잔여 한도와 학위복 보유현황"
      : d.features.unimoney
        ? "유니머니(선결제) 잔여 한도와 사용 내역"
        : d.features.gown
          ? "학위복 보유현황"
          : "안내할 사용 항목";
    var host = location.hostname || "";
    var base = /sanjinimall\.com$/.test(host) ? location.origin : "https://sanjinimall.com";
    return "[유니브굿즈 산지니몰] 학과 담당자 인증 정보\n\n" +
      "· 학과: " + (d.name.ko || "") + "\n" +
      "· 학과 코드: " + (d.code || "") + "\n" +
      "· 비밀번호: " + (d.pw || "") + "\n\n" +
      base + "/#unimoney 에서 위 코드와 비밀번호를 넣으시면 " + perm + "을 확인하실 수 있습니다.\n" +
      "문의: 1688-0147";
  }

  /* 입력칸 바로 아래 실시간 경고 — 값이 겹칠 때만 보입니다. */
  function setWarn(fieldId, warnId, text, soft) {
    var f = $(fieldId), w = $(warnId);
    if (w) {
      w.textContent = text || "";
      w.hidden = !text;
      w.classList.toggle("is-soft", !!text && !!soft);
    }
    if (f) f.classList.toggle("is-warn", !!text);
  }

  function refreshWarn() {
    var d = S.draft;
    if (!d) return;
    var c = dupCode(d.code);
    var n = dupName(d.name.ko);
    var p = dupPw(d.pw);
    setWarn("fCode", "warnCode",
      c ? "⚠️ 이미 사용 중인 학과 코드입니다 (" + deptLabel(c) + ")" : "", false);
    setWarn("fNameKo", "warnName",
      n ? "⚠️ 같은 이름의 학과가 이미 있습니다. 기존 학과를 수정하려면 왼쪽 목록에서 선택하세요." : "", false);
    setWarn("fPw", "warnPw",
      p ? "⚠️ 다른 학과(" + deptLabel(p) + ")와 비밀번호가 같습니다." : "", true);
  }

  function recalc() {
    var d = S.draft;
    if (!d) return;

    /* 사용 항목이 하나도 없으면 체크박스 아래에 안내 (저장도 막습니다) */
    var fw = $("warnFeat");
    if (fw) fw.hidden = featKeys(d).length > 0;

    var used = Store.usedAmount(d);
    var remain = Store.remaining(d);
    var setText = function (id, v) { var n = $(id); if (n) n.textContent = v; };
    setText("mGranted", money(d.granted));
    setText("mUsed", money(used));
    setText("mRemain", money(remain));
    setText("mRemain2", money(remain));
    var bar = $("mBar");
    if (bar) bar.style.width = (d.granted > 0 ? Math.min(100, Math.round((remain / d.granted) * 100)) : 0) + "%";

    /* 학위복 상태·합계 — 입력한 보유 수량만으로 다시 그립니다 */
    d.gowns.forEach(function (g) {
      g.sizes.forEach(function (s) {
        var st = document.querySelector('[data-state="' + g.kind + ":" + s.size + '"]');
        if (st) st.innerHTML = gownStateTag(s);
      });
      var sum = document.querySelector('[data-sum="' + g.kind + '"]');
      if (sum) sum.textContent = "보유 " + gownTotal(g) + "벌";
    });

    /* 안내 문구 */
    setText("cpCode", d.code || "—");
    setText("cpPw", d.pw || "—");
    var msg = $("cpMsg");
    if (msg) msg.value = messageText(d);

    /* 저장 상태 */
    var dirty = $("admDirty");
    if (dirty) dirty.hidden = !isDirty();

    /* 중복 경고 */
    refreshWarn();
  }

  /* ----------------------------------------------------------- 저장·삭제 */
  function validate(d) {
    if (!featKeys(d).length) {
      return { field: null, msg: "최소 1개 이상의 사용 항목을 선택해 주세요." };
    }
    if (!d.name.ko.trim()) return { field: "fNameKo", msg: "학과명을 입력해 주세요." };
    if (!/^[A-Z0-9][A-Z0-9_-]{3,23}$/.test(d.code)) {
      return { field: "fCode", msg: "학과 코드는 영문·숫자·- 로 4~24자로 입력해 주세요. 예) GTECH-01" };
    }
    var dup = dupCode(d.code);
    if (dup) return { field: "fCode", msg: "이미 쓰고 있는 코드입니다: " + dup.code + " (" + deptLabel(dup) + ")" };
    if (String(d.pw).length < 4) return { field: "fPw", msg: "비밀번호를 4자 이상으로 정해 주세요." };
    return null;
  }

  /* 학위복은 보유 수량만 다룹니다. `rent` 는 화면에서 쓰지 않지만
     서버(admin_save) 계약을 그대로 두기 위해 늘 0으로 보냅니다. */
  function payloadOf(d) {
    var out = clone(d);
    (out.gowns || []).forEach(function (g) {
      (g.sizes || []).forEach(function (s) { s.rent = 0; });
    });
    /* 후드·모자도 화면의 숫자를 그대로 서버 계약 모양으로 보냅니다. */
    out.accessories = accOf(d);
    return out;
  }

  function save() {
    var d = S.draft;
    if (!d) return;
    var bad = validate(d);
    if (bad) {
      toast(bad.msg, 3200);
      var f = bad.field ? $(bad.field) : null;
      if (f) { f.focus(); f.select && f.select(); }
      return;
    }

    var origCode = S.orig ? S.orig.code : null;

    /* 학과명이 다른 학과와 같으면 — 같은 학과를 하나 더 만드는 실수를 한 번 더 확인
       (이름을 손대지 않은 기존 학과는 이미 있던 중복이므로 묻지 않습니다.) */
    var sameName = dupName(d.name.ko);
    var nameChanged = !S.orig || nameKey(S.orig.name.ko) !== nameKey(d.name.ko);
    if (sameName && nameChanged) {
      if (!window.confirm("같은 이름의 학과가 이미 있습니다: " + deptLabel(sameName) + " (" + sameName.code + ")\n" +
        "이대로 저장하면 이름이 같은 학과가 두 개가 됩니다.\n" +
        "기존 학과를 고치려면 왼쪽 목록에서 그 학과를 선택해 주세요.\n\n그래도 저장할까요?")) {
        var nf = $("fNameKo");
        if (nf) { nf.focus(); nf.select && nf.select(); }
        return;
      }
    }

    /* 학과 코드를 바꾸면 옛 코드는 지워집니다 — 담당자 인증 정보가 바뀌므로 한 번 확인 */
    if (origCode && origCode !== d.code) {
      if (!window.confirm("학과 코드를 기존 코드(" + origCode + ")에서 새 코드(" + d.code + ")로 변경할까요?\n" +
        "기존 코드(" + origCode + ")는 더 이상 사용할 수 없게 지웁니다.")) {
        var cf = $("fCode");
        if (cf) { cf.focus(); cf.select && cf.select(); }
        return;
      }
    }

    var btn = document.querySelector('[data-act="save"]');
    if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
    var renameFailed = null;

    Store.saveDepartment(payloadOf(d)).then(function (saved) {
      if (!origCode || origCode === saved.code) return saved;
      /* 코드를 바꿨으면 서버(또는 브라우저 저장소)에서도 옛 코드를 지웁니다.
         목록에서만 지우면 새로고침할 때 옛 코드와 새 코드가 둘 다 남아 중복 학과가 됩니다. */
      return Store.deleteDepartment(origCode).then(function () {
        return saved;
      }, function () {
        renameFailed = origCode;
        return saved;
      });
    }).then(function (saved) {
      if (renameFailed) {
        /* 새 코드는 저장됐지만 옛 코드가 남아 있음 — 서버 기준으로 다시 읽어 눈에 보이게 합니다. */
        S.orig = clone(saved); S.draft = clone(saved); S.isNew = false;
        return load().then(function () {
          toast("새 코드로 저장했습니다. 다만 기존 코드(" + renameFailed + ")를 지우지 못했습니다.\n" +
            "목록에 남아 있는 기존 코드를 직접 삭제해 주세요.", 6000);
        });
      }

      /* 코드를 바꿨으면 옛 코드는 목록에서도 지웁니다 */
      if (origCode && origCode !== saved.code) {
        S.list = S.list.filter(function (x) { return x.code !== origCode; });
      }
      var idx = -1;
      for (var i = 0; i < S.list.length; i++) if (S.list[i].code === saved.code) { idx = i; break; }
      if (idx >= 0) S.list[idx] = saved; else S.list.push(saved);
      S.orig = clone(saved);
      S.draft = clone(saved);
      S.isNew = false;
      renderList();
      renderEditor();
      toast(Store.isLocal() ? "저장했습니다. 이 브라우저에서 담당자 화면에 바로 보입니다." : "저장했습니다. 담당자 화면에 바로 반영됩니다.", 3000);
    }).catch(function (e) {
      toast(e && e.code === "AUTH"
        ? "관리자 인증이 만료되었습니다. 잠갔다가 다시 열어 주세요."
        : "저장하지 못했습니다. 잠시 뒤 다시 시도해 주세요.", 3600);
    }).then(function () {
      if (btn) { btn.disabled = false; btn.removeAttribute("aria-busy"); }
    });
  }

  function deleteDept() {
    if (!S.orig || S.isNew) return;      /* 아직 저장 안 한 새 학과는 지울 것이 없습니다 */
    var d = S.orig;
    var label = (d.name.ko || d.code) + " (" + d.code + ")";
    if (!window.confirm("‘" + label + "’ 학과를 삭제할까요?\n담당자는 더 이상 인증할 수 없고, 되돌릴 수 없습니다.")) return;

    var btns = document.querySelectorAll('[data-act="deldept"]');
    Array.prototype.forEach.call(btns, function (b) { b.disabled = true; b.setAttribute("aria-busy", "true"); });

    Store.deleteDepartment(d.code).then(function () {
      S.list = S.list.filter(function (x) { return x.code !== d.code; });
      S.orig = null; S.draft = null; S.isNew = false;
      renderList();
      var next = S.list[0];
      if (next) openDept(next, false); else renderEmpty();
      toast("‘" + label + "’ 학과를 삭제했습니다.", 2800);
    }).catch(function (e) {
      Array.prototype.forEach.call(btns, function (b) { b.disabled = false; b.removeAttribute("aria-busy"); });
      toast(e && e.code === "AUTH"
        ? "관리자 인증이 만료되었습니다. 잠갔다가 다시 열어 주세요."
        : "삭제하지 못했습니다. 잠시 뒤 다시 시도해 주세요.", 3200);
    });
  }

  /* --------------------------------------------------------------- 복사 */
  function copyText(text, okMsg) {
    function done() { toast(okMsg || "복사했습니다.", 1800); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else {
      fallback();
    }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-1000px";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { toast("복사하지 못했습니다. 직접 선택해 주세요.", 2600); }
      document.body.removeChild(ta);
    }
  }

  function doCopy(what) {
    var d = S.draft;
    if (!d) return;
    if (what === "code") return copyText(d.code || "", "학과 코드를 복사했습니다.");
    if (what === "pw") return copyText(d.pw || "", "비밀번호를 복사했습니다.");
    copyText(messageText(d), "안내 문구를 복사했습니다. 문자·카톡에 붙여 넣으세요.");
  }

  function genPw() {
    var chars = "abcdefghjkmnpqrstuvwxyz23456789";
    function make() {
      var out = "";
      var arr = new Uint32Array(6);
      if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(arr);
      else for (var k = 0; k < 6; k++) arr[k] = Math.floor(Math.random() * 1e6);
      for (var i = 0; i < 6; i++) out += chars.charAt(arr[i] % chars.length);
      return out;
    }
    /* 다른 학과가 이미 쓰는 비밀번호는 피해서 발급합니다. */
    var out = make(), guard = 0;
    while (dupPw(out) && guard++ < 80) out = make();
    S.draft.pw = out;
    var f = $("fPw");
    if (f) f.value = out;
    recalc();
    copyText(out, "새 비밀번호를 만들어 복사했습니다: " + out);
  }

  /* ----------------------------------------------------------- 백업 · 복원 */
  function backup() {
    var data = {
      kind: "sanjinimall-departments",
      version: 1,
      exportedAt: new Date().toISOString(),
      departments: S.list
    };
    var blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    var d = new Date();
    function p(n) { return n < 10 ? "0" + n : "" + n; }
    a.href = url;
    a.download = "sanjinimall-departments-" + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + ".json";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
    toast("학과 자료를 JSON 파일로 내려받았습니다. 보관해 두세요.", 3000);
  }

  function restoreFile(file) {
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      var data = null;
      try { data = JSON.parse(String(reader.result)); } catch (e) { data = null; }
      var list = data && (data.departments || (Array.isArray(data) ? data : null));
      if (!list || !list.length) { toast("불러올 학과 자료를 찾지 못했습니다.", 3200); return; }
      var msg = Store.isLocal()
        ? "지금 있는 학과 " + S.list.length + "곳을 파일의 " + list.length + "곳으로 바꿉니다.\n계속할까요?"
        : "파일의 학과 " + list.length + "곳을 서버에 저장합니다. 파일에 없는 기존 학과는 그대로 둡니다.\n계속할까요?";
      if (!window.confirm(msg)) return;
      Store.replaceAll(list).then(function () {
        S.orig = null; S.draft = null;
        return load();
      }).then(function () {
        toast("불러왔습니다.", 2600);
      }).catch(function () { toast("불러오지 못했습니다.", 3200); });
    };
    reader.readAsText(file, "utf-8");
  }

  function resetLocal() {
    if (!window.confirm("이 브라우저에 저장한 내용을 지우고 시연 데이터 3곳으로 되돌릴까요?")) return;
    Store.resetLocal().then(function () {
      S.orig = null; S.draft = null;
      return load();
    }).then(function () { toast("시연 데이터로 되돌렸습니다.", 2400); });
  }

  /* --------------------------------------------------------------- 시작 */
  function fillMode() {
    if (!el.mode) return;
    var local = Store ? Store.isLocal() : true;
    el.mode.innerHTML = '<i aria-hidden="true"></i><span>' + (local ? "시연 모드" : "서버 연결됨") + "</span>";
    el.mode.classList.toggle("is-server", !local);
    el.mode.title = local
      ? "이 브라우저에만 저장됩니다. 서버 연결은 docs/admin-backend.md 참고"
      : "서버에 저장됩니다 (" + (Store.protocol() === "supabase" ? "Supabase" : "Apps Script") + ")";

    if (el.hint && local) {
      var isLocalHost = /^(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])$/.test(location.hostname) || location.protocol === "file:";
      if (isLocalHost) {
        el.hint.innerHTML = "시연용 비밀번호는 <code>" + esc(CFG.ADMIN_PASSWORD) + "</code> 입니다. " +
          "여기서 입력한 내용은 이 브라우저에만 저장되고, 다른 사람 컴퓨터에는 보이지 않습니다.";
        el.hint.hidden = false;
      }
    } else if (el.hint) {
      el.hint.innerHTML = "서버에 연결되어 있습니다. 모든 변경이 서버에 저장되고 담당자 화면에 바로 반영됩니다.";
      el.hint.hidden = false;
    }
  }

  function bind() {
    if (el.tabs) {
      el.tabs.addEventListener("click", function (e) {
        var b = e.target.closest("[data-view]");
        if (b) setView(b.getAttribute("data-view"));
      });
    }
    if (el.inqReload) {
      el.inqReload.addEventListener("click", function () { loadInquiries(); });
    }
    if (el.delReload) {
      el.delReload.addEventListener("click", function () { loadDeliveries(); });
    }
    if (el.delAdd) el.delAdd.addEventListener("click", delFormOpen);
    if (el.delCancel) el.delCancel.addEventListener("click", function () {
      /* 수정 중에 취소하면 그 자료 값이 추가 폼에 남지 않게 함께 비웁니다. */
      delFormClose(!!S.delEdit);
    });
    if (el.delSave) el.delSave.addEventListener("click", delSave);
    [el.dPhotos, el.dNotes, el.dVideos].forEach(function (n) {
      if (n) n.addEventListener("change", delPicked);
    });
    if (el.delList) {
      el.delList.addEventListener("click", function (e) {
        var b = e.target.closest("[data-act]");
        if (!b) return;
        var act = b.getAttribute("data-act");
        var id = b.getAttribute("data-id");
        if (act === "del-preview") return delPreview(id, b);
        if (act === "del-view") return delView(id);
        if (act === "del-edit") return delEditStart(id);
        if (act === "del-extend") return delExtend(id);
        if (act === "del-hide") return delHide(id);
        if (act === "del-del") return delDelete(id);
      });
    }
    if (el.inqList) {
      el.inqList.addEventListener("click", function (e) {
        var b = e.target.closest("[data-act]");
        if (!b) return;
        var act = b.getAttribute("data-act");
        var id = b.getAttribute("data-id");
        if (act === "inq-toggle") return setInqStatus(id, b.getAttribute("data-status"));
        if (act === "inq-del") return deleteInquiry(id);
      });
    }
    if (el.gateForm) {
      el.gateForm.addEventListener("submit", function (e) {
        e.preventDefault();
        unlock((el.pw && el.pw.value) || "");
      });
    }
    if (el.lock) el.lock.addEventListener("click", lock);
    if (el.add) el.add.addEventListener("click", addDept);
    if (el.backup) el.backup.addEventListener("click", backup);
    if (el.restore) el.restore.addEventListener("click", function () { if (el.restoreFile) el.restoreFile.click(); });
    if (el.restoreFile) el.restoreFile.addEventListener("change", function () {
      restoreFile(el.restoreFile.files && el.restoreFile.files[0]);
      el.restoreFile.value = "";
    });
    if (el.search) el.search.addEventListener("input", function () {
      S.filter = el.search.value || "";
      renderList();
    });

    if (el.list) {
      el.list.addEventListener("click", function (e) {
        var b = e.target.closest("[data-code]");
        if (b) selectCode(b.getAttribute("data-code"));
      });
    }
    if (el.listFoot) {
      el.listFoot.addEventListener("click", function (e) {
        if (e.target.closest('[data-act="reset-local"]')) resetLocal();
      });
    }

    if (el.edit) {
      el.edit.addEventListener("input", onInput);
      el.edit.addEventListener("change", onInput);
      /* 금액 칸은 포커스를 벗어날 때 천 단위 콤마로 정리해 줍니다. */
      el.edit.addEventListener("focusout", function (e) {
        var t = e.target;
        if (!t || !t.getAttribute || t.getAttribute("data-money") === null) return;
        t.value = money(digits(t.value));
      });
      el.edit.addEventListener("click", function (e) {
        var btn = e.target.closest("[data-act]");
        if (!btn) return;
        var act = btn.getAttribute("data-act");
        if (act === "save") return save();
        if (act === "revert") {
          if (!S.orig) { S.draft = clone(Store.emptyDept()); renderEditor(); }
          else { S.draft = clone(S.orig); renderEditor(); }
          toast("저장된 값으로 되돌렸습니다.", 1800);
          return;
        }
        if (act === "genpw") return genPw();
        if (act === "copy") return doCopy(btn.getAttribute("data-copy"));
        if (act === "deldept") return deleteDept();
        if (act === "addrow") return addRow();
        if (act === "delrow") {
          var i = parseInt(btn.getAttribute("data-i"), 10);
          S.draft.rows.splice(i, 1);
          var tb = $("mRows");
          if (tb) tb.innerHTML = rowsHTML(S.draft);
          recalc();
          return;
        }
        if (act === "reset-local") return resetLocal();
      });
    }
  }

  function addRow() {
    var d = S.draft;
    var dateEl = $("addDate"), itemEl = $("addItem"), amtEl = $("addAmt"), okEl = $("addOk");
    var item = (itemEl && itemEl.value || "").trim();
    var amt = intVal(digits(amtEl && amtEl.value));
    if (!item) { toast("출고 품목을 입력해 주세요.", 2400); if (itemEl) itemEl.focus(); return; }
    if (amt <= 0) { toast("차감액을 숫자로 입력해 주세요.", 2400); if (amtEl) amtEl.focus(); return; }
    d.rows.unshift({
      id: "r" + Date.now(),
      d: ((dateEl && dateEl.value) || "").trim() || today(),
      ko: item, en: item, amt: amt, ok: okEl ? !!okEl.checked : true
    });
    var tb = $("mRows");
    if (tb) tb.innerHTML = rowsHTML(d);
    if (itemEl) itemEl.value = "";
    if (amtEl) amtEl.value = "";
    recalc();
    toast("차감 내역을 추가했습니다. 저장을 눌러 주세요.", 2400);
  }

  function init() {
    el = {
      gate: $("admGate"), gateForm: $("admGateForm"), gateBtn: $("admGateBtn"),
      pw: $("admPw"), gateErr: $("admGateErr"), hint: $("admHint"),
      app: $("admApp"), lock: $("admLock"), mode: $("admMode"), toast: $("admToast"),
      list: $("admList"), listFoot: $("admListFoot"), search: $("admSearch"),
      edit: $("admEdit"), count: $("admCount"),
      tabs: $("admTabs"), tabDept: $("admTabDept"), tabInq: $("admTabInq"), tabDel: $("admTabDel"), inqBadge: $("admInqBadge"),
      inq: $("admInq"), inqList: $("admInqList"), inqCount: $("admInqCount"), inqReload: $("admInqReload"),
      del: $("admDel"), delList: $("admDelList"), delCount: $("admDelCount"), delReload: $("admDelReload"),
      delAdd: $("admDelAdd"), delForm: $("admDelForm"), dDept: $("dDept"), dTitle: $("dTitle"), dMemo: $("dMemo"),
      dOrderDate: $("dOrderDate"), dDays: $("dDays"), dPhotos: $("dPhotos"), dNotes: $("dNotes"), dVideos: $("dVideos"),
      delFormH: $("admDelFormH"), delFormD: $("admDelFormD"), delTarget: $("admDelTarget"), delDaysField: $("admDelDaysField"),
      dPhotosH: $("dPhotosH"), dNotesH: $("dNotesH"), dVideosH: $("dVideosH"),
      delPicked: $("admDelPicked"), delProg: $("admDelProg"), delErr: $("admDelErr"),
      delSave: $("admDelSave"), delCancel: $("admDelCancel"),
      add: $("admAdd"), backup: $("admBackup"), restore: $("admRestore"), restoreFile: $("admRestoreFile")
    };
    fillMode();
    bind();

    /* 같은 탭에서 새로 고친 경우: 유효한 관리자 토큰이 있으면 다시 열어 둔다. */
    if (Store && Store.adminToken()) {
      showApp();
      setView("dept");
      load().then(function (ok) {
        if (!ok) { Store.adminLogout(); showGate(); return; }
        loadInquiries();
      });
    } else {
      showGate();
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
