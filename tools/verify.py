#!/usr/bin/env python3
"""Render the site in headless Chromium and verify layout, copy, i18n and the form.

    (from /workspace) python3 -m http.server 8099 --bind 127.0.0.1 &
    python3 tools/verify.py
"""
import os
import re
import sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8099/work/univgoods-custom/index.html"
OUT = ROOT

FORBIDDEN = ["부산대", "PNU", "후원의 집", "윙바디", "스타렉스", "봉고",
             "제습", "QR 대여", "학위수여식", "졸업식", "소개 영상"]
# '산지니'는 부산대 캐릭터를 뜻할 때만 금지한다. 검색어 '산지니몰'(관리자 전용 공간)은 허용.
FORBIDDEN_PATTERNS = [("sanjini_character", re.compile(r"산지니(?!몰)"))]
ALLOWED_TERMS = ["산지니몰"]


def strip_allowed(text):
    """지우면 안 되는(=허용된) 검색어를 잠시 빼고 금지어를 검사한다."""
    for term in ALLOWED_TERMS:
        text = text.replace(term, "")
    return text


REQUIRED = ["정산", "유니머니", "학과 코드", "상품 안내", "석·박사 학위복", "학교 점퍼", "과잠", "굿즈 각인", "행사 선물세트",
            "현장 카드", "행정 서류 5종", "거래명세서", "전자세금계산서", "사업자등록증", "통장사본",
            "유학생", "시안", "샘플", "받는 분"]

# 폐기해야 할 이전 배색·장식
RETIRED_HEX = ["#c49b4b", "#c6a15b", "#dfc48c", "#8e6f34", "#0f1f38", "#0c2337", "#123049", "#fcfaf5",
               "#0e8577", "#0a6a5f", "#0d7a6e", "#14b8a6", "#0fb5a3"]
RETIRED_CLASSES = ["core__no", "core__ico", "reel__badge", "reel__film", "reel__play",
                   "reel__scene", "mmedia__play", "item__ico", "umbal__badge", "pay__ico",
                   "idx__row", "idx__head", "core__card", "core__title", "core__list", "core__desc"]


FAILURES = []


def report(name, value):
    print(f"[{name}] {value}")


def check(name, cond):
    """Print a pass/fail line; any failure makes the script exit non-zero."""
    report(name, bool(cond))
    if not cond:
        FAILURES.append(name)


def um_open(page):
    """UniMoney는 기본이 접힌 상태이므로, 조회 전에 토글을 눌러 펼친다."""
    if page.get_attribute("#umToggle", "aria-expanded") != "true":
        page.click("#umToggle")
        page.wait_for_timeout(650)


def um_fold_state(page):
    return page.evaluate("""() => {
        const sec = document.getElementById('unimoney');
        const btn = document.getElementById('umToggle');
        const body = document.getElementById('umBody');
        const inner = document.querySelector('.umquiet__inner');
        const panel = document.querySelector('#unimoney .umpanel');
        return {
          open: sec.classList.contains('is-open'),
          expanded: btn.getAttribute('aria-expanded'),
          bodyH: Math.round(body.getBoundingClientRect().height),
          innerH: Math.round(inner.getBoundingClientRect().height),
          visibility: getComputedStyle(body).visibility,
          inert: body.hasAttribute('inert'),
          panelH: Math.round(panel.getBoundingClientRect().height),
          toggleText: btn.innerText.trim()
        };
    }""")


def scroll_all(page):
    """Walk the page so lazy video and long sections are rendered, then return to top."""
    page.evaluate("""async () => {
        const h = document.body.scrollHeight;
        for (let y = 0; y < h; y += 300) {
            window.scrollTo(0, y);
            await new Promise(r => setTimeout(r, 110));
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

    # ------------------------------------------------------------ stylesheet audit
    css = open(os.path.join(ROOT, "assets/css/style.css"), encoding="utf-8").read().lower()
    html_src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    report("css_retired_hex", [h for h in RETIRED_HEX if h in css])
    report("css_retired_classes", [c for c in RETIRED_CLASSES if c in css])
    report("html_retired_classes", [c for c in RETIRED_CLASSES if c in html_src])
    report("css_old_palette", [h for h in ["#f8f7f4", "#efece6", "#1b1a18", "#66635d", "#ddd9d0", "#24302c"] if h in css])
    report("css_mint_tokens", {k: (k in css) for k in
        ["#ffffff", "#f4fdfc", "#e8fbf9", "#ccf5f0",
         "#2ec4b6", "#4fd1c5", "#38c6b9", "#0b8f84", "#0f2926",
         "#18181b", "#52525b", "#e5e7eb"]})
    report("css_serif_left", [s for s in ["UG Serif", "Noto Serif", "Georgia", "--serif", "Myeongjo"] if s in css])
    report("css_radius_values", sorted(set(re.findall(r"border-radius:\s*([^;]+);", css))))
    report("css_shadow_count", css.count("box-shadow"))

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
    report("literal_markup_in_text",
           page.evaluate(r"() => (document.body.innerText.match(/<\/?(br|strong|span|em|a)\b/gi) || []).slice(0, 5)"))

    body = page.inner_text("body")
    html = page.content()
    report("forbidden_in_text", [w for w in FORBIDDEN if w in strip_allowed(body)] +
           [n for n, p in FORBIDDEN_PATTERNS if p.search(strip_allowed(body))])
    report("forbidden_in_html", [w for w in FORBIDDEN if w in strip_allowed(html)] +
           [n for n, p in FORBIDDEN_PATTERNS if p.search(strip_allowed(html))])
    report("required_missing", [w for w in REQUIRED if w not in body])

    # '산지니몰' = 관리자 전용 공간 반영 확인
    report("sanjinimall_title", page.title())
    report("sanjinimall_meta", page.evaluate("""() => ({
        description: (document.querySelector('meta[name=\"description\"]')||{}).content || '',
        keywords: (document.querySelector('meta[name=\"keywords\"]')||{}).content || '',
        ogTitle: (document.querySelector('meta[property=\"og:title\"]')||{}).content || '',
        ogDesc: (document.querySelector('meta[property=\"og:description\"]')||{}).content || '',
        twTitle: (document.querySelector('meta[name=\"twitter:title\"]')||{}).content || '',
        twDesc: (document.querySelector('meta[name=\"twitter:description\"]')||{}).content || ''
      })"""))
    report("sanjinimall_ld", page.evaluate("""() => { const el = document.querySelector('script[type=\"application/ld+json\"]');
        if (!el) return null; try { const j = JSON.parse(el.textContent);
          return {name: j.name, alternateName: j.alternateName, desc: j.description}; } catch (e) { return 'parse_error'; } }"""))
    report("sanjinimall_visible", {
        "count_in_body_text": body.count("산지니몰"),   # 화면 문구에는 넣지 않음(0이 정상)
        "topbar": page.inner_text(".topbar__brand"),
        "footer": page.inner_text(".footer__brand p").replace("\n", " ")})
    # 화면 문구는 기존 그대로, 검색엔진용 태그에만 '산지니몰' 반영
    meta_desc = page.evaluate("() => (document.querySelector('meta[name=\"description\"]')||{}).content || ''")
    report("manager_space_phrase", "관리자 전용공간" in meta_desc)
    report("sanjini_meaning_in_meta", {"통합": "통합" in meta_desc, "지니": "지니" in meta_desc,
                                        "척척": "척척" in meta_desc, "예산·정산": "예산·정산" in meta_desc,
                                        "한 곳에 통합": "한 곳에 통합" in meta_desc})

    # 카탈로그형 구조: 히어로 요약표 / 4대 영역 인덱스
    report("hero_facts_rows", page.evaluate("() => document.querySelectorAll('.facts tbody tr').length"))
    report("hero_facts_text", page.inner_text(".facts").replace("\n", " | ")[:160])
    report("services_removed", page.evaluate("() => document.getElementById('services') === null"))
    order = page.evaluate("() => Array.from(document.querySelectorAll('main > section')).map(s => s.id)")
    report("section_order", order)
    check("section_order_expected", order == ["top", "items", "process", "contact", "unimoney"])
    check("items_second", order[1:2] == ["items"])
    check("process_third", order[2:3] == ["process"])
    check("contact_fourth", order[3:4] == ["contact"])
    check("unimoney_above_footer", page.evaluate("""() => {
        const sec = document.getElementById('unimoney');
        const foot = document.querySelector('.footer');
        return !!sec && !!foot && sec.compareDocumentPosition(foot) & Node.DOCUMENT_POSITION_FOLLOWING ? true : false; }"""))
    nav_labels = page.evaluate("() => Array.from(document.querySelectorAll('.nav a')).map(a => a.innerText.trim())")
    report("nav_labels", nav_labels)
    check("nav_simple", nav_labels == ["상품 안내", "진행 절차", "상담 · 문의"])
    nav_targets = page.evaluate("() => Array.from(document.querySelectorAll('.nav a')).map(a => a.getAttribute('href'))")
    report("nav_targets", nav_targets)
    check("nav_without_unimoney", "#unimoney" not in nav_targets)
    check("footer_menu_without_unimoney", page.evaluate("""() => Array.from(document.querySelectorAll('.footer__menu a'))
        .every(a => a.getAttribute('href') !== '#unimoney')"""))
    report("btn_radius", page.evaluate("() => getComputedStyle(document.querySelector('.btn')).borderRadius"))
    report("card_radius", page.evaluate("""() => ['.item','.step','.reel__media','.umpanel','.form','.hero__aside']
        .map(s => s + ':' + getComputedStyle(document.querySelector(s)).borderRadius)"""))
    report("head_fonts", page.evaluate("""() => ['.hero__title','.h2','.reel__h','.step h3','.facts td','.item__name']
        .map(function(s){ var f=getComputedStyle(document.querySelector(s)).fontFamily;
                          return s + ':' + (f.split(',')[0]); })"""))
    report("surfaces", page.evaluate("""() => ({ body: getComputedStyle(document.body).backgroundColor,
        hero: getComputedStyle(document.querySelector('.hero')).backgroundImage.slice(0,60),
        items: getComputedStyle(document.getElementById('items')).backgroundColor,
        unimoney: getComputedStyle(document.getElementById('unimoney')).backgroundColor,
        footer: getComputedStyle(document.querySelector('.footer')).backgroundColor,
        primaryBtn: getComputedStyle(document.querySelector('.btn--primary')).backgroundColor,
        primaryBtnInk: getComputedStyle(document.querySelector('.btn--primary')).color })"""))
    report("cards_no_shadow", page.evaluate("""() => Array.from(document.querySelectorAll('.item,.step,.reel__media,.umpanel,.form'))
        .every(el => getComputedStyle(el).boxShadow === 'none')"""))

    # 상품 안내 · 쇼케이스
    report("showcase_cards", page.evaluate("() => document.querySelectorAll('.reel').length"))
    report("showcase_titles", page.evaluate("() => Array.from(document.querySelectorAll('.reel__h')).map(e => e.innerText)"))
    report("showcase_states", page.evaluate("() => Array.from(document.querySelectorAll('.reel')).map(r => (r.querySelector('.reel__open') || r.querySelector('.reel__plateS') || {}).innerText)"))
    report("showcase_pt_counts", page.evaluate("""() => Array.from(document.querySelectorAll('.reel'))
        .map(r => [r.querySelector('.reel__pts').children.length,
                   r.querySelectorAll('.reel__detail .rd__list--react li').length])"""))
    report("showcase_frame_ratio", page.evaluate("""() => { const r = document.querySelector('.reel__media').getBoundingClientRect();
        return Math.round(r.width / r.height * 100) / 100; }"""))
    report("showcase_flags", page.evaluate("() => Array.from(document.querySelectorAll('.reel__flag')).map(e => e.innerText)"))
    report("showcase_calls", page.evaluate("() => Array.from(document.querySelectorAll('.reel__call')).map(a => a.innerText.trim() + ' ' + a.getAttribute('href'))"))
    report("gift_label", page.inner_text(".reel__open--live"))
    report("gift_label_no_muted", "무음" not in page.inner_text(".reel__open--live"))

    # 04 실제 제작 사례 영상: 카드에서 바로 재생
    page.wait_for_function("""() => { const v = document.querySelector('.reel__video');
        return v && v.readyState >= 1 && v.videoWidth > 0; }""", timeout=20000)
    report("gift_video", page.evaluate("""() => { const v = document.querySelector('.reel__video');
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, muted: v.muted, loop: v.loop,
                 src: (v.currentSrc || '').split('/').pop(),
                 poster: (v.poster || '').split('/').pop() }; }"""))
    report("gift_video_fill", page.evaluate("""() => { const v = document.querySelector('.reel__video');
        const r = v.getBoundingClientRect(); const c = v.closest('.reel__media').getBoundingClientRect();
        return [Math.round(r.width), Math.round(r.height), Math.round(c.width), Math.round(c.height)]; }"""))

    report("items_count", page.evaluate("() => document.querySelectorAll('.item').length"))
    report("item_names", page.evaluate("() => Array.from(document.querySelectorAll('.item__name')).map(e => e.innerText)"))
    report("ledger_cats", page.evaluate("() => Array.from(document.querySelectorAll('.ledger__cat span')).map(e => e.innerText)"))
    report("ledger_rows", page.evaluate("() => document.querySelectorAll('.ledger__row').length"))
    report("ledger_row_cost", page.evaluate("() => Math.round(document.querySelector('.ledger').getBoundingClientRect().height)"))
    report("ledger_row_cols", page.evaluate("() => getComputedStyle(document.querySelector('.ledger__row')).gridTemplateColumns"))
    report("moq_text", page.inner_text(".moq h3"))

    # 진행 절차 · 결제 · 서류
    report("steps", page.evaluate("() => document.querySelectorAll('.step').length"))
    report("step_titles", page.evaluate("() => Array.from(document.querySelectorAll('.step h3')).map(e => e.innerText)"))
    report("step_cols", page.evaluate("() => getComputedStyle(document.querySelector('.steps')).gridTemplateColumns"))
    report("pay_docs", page.evaluate("() => Array.from(document.querySelectorAll('.pay__doclist li')).map(e => e.innerText.replace('\\n',' '))"))
    report("pay_heading", page.inner_text(".pay__main h3"))
    check("pay_in_process", page.evaluate("() => !!document.querySelector('#process .pay')"))
    check("pay_docs_in_process", page.evaluate("() => document.querySelectorAll('#process .pay__doclist li').length") == 5)
    check("pay_out_of_unimoney", page.evaluate("() => !document.querySelector('#unimoney .pay')"))

    # 유니머니: 기본은 접힌 한 줄 → 토글로 펼침 → 코드 조회
    folded = um_fold_state(page)
    report("um_folded_default", folded)
    check("um_folded_by_default",
          folded["open"] is False and folded["expanded"] == "false" and folded["bodyH"] <= 1
          and folded["visibility"] == "hidden" and folded["inert"] is True)
    check("um_quiet_line_visible", page.evaluate("""() => {
        const bar = document.querySelector('.umquiet__bar');
        const q = document.querySelector('.umquiet__q').innerText;
        const btn = document.getElementById('umToggle').innerText;
        const r = bar.getBoundingClientRect();
        return r.height > 0 && r.height < 120 && q.indexOf('이미 등록된 학과') === 0
               && btn.indexOf('유니머니') >= 0 && btn.indexOf('열기') >= 0; }"""))
    check("um_bar_one_line_desktop", page.evaluate("""() => {
        const q = document.querySelector('.umquiet__q').getBoundingClientRect();
        const b = document.getElementById('umToggle').getBoundingClientRect();
        return Math.abs((q.top + q.height / 2) - (b.top + b.height / 2)) < 12; }"""))

    page.click("#umToggle")
    page.wait_for_timeout(700)
    unfolded = um_fold_state(page)
    report("um_after_click", unfolded)
    check("um_expands_on_click",
          unfolded["open"] is True and unfolded["expanded"] == "true" and unfolded["bodyH"] > 300
          and unfolded["visibility"] == "visible" and unfolded["inert"] is False)
    check("um_toggle_says_close", "접기" in unfolded["toggleText"])
    check("um_panel_reachable", page.evaluate("""() => {
        const inp = document.getElementById('umCode').getBoundingClientRect();
        const bar = document.querySelector('.umquiet__bar').getBoundingClientRect();
        return inp.height > 20 && inp.top > bar.bottom; }"""))

    page.click("#umToggle")
    page.wait_for_timeout(700)
    refolded = um_fold_state(page)
    report("um_after_second_click", refolded)
    check("um_collapses_again", refolded["open"] is False and refolded["bodyH"] <= 1
          and refolded["visibility"] == "hidden" and "열기" in refolded["toggleText"])
    check("um_still_on_screen_after_fold", page.evaluate("""() => {
        const r = document.querySelector('.umquiet__bar').getBoundingClientRect();
        return r.height > 0 && r.width > 0; }"""))

    # 유니머니 조회
    report("um_steps", page.evaluate("() => document.querySelectorAll('.umstep').length"))
    report("um_guard", page.evaluate("() => document.querySelectorAll('.umguard li').length"))
    report("um_section_bg", page.evaluate("() => getComputedStyle(document.getElementById('unimoney')).backgroundColor"))
    report("um_panel_bg", page.evaluate("() => getComputedStyle(document.querySelector('.umpanel')).backgroundColor"))
    um_open(page)
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(350)
    report("um_dept", page.inner_text(".umbal__dept"))
    report("um_remain", page.inner_text(".umbal__num") + " " + page.inner_text(".umbal__unit"))
    report("um_stats", page.inner_text(".umbal__stats").replace("\n", " | "))
    report("um_rows", page.evaluate("""() => Array.from(document.querySelectorAll('.umtable tbody tr'))
        .map(tr => Array.from(tr.children).map(td => td.innerText).join(' / '))"""))
    report("um_note", page.inner_text(".umbal__note")[:60])
    report("um_state_hidden", page.evaluate("() => document.getElementById('umState').hidden"))
    check("um_query_works", page.evaluate("""() => { const b = document.querySelector(".umbal__num");
        return !!b && b.innerText.trim() === "315"; }"""))
    page.fill("#umCode", "demo-b202")
    page.click("#umForm button[type='submit']")
    page.wait_for_timeout(300)
    report("um_b", page.inner_text(".umbal__dept") + " / " + page.inner_text(".umbal__num"))
    report("um_b_rows", page.evaluate("() => document.querySelectorAll('.umtable tbody tr').length"))
    page.fill("#umCode", "NOPE-999")
    page.click("#umForm button[type='submit']")
    page.wait_for_timeout(300)
    report("um_unknown", page.inner_text("#umOut")[:48])
    report("um_currency_shown", page.evaluate("() => /\\d{1,3}(,\\d{3})+\\s*원/.test(document.getElementById('unimoney').innerText)"))

    # 상담·문의
    report("contact_info_rows", page.evaluate("() => document.querySelectorAll('.cinfo tbody tr').length"))
    report("contact_info_head", page.inner_text(".cinfo").replace("\n", " | ")[:120])

    over = page.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('body *'))
          .filter(el => { const r = el.getBoundingClientRect();
                          return r.width > 0 && (r.right > w + 1 || r.left < -1); })
          .slice(0, 6).map(el => el.className || el.tagName);
    }""")
    report("overflow_desktop", over)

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
    report("i18n_missing", missing)
    report("html_lang_after_toggle", page.get_attribute("html", "lang"))
    report("i18n_placeholder_missing", page.evaluate("""() => {
        document.querySelector('.lang__btn[data-lang=\"en\"]').click();
        const bad = Array.from(document.querySelectorAll('[data-i18n-ph]'))
          .filter(el => !el.getAttribute('placeholder')).map(el => el.getAttribute('data-i18n-ph'));
        document.querySelector('.lang__btn[data-lang=\"ko\"]').click();
        return bad; }"""))

    # KO/EN 버튼: 터치 영역과 실제 클릭 수신(다른 요소에 가려지지 않는지)
    report("lang_boxes", page.evaluate("""() => Array.from(document.querySelectorAll('.lang__btn')).map(b => {
        const r = b.getBoundingClientRect();
        return [b.innerText.trim(), Math.round(r.width), Math.round(r.height)]; })"""))
    report("lang_hit_test", page.evaluate("""() => Array.from(document.querySelectorAll('.lang__btn')).map(b => {
        const r = b.getBoundingClientRect();
        const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return [b.innerText.trim(), el === b || b.contains(el)]; })"""))

    # EN 전환: 페이지 전체(정산·상품·절차·문의)가 영문으로 바뀌는지
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(400)
    report("en_page_sections", page.evaluate("""() => ({
        settlement: document.querySelector('#unimoney .h2').innerText.replace(/\\n/g, ' / '),
        umPanel: document.querySelector('.umpanel__head h3').innerText,
        pay: document.querySelector('.pay__main h3').innerText,
        showcase: Array.from(document.querySelectorAll('.reel__h')).map(e => e.innerText),
        itemsTitle: document.querySelector('#items .h3').innerText,
        process: Array.from(document.querySelectorAll('.step h3')).map(e => e.innerText),
        contact: document.querySelector('#contact .h2').innerText.replace(/\\n/g, ' / '),
        submit: document.querySelector('#submitBtn').innerText.trim(),
        nav: Array.from(document.querySelectorAll('.nav a')).map(a => a.innerText.trim())
      })"""))
    report("en_hangul_left", page.evaluate("() => (document.body.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length"))
    report("en_hangul_outside_footer", page.evaluate("""() => { const f = document.querySelector('.footer').innerText;
        const rest = document.body.innerText.replace(f, '');
        return (rest.match(/[\\uAC00-\\uD7A3]/g) || []).length; }"""))
    report("en_hangul_sample", page.evaluate("() => (document.body.innerText.match(/[^\\n]*[\\uAC00-\\uD7A3][^\\n]*/g) || []).slice(0, 8)"))
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)
    report("ko_back", page.evaluate("() => document.querySelector('#unimoney .h2').innerText.replace(/\\n/g, ' / ')"))

    # EN view
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(300)
    report("en_h1", page.inner_text("h1").replace("\n", " / "))
    report("en_nav", page.inner_text(".nav").replace("\n", " | "))
    report("en_hero_table", page.inner_text(".facts").replace("\n", " | ")[:140])
    report("en_pay", page.inner_text(".pay__main h3"))
    report("en_docs", page.inner_text(".pay__doclist").replace("\n", " | "))
    report("en_submit", page.inner_text("#submitBtn").strip())
    um_open(page)
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(300)
    report("en_um_title", page.inner_text("#unimoney .h2").replace("\n", " / "))
    report("en_um_toggle", page.inner_text("#umToggle").strip())
    report("en_um_dept", page.inner_text(".umbal__dept"))
    report("en_um_stats", page.inner_text(".umbal__stats").replace("\n", " | "))
    report("en_um_headers", page.inner_text(".umtable thead").replace("\n", " | "))
    report("en_contact", page.inner_text(".cinfo").replace("\n", " | ")[:110])
    en_body = page.inner_text("body")
    report("en_forbidden", [w for w in ["PNU", "Pusan National", "Sponsor House"] if w in en_body] +
           (["Sanjini(character)"] if re.search(r"Sanjini(?!\s*Mall)", en_body, re.I) else []))
    report("en_sanjinimall", "Sanjini Mall" in page.title())
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-desktop-en.png")
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

    # product item -> quote form
    page.click('.item[data-item="학교 점퍼(과잠)"]')
    page.wait_for_timeout(900)
    report("form_items_after_jacket", page.input_value("#f-items"))
    report("kind_after_jacket", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))
    page.click('.item[data-item="텀블러"]')
    page.wait_for_timeout(500)
    report("form_items_after_second", page.input_value("#f-items"))
    report("kind_after_tumbler", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))

    # empty submit blocked
    page.evaluate("() => document.getElementById('quoteForm').reset()")
    page.click("#submitBtn")
    page.wait_for_timeout(300)
    report("status_after_empty_submit", repr(page.inner_text("#formStatus").strip()))
    report("invalid_fields", page.evaluate("""() => Array.from(document.querySelectorAll('#quoteForm :invalid'))
        .map(el => el.id || el.name)"""))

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

    err_before = len(errors)
    net_before = len(issues)
    page.route("https://formsubmit.co/**", lambda route: route.abort())
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_failure", page.inner_text("#formStatus").strip()[:60])
    report("fields_kept_on_failure", page.input_value("#f-org"))
    del errors[err_before:]
    del issues[net_before:]  # 의도적으로 끊은 요청
    page.screenshot(path=OUT + "/verify-form-fallback.png")

    page.unroute("https://formsubmit.co/**")
    page.route("https://formsubmit.co/**", lambda route: route.fulfill(
        status=200, content_type="application/json", body='{"success":"true","message":"ok"}'))
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_success", page.inner_text("#formStatus").strip()[:60])
    report("form_reset_after_success", page.input_value("#f-org") == "")

    # 상품 카드 → 구성 모달 → 문의 폼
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
    report("modal_note", page.inner_text("#reelDetail .rd__note")[:60])
    report("modal_video", page.evaluate("""() => { const v = document.querySelector('#reelMedia video');
        if (!v) return null;
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, controls: v.controls, src: (v.currentSrc || '').split('/').pop() }; }"""))
    report("modal_media_size", page.evaluate("""() => { const r = document.querySelector('#reelMedia video');
        const p = document.querySelector('#reelMedia');
        if (!r) return null; const a = r.getBoundingClientRect(), b = p.getBoundingClientRect();
        return [Math.round(a.width), Math.round(a.height), Math.round(b.width), Math.round(b.height)]; }"""))
    report("modal_no_play_button", page.evaluate("() => document.querySelectorAll('#reelMedia .mmedia__play').length"))
    report("modal_scroll_locked", page.evaluate("() => document.body.classList.contains('is-locked')"))
    page.screenshot(path=OUT + "/verify-showcase-modal.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(350)
    report("modal_closed_esc", page.evaluate("() => document.getElementById('reelModal').hidden"))
    report("modal_video_stopped", page.evaluate("() => document.querySelectorAll('#reelMedia video').length"))
    report("modal_scroll_unlocked", page.evaluate("() => !document.body.classList.contains('is-locked')"))

    page.click(".reel:nth-child(2) .reel__media")
    page.wait_for_timeout(400)
    report("modal_placeholder_plate", page.inner_text("#reelMedia").replace("\n", " / "))
    page.click("#reelAsk")
    page.wait_for_timeout(900)
    report("modal_ask_closed", page.evaluate("() => document.getElementById('reelModal').hidden"))
    report("modal_ask_items", page.input_value("#f-items"))
    report("modal_ask_kind", page.evaluate("() => document.querySelector('input[name=\"kind\"]:checked').value"))

    # reload so captures show the page as a first-time visitor sees it
    page.reload(wait_until="load")
    page.wait_for_timeout(500)
    scroll_all(page)
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(250)
    page.screenshot(path=OUT + "/verify-desktop.png")
    page.screenshot(path=OUT + "/verify-desktop-full.png", full_page=True)

    for sel, name in [("#items", "items"), ("#process", "process"), ("#contact", "contact")]:
        page.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'start', behavior: 'instant'})", sel)
        page.wait_for_timeout(500)
        page.evaluate("() => window.scrollBy({top: -80, behavior: 'instant'})")
        page.wait_for_timeout(300)
        page.screenshot(path=OUT + f"/verify-sec-{name}.png")

    # 유니머니: 접힌 모습 → 펼친 모습
    page.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(400)
    report("um_folded_after_reload", um_fold_state(page))
    check("um_folded_after_reload_state", um_fold_state(page)["open"] is False)
    page.screenshot(path=OUT + "/verify-sec-unimoney.png")
    page.click("#umToggle")
    page.wait_for_timeout(700)
    page.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=OUT + "/verify-sec-unimoney-open.png")

    # URL 해시(#unimoney)로 들어오면 자동으로 펼쳐진다
    page.goto(URL + "#unimoney", wait_until="load")
    page.wait_for_timeout(900)
    hash_state = um_fold_state(page)
    report("um_hash_state", hash_state)
    check("um_opens_from_hash", hash_state["open"] is True and hash_state["expanded"] == "true")
    check("um_hash_in_view", page.evaluate("""() => {
        const r = document.getElementById('unimoney').getBoundingClientRect();
        return r.top < window.innerHeight && r.bottom > 0; }"""))
    page.screenshot(path=OUT + "/verify-unimoney-hash.png")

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
    report("mobile_ledger_cols", mp.evaluate("() => getComputedStyle(document.querySelector('.ledger__row')).gridTemplateColumns"))

    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.screenshot(path=OUT + "/verify-mobile.png")
    mp.screenshot(path=OUT + "/verify-mobile-full.png", full_page=True)

    mp.evaluate("() => document.getElementById('showcase').scrollIntoView()")
    mp.wait_for_timeout(700)
    mp.locator("#showcase").screenshot(path=OUT + "/verify-showcase-mobile.png")
    mp.evaluate("() => document.querySelectorAll('.reel')[3].scrollIntoView({block: 'center'})")
    mp.wait_for_timeout(900)
    report("mobile_gift_video", mp.evaluate("""() => { const v = document.querySelector('.reel__video');
        if (!v) return null; const r = v.getBoundingClientRect();
        return { readyState: v.readyState, videoWidth: v.videoWidth, paused: v.paused,
                 box: [Math.round(r.width), Math.round(r.height)] }; }"""))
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
    # 모바일 유니머니: 접힌 상태 → 탭으로 펼침
    mfold = um_fold_state(mp)
    report("mobile_um_folded", mfold)
    check("mobile_um_folded_by_default", mfold["open"] is False and mfold["bodyH"] <= 1)
    mp.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'center', behavior: 'instant'})")
    mp.wait_for_timeout(300)
    mp.screenshot(path=OUT + "/verify-mobile-unimoney.png")
    mp.tap("#umToggle")
    mp.wait_for_timeout(700)
    mopen = um_fold_state(mp)
    report("mobile_um_open", mopen)
    check("mobile_um_opens_on_tap", mopen["open"] is True and mopen["bodyH"] > 300)
    check("mobile_um_no_overflow", mp.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('#unimoney *'))
          .every(el => el.getBoundingClientRect().right <= w + 1); }"""))
    mp.screenshot(path=OUT + "/verify-mobile-unimoney-open.png")

    report("mobile_lang_boxes", mp.evaluate("""() => Array.from(document.querySelectorAll('.lang__btn')).map(b => {
        const r = b.getBoundingClientRect();
        return [b.innerText.trim(), Math.round(r.width), Math.round(r.height)]; })"""))
    report("mobile_lang_hit_test", mp.evaluate("""() => Array.from(document.querySelectorAll('.lang__btn')).map(b => {
        const r = b.getBoundingClientRect();
        const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return [b.innerText.trim(), el === b || b.contains(el)]; })"""))
    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.tap('.lang__btn[data-lang="en"]')
    mp.wait_for_timeout(400)
    report("mobile_en_title", mp.evaluate("() => document.querySelector('#unimoney .h2').innerText.replace(/\\n/g, ' / ')"))
    report("mobile_en_hangul", mp.evaluate("() => (document.body.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length"))
    mp.tap('.lang__btn[data-lang="ko"]')
    mp.wait_for_timeout(300)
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
    if FAILURES:
        print("[FAILED] " + ", ".join(FAILURES))
        sys.exit(1)
    print("[ALL CHECKS PASSED]")
