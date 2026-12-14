#!/usr/bin/env python3
"""admin.html(관리자 화면) 자동 검증 + 스크린샷.

    (권장) 그냥 실행하면 정적 서버(8099)와 모의 API(8098)를 스스로 띄웁니다.
        LD_LIBRARY_PATH=/workspace/tools-libs python3 tools/verify_admin.py

    확인하는 것
      · 잠금 전에는 학과 자료가 화면·DOM 어디에도 없다
      · 관리자 비밀번호 오류/성공, 시연 모드 저장(localStorage) 지속
      · 관리자에서 고친 유니머니·학위복이 index.html 담당자 화면에 그대로 나온다
      · 권한(학위복만) 학과는 유니머니 영역이 생기지 않는다
      · 서버 모드(API_URL 설정)에서는 fetch 로만 오가고 localStorage 를 쓰지 않는다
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
    "granted": 200, "rows": MOCK_ROWS, "gowns": MOCK_GOWNS,
}
CALLS = []
SAVED = {}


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

        token = body.get("p_token")
        if token != "srv-token":
            return self._send(401, {"ok": False, "code": "AUTH"})

        if action == "admin_list":
            return self._send(200, {"ok": True, "departments": [SAVED.get("GTEST-01", MOCK_DEPT)]})

        if action == "admin_save":
            dept = body.get("p_dept") or {}
            SAVED[dept.get("code")] = dept
            return self._send(200, {"ok": True, "dept": dept})

        if action == "admin_delete":
            SAVED.pop(body.get("p_code"), None)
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
    page.on("dialog", lambda d: d.accept())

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
    mp.evaluate("() => document.querySelector('[data-panel=\"gown\"]').scrollIntoView({block:'start'})")
    mp.wait_for_timeout(250)
    mp.screenshot(path=OUT + "/verify-admin-mobile-gown-390.png")
    mctx.close()

    report("console_errors", errors)
    check("no_console_errors", not errors)

    # ============================================================ 서버 모드 (모의 API)
    serr = []
    sctx = browser.new_context(viewport={"width": 1440, "height": 960}, locale="ko-KR")
    sctx.add_init_script("""window.SJ_CONFIG_OVERRIDE = {
        API_URL: '%s', API_MODE: 'supabase', API_KEY: 'test-anon-key' };""" % MOCK)
    sp = sctx.new_page()
    sp.on("console", lambda m: serr.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    sp.on("pageerror", lambda e: serr.append("pageerror: " + str(e)))
    sp.on("dialog", lambda d: d.accept())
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
    check("server_used_fetch", "admin_login" in CALLS and "admin_list" in CALLS)
    check("server_no_localstorage", sp.evaluate(
        "() => localStorage.getItem('sanjinimall.departments.v1') === null"))

    sp.fill("#fGranted", "260")
    sp.wait_for_timeout(120)
    sp.click('[data-act="save"]')
    sp.wait_for_timeout(600)
    check("server_save_called", "admin_save" in CALLS)
    check("server_save_value", (SAVED.get("GTEST-01") or {}).get("granted") == 260)
    # 화면에서 대여 중을 빼도 payload 는 기존 API 계약대로 rent: 0 을 함께 보낸다
    sv_gowns = (SAVED.get("GTEST-01") or {}).get("gowns") or []
    sv_rents = [s.get("rent") for g in sv_gowns for s in (g.get("sizes") or [])]
    report("server_save_rents", sv_rents)
    check("server_save_rent_zero", len(sv_rents) == 12 and all(r == 0 for r in sv_rents))
    sp.screenshot(path=OUT + "/verify-admin-server-1440.png")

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
    st.screenshot(path=OUT + "/verify-admin-server-team-1440.png")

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
