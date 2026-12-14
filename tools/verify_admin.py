#!/usr/bin/env python3
"""admin.html(관리자 화면) 자동 검증 + 스크린샷.

    (권장) 그냥 실행하면 정적 서버(8099)와 모의 API(8098)를 스스로 띄웁니다.
        LD_LIBRARY_PATH=/workspace/tools-libs python3 tools/verify_admin.py

    확인하는 것
      · 잠금 전에는 학과 자료가 화면·DOM 어디에도 없다
      · 관리자 비밀번호 오류/성공, 시연 모드 저장(localStorage) 지속
      · 관리자에서 고친 유니머니·학위복이 index.html 담당자 화면에 그대로 나온다
      · 권한은 라디오 3종이 아니라 항목별 체크박스(유니머니 · 학위복) — 켜고 끄면 패널·배지가 따라온다
      · 사용 항목을 모두 끄면 안내가 뜨고 저장이 막힌다
      · 상단 고정 액션 바의 ‘학과 삭제’ 버튼으로 스크롤 없이 지우고 목록·DB에서 완전히 사라진다
      · 권한(학위복만) 학과는 유니머니 영역이 생기지 않는다
      · 서버 모드(API_URL 설정)에서는 fetch 로만 오가고 localStorage 를 쓰지 않는다
      · 관리자 화면 학과별 담당자 정보(기본 정보 안) · 회계담당자 정보 + 메모(제일 끝 섹션) 입력·표시·저장·되돌리기
      · 담당자·회계담당자 이름·연락처로도 목록 검색
    스크린샷: verify-admin-*.png (저장소 루트)
"""
import json
import os
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.dirname(os.path.dirname(ROOT))          # /workspace
BASE = "http://127.0.0.1:8099/work/univgoods-custom"
MOCK = "http://127.0.0.1:8098/rest/v1"
OUT = ROOT

FAILURES = []

# 확인창(confirm)을 테스트마다 다르게 답한다 — 비어 있으면 수락(accept).
DIALOG_PLAN = []
DIALOG_LOG = []


def on_dialog(dialog):
    act = DIALOG_PLAN.pop(0) if DIALOG_PLAN else "accept"
    try:
        DIALOG_LOG.append((dialog.message.split("\n")[0], act))
    except Exception:
        pass
    try:
        if act == "dismiss":
            dialog.dismiss()
        else:
            dialog.accept()
    except Exception:
        pass

# config.js 는 실서버(Supabase)를 가리킨다. 아래 시연 모드 구간은 로컬 동작을 보는
# 것이므로 브라우저에만 로컬 모드를 덮어쓴다(서버 모드 구간은 모의 API 로 따로 검증).
LOCAL_MODE_JS = """window.SJ_CONFIG_OVERRIDE = {
    API_URL: '', API_MODE: 'auto', API_KEY: '', ADMIN_PASSWORD: 'sanjini2026' };"""


def report(name, value):
    print(f"[{name}] {value}")


def check(name, cond, note=""):
    report(name + (" " + str(note) if note else ""), bool(cond))
    if not cond:
        FAILURES.append(name)


# ----------------------------------------------------------------- 모의 API
MOCK_ROWS = [
    {"id": "s1", "d": "2026.12.10", "ko": "행사 선물세트 20세트", "en": "Gift sets x 20", "amt": 60, "ok": True},
]
MOCK_GOWNS = [
    {"kind": "phd", "sizes": [{"size": "S", "have": 2, "rent": 1}, {"size": "M", "have": 3, "rent": 0},
                              {"size": "L", "have": 1, "rent": 0}, {"size": "XL", "have": 0, "rent": 0}]},
]
MOCK_DEPT = {
    "code": "GTEST-01", "pw": "4321",
    "name": {"ko": "기술창업대학원", "en": "Graduate School of Tech Entrepreneurship"},
    "features": {"unimoney": True, "gown": True},
    "contact": {"name": "이경선", "phone": "051-510-1421", "email": "ksylee@pusan.ac.kr"},
    "acct": {"name": "박미숙", "phone": "051-510-1461", "email": "jst@pusan.ac.kr"},
    "memo": "부재중 / 학위복 케어서비스 관련 내용 전달 요청 / 연락완료 (8/7)",
    "granted": 200, "rows": MOCK_ROWS, "gowns": MOCK_GOWNS,
    "accessories": {"hood_orange": 7, "hood_yellow": 3, "cap": 9},
}
CALLS = []
SAVED = {}

# 접수된 상담 문의(모의 서버) — 서버 모드 관리자 문의 내역·공개 폼 접수 시험용
MOCK_INQ_SEED = [
    {"id": "11111111-1111-1111-1111-111111111111",
     "kind": "학사 · 석사 · 박사 학위복 제작·대여", "org": "간호학과", "name": "김간호",
     "phone": "010-2222-3333", "email": "nurse@pusan.ac.kr", "items": "학사 학위복 30벌",
     "due": "2월 셋째 주", "size": "M 20 · L 10", "memo": "가슴 로고 자수 희망",
     "status": "new", "created_at": "2026-12-14T08:30:00+00:00"},
    {"id": "22222222-2222-2222-2222-222222222222",
     "kind": "행사 선물세트 제작", "org": "기계공학과", "name": "박기계",
     "phone": "051-510-0000", "email": "mech@pusan.ac.kr", "items": "선물세트 40세트",
     "due": "12월 24일", "size": "", "memo": "",
     "status": "done", "created_at": "2026-12-13T02:10:00+00:00"},
]
MOCK_INQ = []


class MockAPI(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, {})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else "{}"
        try:
            body = json.loads(raw)
        except Exception:
            body = {}
        action = self.path.rsplit("/", 1)[-1] if "/rpc/" in self.path else body.get("action")
        CALLS.append(action)
        report("mock", action)

        if action == "dept_auth":
            if body.get("p_code") == MOCK_DEPT["code"] and body.get("p_pw") == MOCK_DEPT["pw"]:
                return self._send(200, {"ok": True, "dept": MOCK_DEPT})
            return self._send(200, {"ok": False})

        if action == "admin_login":
            if body.get("p_pw") == "srv-admin":
                return self._send(200, {"ok": True, "token": "srv-token"})
            return self._send(200, {"ok": False, "code": "AUTH"})

        # 상담 문의 접수 — 누구나(토큰 없이) 부를 수 있다
        if action == "submit_inquiry":
            d = body.get("p_data") or {}
            if not str(d.get("name") or "").strip() or not str(d.get("phone") or "").strip():
                return self._send(200, {"ok": False, "code": "REQUIRED"})
            new_id = "33333333-3333-3333-3333-333333333333"
            MOCK_INQ.insert(0, {
                "id": new_id, "kind": d.get("kind", ""), "org": d.get("org", ""),
                "name": d.get("name", ""), "phone": d.get("phone", ""), "email": d.get("email", ""),
                "items": d.get("items", ""), "due": d.get("due", ""), "size": d.get("size", ""),
                "memo": d.get("memo", ""), "status": "new", "created_at": "2026-12-14T09:05:00+00:00"})
            return self._send(200, {"ok": True, "id": new_id})

        token = body.get("p_token")
        if token != "srv-token":
            return self._send(401, {"ok": False, "code": "AUTH"})

        if action == "admin_list":
            return self._send(200, {"ok": True, "departments": list(SAVED.values()) or [MOCK_DEPT]})

        if action == "admin_save":
            dept = body.get("p_dept") or {}
            SAVED[dept.get("code")] = dept
            return self._send(200, {"ok": True, "dept": dept})

        if action == "admin_delete":
            SAVED.pop(body.get("p_code"), None)
            return self._send(200, {"ok": True})

        if action == "admin_inquiries":
            return self._send(200, {"ok": True, "inquiries": list(MOCK_INQ)})

        if action == "admin_inquiry_status":
            iid, st = body.get("p_id"), body.get("p_status")
            if st == "delete":
                MOCK_INQ[:] = [q for q in MOCK_INQ if q["id"] != iid]
            else:
                for q in MOCK_INQ:
                    if q["id"] == iid:
                        q["status"] = st or "done"
            return self._send(200, {"ok": True})

        return self._send(200, {"ok": False, "code": "UNKNOWN"})


def start_mock():
    srv = ThreadingHTTPServer(("127.0.0.1", 8098), MockAPI)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def start_static_if_needed():
    try:
        urllib.request.urlopen(BASE + "/admin.html", timeout=2).read(64)
        report("static_server", "이미 실행 중")
        return None
    except Exception:
        pass

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=WORKSPACE, **kw)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 8099), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    report("static_server", "verify_admin 이 직접 실행")
    return srv


# -------------------------------------------------------------------- 유틸
def unlock(page, pw="sanjini2026"):
    page.fill("#admPw", pw)
    page.click("#admGateBtn")
    page.wait_for_timeout(450)


def list_codes(page):
    return page.evaluate("() => Array.from(document.querySelectorAll('#admList .adm-item'))"
                         ".map(b => b.getAttribute('data-code'))")


def remain(page):
    return page.inner_text("#mRemain").strip()


def signed(page):
    return page.evaluate("""() => ({
        gate: document.getElementById('admApp').hidden,
        lockShown: !!document.getElementById('admLock').offsetParent
    })""")


def run(pw):
    static_srv = start_static_if_needed()
    mock_srv = start_mock()
    MOCK_INQ[:] = [dict(q) for q in MOCK_INQ_SEED]

    browser = pw.chromium.launch()
    errors = []

    # ============================================================ 데스크톱 · 시연 모드
    ctx = browser.new_context(viewport={"width": 1440, "height": 960},
                              device_scale_factor=1, locale="ko-KR")
    ctx.add_init_script(LOCAL_MODE_JS)
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("dialog", on_dialog)

    page.goto(BASE + "/admin.html", wait_until="load")
    page.wait_for_timeout(400)

    # ① 잠금 전 — 아무 자료도 없다
    report("gate_title", page.title())
    report("gate_robots", page.evaluate("() => (document.querySelector('meta[name=robots]')||{}).content"))
    locked_html = page.content()
    check("gate_hides_data", page.is_visible("#admGate") and not page.is_visible("#admApp")
          and "공학계열" not in locked_html and "DEMO-A101" not in locked_html
          and page.evaluate("() => document.getElementById('admList').children.length === 0"))
    check("gate_hint_local", "sanjini2026" in page.inner_text("#admHint"))
    check("gate_lock_btn_hidden", not page.is_visible("#admLock"))
    check("gate_mode_chip", "시연" in page.inner_text("#admMode"))
    page.screenshot(path=OUT + "/verify-admin-gate-1440.png")
    page.locator(".adm-gate__card").screenshot(path=OUT + "/verify-admin-gate-card.png")

    # ② 틀린 비밀번호
    unlock(page, "0000")
    report("wrong_pw", page.evaluate("() => ({ err: !document.getElementById('admGateErr').hidden,"
                                     " appHidden: document.getElementById('admApp').hidden })"))
    check("wrong_pw_rejected", page.is_visible("#admGateErr")
          and not page.is_visible("#admApp") and "DEMO-A101" not in page.content())

    # ③ 시연용 비밀번호
    unlock(page)
    report("codes", list_codes(page))
    check("unlock_shows_list", list_codes(page) == ["DEMO-A101", "DEMO-B202", "DEMO-C303"])
    check("unlock_hides_gate", not page.is_visible("#admGate") and page.is_visible("#admLock"))

    # ④ 유니머니 · 학위복 둘 다 — 계산과 저장
    page.click('#admList .adm-item[data-code="DEMO-A101"]')
    page.wait_for_timeout(250)
    check("a101_remain", remain(page) == "315")
    check("a101_panels", page.is_visible('[data-panel="um"]') and page.is_visible('[data-panel="gown"]'))
    # 학위복 표는 사이즈 | 보유 수량 | 상태 — 대여 중·잔여 입력칸과 컬럼이 없다
    gown_table = page.evaluate("""() => ({
        heads: Array.from(document.querySelectorAll('[data-panel="gown"] thead th')).map(t => t.innerText.trim()),
        haveInputs: document.querySelectorAll('[data-panel="gown"] input[data-bind$=".have"]').length,
        rentInputs: document.querySelectorAll('[data-panel="gown"] input[data-bind$=".rent"]').length,
        freeCells: document.querySelectorAll('[data-free]').length,
        sum: (document.querySelector('[data-sum="phd"]') || {}).innerText || '',
        state: (document.querySelector('[data-state="phd:S"]') || {}).innerText || ''
    })""")
    report("a101_gown_table", gown_table)
    check("a101_gown_heads", gown_table["heads"] == ["사이즈", "보유 수량", "상태"])
    check("a101_gown_have_only", gown_table["haveInputs"] == 12
          and gown_table["rentInputs"] == 0 and gown_table["freeCells"] == 0)
    check("a101_gown_status", gown_table["state"] == "대여 가능" and gown_table["sum"] == "보유 10벌")

    page.fill("#fGranted", "600")
    page.wait_for_timeout(150)
    check("granted_recalc", remain(page) == "435")

    # 금액은 천 단위 콤마 — 네 자리가 넘으면 12,000 / 11,835 로 보인다
    page.fill("#fGranted", "12000")
    page.wait_for_timeout(180)
    money_admin = page.evaluate("""() => ({
        input: document.getElementById('fGranted').value,
        granted: document.getElementById('mGranted').innerText.trim(),
        used: document.getElementById('mUsed').innerText.trim(),
        remain: document.getElementById('mRemain').innerText.trim(),
        remain2: document.getElementById('mRemain2').innerText.trim()
    })""")
    report("money_admin", money_admin)
    check("money_admin_commas", money_admin["granted"] == "12,000"
          and money_admin["used"] == "165" and money_admin["remain"] == "11,835"
          and money_admin["remain2"] == "11,835")
    page.click("#admDocTitle")            # 포커스 아웃 → 입력칸도 콤마 서식으로 정리
    page.wait_for_timeout(200)
    check("money_input_blur_format", page.evaluate(
        "() => document.getElementById('fGranted').value") == "12,000")
    # 콤마가 들어간 값을 다시 넣어도 숫자로 읽는다
    page.fill("#fGranted", "1,200")
    page.wait_for_timeout(180)
    check("money_input_parses_commas", page.evaluate(
        "() => document.getElementById('mGranted').innerText.trim()") == "1,200")
    page.fill("#fGranted", "600")
    page.wait_for_timeout(150)
    check("granted_back_to_600", remain(page) == "435")
    # 차감 내역의 차감액도 콤마 서식
    page.fill("#addAmt", "1500")
    page.click("#addDate")
    page.wait_for_timeout(180)
    report("money_addamt", page.evaluate("() => document.getElementById('addAmt').value"))
    check("money_addamt_blur_format", page.evaluate(
        "() => document.getElementById('addAmt').value") == "1,500")
    page.fill("#addAmt", "")

    page.fill("#addDate", "2026.12.14")
    page.fill("#addItem", "박사 학위복 대여 2벌")
    page.fill("#addAmt", "80")
    page.click('[data-act="addrow"]')
    page.wait_for_timeout(200)
    check("row_added_remain", remain(page) == "355")
    check("row_pending_badge", page.evaluate(
        "() => !!document.getElementById('admDirty') && !document.getElementById('admDirty').hidden"))
    page.locator('[data-panel="um"]').screenshot(path=OUT + "/verify-admin-money-1440.png")

    page.click('[data-act="save"]')
    page.wait_for_timeout(500)
    check("save_toast", "저장했습니다" in page.inner_text("#admToast"))
    stored = page.evaluate("() => localStorage.getItem('sanjinimall.departments.v1') || ''")
    check("save_localstorage", "박사 학위복 대여 2벌" in stored and '"granted":600' in stored)

    # 새로 고침해도 남아 있다
    page.reload(wait_until="load")
    page.wait_for_timeout(600)
    # 같은 탭에서 새로 고치면 관리자 잠금이 유지된다(토큰이 살아 있는 동안)
    check("reload_stays_unlocked", page.is_visible("#admApp") and not page.is_visible("#admGate"))
    if page.is_visible("#admGate"):
        unlock(page)
    first_row = page.evaluate("() => (document.querySelector('[data-bind=\"rows.0.ko\"]') || {}).value || ''")
    report("after_reload", {"remain": remain(page), "first_row": first_row, "title": page.inner_text("#admDocTitle")})
    check("persist_after_reload", remain(page) == "355" and first_row == "박사 학위복 대여 2벌")

    # ⑤ 학위복 보유 수량 입력 — 상태·합계가 바로 따라 바뀌고, 0이면 대여불가
    page.fill('[data-bind="gowns.phd.S.have"]', "5")
    page.wait_for_timeout(120)
    phd_s = page.evaluate("""() => ({
        state: document.querySelector('[data-state="phd:S"]').innerText.trim(),
        sum: document.querySelector('[data-sum="phd"]').innerText.trim(),
        have: document.querySelector('[data-bind="gowns.phd.S.have"]').value
    })""")
    report("gown_have_change", phd_s)
    check("gown_have_recalc", phd_s["have"] == "5" and phd_s["state"] == "대여 가능"
          and phd_s["sum"] == "보유 13벌")
    page.fill('[data-bind="gowns.phd.S.have"]', "0")
    page.wait_for_timeout(120)
    phd_zero = page.evaluate("""() => ({
        state: document.querySelector('[data-state="phd:S"]').innerText.trim(),
        cls: document.querySelector('[data-state="phd:S"] .adm-st').className,
        sum: document.querySelector('[data-sum="phd"]').innerText.trim()
    })""")
    report("gown_zero", phd_zero)
    check("gown_zero_unavailable", phd_zero["state"] == "대여불가"
          and "is-out" in phd_zero["cls"] and phd_zero["sum"] == "보유 8벌")
    page.fill('[data-bind="gowns.phd.S.have"]', "2")
    page.wait_for_timeout(120)
    page.locator('[data-panel="gown"]').screenshot(path=OUT + "/verify-admin-gown-1440.png")
    page.click('[data-act="save"]')
    page.wait_for_timeout(400)

    # ⑤-0 석사 후드(공학 주황 · 자연 노랑) · 모자 — 학위복 패널 안 입력칸(표는 3열 그대로)
    acc = page.evaluate("""() => {
        const sec = document.querySelector('[data-panel="gown"]');
        const box = sec ? sec.querySelector('.adm-gownacc') : null;
        const ins = box ? Array.from(box.querySelectorAll('input')) : [];
        const label = n => { const f = n.closest('.adm-field');
          const l = f && f.querySelector('.adm-field__label'); return l ? l.innerText.trim() : ''; };
        const heads = sec ? Array.from(sec.querySelectorAll('table.adm-table--gown thead th'))
          .map(t => t.innerText.trim()) : [];
        return {
          inGownPanel: !!box && sec.contains(box),
          count: ins.length,
          binds: ins.map(n => n.getAttribute('data-bind')),
          types: ins.map(n => n.type),
          mins: ins.map(n => n.getAttribute('min')),
          labels: ins.map(label),
          values: ins.map(n => n.value),
          heading: box ? (box.querySelector('.adm-gownacc__t') || {}).innerText : '',
          hint: box ? (box.querySelector('.adm-gownacc__d') || {}).innerText : '',
          tableHeads: heads
        };
    }""")
    report("acc_fields", acc)
    check("acc_in_gown_panel", acc["inGownPanel"] is True and acc["count"] == 3)
    check("acc_binds", acc["binds"] == ["accessories.hood_orange", "accessories.hood_yellow", "accessories.cap"])
    check("acc_number_inputs", acc["types"] == ["number"] * 3 and acc["mins"] == ["0"] * 3)
    check("acc_labels", acc["labels"] == ["후드 (공학 주황)", "후드 (자연 노랑)", "모자 (학사모)"])
    check("acc_seed_values", acc["values"] == ["22", "8", "30"])
    check("acc_hint_text", acc["hint"] == "석사 학위복은 전공별 후드 색상(주황/노랑)과 모자를 함께 관리합니다.")
    check("acc_keeps_gown_table", acc["tableHeads"] == ["사이즈", "보유 수량", "상태"])
    check("acc_stored_before", page.evaluate("""() => {
        const d = JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
            .filter(x => x.code === 'DEMO-A101')[0] || {};
        return d.accessories || null;
    }""") == {"hood_orange": 22, "hood_yellow": 8, "cap": 30})

    # 값이 바뀌면 ‘저장 안 됨’이 뜨고, ‘되돌리기’로 저장된 값으로 돌아온다
    page.fill('#fAccHoodOrange', "40")
    page.wait_for_timeout(150)
    check("acc_input_dirty", page.evaluate(
        "() => !document.getElementById('admDirty').hidden") is True)
    page.locator('[data-panel="gown"]').screenshot(path=OUT + "/verify-admin-gownacc-1440.png")
    page.click('[data-act="revert"]')
    page.wait_for_timeout(300)
    reverted_acc = page.evaluate("""() => ({
        v: document.getElementById('fAccHoodOrange').value,
        dirty: !document.getElementById('admDirty').hidden,
        stored: (JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
                 .filter(x => x.code === 'DEMO-A101')[0] || {}).accessories || null
    })""")
    report("acc_revert", reverted_acc)
    check("acc_revert_restores", reverted_acc["v"] == "22" and reverted_acc["dirty"] is False
          and reverted_acc["stored"] == {"hood_orange": 22, "hood_yellow": 8, "cap": 30})

    # 고친 후드·모자 수량이 저장되고, 새로고침 뒤에도 그대로 남는다
    page.fill('#fAccHoodOrange', "30")
    page.fill('#fAccHoodYellow', "5")
    page.fill('#fAccCap', "31")
    page.wait_for_timeout(200)
    page.click('[data-act="save"]')
    page.wait_for_timeout(600)
    saved_acc = page.evaluate("""() => (JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
        .filter(x => x.code === 'DEMO-A101')[0] || {}).accessories || null""")
    report("acc_saved", saved_acc)
    check("acc_save_localstorage", saved_acc == {"hood_orange": 30, "hood_yellow": 5, "cap": 31})
    page.reload(wait_until="load")
    page.wait_for_timeout(700)
    if page.is_visible("#admGate"):
        unlock(page)
    page.click('#admList .adm-item[data-code="DEMO-A101"]')
    page.wait_for_timeout(350)
    kept_acc = page.evaluate("""() => [document.getElementById('fAccHoodOrange').value,
        document.getElementById('fAccHoodYellow').value, document.getElementById('fAccCap').value,
        !document.getElementById('admDirty').hidden]""")
    report("acc_after_reload", kept_acc)
    check("acc_persist", kept_acc == ["30", "5", "31", False])

    # ⑤-1 사용 항목 — 라디오 3종 대신 항목별 체크박스 ON/OFF
    feats = page.evaluate("""() => ({
        radios: document.querySelectorAll('input[type=radio][name="perm"]').length,
        boxes: Array.from(document.querySelectorAll('[data-feat]')).map(b => ({
            key: b.getAttribute('data-feat'), type: b.type, checked: b.checked,
            label: (b.closest('.adm-feat').querySelector('.adm-feat__t') || {}).innerText || '',
            desc: (b.closest('.adm-feat').querySelector('.adm-feat__d') || {}).innerText || ''
        })),
        tags: Array.from(document.querySelectorAll('.adm-doc__tags .adm-tag--feat')).map(t => t.innerText.trim())
    })""")
    report("feat_ui", feats)
    check("feat_no_radios", feats["radios"] == 0)
    check("feat_checkboxes", [(b["key"], b["type"], b["checked"]) for b in feats["boxes"]] ==
          [("unimoney", "checkbox", True), ("gown", "checkbox", True)])
    check("feat_labels", [b["label"] for b in feats["boxes"]] == ["유니머니(선결제)", "학위복"])
    check("feat_descs", "선결제 한도와 차감 내역" in feats["boxes"][0]["desc"]
          and "학위복 보유 수량" in feats["boxes"][1]["desc"])
    check("feat_tags_both", feats["tags"] == ["유니머니", "학위복"])
    page.locator("#admGridBasic").screenshot(path=OUT + "/verify-admin-checkbox-1440.png")

    # 학위복을 끄면 학위복 패널·배지가 바로 사라지고 유니머니만 남는다
    page.uncheck('[data-feat="gown"]')
    page.wait_for_timeout(250)
    off_gown = page.evaluate("""() => ({
        um: !!document.querySelector('[data-panel="um"]'),
        gown: !!document.querySelector('[data-panel="gown"]'),
        tags: Array.from(document.querySelectorAll('.adm-doc__tags .adm-tag--feat')).map(t => t.innerText.trim()),
        checked: document.querySelector('[data-feat="gown"]').checked,
        onCls: document.querySelector('[data-feat="gown"]').closest('.adm-feat').className,
        warn: !document.getElementById('warnFeat').hidden
    })""")
    report("feat_off_gown", off_gown)
    check("feat_off_hides_gown_panel", off_gown["um"] is True and off_gown["gown"] is False
          and off_gown["checked"] is False and "is-on" not in off_gown["onCls"])
    check("feat_off_updates_tags", off_gown["tags"] == ["유니머니"] and off_gown["warn"] is False)

    # 유니머니도 끄면 — 최소 1개 안내가 뜨고, 저장이 막힌다
    page.uncheck('[data-feat="unimoney"]')
    page.wait_for_timeout(250)
    none_on = page.evaluate("""() => ({
        um: !!document.querySelector('[data-panel="um"]'),
        gown: !!document.querySelector('[data-panel="gown"]'),
        warn: !document.getElementById('warnFeat').hidden,
        warnText: document.getElementById('warnFeat').innerText.trim(),
        tags: Array.from(document.querySelectorAll('.adm-doc__tags .adm-tag')).map(t => t.innerText.trim()),
        warnTag: !!document.querySelector('.adm-doc__tags .adm-tag--warn')
    })""")
    report("feat_none", none_on)
    check("feat_none_warns", none_on["warn"] is True and "최소 1개 이상의 사용 항목" in none_on["warnText"])
    check("feat_none_hides_panels", none_on["um"] is False and none_on["gown"] is False)
    check("feat_none_tag_warn", none_on["warnTag"] is True and "사용 항목 없음" in none_on["tags"])

    saved_before = page.evaluate("""() => JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')""")
    page.click('[data-act="save"]')
    page.wait_for_timeout(400)
    blocked_feat = page.evaluate("""() => ({
        toast: document.getElementById('admToast').innerText.trim(),
        list: JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
    })""")
    report("feat_none_save_blocked", blocked_feat["toast"])
    check("feat_none_blocks_save", "최소 1개 이상의 사용 항목" in blocked_feat["toast"]
          and [(d["code"], d["features"]) for d in blocked_feat["list"]] ==
              [(d["code"], d["features"]) for d in saved_before])

    # 다시 켜면 두 패널이 돌아오고 저장된다
    page.check('[data-feat="unimoney"]')
    page.wait_for_timeout(200)
    page.check('[data-feat="gown"]')
    page.wait_for_timeout(200)
    back_on = page.evaluate("""() => ({
        um: !!document.querySelector('[data-panel="um"]'), gown: !!document.querySelector('[data-panel="gown"]'),
        warn: !document.getElementById('warnFeat').hidden
    })""")
    report("feat_back_on", back_on)
    check("feat_back_on_restores", back_on["um"] is True and back_on["gown"] is True and back_on["warn"] is False)
    page.click('[data-act="save"]')
    page.wait_for_timeout(450)
    check("feat_saved_both", page.evaluate("""() => {
        const d = JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
            .filter(x => x.code === 'DEMO-A101')[0] || {};
        return !!(d.features && d.features.unimoney && d.features.gown);
    }"""))

    # 사이드바 배지도 ‘학위복만 관리’ 같은 고정 표현 대신 켜진 항목만
    badges = page.evaluate("""() => Object.fromEntries(Array.from(document.querySelectorAll('#admList .adm-item')).map(b =>
        [b.getAttribute('data-code'), b.querySelector('.adm-item__meta').innerText.replace(/\\s+/g, ' ').trim()]))""")
    report("list_badges", badges)
    check("list_badges_features", badges["DEMO-A101"] == "DEMO-A101 · 유니머니 · 학위복"
          and badges["DEMO-B202"] == "DEMO-B202 · 유니머니" and badges["DEMO-C303"] == "DEMO-C303 · 학위복")

    # ⑤-2 담당자 · 회계담당자 정보 — 기본 정보(비밀번호 아래) 3칸, 사용 항목 뒤 제일 끝 회계담당자 + 메모
    page.click('#admList .adm-item[data-code="DEMO-A101"]')
    page.wait_for_timeout(250)
    ppl = page.evaluate("""() => {
        const secs = Array.from(document.querySelectorAll('#admEdit .adm-sec'));
        const all = Array.from(document.querySelectorAll('#admEdit [data-bind]'));
        const binds = all.map(n => n.getAttribute('data-bind'));
        const box = n => { const r = n.getBoundingClientRect(); return { top: r.top, bottom: r.bottom }; };
        const pw = document.getElementById('fPw'), cn = document.getElementById('fContactName');
        const first = secs[0], last = secs[secs.length - 1];
        const one = b => {
            const n = document.querySelector('#admEdit [data-bind="' + b + '"]');
            const field = n && n.closest('.adm-field');
            const lab = field && field.querySelector('.adm-field__label');
            return { bind: b, present: !!n, count: all.filter(x => x.getAttribute('data-bind') === b).length,
                     tag: n ? n.tagName.toLowerCase() : '', type: n ? n.type : '',
                     label: lab ? lab.innerText.trim() : '', value: n ? n.value : null };
        };
        return {
            binds,
            contactInFirst: !!(first && first.querySelector('[data-bind="contact.name"]')),
            subHead: (first && first.querySelector('.adm-sub') ? first.querySelector('.adm-sub').innerText.trim() : ''),
            contactBelowPw: !!(pw && cn) && box(cn).top > box(pw).bottom,
            acctSectionLast: secs.length > 0 && last.getAttribute('data-panel') === 'acct',
            acctHeading: last ? (last.querySelector('.adm-sec__t') || {}).innerText : '',
            acctAfterFeatures: (() => {
                const gown = document.querySelector('[data-panel="gown"]');
                return !!(gown && last) && box(last).top >= box(gown).top;
            })(),
            memoIsLastBind: all.length > 0 && all[all.length - 1] === document.getElementById('fMemo'),
            fields: ['contact.name', 'contact.phone', 'contact.email',
                     'acct.name', 'acct.phone', 'acct.email', 'memo'].map(one)
        };
    }""")
    report("people_fields", {"binds": ppl["binds"][-7:], "headings": ppl["acctHeading"],
                             "fields": [(f["bind"], f["label"], f["tag"], f["value"]) for f in ppl["fields"]]})
    binds_now = ppl["binds"]
    check("people_contact_binds",
          [b for b in binds_now if b.startswith("contact.")] == ["contact.name", "contact.phone", "contact.email"])
    check("people_acct_binds",
          [b for b in binds_now if b.startswith("acct.")] == ["acct.name", "acct.phone", "acct.email"]
          and binds_now.count("memo") == 1)
    check("people_unique_binds", all(f["count"] == 1 and f["present"] for f in ppl["fields"]))
    check("people_labels", [f["label"] for f in ppl["fields"]] ==
          ["담당자명", "연락처", "이메일 주소", "회계담당자명", "연락처", "이메일 주소", "메모 / 비고"])
    check("people_contact_in_basic_info", ppl["contactInFirst"] is True and ppl["contactBelowPw"] is True
          and ppl["subHead"] == "담당자 정보")
    check("people_memo_textarea", ppl["fields"][6]["tag"] == "textarea")
    # 회계담당자는 사용 항목(유니머니·학위복) 패널을 모두 지난 ‘제일 끝’ 섹션
    check("people_acct_section_last", ppl["acctSectionLast"] is True
          and ppl["acctHeading"] == "회계담당자 정보" and ppl["acctAfterFeatures"] is True
          and ppl["memoIsLastBind"] is True)
    check("people_empty_default", [f["value"] for f in ppl["fields"]] == [""] * 7)

    page.fill("#fContactName", "이경선")
    page.fill("#fContactPhone", "051-510-1421")
    page.fill("#fContactEmail", "ksylee@pusan.ac.kr")
    page.fill("#fAcctName", "박미숙")
    page.fill("#fAcctPhone", "051-510-1461")
    page.fill("#fAcctEmail", "jst@pusan.ac.kr")
    page.fill("#fMemo", "부재중 / 학위복 케어서비스 관련 내용 전달 요청 / 연락완료 (8/7)")
    page.wait_for_timeout(200)
    ppl_typing = page.evaluate("""() => ({
        dirty: !document.getElementById('admDirty').hidden,
        memo: document.getElementById('fMemo').value,
        contact: document.getElementById('fContactEmail').value
    })""")
    report("people_typing", ppl_typing)
    check("people_typing_marks_dirty", ppl_typing["dirty"] is True)

    page.click('[data-act="save"]')
    page.wait_for_timeout(600)
    stored_ppl = page.evaluate("""() => {
        const d = JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
            .filter(x => x.code === 'DEMO-A101')[0] || {};
        return { contact: d.contact, acct: d.acct, memo: d.memo };
    }""")
    report("people_saved", stored_ppl)
    check("people_saved_contact", stored_ppl["contact"] ==
          {"name": "이경선", "phone": "051-510-1421", "email": "ksylee@pusan.ac.kr"})
    check("people_saved_acct", stored_ppl["acct"] ==
          {"name": "박미숙", "phone": "051-510-1461", "email": "jst@pusan.ac.kr"})
    check("people_saved_memo", "연락완료 (8/7)" in (stored_ppl["memo"] or ""))

    # 다시 쓴 값이 새로고침 뒤에도 그대로
    page.reload(wait_until="load")
    page.wait_for_timeout(700)
    if page.is_visible("#admGate"):
        unlock(page)
    page.click('#admList .adm-item[data-code="DEMO-A101"]')
    page.wait_for_timeout(300)
    kept = page.evaluate("""() => ({
        contact: document.getElementById('fContactName').value + ' / ' + document.getElementById('fContactPhone').value,
        acct: document.getElementById('fAcctName').value + ' / ' + document.getElementById('fAcctEmail').value,
        memo: document.getElementById('fMemo').value,
        dirty: !document.getElementById('admDirty').hidden
    })""")
    report("people_after_reload", kept)
    check("people_persist", kept["contact"] == "이경선 / 051-510-1421"
          and kept["acct"] == "박미숙 / jst@pusan.ac.kr"
          and "연락완료 (8/7)" in kept["memo"] and kept["dirty"] is False)

    # 담당자 칸도 ‘되돌리기’ 대상 — 저장된 값으로 돌아오고 저장 상태 표시가 사라진다
    page.fill("#fAcctName", "김철수")
    page.fill("#fMemo", "임시 메모")
    page.wait_for_timeout(180)
    check("people_revert_dirty", page.evaluate(
        "() => !document.getElementById('admDirty').hidden") is True)
    page.click('[data-act="revert"]')
    page.wait_for_timeout(300)
    reverted = page.evaluate("""() => ({
        acct: document.getElementById('fAcctName').value,
        memo: document.getElementById('fMemo').value,
        dirty: !document.getElementById('admDirty').hidden,
        stored: (JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]')
                 .filter(x => x.code === 'DEMO-A101')[0] || {}).acct
    })""")
    report("people_revert", reverted)
    check("people_revert_restores", reverted["acct"] == "박미숙" and "연락완료 (8/7)" in reverted["memo"]
          and reverted["dirty"] is False and reverted["stored"] ==
          {"name": "박미숙", "phone": "051-510-1461", "email": "jst@pusan.ac.kr"})

    # 왼쪽 검색 — 학과명·코드뿐 아니라 담당자·회계담당자 이름으로도 찾힌다
    page.fill("#admSearch", "박미숙")
    page.wait_for_timeout(220)
    by_acct = list_codes(page)
    page.fill("#admSearch", "이경선")
    page.wait_for_timeout(220)
    by_contact = list_codes(page)
    page.fill("#admSearch", "051-510-1461")
    page.wait_for_timeout(220)
    by_phone = list_codes(page)
    page.fill("#admSearch", "")
    page.wait_for_timeout(200)
    report("people_search", {"acct": by_acct, "contact": by_contact, "phone": by_phone})
    check("people_search_by_person", by_acct == ["DEMO-A101"] and by_contact == ["DEMO-A101"]
          and by_phone == ["DEMO-A101"] and len(list_codes(page)) == 3)

    page.evaluate("() => document.querySelector('#admEdit').scrollIntoView({block: 'start'})")
    page.wait_for_timeout(200)
    page.locator('#admEdit .adm-sec').first.screenshot(path=OUT + "/verify-admin-contact-local-1440.png")
    page.locator('#admEdit .adm-sec[data-panel="acct"]').screenshot(path=OUT + "/verify-admin-acct-local-1440.png")
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(150)

    # ⑥ 권한 ‘학위복만’ — 유니머니 영역이 아예 없다
    page.click('#admList .adm-item[data-code="DEMO-C303"]')
    page.wait_for_timeout(300)
    c303 = page.evaluate("""() => ({
        um: !!document.querySelector('[data-panel="um"]'),
        gown: !!document.querySelector('[data-panel="gown"]'),
        text: document.getElementById('admEdit').innerText
    })""")
    report("c303_panels", {"um": c303["um"], "gown": c303["gown"]})
    check("c303_gown_only", c303["gown"] is True and c303["um"] is False
          and "잔여 유니머니" not in c303["text"] and "부여 한도" not in c303["text"])

    # ⑦ 새 학과 — 기술창업대학원 · 학위복만
    page.click("#admAdd")
    page.wait_for_timeout(250)
    check("new_dept_form", page.evaluate(
        "() => !!document.getElementById('fNameKo') && document.getElementById('admDocTitle').innerText === '새 학과'"))
    check("new_dept_default_gown_only", page.is_visible('[data-panel="gown"]')
          and not page.query_selector('[data-panel="um"]'))
    check("new_dept_gown_box_checked", page.evaluate(
        "() => document.querySelector('[data-feat=\"gown\"]').checked === true"
        " && document.querySelector('[data-feat=\"unimoney\"]').checked === false"))
    # 새로 추가 중인 학과는 지울 것이 없으므로 상단 삭제 버튼을 만들지 않는다
    check("new_dept_no_delete_btn", page.evaluate(
        "() => document.querySelector('.adm-doc__acts [data-act=\"deldept\"]') === null"))
    page.fill("#fNameKo", "기술창업대학원")
    page.fill("#fNameEn", "Graduate School of Technology Entrepreneurship")
    page.fill("#fCode", "gtech-01")          # 소문자로 넣어도 대문자로 바뀐다
    page.fill("#fPw", "2024")
    page.wait_for_timeout(150)
    check("code_uppercased", page.evaluate("() => document.getElementById('fCode').value") == "GTECH-01")
    page.fill('[data-bind="gowns.phd.S.have"]', "3")
    page.fill('[data-bind="gowns.phd.M.have"]', "4")
    page.fill('[data-bind="gowns.phd.L.have"]', "2")
    page.fill('[data-bind="gowns.phd.XL.have"]', "1")
    page.fill('[data-bind="gowns.ms.M.have"]', "6")
    page.fill('[data-bind="gowns.bs.L.have"]', "8")
    page.wait_for_timeout(150)
    page.click('[data-act="save"]')
    page.wait_for_timeout(450)
    check("new_dept_saved", "GTECH-01" in list_codes(page) and page.inner_text("#admCount").startswith("학과 4곳"))
    check("new_dept_title", page.inner_text("#admDocTitle") == "기술창업대학원")
    check("copy_code_text", page.inner_text("#cpCode") == "GTECH-01" and page.inner_text("#cpPw") == "2024")
    check("message_preview", "기술창업대학원" in page.input_value("#cpMsg")
          and "GTECH-01" in page.input_value("#cpMsg") and "sanjinimall.com" in page.input_value("#cpMsg"))
    page.click('[data-act="copy"][data-copy="code"]')
    page.wait_for_timeout(400)
    clip = ""
    try:
        clip = page.evaluate("() => navigator.clipboard.readText()")
    except Exception:
        clip = ""
    report("clipboard", clip)
    check("copy_works", clip == "GTECH-01" or "복사했습니다" in page.inner_text("#admToast"))
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-admin-desk-1440.png")

    # ⑧ 담당자 화면(index.html)에 그대로 나온다 — 같은 브라우저
    team = ctx.new_page()
    team.goto(BASE + "/index.html#unimoney", wait_until="load")
    team.wait_for_timeout(700)
    team.fill("#umCode", "GTECH-01")
    team.fill("#umPw", "2024")
    team.click("#umSubmit")
    team.wait_for_timeout(700)
    team_state = team.evaluate("""() => ({
        open: !document.getElementById('umOpen').hidden,
        gate: !document.getElementById('umGate').hidden,
        um: !!document.querySelector('#umOpen .umopen__col'),
        gown: !!document.getElementById('umGown'),
        dept: (document.querySelector('.umbal__dept') || {}).innerText || '',
        lots: Array.from(document.querySelectorAll('.umg__sum')).map(e => e.innerText.replace(/\\n/g, ' ')),
        title: (document.querySelector('#umOpen .um__title') || {}).innerText || ''
    })""")
    report("team_gtech", team_state)
    check("team_gtech_opens", team_state["open"] and not team_state["gate"])
    check("team_gtech_gown_only", team_state["um"] is False and team_state["gown"] is True
          and "학위복" in team_state["title"])
    check("team_gtech_counts", any("보유 10" in s for s in team_state["lots"]))
    team.screenshot(path=OUT + "/verify-admin-team-gtech-1440.png")
    team.locator("#umOpen").screenshot(path=OUT + "/verify-admin-team-gtech-open.png")

    # A101 은 관리자에서 고친 값(잔여 340)이 그대로
    team.click("#umLock")
    team.wait_for_timeout(250)
    team.fill("#umCode", "DEMO-A101")
    team.fill("#umPw", "1234")
    team.click("#umSubmit")
    team.wait_for_timeout(600)
    check("team_a101_updated", team.inner_text(".umbal__num").strip() == "355")
    # 천 단위 콤마 — 관리자에서 12,000 으로 올리면 담당자 화면에 12,000 / 11,755 로 나온다
    page.click('#admList .adm-item[data-code="DEMO-A101"]')
    page.wait_for_timeout(250)
    page.fill("#fGranted", "12000")
    page.wait_for_timeout(150)
    page.click('[data-act="save"]')
    page.wait_for_timeout(450)
    team.click("#umLock")
    team.wait_for_timeout(250)
    team.fill("#umCode", "DEMO-A101")
    team.fill("#umPw", "1234")
    team.click("#umSubmit")
    team.wait_for_timeout(600)
    money_team = team.evaluate("""() => ({
        remain: (document.querySelector('.umbal__num') || {}).innerText || '',
        stats: Array.from(document.querySelectorAll('.umbal__stats b')).map(b => b.innerText.trim()),
        row: Array.from(document.querySelectorAll('.umtable tbody tr')[0].children).map(td => td.innerText.trim())
    })""")
    report("money_team", money_team)
    check("money_team_commas", money_team["remain"].strip() == "11,755"
          and money_team["stats"] == ["12,000", "245", "11,755"]
          and money_team["row"][2] == "-80" and money_team["row"][3] == "11,755")
    team.close()

    # ⑨ 모바일
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale="ko-KR")
    mctx.add_init_script(LOCAL_MODE_JS)
    mp = mctx.new_page()
    mp.on("pageerror", lambda e: errors.append("mobile pageerror: " + str(e)))
    mp.goto(BASE + "/admin.html", wait_until="load")
    mp.wait_for_timeout(350)
    mp.screenshot(path=OUT + "/verify-admin-mobile-gate-390.png")
    mp.fill("#admPw", "sanjini2026")
    mp.click("#admGateBtn")
    mp.wait_for_timeout(500)
    over = mp.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    report("mobile_overflow", over)
    check("mobile_no_hscroll", over["sw"] <= over["cw"] + 1)
    mp.screenshot(path=OUT + "/verify-admin-mobile-390.png")
    mp.click('#admList .adm-item[data-code="DEMO-A101"]')
    mp.wait_for_timeout(300)
    mp.evaluate("() => document.querySelector('[data-panel=\"acct\"]').scrollIntoView({block:'start'})")
    mp.wait_for_timeout(250)
    mp.screenshot(path=OUT + "/verify-admin-acct-mobile-390.png")
    mp.evaluate("() => document.querySelector('[data-panel=\"gown\"]').scrollIntoView({block:'start'})")
    mp.wait_for_timeout(250)
    mp.screenshot(path=OUT + "/verify-admin-mobile-gown-390.png")
    mctx.close()

    report("console_errors", errors)
    check("no_console_errors", not errors)

    # ============================================================ ⑩ 중복 경고 · 코드 변경 정리
    dctx = browser.new_context(viewport={"width": 1440, "height": 960},
                               device_scale_factor=1, locale="ko-KR")
    dctx.add_init_script(LOCAL_MODE_JS)
    dp = dctx.new_page()
    dp.on("console", lambda m: errors.append(f"dup {m.type}: {m.text}") if m.type == "error" else None)
    dp.on("pageerror", lambda e: errors.append("dup pageerror: " + str(e)))
    dp.on("dialog", on_dialog)

    dp.goto(BASE + "/admin.html", wait_until="load")
    dp.wait_for_timeout(400)
    dp.fill("#admPw", "sanjini2026")
    dp.click("#admGateBtn")
    dp.wait_for_timeout(450)
    check("dup_seed_list", list_codes(dp) == ["DEMO-A101", "DEMO-B202", "DEMO-C303"])

    # 새 학과로 코드·이름·비밀번호를 모두 기존 학과(DEMO-A101 공학계열 A학과)와 겹치게 넣는다
    dp.click("#admAdd")
    dp.wait_for_timeout(250)
    dp.fill("#fNameKo", "공학계열 A학과")
    dp.fill("#fCode", "demo-a101")
    dp.fill("#fPw", "1234")
    dp.wait_for_timeout(250)
    dup = dp.evaluate("""() => {
        const rd = id => {
          const n = document.getElementById(id);
          return n ? { text: n.innerText.trim(), hidden: n.hidden, soft: n.classList.contains('is-soft') } : null;
        };
        return {
          code: rd('warnCode'), name: rd('warnName'), pw: rd('warnPw'),
          codeCls: document.getElementById('fCode').className,
          nameCls: document.getElementById('fNameKo').className,
          pwCls: document.getElementById('fPw').className,
          values: { code: document.getElementById('fCode').value, pw: document.getElementById('fPw').value }
        };
    }""")
    report("dup_warn", dup)
    check("dup_code_warn", dup["code"] is not None and dup["code"]["hidden"] is False
          and "이미 사용 중인 학과 코드입니다" in dup["code"]["text"]
          and "공학계열 A학과" in dup["code"]["text"]
          and "is-warn" in dup["codeCls"])
    check("dup_code_uppercased", dup["values"]["code"] == "DEMO-A101")
    check("dup_name_warn", dup["name"] is not None and dup["name"]["hidden"] is False
          and "같은 이름의 학과가 이미 있습니다" in dup["name"]["text"]
          and "is-warn" in dup["nameCls"])
    check("dup_pw_warn", dup["pw"] is not None and dup["pw"]["hidden"] is False
          and "다른 학과" in dup["pw"]["text"] and "공학계열 A학과" in dup["pw"]["text"]
          and "비밀번호가 같습니다" in dup["pw"]["text"] and "is-warn" in dup["pwCls"])
    # 경고 문구는 입력칸 바로 아래에 붙는다
    order = dp.evaluate("""() => {
        const inCode = document.getElementById('fCode').getBoundingClientRect();
        const wCode = document.getElementById('warnCode').getBoundingClientRect();
        const inName = document.getElementById('fNameKo').getBoundingClientRect();
        const wName = document.getElementById('warnName').getBoundingClientRect();
        const inPw = document.getElementById('fPw').getBoundingClientRect();
        const wPw = document.getElementById('warnPw').getBoundingClientRect();
        return { code: wCode.top >= inCode.bottom - 1 && wCode.top - inCode.bottom < 24,
                 name: wName.top >= inName.bottom - 1 && wName.top - inName.bottom < 24,
                 pw: wPw.top >= inPw.bottom - 1 && wPw.top - inPw.bottom < 24 };
    }""")
    report("dup_warn_pos", order)
    check("dup_warn_below_inputs", order["code"] and order["name"] and order["pw"])
    dp.locator("#admGridBasic").screenshot(path=OUT + "/verify-admin-dup-warn-1440.png")
    dp.screenshot(path=OUT + "/verify-admin-dup-warn.png")

    # 코드가 겹치면 저장은 막힌다 — 목록·저장소 모두 그대로
    DIALOG_PLAN.clear()
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(400)
    blocked = dp.evaluate("""() => ({
        toast: document.getElementById('admToast').innerText.trim(),
        codes: JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]').map(d => d.code)
    })""")
    report("dup_save_blocked", blocked)
    check("dup_code_blocks_save", "이미 쓰고 있는 코드입니다" in blocked["toast"]
          and blocked["codes"] == [] and list_codes(dp) == ["DEMO-A101", "DEMO-B202", "DEMO-C303"])

    # 학과명만(공백만 다르게) 겹치면 경고가 남고, 저장할 때 한 번 더 묻는다
    dp.fill("#fCode", "DEMO-K101")
    dp.fill("#fPw", "5566")
    dp.fill("#fNameKo", "공학계열  A학과")
    dp.wait_for_timeout(220)
    space_warn = dp.evaluate("""() => ({
        name: !document.getElementById('warnName').hidden,
        nameText: document.getElementById('warnName').innerText.trim(),
        code: !document.getElementById('warnCode').hidden,
        pw: !document.getElementById('warnPw').hidden
    })""")
    report("dup_name_space", space_warn)
    check("dup_name_warn_ignores_spaces", space_warn["name"] is True and space_warn["code"] is False
          and space_warn["pw"] is False)
    dp.locator("#admGridBasic").screenshot(path=OUT + "/verify-admin-dup-name-warn-1440.png")

    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("dismiss")     # 확인창에서 ‘취소’
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(450)
    check("dup_name_confirm_cancel", "DEMO-K101" not in list_codes(dp)
          and dp.evaluate("() => (localStorage.getItem('sanjinimall.departments.v1') || '')") == "")

    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")      # 확인창에서 ‘확인’
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(600)
    check("dup_name_confirm_accept", "DEMO-K101" in list_codes(dp)
          and dp.inner_text("#admCount").startswith("학과 4곳"))

    # ⑪ 코드 변경 — 목록만이 아니라 저장소에서도 옛 코드가 지워져 중복이 남지 않는다
    dp.click('#admList .adm-item[data-code="DEMO-K101"]')
    dp.wait_for_timeout(300)
    dp.fill("#fCode", "DEMO-K102")
    dp.wait_for_timeout(200)
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("dismiss")
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(450)
    check("rename_confirm_cancel", "DEMO-K101" in list_codes(dp) and "DEMO-K102" not in list_codes(dp))

    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(700)
    renamed = dp.evaluate("""() => ({
        codes: Array.from(document.querySelectorAll('#admList .adm-item')).map(b => b.getAttribute('data-code')),
        stored: JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]').map(d => d.code),
        toast: document.getElementById('admToast').innerText.trim()
    })""")
    report("rename_result", renamed)
    check("rename_updates_list", "DEMO-K102" in renamed["codes"] and "DEMO-K101" not in renamed["codes"])
    check("rename_clears_old_in_store", "DEMO-K101" not in renamed["stored"]
          and renamed["stored"].count("DEMO-K102") == 1 and len(renamed["stored"]) == 4)

    # 새로고침해도 옛 코드가 되살아나지 않는다 (예전 버그: 두 코드가 함께 남음)
    dp.reload(wait_until="load")
    dp.wait_for_timeout(700)
    if dp.is_visible("#admGate"):
        dp.fill("#admPw", "sanjini2026")
        dp.click("#admGateBtn")
        dp.wait_for_timeout(500)
    after_reload = list_codes(dp)
    report("rename_after_reload", after_reload)
    check("rename_no_duplicate_after_reload", after_reload.count("DEMO-K102") == 1
          and "DEMO-K101" not in after_reload and len(after_reload) == 4)
    dp.evaluate("() => window.scrollTo(0,0)")
    dp.wait_for_timeout(150)
    dp.screenshot(path=OUT + "/verify-admin-dup-rename-1440.png")

    # 이름이 이미 같은 두 학과를 고칠 때는 (이름을 손대지 않았으므로) 확인창이 또 뜨지 않는다
    dp.click('#admList .adm-item[data-code="DEMO-A101"]')
    dp.wait_for_timeout(300)
    DIALOG_PLAN.clear()
    DIALOG_LOG.clear()
    dp.fill("#fGranted", "900")
    dp.wait_for_timeout(150)
    dp.click('[data-act="save"]')
    dp.wait_for_timeout(600)
    report("dialog_log", DIALOG_LOG)
    check("name_dup_no_nag_on_edit", not any("같은 이름의 학과" in m for m, _ in DIALOG_LOG)
          and "900" in dp.inner_text("#mGranted"))

    # ⑫ ‘새로 발급’ 비밀번호는 다른 학과와 겹치지 않는다
    dp.click('#admList .adm-item[data-code="DEMO-B202"]')
    dp.wait_for_timeout(300)
    dp.click('[data-act="genpw"]')
    dp.wait_for_timeout(350)
    genpw = dp.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]');
        return {
            pw: document.getElementById('fPw').value,
            others: list.filter(d => d.code !== 'DEMO-B202').map(d => d.pw),
            warn: document.getElementById('warnPw').hidden,
            cls: document.getElementById('fPw').className
        };
    }""")
    report("genpw", genpw)
    check("genpw_unique", bool(genpw["pw"]) and genpw["pw"] not in genpw["others"])
    check("genpw_no_warn", genpw["warn"] is True and "is-warn" not in genpw["cls"])

    # ⑭ 상단 학과 삭제 — 중복 학과를 스크롤 없이 지운다(맨 아래 위험 영역은 상단 바로 하나로 정리)
    dp.click('#admList .adm-item[data-code="DEMO-K102"]')
    dp.wait_for_timeout(300)
    dp.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
    dp.wait_for_timeout(250)
    del_btn = dp.evaluate("""() => {
        const b = document.querySelector('.adm-doc__acts [data-act="deldept"]');
        if (!b) return null;
        const r = b.getBoundingClientRect();
        return {
            text: b.innerText.trim(),
            cls: b.className,
            color: getComputedStyle(b).color,
            inView: r.top >= 0 && r.bottom <= window.innerHeight,
            afterSave: !!b.parentElement.querySelector('.btn--primary'),
            danger: document.querySelectorAll('.adm-danger').length,
            dangerBtns: document.querySelectorAll('[data-act="deldept"]').length
        };
    }""")
    report("top_delete_btn", del_btn)
    check("top_delete_present", del_btn is not None and del_btn["text"] == "학과 삭제")
    check("top_delete_danger_style", "btn--danger-line" in del_btn["cls"])
    check("top_delete_visible_while_scrolled", del_btn["inView"] is True)
    check("delete_single_place", del_btn["danger"] == 0 and del_btn["dangerBtns"] == 1)
    dp.evaluate("() => window.scrollTo(0,0)")
    dp.wait_for_timeout(200)
    dp.screenshot(path=OUT + "/verify-admin-delete-top-1440.png")

    # 확인창에서 ‘취소’하면 그대로 남는다
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("dismiss")
    dp.click('.adm-doc__acts [data-act="deldept"]')
    dp.wait_for_timeout(400)
    check("delete_cancel_keeps", "DEMO-K102" in list_codes(dp))

    # ‘확인’하면 목록·저장소(localStorage)에서 함께 사라지고 다음 학과가 열린다
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    dp.click('.adm-doc__acts [data-act="deldept"]')
    dp.wait_for_timeout(700)
    deleted = dp.evaluate("""() => ({
        codes: Array.from(document.querySelectorAll('#admList .adm-item')).map(b => b.getAttribute('data-code')),
        stored: JSON.parse(localStorage.getItem('sanjinimall.departments.v1') || '[]').map(d => d.code),
        count: document.getElementById('admCount').innerText.trim(),
        toast: document.getElementById('admToast').innerText.trim(),
        title: document.getElementById('admDocTitle').innerText.trim()
    })""")
    report("delete_result", deleted)
    check("delete_removes_from_list", "DEMO-K102" not in deleted["codes"] and len(deleted["codes"]) == 3)
    check("delete_removes_from_store", "DEMO-K102" not in deleted["stored"] and len(deleted["stored"]) == 3)
    check("delete_toast", "DEMO-K102" in deleted["toast"] and "삭제했습니다" in deleted["toast"])
    check("delete_opens_next", deleted["title"] not in ("", "새 학과") and deleted["count"].startswith("학과 3곳"))
    dp.reload(wait_until="load")
    dp.wait_for_timeout(700)
    if dp.is_visible("#admGate"):
        dp.fill("#admPw", "sanjini2026")
        dp.click("#admGateBtn")
        dp.wait_for_timeout(500)
    check("delete_survives_reload", "DEMO-K102" not in list_codes(dp)
          and len(list_codes(dp)) == 3)

    # ⑭ 문의 내역 탭 — 시연(로컬) 모드: 비어 있음 → 접수분 카드 → 확인 완료 → 삭제
    tabs = dp.evaluate("""() => ({
        shown: !!document.getElementById('admTabs') && document.getElementById('admTabs').offsetParent !== null,
        labels: Array.from(document.querySelectorAll('#admTabs .adm-tabs__btn')).map(b => b.innerText.trim()),
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim()
    })""")
    report("inq_tabs", tabs)
    check("inq_tabs_visible", tabs["shown"] is True
          and tabs["labels"][0] == "학과 관리" and "문의 내역" in tabs["labels"][1])

    dp.click("#admTabInq")
    dp.wait_for_timeout(500)
    local_empty = dp.evaluate("""() => ({
        inqShown: !document.getElementById('admInq').hidden,
        appHidden: document.getElementById('admApp').hidden,
        text: document.getElementById('admInqList').innerText,
        on: document.getElementById('admTabInq').classList.contains('is-on')
    })""")
    report("inq_local_empty", local_empty["text"].split("\n")[0])
    check("inq_switch_hides_depts", local_empty["inqShown"] and local_empty["appHidden"] and local_empty["on"])
    check("inq_local_empty_state", "아직 접수된 문의가 없습니다" in local_empty["text"])

    dp.evaluate("""() => localStorage.setItem('sanjinimall.inquiries.v1', JSON.stringify([{
        id: 'q1', kind: '학사 · 석사 · 박사 학위복 제작·대여', org: '간호학과', name: '김간호',
        phone: '010-2222-3333', email: 'nurse@pusan.ac.kr', items: '학사 학위복 30벌',
        due: '2월 셋째 주', size: 'M 20 · L 10', memo: '가슴 로고 자수 희망',
        status: 'new', created_at: '2026-12-14T08:30:00Z' }]))""")
    dp.click("#admInqReload")
    dp.wait_for_timeout(500)
    local_card = dp.evaluate("""() => {
        const c = document.querySelector('#admInqList .admi-card');
        if (!c) return null;
        const t = (sel) => { const e = c.querySelector(sel); return e ? e.innerText.trim() : ''; };
        return {
            id: c.getAttribute('data-id'),
            kind: t('.admi-card__kind'), st: t('.admi-card__st'), date: t('.admi-card__date'),
            org: t('.admi-card__org'), who: t('.admi-card__who'),
            meta: Array.from(c.querySelectorAll('.admi-meta__row')).map(r => r.innerText.replace(/\\n/g, ' ')),
            memo: t('.admi-card__memo'),
            tel: (c.querySelector('a[href^="tel:"]') || {}).getAttribute ? c.querySelector('a[href^="tel:"]').getAttribute('href') : '',
            mail: (c.querySelector('a[href^="mailto:"]') || {}).getAttribute ? c.querySelector('a[href^="mailto:"]').getAttribute('href') : '',
            acts: Array.from(c.querySelectorAll('.admi-card__acts button')).map(b => b.innerText.trim()),
            badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim(),
            count: document.getElementById('admInqCount').innerText.trim()
        };
    }""")
    report("inq_local_card", local_card)
    check("inq_card_fields", local_card is not None
          and local_card["org"] == "간호학과" and local_card["who"] == "김간호"
          and local_card["kind"].startswith("학사 · 석사 · 박사") and local_card["st"] == "확인 대기"
          and local_card["date"].startswith("2026.12.14")
          and any("010-2222-3333" in m for m in local_card["meta"])
          and any("nurse@pusan.ac.kr" in m for m in local_card["meta"])
          and any("학사 학위복 30벌" in m for m in local_card["meta"])
          and any("2월 셋째 주" in m for m in local_card["meta"])
          and any("M 20 · L 10" in m for m in local_card["meta"])
          and local_card["memo"] == "가슴 로고 자수 희망")
    check("inq_card_links", local_card["tel"] == "tel:01022223333" and local_card["mail"] == "mailto:nurse@pusan.ac.kr")
    check("inq_card_actions", local_card["acts"] == ["확인 완료로 표시", "삭제"])
    check("inq_badge_counts_new", local_card["badge"] == "1" and "문의 1건" in local_card["count"])
    dp.screenshot(path=OUT + "/verify-admin-inquiry-local-1440.png")

    dp.click('#admInqList [data-act="inq-toggle"]')
    dp.wait_for_timeout(600)
    local_done = dp.evaluate("""() => ({
        st: (document.querySelector('#admInqList .admi-card__st') || {}).innerText || '',
        stored: JSON.parse(localStorage.getItem('sanjinimall.inquiries.v1') || '[]')[0].status,
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim(),
        act: (document.querySelector('#admInqList [data-act="inq-toggle"]') || {}).innerText || ''
    })""")
    report("inq_local_done", local_done)
    check("inq_toggle_done", local_done["st"] == "확인 완료" and local_done["stored"] == "done"
          and local_done["badge"] == "" and "확인 완료" in local_done["act"])

    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    dp.click('#admInqList [data-act="inq-del"]')
    dp.wait_for_timeout(700)
    local_del = dp.evaluate("""() => ({
        cards: document.querySelectorAll('#admInqList .admi-card').length,
        text: document.getElementById('admInqList').innerText,
        stored: JSON.parse(localStorage.getItem('sanjinimall.inquiries.v1') || '[]').length,
        toast: document.getElementById('admToast').innerText.trim()
    })""")
    report("inq_local_deleted", local_del)
    check("inq_delete_local", local_del["cards"] == 0 and local_del["stored"] == 0
          and "아직 접수된 문의가 없습니다" in local_del["text"] and "삭제했습니다" in local_del["toast"])

    dctx.close()

    # ============================================================ 서버 모드 (모의 API)
    serr = []
    sctx = browser.new_context(viewport={"width": 1440, "height": 960}, locale="ko-KR")
    sctx.add_init_script("""window.SJ_CONFIG_OVERRIDE = {
        API_URL: '%s', API_MODE: 'supabase', API_KEY: 'test-anon-key' };""" % MOCK)
    sp = sctx.new_page()
    sp.on("console", lambda m: serr.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    sp.on("pageerror", lambda e: serr.append("pageerror: " + str(e)))
    sp.on("dialog", on_dialog)
    sp.goto(BASE + "/admin.html", wait_until="load")
    sp.wait_for_timeout(400)

    check("server_mode_chip", "서버" in sp.inner_text("#admMode"))
    check("server_no_demo_hint", not sp.is_visible("#admHint") or "sanjini2026" not in sp.inner_text("#admHint"))
    check("server_locked_no_data", "기술창업대학원" not in sp.content() and not sp.is_visible("#admApp"))

    unlock(sp, "wrong-pass")
    sp.wait_for_timeout(500)
    check("server_rejects_wrong_pw", sp.is_visible("#admGateErr") and not sp.is_visible("#admApp"))

    unlock(sp, "srv-admin")
    sp.wait_for_timeout(700)
    report("server_codes", list_codes(sp))
    check("server_login_ok", list_codes(sp) == ["GTEST-01"])
    check("server_data_only_from_api", sp.inner_text("#admDocTitle") == "기술창업대학원"
          and remain(sp) == "140")
    # 서버가 준 담당자·회계담당자·메모가 그대로 입력칸에 들어온다
    srv_ppl = sp.evaluate("""() => ({
        contact: [document.getElementById('fContactName').value, document.getElementById('fContactPhone').value,
                  document.getElementById('fContactEmail').value],
        acct: [document.getElementById('fAcctName').value, document.getElementById('fAcctPhone').value,
               document.getElementById('fAcctEmail').value],
        memo: document.getElementById('fMemo').value,
        acctLast: (() => { const s = document.querySelectorAll('#admEdit .adm-sec');
          return s.length > 0 && s[s.length - 1].getAttribute('data-panel') === 'acct'; })()
    })""")
    report("server_people", srv_ppl)
    check("server_people_from_api", srv_ppl["contact"] == ["이경선", "051-510-1421", "ksylee@pusan.ac.kr"]
          and srv_ppl["acct"] == ["박미숙", "051-510-1461", "jst@pusan.ac.kr"]
          and "연락완료 (8/7)" in srv_ppl["memo"] and srv_ppl["acctLast"] is True)
    check("server_used_fetch", "admin_login" in CALLS and "admin_list" in CALLS)
    check("server_no_localstorage", sp.evaluate(
        "() => localStorage.getItem('sanjinimall.departments.v1') === null"))

    # 서버가 준 후드·모자 수량도 그대로 입력칸에 들어온다
    srv_acc = sp.evaluate("""() => ({
        binds: Array.from(document.querySelectorAll('[data-panel="gown"] .adm-gownacc input'))
          .map(n => n.getAttribute('data-bind')),
        values: [document.getElementById('fAccHoodOrange').value,
                 document.getElementById('fAccHoodYellow').value,
                 document.getElementById('fAccCap').value]
    })""")
    report("server_acc", srv_acc)
    check("server_acc_from_api", srv_acc["values"] == ["7", "3", "9"]
          and srv_acc["binds"] == ["accessories.hood_orange", "accessories.hood_yellow", "accessories.cap"])

    sp.fill("#fGranted", "260")
    sp.fill("#fAccHoodOrange", "9")
    sp.wait_for_timeout(120)
    sp.click('[data-act="save"]')
    sp.wait_for_timeout(600)
    check("server_save_called", "admin_save" in CALLS)
    check("server_save_value", (SAVED.get("GTEST-01") or {}).get("granted") == 260)
    # 후드·모자도 admin_save payload 에 숫자로 실리고, 서버가 돌려준 값이 그대로 남는다
    sv_acc = (SAVED.get("GTEST-01") or {}).get("accessories")
    report("server_save_acc", sv_acc)
    check("server_save_accessories", sv_acc == {"hood_orange": 9, "hood_yellow": 3, "cap": 9})
    # 화면에서 대여 중을 빼도 payload 는 기존 API 계약대로 rent: 0 을 함께 보낸다
    sv_gowns = (SAVED.get("GTEST-01") or {}).get("gowns") or []
    sv_rents = [s.get("rent") for g in sv_gowns for s in (g.get("sizes") or [])]
    report("server_save_rents", sv_rents)
    check("server_save_rent_zero", len(sv_rents) == 12 and all(r == 0 for r in sv_rents))

    # 담당자 · 회계담당자 · 메모도 서버(admin_save) payload 에 빠짐없이 실린다
    sp.fill("#fAcctName", "박미숙")
    sp.fill("#fAcctEmail", "jst2@pusan.ac.kr")
    sp.fill("#fMemo", "연락완료 (12/14) · 세금계산서 담당")
    sp.wait_for_timeout(200)
    sp.click('[data-act="save"]')
    sp.wait_for_timeout(700)
    sv_ppl = SAVED.get("GTEST-01") or {}
    report("server_save_people", {"contact": sv_ppl.get("contact"), "acct": sv_ppl.get("acct"),
                                  "memo": sv_ppl.get("memo")})
    check("server_save_contact", sv_ppl.get("contact") ==
          {"name": "이경선", "phone": "051-510-1421", "email": "ksylee@pusan.ac.kr"})
    check("server_save_acct", sv_ppl.get("acct") ==
          {"name": "박미숙", "phone": "051-510-1461", "email": "jst2@pusan.ac.kr"})
    check("server_save_memo", "연락완료 (12/14)" in (sv_ppl.get("memo") or ""))
    sp.screenshot(path=OUT + "/verify-admin-server-1440.png")

    # ⑮ 문의 내역 — 서버 모드(모의 API): 잠금 해제 시 배지, 목록, 확인 완료, 삭제
    srv_badge = sp.evaluate("""() => ({
        shown: !!document.getElementById('admTabs') && document.getElementById('admTabs').offsetParent !== null,
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim()
    })""")
    report("server_inq_badge", srv_badge)
    check("server_inq_badge", srv_badge["shown"] is True and srv_badge["badge"] == "1")

    sp.click("#admTabInq")
    sp.wait_for_timeout(600)
    srv_list = sp.evaluate("""() => ({
        cards: Array.from(document.querySelectorAll('#admInqList .admi-card')).map(c => ({
            id: c.getAttribute('data-id'),
            org: (c.querySelector('.admi-card__org') || {}).innerText || '',
            who: (c.querySelector('.admi-card__who') || {}).innerText || '',
            st: (c.querySelector('.admi-card__st') || {}).innerText || '',
            date: (c.querySelector('.admi-card__date') || {}).innerText || '',
            memo: (c.querySelector('.admi-card__memo') || {}).innerText || ''
        })),
        count: document.getElementById('admInqCount').innerText.trim()
    })""")
    report("server_inq_list", srv_list)
    check("server_inq_list", len(srv_list["cards"]) == 2
          and srv_list["cards"][0]["org"] == "간호학과" and srv_list["cards"][0]["who"] == "김간호"
          and srv_list["cards"][0]["st"] == "확인 대기"
          and srv_list["cards"][1]["st"] == "확인 완료"
          and "문의 2건" in srv_list["count"] and "확인 대기 1건" in srv_list["count"])
    check("server_inq_uses_api", "admin_inquiries" in CALLS)

    sp.click('#admInqList .admi-card[data-id="11111111-1111-1111-1111-111111111111"] [data-act="inq-toggle"]')
    sp.wait_for_timeout(700)
    srv_toggled = sp.evaluate("""() => ({
        st: (document.querySelector('#admInqList .admi-card[data-id=\"11111111-1111-1111-1111-111111111111\"] .admi-card__st') || {}).innerText || '',
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim()
    })""")
    changed = [q for q in MOCK_INQ if q["id"] == "11111111-1111-1111-1111-111111111111"]
    report("server_inq_toggled", {"ui": srv_toggled, "mock": changed[0]["status"] if changed else None})
    check("server_inq_status_api", "admin_inquiry_status" in CALLS
          and changed and changed[0]["status"] == "done"
          and srv_toggled["st"] == "확인 완료" and srv_toggled["badge"] == "")

    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    sp.click('#admInqList .admi-card[data-id="22222222-2222-2222-2222-222222222222"] [data-act="inq-del"]')
    sp.wait_for_timeout(700)
    srv_del = sp.evaluate("""() => ({
        cards: document.querySelectorAll('#admInqList .admi-card').length,
        toast: document.getElementById('admToast').innerText.trim()
    })""")
    report("server_inq_deleted", {"ui": srv_del, "mock_ids": [q["id"] for q in MOCK_INQ]})
    check("server_inq_delete_api", len(MOCK_INQ) == 1
          and all(q["id"] != "22222222-2222-2222-2222-222222222222" for q in MOCK_INQ)
          and srv_del["cards"] == 1 and "삭제했습니다" in srv_del["toast"])
    sp.screenshot(path=OUT + "/verify-admin-inquiry-server-1440.png")
    sp.click("#admTabDept")
    sp.wait_for_timeout(300)

    # 서버 모드 index — 모의 API 학과로 인증, 체험 칩은 숨김
    st = sctx.new_page()
    st.goto(BASE + "/index.html#unimoney", wait_until="load")
    st.wait_for_timeout(700)
    check("server_hides_demo_chips", not st.is_visible(".umform__demo"))
    st.fill("#umCode", "GTEST-01")
    st.fill("#umPw", "4321")
    st.click("#umSubmit")
    st.wait_for_timeout(800)
    sstate = st.evaluate("""() => ({
        open: !document.getElementById('umOpen').hidden,
        remain: (document.querySelector('.umbal__num') || {}).innerText || '',
        gown: Array.from(document.querySelectorAll('.umg__sum')).map(e => e.innerText.replace(/\\n/g,' ')),
        dept: (document.querySelector('.umbal__dept') || {}).innerText || ''
    })""")
    report("server_index", sstate)
    check("server_index_auth", sstate["open"] and sstate["dept"] == "기술창업대학원")
    check("server_index_figures", sstate["remain"].strip() in ("200", "140", "260"))
    # 담당자 화면에도 서버가 준 후드·모자가 그대로 보인다
    sv_acc_tags = st.evaluate("""() => Array.from(document.querySelectorAll('#umGown .umg__acc-tag'))
        .map(t => t.innerText.replace(/\\s+/g, ' ').trim())""")
    report("server_index_acc", sv_acc_tags)
    check("server_index_acc_tags", sv_acc_tags == ["후드(주황) 7개", "후드(노랑) 3개", "모자 9개"])
    st.screenshot(path=OUT + "/verify-admin-server-team-1440.png")

    # 공개 상담 문의 — 서버 모드에서는 Supabase submit_inquiry 로 접수(이메일 사본은 뒤에서 조용히)
    st.route("https://formsubmit.co/**", lambda r: r.fulfill(
        status=200, content_type="text/html", body="<html><body>ok</body></html>"))
    st.fill("#f-name", "정교직")
    st.fill("#f-org", "사범대학 교육학과")
    st.fill("#f-phone", "010-7777-8888")
    st.fill("#f-email", "edu@pusan.ac.kr")
    st.fill("#f-items", "학위복 12벌")
    st.fill("#f-due", "1월 둘째 주")
    st.fill("#f-size", "M 8 · L 4")
    st.fill("#f-memo", "학과 로고 인쇄")
    st.check('input[name="agree"]')
    st.evaluate("() => document.querySelector('#contact').scrollIntoView({block: 'start'})")
    st.wait_for_timeout(200)
    st.click("#submitBtn")
    st.wait_for_timeout(1400)
    st_res = st.evaluate("""() => ({
        status: document.getElementById('formStatus').innerText.trim(),
        org: document.getElementById('f-org').value,
        local: localStorage.getItem('sanjinimall.inquiries.v1'),
        sending: document.getElementById('submitBtn').disabled
    })""")
    report("server_form_result", {"status": st_res["status"], "org": st_res["org"],
                                   "local": st_res["local"], "disabled": st_res["sending"]})
    check("server_form_ok", "정상 접수" in st_res["status"] and st_res["sending"] is False)
    check("server_form_reset", st_res["org"] == "")
    check("server_form_no_localstorage", st_res["local"] is None)
    posted = [q for q in MOCK_INQ if q["name"] == "정교직"]
    report("server_form_posted", posted)
    check("server_form_submit_inquiry", "submit_inquiry" in CALLS and len(posted) == 1
          and posted[0]["org"] == "사범대학 교육학과" and posted[0]["status"] == "new"
          and posted[0]["items"] == "학위복 12벌")
    st.screenshot(path=OUT + "/verify-admin-form-saved-390.png")

    # 관리자 문의 내역에 방금 접수한 문의가 새 건수와 함께 뜬다
    sp.click("#admTabInq")
    sp.wait_for_timeout(700)
    srv_new = sp.evaluate("""() => ({
        first: (document.querySelector('#admInqList .admi-card .admi-card__who') || {}).innerText || '',
        cards: document.querySelectorAll('#admInqList .admi-card').length,
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim(),
        count: document.getElementById('admInqCount').innerText.trim()
    })""")
    report("server_inq_after_form", srv_new)
    check("server_inq_after_form", srv_new["first"] == "정교직" and srv_new["cards"] == 2
          and srv_new["badge"] == "1" and "확인 대기 1건" in srv_new["count"])
    sp.click("#admTabDept")
    sp.wait_for_timeout(300)
    st.close()

    # ⑬ 서버 모드 코드 변경 — admin_save 뒤에 admin_delete 로 옛 코드까지 지운다
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    sp.fill("#fCode", "GTEST-02")
    sp.wait_for_timeout(200)
    sp.click('[data-act="save"]')
    sp.wait_for_timeout(900)
    report("server_rename_saved", list(SAVED.keys()))
    check("server_rename_save_called", CALLS.count("admin_save") >= 2)
    check("server_rename_deleted_old", "admin_delete" in CALLS and "GTEST-01" not in SAVED
          and "GTEST-02" in SAVED)
    sp.reload(wait_until="load")
    sp.wait_for_timeout(800)
    if sp.is_visible("#admGate"):
        unlock(sp, "srv-admin")
        sp.wait_for_timeout(600)
    server_codes = list_codes(sp)
    report("server_rename_codes", server_codes)
    check("server_rename_no_duplicate", server_codes == ["GTEST-02"])

    # 서버 모드 학과 삭제 — 상단 버튼 → admin_delete 로 DB에서 지운다
    sp.click('#admList .adm-item[data-code="GTEST-02"]')
    sp.wait_for_timeout(300)
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    del_calls_before = CALLS.count("admin_delete")
    sp.click('.adm-doc__acts [data-act="deldept"]')
    sp.wait_for_timeout(1000)
    server_deleted = sp.evaluate("""() => ({
        codes: Array.from(document.querySelectorAll('#admList .adm-item')).map(b => b.getAttribute('data-code')),
        count: document.getElementById('admCount').innerText.trim(),
        toast: document.getElementById('admToast').innerText.trim(),
        empty: !!document.querySelector('#admEdit .adm-empty')
    })""")
    report("server_delete", {"ui": server_deleted, "saved": list(SAVED.keys()),
                             "calls": CALLS.count("admin_delete")})
    check("server_delete_called", CALLS.count("admin_delete") > del_calls_before)
    check("server_delete_db", "GTEST-02" not in SAVED)
    check("server_delete_ui_empty", server_deleted["codes"] == [] and server_deleted["empty"] is True
          and "삭제했습니다" in server_deleted["toast"])

    # ⑯ 잠그면 문의 내역(이름·연락처)도 화면·DOM에서 사라지고 전환 탭이 숨는다
    DIALOG_PLAN.clear()
    DIALOG_PLAN.append("accept")
    sp.click("#admLock")
    sp.wait_for_timeout(700)
    after_lock = sp.evaluate("""() => ({
        gate: !document.getElementById('admGate').hidden,
        tabs: !!document.getElementById('admTabs') && document.getElementById('admTabs').offsetParent !== null,
        inqShown: !document.getElementById('admInq').hidden,
        cards: document.getElementById('admInqList').children.length,
        hasName: document.body.innerHTML.indexOf('정교직') >= 0,
        badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim()
    })""")
    report("inq_lock_clears", after_lock)
    check("inq_lock_clears", after_lock["gate"] is True and after_lock["tabs"] is False
          and after_lock["inqShown"] is False and after_lock["cards"] == 0
          and after_lock["hasName"] is False and after_lock["badge"] == "")

    report("server_console_errors", serr)
    check("server_no_console_errors", not serr)
    sctx.close()

    browser.close()
    mock_srv.shutdown()
    if static_srv:
        static_srv.shutdown()


if __name__ == "__main__":
    with sync_playwright() as pw:
        run(pw)
    if FAILURES:
        print("[FAILED] " + ", ".join(FAILURES))
        sys.exit(1)
    print("[ALL CHECKS PASSED]")
