#!/usr/bin/env python3
"""Render the site in headless Chromium and verify layout, copy, i18n and the form.

    python3 -m http.server 8099 --bind 127.0.0.1 &   # from the repository root's parent
    python3 tools/verify.py
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8099/work/univgoods-custom/index.html"
OUT = ROOT

FORBIDDEN = ["부산대", "산지니", "PNU", "후원의 집", "윙바디", "스타렉스", "봉고",
             "제습", "QR 대여", "학위수여식", "졸업식", "소개 영상"]
REQUIRED = ["상품 안내", "석·박사 학위복", "학교 점퍼", "과잠", "굿즈 각인", "행사 선물세트",
            "현장 카드", "거래명세서", "전자세금계산서", "사업자등록증", "통장사본",
            "유학생", "시안", "샘플", "받는 분"]


def report(name, value):
    print(f"[{name}] {value}")


def scroll_all(page):
    """Walk the page so every reveal / lazy image enters the viewport, then return to top."""
    page.evaluate("""async () => {
        const h = document.body.scrollHeight;
        for (let y = 0; y < h; y += 300) {
            window.scrollTo(0, y);
            await new Promise(r => setTimeout(r, 130));
        }
        window.scrollTo(0, h);
        await new Promise(r => setTimeout(r, 400));
        window.scrollTo(0, 0);
        await new Promise(r => setTimeout(r, 400));
    }""")
    page.wait_for_function("""() => Array.from(document.images).every(i => i.complete)""",
                           timeout=15000)


def run(pw):
    browser = pw.chromium.launch()
    errors, issues = [], []

    # ---------------------------------------------------------------- desktop
    ctx = browser.new_context(viewport={"width": 1440, "height": 960},
                              device_scale_factor=1, locale="ko-KR")
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    page.on("requestfailed", lambda r: issues.append(f"FAILED {r.url} :: {r.failure}"))
    page.on("response", lambda r: issues.append(f"{r.status} {r.url}") if r.status >= 400 else None)

    page.goto(URL, wait_until="load")
    page.wait_for_timeout(600)
    scroll_all(page)

    report("title", page.title())
    report("h1", page.inner_text("h1").replace("\n", " / "))
    report("sections", page.evaluate("() => Array.from(document.querySelectorAll('section[id]')).map(s => s.id)"))
    report("nav_targets_ok", page.evaluate("""() => Array.from(document.querySelectorAll('.nav a'))
        .map(a => a.getAttribute('href')).every(h => h.startsWith('#') && document.querySelector(h))"""))

    bad = page.evaluate("""() => Array.from(document.images)
        .filter(i => !i.complete || i.naturalWidth === 0)
        .map(i => i.currentSrc || i.src)""")
    report("images_broken", bad)
    report("images_total", page.evaluate("() => document.images.length"))
    report("literal_markup_in_text", page.evaluate(r"() => (document.body.innerText.match(/<\/?(br|strong|span|em|a)\b/gi) || []).slice(0, 5)"))

    # copy checks
    body = page.inner_text("body")
    html = page.content()
    report("forbidden_in_text", [w for w in FORBIDDEN if w in body])
    report("forbidden_in_html", [w for w in FORBIDDEN if w in html])
    report("required_missing", [w for w in REQUIRED if w not in body])
    report("core_cards", page.evaluate("() => document.querySelectorAll('.core__card').length"))
    report("core_titles", page.evaluate("() => Array.from(document.querySelectorAll('.core__title')).map(e => e.innerText.replace(/\\n/g, ' '))"))
    report("steps", page.evaluate("() => document.querySelectorAll('.step').length"))
    report("pay_docs", page.evaluate("() => Array.from(document.querySelectorAll('.pay__docs li')).map(e => e.innerText)"))

    # 상품 안내 · 영상 쇼케이스
    report("showcase_cards", page.evaluate("() => document.querySelectorAll('.reel').length"))
    report("showcase_titles", page.evaluate("() => Array.from(document.querySelectorAll('.reel__h')).map(e => e.innerText)"))
    report("showcase_ready", page.evaluate("() => Array.from(new Set(Array.from(document.querySelectorAll('.reel__capS')).map(e => e.innerText)))"))
    report("showcase_section_title", page.inner_text("#items .h2").replace("\n", " / "))
    report("showcase_order", page.evaluate("""() => Array.from(document.querySelectorAll('main section[id], main .core[id]'))
        .map(s => s.id)"""))
    report("showcase_pt_counts", page.evaluate("""() => Array.from(document.querySelectorAll('.reel'))
        .map(r => [r.querySelector('.reel__pts').children.length, r.querySelectorAll('.reel__detail .rd__list--react li').length])"""))

    # 04 실제 제작 사례 영상: 카드에서 바로 재생되는지
    page.wait_for_function("""() => { const v = document.querySelector('.reel__video');
        return v && v.readyState >= 1 && v.videoWidth > 0; }""", timeout=20000)
    report("gift_video", page.evaluate("""() => { const v = document.querySelector('.reel__video');
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, muted: v.muted, loop: v.loop,
                 src: (v.currentSrc || '').split('/').pop(),
                 poster: (v.poster || '').split('/').pop() }; }"""))
    report("gift_badge", page.inner_text(".reel:nth-child(4) .reel__badge"))
    report("gift_card_score", page.evaluate("""() => { const v = document.querySelector('.reel__video');
        const r = v.getBoundingClientRect(); const c = v.closest('.reel__media').getBoundingClientRect();
        return [Math.round(r.width), Math.round(r.height), Math.round(c.width), Math.round(c.height)]; }"""))
    report("items_count", page.evaluate("() => document.querySelectorAll('.item').length"))
    report("item_names", page.evaluate("() => Array.from(document.querySelectorAll('.item__name')).map(e => e.innerText)"))

    # unimoney: demo code lookup
    report("um_cards", page.evaluate("() => document.querySelectorAll('.umstep').length"))
    report("um_guard", page.evaluate("() => Array.from(document.querySelectorAll('.umguard li')).length"))
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(350)
    report("um_dept", page.inner_text(".umbal__dept"))
    report("um_remain", page.inner_text(".umbal__num") + " " + page.inner_text(".umbal__unit"))
    report("um_stats", page.inner_text(".umbal__stats").replace("\n", " | "))
    report("um_rows", page.evaluate("""() => Array.from(document.querySelectorAll('.umtable tbody tr'))
        .map(tr => Array.from(tr.children).map(td => td.innerText).join(' / '))"""))
    report("um_note", page.inner_text(".umbal__note")[:60])
    page.fill("#umCode", "demo-b202")
    page.click("#umForm button[type='submit']")
    page.wait_for_timeout(300)
    report("um_b", page.inner_text(".umbal__dept") + " / " + page.inner_text(".umbal__num"))
    report("um_b_rows", page.evaluate("() => document.querySelectorAll('.umtable tbody tr').length"))
    page.fill("#umCode", "NOPE-999")
    page.click("#umForm button[type='submit']")
    page.wait_for_timeout(300)
    report("um_unknown", page.inner_text("#umOut")[:48])
    report("um_negative_numbers", page.evaluate("() => /\\d{1,3}(,\\d{3})+\\s*원/.test(document.querySelector('.umsec').innerText)"))

    over = page.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('body *'))
          .filter(el => { const r = el.getBoundingClientRect();
                          return r.width > 0 && (r.right > w + 1 || r.left < -1); })
          .slice(0, 6).map(el => el.className || el.tagName);
    }""")
    report("overflow_desktop", over)
    report("hidden_reveals_desktop", page.evaluate("() => document.querySelectorAll('.reveal:not(.is-in)').length"))

    # i18n: every key wired in the HTML must resolve in both languages
    missing = page.evaluate("""() => {
        const keys = new Set();
        document.querySelectorAll('[data-i18n],[data-i18n-html],[data-i18n-ph],[data-i18n-aria]')
          .forEach(el => ['data-i18n','data-i18n-html','data-i18n-ph','data-i18n-aria']
            .forEach(a => { if (el.hasAttribute(a)) keys.add(el.getAttribute(a)); }));
        function langCheck(lang) {
          document.querySelector('.lang__btn[data-lang="' + lang + '"]').click();
          const out = [];
          keys.forEach(k => {
            const el = document.querySelector('[data-i18n="' + k + '"], [data-i18n-html="' + k + '"]');
            if (el && !(el.textContent || '').trim()) out.push(k);
          });
          return out;
        }
        const ko = langCheck('ko');
        const en = langCheck('en');
        document.querySelector('.lang__btn[data-lang="ko"]').click();
        return {keys: keys.size, ko, en};
    }""")
    report("i18n", missing)
    report("html_lang_after_toggle", page.get_attribute("html", "lang"))

    # EN view
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(300)
    report("en_h1", page.inner_text("h1").replace("\n", " / "))
    report("en_nav", page.inner_text(".nav").replace("\n", " | "))
    report("en_pay", page.inner_text(".pay__txt h3"))
    report("en_docs", page.inner_text(".pay__docs"))
    report("en_submit", page.inner_text("#submitBtn").strip())
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(300)
    report("en_um_title", page.inner_text("#unimoney .h2").replace("\n", " / "))
    report("en_um_dept", page.inner_text(".umbal__dept"))
    report("en_um_remain", page.inner_text(".umbal__remain").replace("\n", " "))
    report("en_um_headers", page.inner_text(".umtable thead").replace("\n", " | "))
    report("en_um_note", page.inner_text(".umbal__note")[:50])
    en_body = page.inner_text("body")
    report("en_forbidden", [w for w in ["PNU", "Pusan National", "Sanjini", "Sponsor House"] if w in en_body])
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-desktop-en.png")
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

    # product card -> quote form (item name + enquiry type)
    page.click('.item[data-item="학교 점퍼(과잠)"]')
    page.wait_for_timeout(900)
    report("form_items_after_jacket", page.input_value("#f-items"))
    report("kind_after_jacket", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))
    page.click('.item[data-item="텀블러"]')
    page.wait_for_timeout(500)
    report("form_items_after_second", page.input_value("#f-items"))
    report("kind_after_tumbler", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))

    # empty submit is blocked
    page.evaluate("() => document.getElementById('quoteForm').reset()")
    page.click("#submitBtn")
    page.wait_for_timeout(300)
    report("status_after_empty_submit", repr(page.inner_text("#formStatus").strip()))
    report("invalid_fields", page.evaluate("""() => Array.from(document.querySelectorAll('#quoteForm :invalid'))
        .map(el => el.id || el.name)"""))

    # fill + mailto
    page.fill("#f-name", "김교직")
    page.fill("#f-org", "○○대학교 ○○학과")
    page.fill("#f-phone", "010-1234-5678")
    page.fill("#f-email", "staff@example.com")
    page.fill("#f-items", "과잠 40벌")
    page.fill("#f-due", "2월 셋째 주")
    page.fill("#f-size", "M·L 각 10벌")
    page.fill("#f-memo", "로고 AI 파일 보유, 가슴 자수 희망")
    page.check('input[name="agree"]')
    page.wait_for_timeout(200)
    href = page.get_attribute("#mailtoBtn", "href")
    report("mailto_href_head", href[:90])
    report("mailto_has_body", "body=" in href and "%EA%B3%BC%EC%9E%A0" in href)

    # failure branch (network blocked) -> fallback message, no data lost
    err_before = len(errors)
    page.route("https://formsubmit.co/**", lambda route: route.abort())
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_failure", page.inner_text("#formStatus").strip()[:60])
    report("fields_kept_on_failure", page.input_value("#f-org"))
    report("expected_abort_errors", errors[err_before:])  # 의도적으로 끊은 요청의 콘솔 로그
    del errors[err_before:]
    page.screenshot(path=OUT + "/verify-form-fallback.png")

    # success branch (mocked response)
    page.unroute("https://formsubmit.co/**")
    page.route("https://formsubmit.co/**", lambda route: route.fulfill(
        status=200, content_type="application/json", body='{"success":"true","message":"ok"}'))
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_success", page.inner_text("#formStatus").strip()[:60])
    report("form_reset_after_success", page.input_value("#f-org") == "")

    # 영상 카드 → 미리보기 모달 → 문의 폼 연결
    page.evaluate("() => document.getElementById('showcase').scrollIntoView()")
    page.wait_for_timeout(700)
    page.locator("#showcase").screenshot(path=OUT + "/verify-showcase.png")
    page.click(".reel:nth-child(4) .reel__media")
    page.wait_for_timeout(600)
    report("modal_open", page.evaluate("() => !document.getElementById('reelModal').hidden"))
    report("modal_title", page.inner_text("#reelTitle"))
    report("modal_tag", page.inner_text("#reelTag"))
    report("modal_labels", page.evaluate("() => Array.from(document.querySelectorAll('#reelDetail .rd__h')).map(e => e.innerText)"))
    report("modal_compose_items", page.evaluate("() => document.querySelectorAll('#reelDetail .rd__list:not(.rd__list--react) li').length"))
    report("modal_react_points", page.evaluate("() => document.querySelectorAll('#reelDetail .rd__list--react li').length"))
    report("modal_note", page.inner_text("#reelDetail .rd__note")[:52])
    report("modal_video", page.evaluate("""() => { const v = document.querySelector('#reelMedia video');
        if (!v) return null;
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, controls: v.controls, currentTime: Math.round(v.currentTime * 10) / 10,
                 src: (v.currentSrc || '').split('/').pop() }; }"""))
    report("modal_media_size", page.evaluate("""() => { const r = document.querySelector('#reelMedia video');
        const p = document.querySelector('#reelMedia').getBoundingClientRect();
        return r ? [Math.round(r.getBoundingClientRect().width), Math.round(r.getBoundingClientRect().height),
                    Math.round(p.width), Math.round(p.height)] : null; }"""))
    report("modal_scroll_locked", page.evaluate("() => document.body.classList.contains('is-locked')"))
    page.screenshot(path=OUT + "/verify-showcase-modal.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(350)
    report("modal_closed_esc", page.evaluate("() => document.getElementById('reelModal').hidden"))
    report("modal_video_stopped", page.evaluate("() => document.querySelectorAll('#reelMedia video').length"))
    report("modal_scroll_unlocked", page.evaluate("() => !document.body.classList.contains('is-locked')"))

    page.click(".reel:nth-child(2) .reel__media")
    page.wait_for_timeout(400)
    page.click("#reelAsk")
    page.wait_for_timeout(900)
    report("modal_ask_closed", page.evaluate("() => document.getElementById('reelModal').hidden"))
    report("modal_ask_items", page.input_value("#f-items"))
    report("modal_ask_kind", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))

    # reload so the captures show the page as a first-time visitor sees it
    page.reload(wait_until="load")
    page.wait_for_timeout(500)
    scroll_all(page)
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(250)
    page.screenshot(path=OUT + "/verify-desktop.png")
    page.screenshot(path=OUT + "/verify-desktop-full.png", full_page=True)

    for sel, name in [("#services", "services"), ("#items", "items"), ("#process", "process"),
                      ("#unimoney", "unimoney"), ("#contact", "contact")]:
        page.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'start', behavior: 'instant'})", sel)
        page.wait_for_timeout(500)
        page.evaluate("() => window.scrollBy({top: -90, behavior: 'instant'})")
        page.wait_for_timeout(300)
        page.screenshot(path=OUT + f"/verify-sec-{name}.png")

    report("desktop_console_errors", errors)
    report("desktop_network_issues", [i for i in issues if "favicon" not in i])
    ctx.close()

    # ---------------------------------------------------------------- mobile
    m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
    mp = m.new_page()
    merr, missues = [], []
    mp.on("console", lambda x: merr.append(f"{x.type}: {x.text}") if x.type == "error" else None)
    mp.on("response", lambda r: missues.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    mp.goto(URL, wait_until="load")
    mp.wait_for_timeout(600)
    scroll_all(mp)

    mover = mp.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('body *'))
          .filter(el => { const r = el.getBoundingClientRect();
                          return r.width > 0 && r.right > w + 1; })
          .slice(0, 8).map(el => (el.className || el.tagName) + ' @' + Math.round(el.getBoundingClientRect().right));
    }""")
    report("overflow_mobile", mover)
    report("hidden_reveals_mobile", mp.evaluate("() => document.querySelectorAll('.reveal:not(.is-in)').length"))
    report("mobile_widths", mp.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
    report("mobile_images_broken", mp.evaluate("""() => Array.from(document.images)
        .filter(i => !i.complete || i.naturalWidth === 0).map(i => (i.currentSrc||i.src).split('/').pop())"""))

    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.screenshot(path=OUT + "/verify-mobile.png")
    mp.screenshot(path=OUT + "/verify-mobile-full.png", full_page=True)

    mp.evaluate("() => document.getElementById('showcase').scrollIntoView()")
    mp.wait_for_timeout(700)
    report("mobile_gift_video", mp.evaluate("""() => { const v = document.querySelector('.reel__video');
        if (!v) return null; const r = v.getBoundingClientRect();
        return { readyState: v.readyState, videoWidth: v.videoWidth, paused: v.paused,
                 box: [Math.round(r.width), Math.round(r.height)] }; }"""))
    mp.locator("#showcase").screenshot(path=OUT + "/verify-showcase-mobile.png")
    mp.click(".reel:nth-child(4) .reel__media")
    mp.wait_for_timeout(600)
    report("mobile_modal_video", mp.evaluate("""() => { const v = document.querySelector('#reelMedia video');
        if (!v) return null; const r = v.getBoundingClientRect();
        const m = document.querySelector('#reelMedia').getBoundingClientRect();
        return { readyState: v.readyState, paused: v.paused, controls: v.controls,
                 box: [Math.round(r.width), Math.round(r.height)], media: [Math.round(m.width), Math.round(m.height)] }; }"""))
    mp.screenshot(path=OUT + "/verify-showcase-modal-mobile.png")
    report("mobile_modal_open", mp.evaluate("() => !document.getElementById('reelModal').hidden"))
    report("mobile_modal_size", mp.evaluate("""() => { const p = document.querySelector('.modal__panel').getBoundingClientRect();
        return [Math.round(p.width), Math.round(p.height)]; }"""))
    mp.click(".modal__x")
    mp.wait_for_timeout(300)
    report("mobile_modal_closed", mp.evaluate("() => document.getElementById('reelModal').hidden"))
    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.click("#burger")
    mp.wait_for_timeout(400)
    mp.screenshot(path=OUT + "/verify-mobile-menu.png")
    report("menu_open", mp.evaluate("() => document.getElementById('nav').classList.contains('is-open')"))
    mp.click("#burger")
    mp.wait_for_timeout(250)
    report("menu_closed", not mp.evaluate("() => document.getElementById('nav').classList.contains('is-open')"))

    report("mobile_console_errors", merr)
    report("mobile_network_issues", [i for i in missues if "favicon" not in i])
    m.close()
    browser.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        run(pw)
