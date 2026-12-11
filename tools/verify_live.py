#!/usr/bin/env python3
"""Live check of https://sanjinimall.com — 학과 이용 항목(features)별 유니머니·학위복 노출.

    LD_LIBRARY_PATH=/workspace/.libs2 python3 tools/verify_live.py

로컬 검증(tools/verify.py)은 저장소 파일을, 이 스크립트는 배포된 라이브 페이지를 본다.
실패가 하나라도 있으면 exit 1.
"""
import os
import sys
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://sanjinimall.com/"
CACHE_VERSION = "?v=20261212a"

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
          single: top ? top.classList.contains('um-open--single') : false,
          tracks: cs ? cs.gridTemplateColumns.split(' ').filter(Boolean).length : 0,
          children: kids.map(k => k.className),
          gownInDom: !!gown,
          gownVisible: vis(gown),
          gownCards: document.querySelectorAll('#umOpen .umg__card').length,
          balInDom: !!document.querySelector('#umOpen .umbal'),
          balVisible: vis(document.querySelector('#umOpen .umbal')),
          balanceNums: document.querySelectorAll('#umOpen .umbal__num').length,
          balance: (document.querySelector('#umOpen .umbal__num') || {}).innerText || '',
          guideInDom: !!document.querySelector('#umOpen .umopen__guide'),
          title: title ? title.innerText : '',
          titleKey: title ? title.getAttribute('data-i18n') : '',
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


def unlock(page, code, pw):
    """접힌 상태를 펼치고, 게이트의 체험용 칩으로 해당 학과를 연다."""
    if page.get_attribute("#umToggle", "aria-expanded") != "true":
        page.click("#umToggle")
        page.wait_for_timeout(700)
    page.click('.umchip[data-code="%s"]' % code)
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
        js: (document.querySelector('script[src*="app.js"]') || {}).src || '' })""")
    report("live_assets", assets)
    check("live_cache_version", CACHE_VERSION in assets["css"] and CACHE_VERSION in assets["js"])

    fold = page.evaluate("() => document.getElementById('unimoney').classList.contains('is-open')")
    check("live_opens_from_hash", fold is True)

    chips = page.evaluate("""() => Array.from(document.querySelectorAll('#umDemo .umchip'))
        .map(c => [c.getAttribute('data-code'), c.getAttribute('data-pw')])""")
    report("live_chips", chips)
    check("live_chip_three", chips == [["DEMO-A101", "1234"], ["DEMO-B202", "5678"], ["DEMO-C303", "9012"]])
    page.locator("#umGate").screenshot(path=ROOT + "/verify-live-um-gate.png")

    # 케이스 1 · A101 — 유니머니 + 학위복 2단
    unlock(page, "DEMO-A101", "1234")
    a = feature_state(page)
    report("live_a101", {k: a[k] for k in ["single", "tracks", "gownVisible", "gownCards", "balance", "title"]})
    check("live_a101_both", a["openVisible"] and a["single"] is False and a["tracks"] == 2
          and a["gownVisible"] is True and a["gownCards"] == 3 and a["balVisible"] is True
          and a["balance"].strip() == "315")
    page.locator("#umOpen").screenshot(path=ROOT + "/verify-live-um-a101.png")
    page.click("#umLock")
    page.wait_for_timeout(400)

    # 케이스 2 · B202 — 학위복 보유현황은 DOM·화면 모두 없음, 1단
    unlock(page, "DEMO-B202", "5678")
    b = feature_state(page)
    report("live_b202", {k: b[k] for k in
        ["single", "tracks", "children", "gownInDom", "gownCards", "balance", "title"]})
    check("live_b202_gown_hidden", b["openVisible"] and b["gownInDom"] is False and b["gownCards"] == 0
          and "학위복 보유현황" not in b["text"])
    check("live_b202_single", b["single"] is True and b["tracks"] == 1 and centered(b))
    check("live_b202_balance", b["balance"].strip() == "180")
    page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.locator("#umOpen").screenshot(path=ROOT + "/verify-live-um-b202.png")
    page.click("#umLock")
    page.wait_for_timeout(400)

    # 케이스 3 · C303 — 유니머니 잔여·제도 안내는 DOM·화면 모두 없음, 1단
    unlock(page, "DEMO-C303", "9012")
    c = feature_state(page)
    report("live_c303", {k: c[k] for k in
        ["single", "tracks", "children", "balInDom", "balanceNums", "guideInDom", "gownCards", "title"]})
    check("live_c303_um_hidden", c["openVisible"] and c["balInDom"] is False and c["balanceNums"] == 0
          and c["guideInDom"] is False
          and not any(w in c["text"] for w in ["유니머니", "한도 부여", "선결제", "보안 · 관리 원칙"]))
    check("live_c303_gown", c["gownCards"] == 3 and "학위복 보유현황" in c["text"])
    check("live_c303_single", c["single"] is True and c["tracks"] == 1 and centered(c))
    page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.locator("#umOpen").screenshot(path=ROOT + "/verify-live-um-c303.png")

    # 영문에서도 학위복만 쓰는 학과는 학위복 문구만 나온다
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(500)
    c_en = feature_state(page)
    report("live_c303_en", {"title": c_en["title"], "titleKey": c_en["titleKey"]})
    check("live_c303_en", "Gown inventory" in c_en["title"] and "UniMoney" not in c_en["text"]
          and not any("\uac00" <= ch <= "\ud7a3" for ch in c_en["text"]))
    page.screenshot(path=ROOT + "/verify-live-um-c303-en.png")
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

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
