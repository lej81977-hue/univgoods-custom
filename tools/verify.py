#!/usr/bin/env python3
"""Render the site in headless Chromium and verify layout, assets, i18n and form.

    python3 tools/verify.py
Requires: a local server at http://127.0.0.1:8099 serving the repository root.
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8099/work/univgoods-custom/index.html"
OUT = ROOT


def report(name, value):
    print(f"[{name}] {value}")


def scroll_all(page):
    """Walk the page so lazy images enter the viewport, then wait until decoded."""
    page.evaluate("""async () => {
        const h = document.body.scrollHeight;
        for (let y = 0; y < h; y += 400) {
            window.scrollTo(0, y);
            await new Promise(r => setTimeout(r, 120));
        }
        window.scrollTo(0, 0);
        await new Promise(r => setTimeout(r, 300));
    }""")
    page.evaluate("() => document.querySelector('.footer__brand img').scrollIntoView()")
    page.wait_for_timeout(700)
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

    bad = page.evaluate("""() => Array.from(document.images)
        .filter(i => !i.complete || i.naturalWidth === 0)
        .map(i => i.currentSrc || i.src)""")
    report("images_broken", bad)
    report("images_loaded", page.evaluate("() => document.images.length"))
    report("literal_markup_in_text", page.evaluate(r"() => (document.body.innerText.match(/<\/?(br|strong|span|em|a)\b/gi) || []).slice(0, 5)"))

    # every product card and photo is actually painted with a sensible size
    small = page.evaluate("""() => Array.from(document.images)
        .filter(i => i.clientWidth < 40 || i.clientHeight < 20)
        .map(i => (i.currentSrc || '').split('/').pop() + ' ' + i.clientWidth + 'x' + i.clientHeight)""")
    report("images_tiny", small)

    # video metadata (faststart moov) without downloading the whole file
    meta = page.evaluate("""() => new Promise(res => {
        const v = document.getElementById('promoVideo');
        const done = () => res({duration: Math.round(v.duration), w: v.videoWidth, h: v.videoHeight,
                                poster: !!v.poster, error: v.error ? v.error.code : null});
        if (v.readyState >= 1) return done();
        v.addEventListener('loadedmetadata', done, {once: true});
        v.addEventListener('error', done, {once: true});
        v.preload = 'metadata'; v.load();
        setTimeout(done, 8000);
    })""")
    report("video", meta)

    played = page.evaluate("""() => new Promise(res => {
        const v = document.getElementById('promoVideo');
        const t0 = Date.now();
        const tick = () => {
            if (v.currentTime > 0.4) { v.pause(); return res({played: true, at: +v.currentTime.toFixed(2)}); }
            if (Date.now() - t0 > 12000) return res({played: false, readyState: v.readyState, error: v.error && v.error.code});
            setTimeout(tick, 200);
        };
        document.querySelector('.film__play').click();
        tick();
    })""")
    report("video_playback", played)
    report("film_overlay_hidden", page.evaluate("() => document.querySelector('.film').classList.contains('is-playing')"))
    report("film_poster_frame", page.evaluate("() => { const v = document.getElementById('promoVideo'); return {paused: v.paused, t: +v.currentTime.toFixed(2)}; }"))

    # reload so the captures below show the page as a first-time visitor sees it
    page.reload(wait_until="load")
    page.wait_for_timeout(500)
    scroll_all(page)
    report("film_overlay_default", page.evaluate("() => !document.querySelector('.film').classList.contains('is-playing')"))

    over = page.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('body *'))
          .filter(el => { const r = el.getBoundingClientRect();
                          return r.width > 0 && (r.right > w + 1 || r.left < -1); })
          .slice(0, 6).map(el => el.className || el.tagName);
    }""")
    report("overflow_desktop", over)

    missing = page.evaluate("""() => {
        const keys = new Set();
        document.querySelectorAll('[data-i18n],[data-i18n-html],[data-i18n-ph],[data-i18n-aria]')
          .forEach(el => ['data-i18n','data-i18n-html','data-i18n-ph','data-i18n-aria']
            .forEach(a => { if (el.hasAttribute(a)) keys.add(el.getAttribute(a)); }));
        function langCheck(lang) {
          document.querySelector('.lang__btn[data-lang="' + lang + '"]').click();
          const out = [];
          keys.forEach(k => {
            const el = document.querySelector('[data-i18n="' + k + '"]');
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

    # EN
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(300)
    report("en_h1", page.inner_text("h1").replace("\n", " / "))
    report("en_nav", page.inner_text(".nav").replace("\n", " | "))
    report("en_submit", page.inner_text("#submitBtn").strip())
    page.evaluate("() => window.scrollTo(0,0)")
    page.screenshot(path=OUT + "/verify-desktop-en.png")
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

    # product card -> quote form
    page.click('.item[data-item="에코백"]')
    page.wait_for_timeout(900)
    report("form_items_after_click", page.input_value("#f-items"))
    page.click('.item[data-item="텀블러"]')
    page.wait_for_timeout(400)
    report("form_items_after_second_click", page.input_value("#f-items"))

    # empty submit is blocked
    page.evaluate("() => document.getElementById('quoteForm').reset()")
    page.click("#submitBtn")
    page.wait_for_timeout(300)
    report("status_after_empty_submit", repr(page.inner_text("#formStatus").strip()))
    report("invalid_fields", page.evaluate("""() => Array.from(document.querySelectorAll('#quoteForm :invalid'))
        .map(el => el.id || el.name)"""))

    # fill
    page.fill("#f-org", "부산대학교 ○○학과")
    page.fill("#f-name", "홍길동")
    page.fill("#f-phone", "010-1234-5678")
    page.fill("#f-email", "test@example.com")
    page.fill("#f-items", "에코백 300개")
    page.fill("#f-due", "2027년 2월 학위수여식 전")
    page.fill("#f-memo", "로고 AI 파일 보유, 흰색 1도 인쇄 희망")
    page.check('input[name="agree"]')
    page.wait_for_timeout(200)
    href = page.get_attribute("#mailtoBtn", "href")
    report("mailto_href_head", href[:110])
    report("mailto_has_body", "body=" in href and "%EC%97%90%EC%BD%94%EB%B0%B1" in href)

    # failure branch (network blocked) -> fallback message, no data lost
    page.route("https://formsubmit.co/**", lambda route: route.abort())
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_failure", page.inner_text("#formStatus").strip()[:60])
    report("fields_kept_on_failure", page.input_value("#f-org"))
    page.screenshot(path=OUT + "/verify-form-fallback.png", full_page=False)

    # success branch (mocked response)
    page.unroute("https://formsubmit.co/**")
    page.route("https://formsubmit.co/**", lambda route: route.fulfill(
        status=200, content_type="application/json", body='{"success":"true","message":"ok"}'))
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_success", page.inner_text("#formStatus").strip()[:60])
    report("form_reset_after_success", page.input_value("#f-org") == "")
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-desktop.png")
    page.screenshot(path=OUT + "/verify-desktop-full.png", full_page=True)

    for sel, name in [("#custom", "custom"), ("#items", "items"), ("#process", "process"),
                      ("#gowns", "gowns"), ("#film", "film"), ("#facility", "facility"),
                      ("#contact", "contact")]:
        el = page.query_selector(sel)
        if el:
            page.evaluate("(s) => document.querySelector(s).scrollIntoView()", sel)
            page.wait_for_timeout(400)
            page.evaluate("() => window.scrollBy(0, -90)")
            page.wait_for_timeout(250)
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
    report("mobile_widths", mp.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
    report("mobile_images_broken", mp.evaluate("""() => Array.from(document.images)
        .filter(i => !i.complete || i.naturalWidth === 0).map(i => (i.currentSrc||i.src).split('/').pop())"""))

    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.screenshot(path=OUT + "/verify-mobile.png")
    mp.screenshot(path=OUT + "/verify-mobile-full.png", full_page=True)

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
