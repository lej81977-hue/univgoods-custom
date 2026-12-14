#!/usr/bin/env python3
"""Live check of https://sanjinimall.com — 배포본이 실서버(Supabase)에 붙어 있는지 확인.

    LD_LIBRARY_PATH=/workspace/.libs2 python3 tools/verify_live.py

config.js 가 실서버를 가리키므로 라이브는 '서버 모드'입니다.
  · 체험용(DEMO-*) 코드 칩은 보이지 않아야 합니다.
  · 학과 인증은 실제 발급 코드로만 됩니다. 코드·비밀번호는 저장소에 두지 않고
    환경변수로 받습니다:  SJ_DEPT_CODE=... SJ_DEPT_PW=... python3 tools/verify_live.py
    (넘기지 않으면 게이트·체험 칩 숨김·오답 거절까지만 확인합니다.)

로컬 검증(tools/verify.py)은 저장소 파일을, 이 스크립트는 배포된 라이브 페이지를 봅니다.
실패가 하나라도 있으면 exit 1.
"""
import os
import re
import sys
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://sanjinimall.com/"
CACHE_VERSION = "?v=20261214h"
# 이번 배포(학위복 보유 수량만 표시)에서 올린 style.css · app.js 캐시 버전
ASSET_VERSION = "20261214i"
DEPT_CODE = os.environ.get("SJ_DEPT_CODE", "")
DEPT_PW = os.environ.get("SJ_DEPT_PW", "")

FAILURES = []


def report(name, value):
    print(f"[{name}] {value}")


def check(name, cond):
    report(name, bool(cond))
    if not cond:
        FAILURES.append(name)


def feature_state(page):
    return page.evaluate("""() => {
        const open = document.getElementById('umOpen');
        const top = document.querySelector('#umOpen .umopen__top');
        const cs = top ? getComputedStyle(top) : null;
        const kids = top ? Array.from(top.children) : [];
        const vis = el => !!el && el.offsetParent !== null && el.getBoundingClientRect().height > 0;
        const gown = document.querySelector('#umOpen .umgown');
        const title = document.querySelector('#umOpen .um__title');
        const box = top ? top.getBoundingClientRect() : null;
        const first = kids.length ? kids[0].getBoundingClientRect() : null;
        return {
          openVisible: !!open && !open.hidden,
          gateVisible: !!document.getElementById('umGate') && !document.getElementById('umGate').hidden,
          errVisible: !!document.getElementById('umErr') && !document.getElementById('umErr').hidden,
          single: top ? top.classList.contains('um-open--single') : false,
          tracks: cs ? cs.gridTemplateColumns.split(' ').filter(Boolean).length : 0,
          children: kids.map(k => k.className),
          gownInDom: !!gown,
          gownVisible: vis(gown),
          gownCards: document.querySelectorAll('#umOpen .umg__card').length,
          gownLots: Array.from(document.querySelectorAll('#umOpen .umg__sum')).map(e => e.innerText.replace(/\\n/g, ' ')),
          gownHeads: (() => { const c = document.querySelector('#umOpen .umg__card');
            return c ? Array.from(c.querySelectorAll('th')).map(t => t.innerText.trim()) : []; })(),
          gownStates: Array.from(document.querySelectorAll('#umOpen .umg__st')).map(e => e.innerText.trim()),
          gownText: (document.querySelector('#umOpen .umgown') || {}).innerText || '',
          balInDom: !!document.querySelector('#umOpen .umbal'),
          balVisible: vis(document.querySelector('#umOpen .umbal')),
          balanceNums: document.querySelectorAll('#umOpen .umbal__num').length,
          balance: (document.querySelector('#umOpen .umbal__num') || {}).innerText || '',
          guideInDom: !!document.querySelector('#umOpen .umopen__guide'),
          title: title ? title.innerText : '',
          text: open ? open.innerText : '',
          boxLeft: box ? Math.round(box.left) : 0,
          boxWidth: box ? Math.round(box.width) : 0,
          firstLeft: first ? Math.round(first.left) : 0,
          firstWidth: first ? Math.round(first.width) : 0
        };
    }""")


def centered(state, tol=2):
    expected = state["boxLeft"] + (state["boxWidth"] - state["firstWidth"]) / 2
    return abs(state["firstLeft"] - expected) <= tol and state["firstWidth"] <= 821


def demo_chips(page):
    return page.evaluate("""() => {
        const d = document.getElementById('umDemo');
        if (!d) return { shown: false, chips: [] };
        const box = d.getBoundingClientRect();
        return {
          shown: d.offsetParent !== null && box.height > 0,
          chips: Array.from(d.querySelectorAll('.umchip')).map(c => [c.getAttribute('data-code'), c.getAttribute('data-pw')])
        };
    }""")


def unfold(page):
    if page.get_attribute("#umToggle", "aria-expanded") != "true":
        page.click("#umToggle")
        page.wait_for_timeout(700)


def run(pw):
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)

    page.goto(BASE + "?live=" + str(int(time.time())) + "#unimoney", wait_until="load")
    page.wait_for_timeout(900)

    assets = page.evaluate("""() => ({
        css: (document.querySelector('link[rel="stylesheet"]') || {}).href || '',
        js: (document.querySelector('script[src*="app.js"]') || {}).src || '',
        config: (document.querySelector('script[src*="config.js"]') || {}).src || '' })""")
    report("live_assets", assets)
    check("live_cache_version", "?v=" in assets["css"] and "?v=" in assets["js"])
    check("live_asset_version", ASSET_VERSION in assets["css"] and ASSET_VERSION in assets["js"])
    check("live_config_version", CACHE_VERSION in assets["config"])

    cfg = page.evaluate("() => ({ url: window.SJ_CONFIG.API_URL, mode: window.SJ_CONFIG.API_MODE,"
                        " pw: window.SJ_CONFIG.ADMIN_PASSWORD, store: window.SJStore.mode() })")
    report("live_config", {k: cfg[k] for k in ["url", "mode", "store"]})
    check("live_server_mode", cfg["store"] == "server" and "supabase.co" in cfg["url"]
          and cfg["mode"] == "supabase")
    check("live_no_demo_password", cfg["pw"] == "")

    fold = page.evaluate("() => document.getElementById('unimoney').classList.contains('is-open')")
    check("live_opens_from_hash", fold is True)

    chips = demo_chips(page)
    report("live_chips", {"shown": chips["shown"], "count": len(chips["chips"])})
    # 서버 모드에서는 CSS(body.is-server)로 숨기고 DOM 에는 남겨 둔다 — 화면에 보이지만 않으면 된다
    check("live_hides_demo_chips", chips["shown"] is False)
    page.locator("#umGate").screenshot(path=ROOT + "/verify-live-um-gate.png")

    # 서버 모드: 없는 체험 코드는 열리지 않는다
    if not DEPT_CODE:
        unfold(page)
        page.fill("#umCode", "DEMO-A101")
        page.fill("#umPw", "1234")
        page.click("#umSubmit")
        page.wait_for_timeout(1800)
        wrong = feature_state(page)
        report("live_bad_code", {"gate": wrong["gateVisible"], "open": wrong["openVisible"],
                                 "err": wrong["errVisible"]})
        check("live_bad_code_rejected", wrong["gateVisible"] and not wrong["openVisible"])
    else:
        # 발급된 학과 코드로 실제 인증 (환경변수로만 전달)
        unfold(page)
        page.fill("#umCode", DEPT_CODE)
        page.fill("#umPw", DEPT_PW)
        page.click("#umSubmit")
        page.wait_for_timeout(2200)
        s = feature_state(page)
        report("live_dept", {k: s[k] for k in ["single", "tracks", "gownCards", "gownLots", "gownHeads",
                                               "gownStates", "balanceNums", "balance", "title"]})
        check("live_dept_auth", s["openVisible"] and not s["gateVisible"])
        # 학위복만 쓰는 학과면 1단, 유니머니도 쓰면 유니머니 + 학위복 2단
        if s["balanceNums"] == 0:
            check("live_dept_layout", s["single"] is True and s["tracks"] == 1 and centered(s))
        else:
            check("live_dept_layout", s["single"] is False and s["tracks"] == 2)
        # 유니머니 권한이 없는 학과(학위복만)라면 유니머니 영역이 없어야 한다
        if s["balanceNums"] == 0:
            check("live_dept_um_hidden", s["balInDom"] is False and s["guideInDom"] is False
                  and not any(w in s["text"] for w in ["유니머니", "한도 부여", "선결제"]))
        check("live_dept_gown", s["gownCards"] == 3 and "학위복 보유현황" in s["text"])
        # 학위복은 사이즈 | 보유 | 상태 3열 · 상단은 ‘보유 N벌’ — 대여 중·잔여 없음
        check("live_dept_gown_table", s["gownHeads"] == ["사이즈", "보유", "상태"])
        check("live_dept_gown_lots", len(s["gownLots"]) == 3
              and all(re.fullmatch(r"보유 \d+벌", x.strip()) for x in s["gownLots"]))
        check("live_dept_gown_states", bool(s["gownStates"])
              and set(s["gownStates"]) <= {"대여 가능", "대여불가"})
        check("live_dept_no_rent_words", not any(w in s["gownText"] for w in ["대여 중", "잔여", "대여 마감"]))
        page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
        page.wait_for_timeout(300)
        page.locator("#umOpen").screenshot(path=ROOT + "/verify-live-um-dept.png")

    # 관리자 화면 — 비밀번호는 저장소에 두지 않는다(서버 모드 표시만 확인)
    adm = ctx.new_page()
    adm.goto(BASE + "admin.html?live=" + str(int(time.time())), wait_until="load")
    adm.wait_for_timeout(700)
    report("live_admin_mode", adm.inner_text("#admMode").strip())
    report("live_admin_hint", adm.inner_text("#admHint").strip())
    check("live_admin_server_chip", "서버" in adm.inner_text("#admMode"))
    check("live_admin_no_demo_hint", "sanjini2026" not in adm.inner_text("#admHint"))

    report("live_console_errors", errors)
    check("live_no_console_errors", not errors)
    ctx.close()
    browser.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        run(pw)
    if FAILURES:
        print("[FAILED] " + ", ".join(FAILURES))
        sys.exit(1)
    print("[LIVE CHECKS PASSED]")
