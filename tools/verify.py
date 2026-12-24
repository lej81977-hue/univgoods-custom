#!/usr/bin/env python3
"""Render the site in headless Chromium and verify layout, copy, i18n and the form.

    (from /workspace) python3 -m http.server 8099 --bind 127.0.0.1 &
    python3 tools/verify.py
"""
import os
import re
import sys
import urllib.parse
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8099/work/univgoods-custom/index.html"
OUT = ROOT

FORBIDDEN = ["부산대", "PNU", "후원의 집", "윙바디", "스타렉스", "봉고",
             "제습", "QR 대여", "학위수여식", "졸업식", "소개 영상",
             # 2026-12-14 사용자 요청: '과잠' 표기를 지우고 '학교 점퍼'로 통일한다
             "과잠"]
# '산지니'는 부산대 캐릭터를 뜻할 때만 금지한다. 검색어 '산지니몰'(관리자 전용 공간)은 허용.
FORBIDDEN_PATTERNS = [("sanjini_character", re.compile(r"산지니(?!몰)"))]
# 2026-12-14 사용자 요청으로 '산지니 탈인형 대여'(발전재단 기부) 카드를 넣었다.
# 그 카드가 사실을 밝혀야 하는 고유 이름만 허용하고, 나머지 화면에서는 계속 금지한다.
ALLOWED_TERMS = ["산지니몰", "산지니 탈인형", "산지니 공식 캐릭터",
                 "부산대학교 발전재단", "부산대학교 후원의 집",
                 # 2026-12-24 사용자 요청: 웰컴 기프트 카드 리드 문구에만 '산지니가 반깁니다' 허용
                 "산지니가 반깁니다"]


def strip_allowed(text):
    """지우면 안 되는(=허용된) 검색어를 잠시 빼고 금지어를 검사한다."""
    for term in ALLOWED_TERMS:
        text = text.replace(term, "")
    return text


REQUIRED = ["정산", "유니머니", "학과 코드", "상품 안내", "학사 · 석사 · 박사 학위복", "학교 점퍼", "학교 점퍼 제작", "굿즈 각인", "행사 선물세트",
            "상장케이스", "상패",
            "현장 카드", "행정 서류 6종", "거래명세서", "전자세금계산서", "사업자등록증", "통장사본", "승낙사항",
            "유학생", "시안", "샘플"]

# 폐기해야 할 이전 배색·장식
RETIRED_HEX = ["#c49b4b", "#c6a15b", "#dfc48c", "#8e6f34", "#0f1f38", "#0c2337", "#123049", "#fcfaf5",
               "#0e8577", "#0a6a5f", "#0d7a6e", "#14b8a6", "#0fb5a3"]
RETIRED_CLASSES = ["core__no", "core__ico", "reel__badge", "reel__film", "reel__play",
                   "reel__scene", "mmedia__play", "item__ico", "umbal__badge", "pay__ico",
                   "idx__row", "idx__head", "core__card", "core__title", "core__list", "core__desc"]



def grid_rows_ok(tops, expect):
    """썸네일 줄 묶음이 expect(줄별 개수)와 같고, 같은 줄 안에서 왼쪽부터 겹치지 않는지."""
    if len(tops) != sum(expect):
        return False
    i = 0
    for n in expect:
        if len(set(tops[i:i + n])) != 1:
            return False
        i += n
    return True


def grid_cells_ok(cells, expect):
    """줄별 썸네일이 왼쪽부터 순서대로 놓이고 서로 겹치지 않는지(줄 사이도 겹치지 않는다)."""
    if len(cells) != sum(expect):
        return False
    i = 0
    for n in expect:
        row = cells[i:i + n]
        for a, b in zip(row, row[1:]):
            if a["right"] > b["left"] + 1:
                return False
        i += n
    # 줄 사이 세로 겹침
    i = 0
    rows = []
    for n in expect:
        rows.append(cells[i:i + n])
        i += n
    for upper, lower in zip(rows, rows[1:]):
        if max(c["bottom"] for c in upper) > min(c["top"] for c in lower) + 1:
            return False
    return True

FAILURES = []

# config.js 는 이제 실서버(Supabase)를 가리킨다. 이 검증은 시연(로컬) 모드의
# 화면·문구·게이트 동작을 보는 것이므로, 브라우저에만 로컬 모드를 덮어쓴다.
LOCAL_MODE_JS = """window.SJ_CONFIG_OVERRIDE = {
    API_URL: '', API_MODE: 'auto', API_KEY: '', ADMIN_PASSWORD: 'sanjini2026' };"""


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
        const card = document.querySelector('.umgate__card');
        return {
          open: sec.classList.contains('is-open'),
          expanded: btn.getAttribute('aria-expanded'),
          bodyH: Math.round(body.getBoundingClientRect().height),
          innerH: Math.round(inner.getBoundingClientRect().height),
          visibility: getComputedStyle(body).visibility,
          inert: body.hasAttribute('inert'),
          gateH: card ? Math.round(card.getBoundingClientRect().height) : 0,
          toggleText: btn.innerText.trim()
        };
    }""")


def um_gate_state(page):
    """1단계 게이트 / 2단계 공개 영역의 지금 상태를 한 번에 읽는다."""
    return page.evaluate("""() => {
        const shown = el => !!el && !el.hidden && el.offsetParent !== null;
        const sec = document.getElementById('unimoney');
        const gate = document.getElementById('umGate');
        const open = document.getElementById('umOpen');
        const code = document.getElementById('umCode');
        const pw = document.getElementById('umPw');
        const err = document.getElementById('umErr');
        const bar = document.querySelector('.umquiet__bar').getBoundingClientRect();
        return {
          gateVisible: shown(gate),
          openVisible: shown(open),
          codeVisible: shown(code),
          pwVisible: shown(pw),
          pwType: pw ? pw.getAttribute('type') : '',
          errVisible: !!err && !err.hidden,
          codeValue: code ? code.value : '',
          pwValue: pw ? pw.value : '',
          text: sec.innerText,
          panelText: ['#umOut', '#umGown', '#umOpen .umopen__guide']
            .map(sel => { const el = document.querySelector(sel);
              return el && el.offsetParent !== null ? el.innerText : ''; }).join(' '),
          gownCards: document.querySelectorAll('.umg__card').length,
          gownRows: document.querySelectorAll('.umg__table tbody tr').length,
          balanceNums: document.querySelectorAll('.umbal__num').length,
          barBottom: Math.round(bar.bottom),
          codeTop: code ? Math.round(code.getBoundingClientRect().top) : 0
        };
    }""")


def um_feature_state(page):
    """학과 이용 항목(features)에 따라 어느 패널이 열렸는지, 1단/2단 배치인지 읽는다."""
    return page.evaluate("""() => {
        const open = document.getElementById('umOpen');
        const top = document.querySelector('#umOpen .umopen__top');
        const cs = top ? getComputedStyle(top) : null;
        const kids = top ? Array.from(top.children) : [];
        const vis = el => !!el && el.offsetParent !== null && el.getBoundingClientRect().height > 0;
        const gown = document.querySelector('#umOpen .umgown');
        const col = document.querySelector('#umOpen .umopen__col');
        const title = document.querySelector('#umOpen .um__title');
        const box = top ? top.getBoundingClientRect() : null;
        const first = kids.length ? kids[0].getBoundingClientRect() : null;
        return {
          openVisible: !!open && !open.hidden,
          single: top ? top.classList.contains('um-open--single') : false,
          tracks: cs ? cs.gridTemplateColumns.split(' ').filter(Boolean).length : 0,
          cols: cs ? cs.gridTemplateColumns : '',
          children: kids.map(k => k.className),
          childBoxes: kids.map(k => { const r = k.getBoundingClientRect();
            return [k.className, Math.round(r.left), Math.round(r.width)]; }),
          gownInDom: !!gown,
          gownVisible: vis(gown),
          gownCards: document.querySelectorAll('#umOpen .umg__card').length,
          gownTables: document.querySelectorAll('#umOpen .umg__table').length,
          gownHeads: document.querySelectorAll('#umOpen .umgown__head').length,
          colInDom: !!col,
          colVisible: vis(col),
          balInDom: !!document.querySelector('#umOpen .umbal'),
          balVisible: vis(document.querySelector('#umOpen .umbal')),
          balanceNums: document.querySelectorAll('#umOpen .umbal__num').length,
          guideInDom: !!document.querySelector('#umOpen .umopen__guide'),
          guideVisible: vis(document.querySelector('#umOpen .umopen__guide')),
          title: title ? title.innerText : '',
          titleKey: title ? title.getAttribute('data-i18n') : '',
          text: open ? open.innerText : '',
          boxLeft: box ? Math.round(box.left) : 0,
          boxWidth: box ? Math.round(box.width) : 0,
          firstLeft: first ? Math.round(first.left) : 0,
          firstWidth: first ? Math.round(first.width) : 0
        };
    }""")


def centered_in_single(state, tol=2):
    """1단일 때 패널이 격자 안에서 가운데로 정돈됐는지 (빈 칸 없이 폭을 다 쓰는지)."""
    expected = state["boxLeft"] + (state["boxWidth"] - state["firstWidth"]) / 2
    return abs(state["firstLeft"] - expected) <= tol and state["firstWidth"] <= 821 \
        and state["firstWidth"] >= min(state["boxWidth"], 820) - 2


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
    ctx.add_init_script(LOCAL_MODE_JS)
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
        .map(a => a.getAttribute('href')).every(h => h.startsWith('https://') || (h.startsWith('#') && document.querySelector(h)))"""))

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
    # 2026-12-14 사용자 요청: 상단 바는 '…위한 공간', 로고 옆 중복 표기는 제거
    check("topbar_wording_space",
          page.inner_text(".topbar__brand") == "대학 굿즈 전문 기업 · 학과·행사 담당자를 위한 공간")
    check("brand_tag_removed", page.evaluate("() => !document.querySelector('.brand__tag')"))
    # 2026-12-14 사용자 요청: 영문 로고 옆에 한글 '유니브굿즈' 표기 (데스크톱·모바일 모두 노출)
    brand_name_d = page.evaluate("""() => {
        const n = document.querySelector('.brand__name');
        if (!n) return null;
        const logo = document.querySelector('.brand__logo');
        const tools = document.querySelector('.header__tools');
        const r = n.getBoundingClientRect(), l = logo.getBoundingClientRect();
        const t = tools.getBoundingClientRect();
        const cs = getComputedStyle(n);
        return { text: n.innerText.trim(), display: cs.display, visibility: cs.visibility,
                 w: Math.round(r.width), h: Math.round(r.height), fontSize: cs.fontSize,
                 rightOfLogo: Math.round(r.left - l.right),
                 clearOfTools: Math.round(t.left - r.right),
                 clipped: n.scrollWidth - n.clientWidth,
                 lines: Math.round(r.height / parseFloat(cs.lineHeight || r.height)) };
    }""")
    report("brand_name_desktop", brand_name_d)
    check("brand_name_desktop_ok",
          brand_name_d is not None and brand_name_d["text"] == "유니브굿즈"
          and brand_name_d["display"] != "none" and brand_name_d["visibility"] == "visible"
          and brand_name_d["w"] > 0 and brand_name_d["h"] > 0
          and brand_name_d["rightOfLogo"] >= 4 and brand_name_d["clearOfTools"] >= 8
          and brand_name_d["clipped"] <= 0)
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(250)
    page.screenshot(path=OUT + "/verify-header-1440.png",
                    clip={"x": 0, "y": 0, "width": 1440, "height": 130})
    # 2026-12-14 사용자 요청: Hero '한눈 요약' 표 삭제 — 표가 없고, 서류 6종은 진행 절차에 그대로 남는다
    check("hero_summary_removed", page.evaluate("""() => document.querySelector('.hero__aside') === null
        && document.querySelector('.facts') === null
        && document.getElementById('sumCap') === null"""))

    # 2026-12-14 사용자 요청: PC 첫 화면 오른쪽 '상품 안내 바로가기' 3종 + 화살표 대신 키캡 클릭
    sc = page.evaluate("""() => {
        const box = document.querySelector('.hero__shortcuts');
        if (!box) return null;
        const rows = Array.from(box.querySelectorAll('a.shortcut'));
        const rb = box.getBoundingClientRect();
        const heroIn = document.querySelector('.hero__in');
        const heroInB = heroIn.getBoundingClientRect();
        const textB = document.querySelector('.hero__text').getBoundingClientRect();
        return {
          title: (box.querySelector('.shortcuts__title') || {}).innerText || '',
          names: rows.map(a => a.querySelector('.shortcut__name').innerText.trim()),
          hrefs: rows.map(a => a.getAttribute('href')),
          targets: rows.map(a => a.getAttribute('target')),
          rels: rows.map(a => a.getAttribute('rel')),
          keycaps: rows.map(a => { const k = a.querySelector('.keycap');
            return k ? k.innerText.trim() : null; }),
          keycapImgs: rows.map(a => {
            const im = a.querySelector('.keycap__box');
            const kb = a.querySelector('.keycap');
            if (!im || !kb) return null;
            const r = im.getBoundingClientRect(), kr = kb.getBoundingClientRect();
            return {
              src: (im.getAttribute('src') || '').split('/').pop(),
              alt: im.getAttribute('alt'),
              loaded: im.complete && im.naturalWidth > 0,
              nat: [im.naturalWidth, im.naturalHeight],
              box: [Math.round(r.width), Math.round(r.height)],
              inside: r.left >= kr.left - 1 && r.right <= kr.right + 1
                      && r.top >= kr.top - 1 && r.bottom <= kr.bottom + 1
            };
          }),
          keycapBoxes: Array.from(box.querySelectorAll('.keycap')).map(k => {
            const k2 = k.getBoundingClientRect();
            return [Math.round(k2.width), Math.round(k2.height)]; }),
          rowBoxes: rows.map(a => { const r = a.getBoundingClientRect();
            return [Math.round(r.left), Math.round(r.width), Math.round(r.height)]; }),
          arrows: box.innerText.match(/[\u2192\u2197\u25b6\u203a]/g) || [],
          cols: getComputedStyle(heroIn).gridTemplateColumns.split(' ').filter(Boolean).length,
          left: Math.round(rb.left), right: Math.round(rb.right), width: Math.round(rb.width),
          top: Math.round(rb.top),
          sideBySide: rb.left >= textB.right - 8 && rb.top < textB.bottom && rb.bottom > textB.top,
          inHero: document.querySelector('.hero').contains(box),
          insideWrap: rb.right <= heroInB.right + 1 && rb.left >= heroInB.left - 1,
          overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }""")
    report("hero_shortcuts", sc)
    check("hero_shortcuts_present",
          sc is not None and sc["title"] == "상품 안내 바로가기" and sc["inHero"] is True)
    check("hero_shortcuts_three",
          sc is not None and sc["names"] == ["오피스용품", "홍보물품", "학교몰 네이버스마트스토어"])
    check("hero_shortcuts_links",
          sc is not None and sc["hrefs"] == [
              "https://univgoods.kr/shop/list.php?cate=902",
              "https://univgoods.kr",
              "https://smartstore.naver.com/univgoods"]
          and all(t == "_blank" for t in sc["targets"])
          and all("noopener" in (r or "") for r in sc["rels"]))
    # 2026-12-14 사용자 요청: 숫자 키캡 → 유니브굿즈 포장상자 로고(흰 상자 그대로, 리본만 파랑·주황·노랑)
    #   [#13168] 상품 안내 바로가기에 유니브굿즈 포장상자 로고를 파랑 주황 노랑으로
    #   [#13183] 박스는 흰색 그대로고 리본만
    ki = (sc or {}).get("keycapImgs") or []
    check("hero_shortcuts_keycap_boxes",
          sc is not None and len(ki) == 3
          and [i and i["src"] for i in ki] == ["box-blue.png", "box-orange.png", "box-yellow.png"]
          and all(i and i["loaded"] and i["alt"] == "" and i["inside"] for i in ki)
          and all(i and i["nat"][0] >= 2 * i["box"][0] for i in ki)
          and all(w >= 34 and h >= 34 for w, h in sc["keycapBoxes"])
          and all(b[2] >= 44 for b in sc["rowBoxes"]))
    check("hero_shortcuts_no_numbers", sc is not None and sc["keycaps"] == ["", "", ""])
    # 키캡 이미지 세 장이 실제로 파랑 · 주황 · 노랑 리본인지 픽셀로 확인한다.
    ribbons = page.evaluate("""async () => {
        const load = src => new Promise(res => { const im = new Image();
          im.onload = () => res(im); im.onerror = () => res(null); im.src = src; });
        const names = ['box-blue.png', 'box-orange.png', 'box-yellow.png'];
        const out = [];
        for (const n of names) {
          const im = await load('assets/img/' + n);
          if (!im) { out.push(null); continue; }
          const c = document.createElement('canvas');
          c.width = im.naturalWidth; c.height = im.naturalHeight;
          const ctx = c.getContext('2d');
          ctx.drawImage(im, 0, 0);
          const d = ctx.getImageData(0, 0, c.width, c.height).data;
          let hueSum = 0, hueW = 0, white = 0, opaque = 0;
          for (let i = 0; i < d.length; i += 4) {
            const a = d[i + 3];
            if (a < 200) continue;
            opaque++;
            const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255;
            const mx = Math.max(r, g, b), mn = Math.min(r, g, b), df = mx - mn;
            const s = mx === 0 ? 0 : df / mx;
            if (mx > 0.80 && s < 0.12) { white++; continue; }
            if (s < 0.25 || mx < 0.20) continue;
            let h = 0;
            if (mx === r) h = 60 * (((g - b) / df) % 6);
            else if (mx === g) h = 60 * ((b - r) / df + 2);
            else h = 60 * ((r - g) / df + 4);
            if (h < 0) h += 360;
            /* 채도·명도로 가중해 평균을 낸다 — 가장자리 번짐 픽셀에 흔들리지 않도록 */
            const wt = s * mx;
            hueSum += h * wt; hueW += wt;
          }
          out.push({ name: n, hue: hueW ? Math.round(hueSum / hueW) : null,
                     whitePct: opaque ? Math.round(100 * white / opaque) : 0 });
        }
        return out;
    }""")
    report("keycap_ribbon_hues", ribbons)
    check("keycap_ribbon_colors",
          len(ribbons) == 3 and all(r for r in ribbons)
          # 흰색 상자 면이 이미지의 상당 부분을 차지한다 (박스는 흰색 그대로)
          and all(r["whitePct"] >= 25 for r in ribbons)
          # 리본 색: 파랑 200~230° · 주황 15~45° · 노랑 45~62°
          and ribbons[0]["hue"] is not None and 200 <= ribbons[0]["hue"] <= 230
          and ribbons[1]["hue"] is not None and 12 <= ribbons[1]["hue"] <= 38
          and ribbons[2]["hue"] is not None and 40 <= ribbons[2]["hue"] <= 60)
    check("hero_shortcuts_no_arrows", sc is not None and sc["arrows"] == [])
    # 2026-12-14 사용자 요청: Hero 오른쪽 버튼을 '대표 상품 안내'로 바꾸고 이 페이지의 #items 로 바로 연결
    hcta = page.evaluate("""() => {
        const b = document.querySelector('.hero__cta a[data-i18n="hero.cta2"]');
        const t = document.getElementById('items');
        return b ? {
          text: b.innerText.trim(), href: b.getAttribute('href'),
          target: b.getAttribute('target'), rel: b.getAttribute('rel'),
          inPage: b.getAttribute('href') === '#items' && !!t,
          targetExists: !!t && Math.round(t.getBoundingClientRect().height) > 0,
          besideCta1: !!document.querySelector('.hero__cta a[data-i18n="hero.cta1"]')
        } : null;
    }""")
    report("hero_cta2", hcta)
    check("hero_cta2_label", hcta is not None and hcta["text"] == "대표 상품 안내")
    check("hero_cta2_links_items", hcta is not None and hcta["inPage"] is True
          and hcta["targetExists"] is True and hcta["target"] is None and hcta["rel"] is None)
    # 실제 클릭으로 #items 섹션까지 내려가는지 (주소 해시 + 섹션이 화면 안에 들어오는지)
    page.click('.hero__cta a[data-i18n="hero.cta2"]')
    page.wait_for_timeout(700)
    hgoto = page.evaluate("""() => {
        const t = document.getElementById('items');
        const r = t.getBoundingClientRect();
        return { hash: location.hash, top: Math.round(r.top), inView: r.top < window.innerHeight && r.bottom > 0,
                 scrollY: Math.round(window.scrollY) };
    }""")
    report("hero_cta2_jump", hgoto)
    check("hero_cta2_jumps_to_items", hgoto["hash"] == "#items" and hgoto["inView"] is True
          and hgoto["scrollY"] > 200)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(250)
    check("hero_shortcuts_two_columns",
          sc is not None and sc["cols"] == 2 and sc["sideBySide"] is True
          and sc["width"] >= 260 and sc["insideWrap"] is True)
    # 1440 화면 캡처 (첫 화면 오른쪽 카드 확인용)
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-hero-1440.png",
                    clip={"x": 0, "y": 0, "width": 1440, "height": 760})
    check("process_docs_six", page.evaluate("""() => {
        const li = Array.from(document.querySelectorAll('#process .pay__doclist li')).map(el => el.innerText.trim());
        return li.length === 6 && li.some(t => t.indexOf('견적서') >= 0) && li.some(t => t.indexOf('승낙사항') >= 0); }"""))
    check("acceptance_form_everywhere", page.evaluate("""() => {
        const c = document.querySelector('#contact [data-i18n=\"ct.docsv\"]').innerText;
        const li = Array.from(document.querySelectorAll('#process .pay__doclist li')).map(el => el.innerText);
        return c.indexOf('승낙사항') >= 0 && li.some(t => t.indexOf('승낙사항') >= 0); }"""))
    # 화면 문구는 기존 그대로, 검색엔진용 태그에만 '산지니몰' 반영
    meta_desc = page.evaluate("() => (document.querySelector('meta[name=\"description\"]')||{}).content || ''")
    report("manager_space_phrase", "관리자 전용공간" in meta_desc)
    report("sanjini_meaning_in_meta", {"통합": "통합" in meta_desc, "지니": "지니" in meta_desc,
                                        "척척": "척척" in meta_desc, "예산·정산": "예산·정산" in meta_desc,
                                        "한 곳에 통합": "한 곳에 통합" in meta_desc})

    # 섹션 순서: Hero · 진행 절차 · 상품 안내 · 상담·문의 · 유니머니
    report("services_removed", page.evaluate("() => document.getElementById('services') === null"))
    order = page.evaluate("() => Array.from(document.querySelectorAll('main > section')).map(s => s.id)")
    report("section_order", order)
    check("section_order_expected", order == ["top", "process", "items", "contact", "unimoney"])
    check("process_second", order[1:2] == ["process"])
    check("items_third", order[2:3] == ["items"])
    # 2026-12-14 사용자 요청: #items 상단 중복 바로가기 버튼 2개(판촉물 사이트 / 기존 상품·스마트스토어) 삭제
    report("items_top_links", page.evaluate("""() => {
        const head = document.querySelector('#items .sec__head');
        return { secLinks: document.querySelectorAll('.sec__links').length,
                 headLinks: Array.from(head.querySelectorAll('a')).map(a => a.innerText.trim() + ' ' + a.getAttribute('href')),
                 storeLinks: document.querySelectorAll('#items a[href*=\"smartstore.naver.com\"]').length }; }"""))
    check("items_top_links_removed", page.evaluate("""() => {
        const head = document.querySelector('#items .sec__head');
        const links = Array.from(head.querySelectorAll('a'));
        return document.querySelectorAll('.sec__links').length === 0
            && links.length === 1 && links[0].getAttribute('href') === 'https://univgoods.kr'
            && head.innerText.indexOf('판촉물 사이트') < 0
            && head.innerText.indexOf('기존 상품 찾기') < 0; }"""))
    # 2026-12-14 사용자 요청: #items 제목도 '대표 상품 안내' — 외부 쇼핑몰 링크는 그대로 둔다
    check("items_title_copy", page.evaluate("""() => {
        const h = document.querySelector('#items .sec__head .h2');
        const a = h ? h.querySelector('a') : null;
        return !!h && h.innerText.trim() === '대표 상품 안내'
            && !!a && a.getAttribute('href') === 'https://univgoods.kr';
    }"""))
    # 2026-12-14 사용자 요청: '세부 품목 / 취급 품목 한눈에' 영역을 통째로 삭제
    report("catalog_left", page.evaluate("""() => ({
        grids: document.querySelectorAll('#itemGrid').length,
        ledger: document.querySelectorAll('.ledger, .ledger__row, .ledger__cat, .ledger__chips').length,
        subhead: document.querySelectorAll('.subhead').length,
        chips: document.querySelectorAll('.item, .item__name').length })"""))
    check("catalog_removed", page.evaluate("""() => document.querySelectorAll('#itemGrid, .ledger, .ledger__row, .subhead, .item').length === 0
        && document.body.innerText.indexOf('취급 품목 한눈에') < 0
        && document.body.innerText.indexOf('세부 품목') < 0
        && document.body.innerText.indexOf('기존 상품 찾기') < 0"""))
    check("items_store_link_inside_detail_only", page.evaluate("""() => {
        const links = Array.from(document.querySelectorAll('#items a[href*=\"smartstore.naver.com\"]'));
        return links.length === 1 && links[0].closest('.reel__detail') !== null; }"""))
    # 2026-12-14 사용자 요청: 사이트 전체 텍스트에서 화살표 문자(U+2190-U+21FF 등) 제거
    arrow_hits = page.evaluate("""() => {
        const re = /[\u2190-\u21FF\u25B6\u25B8\u203A\u00BB\u27A1\u27F6]/;
        const t = document.body.innerText;
        return { count: (t.match(new RegExp(re.source, 'g')) || []).length,
                 sample: t.split('\\n').filter(l => re.test(l)).slice(0, 6) }; }""")
    report("arrows_in_page", arrow_hits)
    check("no_text_arrows_sitewide", arrow_hits["count"] == 0)
    check("contact_fourth", order[3:4] == ["contact"])
    check("unimoney_above_footer", page.evaluate("""() => {
        const sec = document.getElementById('unimoney');
        const foot = document.querySelector('.footer');
        return !!sec && !!foot && sec.compareDocumentPosition(foot) & Node.DOCUMENT_POSITION_FOLLOWING ? true : false; }"""))
    # 2026-12-14 사용자 요청: 상단 메뉴는 '학과 안내 · 상담 · 문의' 두 개만
    #   [#13242] 상단에 진행절차·상품안내는 삭제, 상담문의·학과안내로 해서 하부 등록학과 바로가기 연결
    nav_labels = page.evaluate("() => Array.from(document.querySelectorAll('.nav a')).map(a => a.innerText.trim())")
    report("nav_labels", nav_labels)
    check("nav_two_items", nav_labels == ["학과 안내", "상담 · 문의"])
    nav_targets = page.evaluate("() => Array.from(document.querySelectorAll('.nav a')).map(a => a.getAttribute('href'))")
    report("nav_targets", nav_targets)
    check("nav_targets_ok", nav_targets == ["#unimoney", "#contact"])
    check("nav_no_process_or_items", page.evaluate("""() => Array.from(document.querySelectorAll('.nav a'))
        .every(a => !/process|univgoods\\.kr/.test(a.getAttribute('href') || ''))"""))
    check("footer_menu_without_unimoney", page.evaluate("""() => Array.from(document.querySelectorAll('.footer__menu a'))
        .every(a => a.getAttribute('href') !== '#unimoney')"""))
    # '학과 안내'를 누르면 하부 등록 학과(담당자 인증) 영역으로 내려가며 자동으로 펼쳐진다
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(300)
    page.click('.nav a[data-i18n="nav.dept"]')
    # smooth scroll 이 끝날 때까지 기다린다 (세 프레임 연속 같은 위치면 끝난 것)
    page.wait_for_function("""() => new Promise(res => {
        let last = -1, same = 0, n = 0;
        const tick = () => {
          const y = Math.round(window.scrollY);
          same = y === last ? same + 1 : 0; last = y; n++;
          if (same >= 3 || n > 90) res(true); else requestAnimationFrame(tick);
        };
        tick();
    })""", timeout=10000)
    page.wait_for_timeout(250)
    dept_jump = page.evaluate("""() => {
        const sec = document.getElementById('unimoney');
        const gate = document.getElementById('umGate');
        const head = document.querySelector('.header').getBoundingClientRect();
        const r = sec.getBoundingClientRect();
        return { hash: location.hash, y: Math.round(window.scrollY),
                 open: sec.classList.contains('is-open'),
                 expanded: document.getElementById('umToggle').getAttribute('aria-expanded'),
                 gateVisible: !!gate && !!gate.offsetParent,
                 topGap: Math.round(r.top - head.bottom),
                 inView: r.top < window.innerHeight && r.bottom > 0 }; }""")
    report("nav_dept_jump", dept_jump)
    check("nav_dept_jumps_to_unimoney",
          dept_jump["hash"] == "#unimoney" and dept_jump["y"] > 400
          and dept_jump["open"] is True and dept_jump["expanded"] == "true"
          and dept_jump["gateVisible"] is True and dept_jump["inView"] is True
          and -2 <= dept_jump["topGap"] <= 40)
    # 다음 검사를 위해 처음 상태(해시 없음 · 접힌 유니머니 · 맨 위)로 돌려 놓는다
    page.evaluate("() => history.replaceState(null, '', location.pathname)")
    if page.get_attribute("#umToggle", "aria-expanded") == "true":
        page.click("#umToggle")
        page.wait_for_timeout(700)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(400)
    report("btn_radius", page.evaluate("() => getComputedStyle(document.querySelector('.btn')).borderRadius"))
    report("card_radius", page.evaluate("""() => ['.step','.reel__media','.umgate__card','.umgown','.form','.contact__aside']
        .map(s => s + ':' + getComputedStyle(document.querySelector(s)).borderRadius)"""))
    report("head_fonts", page.evaluate("""() => ['.hero__title','.h2','.reel__h','.step h3','.pay__doclist li','.moq h3']
        .map(function(s){ var f=getComputedStyle(document.querySelector(s)).fontFamily;
                          return s + ':' + (f.split(',')[0]); })"""))
    report("surfaces", page.evaluate("""() => ({ body: getComputedStyle(document.body).backgroundColor,
        hero: getComputedStyle(document.querySelector('.hero')).backgroundImage.slice(0,60),
        items: getComputedStyle(document.getElementById('items')).backgroundColor,
        unimoney: getComputedStyle(document.getElementById('unimoney')).backgroundColor,
        footer: getComputedStyle(document.querySelector('.footer')).backgroundColor,
        primaryBtn: getComputedStyle(document.querySelector('.btn--primary')).backgroundColor,
        primaryBtnInk: getComputedStyle(document.querySelector('.btn--primary')).color })"""))
    report("cards_no_shadow", page.evaluate("""() => Array.from(document.querySelectorAll('.step,.reel__media,.umgate__card,.umgown,.form'))
        .every(el => getComputedStyle(el).boxShadow === 'none')"""))

    # 상품 안내 · 쇼케이스
    report("showcase_cards", page.evaluate("() => document.querySelectorAll('.reel').length"))
    # 2026-12-24 사용자 요청: 7번째 카드 '웰컴 기프트' 추가
    check("showcase_seven_cards", page.evaluate("() => document.querySelectorAll('.reel').length") == 7)
    # 2026-12-14 사용자 요청: 대표 상품 6장을 데스크톱 3열 × 2줄로 (2026-12-24 웰컴 기프트를 더해 3열 × 3줄, 마지막 줄 1장)
    report("showcase_grid", page.evaluate("""() => { const g = document.querySelector('.showcase');
        const cs = getComputedStyle(g);
        const cards = Array.from(g.querySelectorAll('.reel'));
        const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
        return { cols: cs.gridTemplateColumns.split(' ').length, rows: rows.size, cards: cards.length }; }"""))
    check("showcase_grid_three_columns", page.evaluate("""() => { const g = document.querySelector('.showcase');
        const cs = getComputedStyle(g);
        const cards = Array.from(g.querySelectorAll('.reel'));
        const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
        return cs.gridTemplateColumns.split(' ').length === 3 && rows.size === 3 && cards.length === 7; }"""))
    report("showcase_titles", page.evaluate("() => Array.from(document.querySelectorAll('.reel__h')).map(e => e.innerText)"))
    # 2026-12-14 사용자 요청: '과잠' 표기를 지우고 '학교 점퍼'로 통일
    check("jacket_wording_unified", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        const radio = document.querySelector('input[name=\"kind\"][value=\"학교 점퍼 제작\"]');
        const items = document.getElementById('f-items');
        const size = document.getElementById('f-size');
        return r.querySelector('.reel__h').innerText.trim() === '학교 점퍼'
            && r.getAttribute('data-item') === '학교 점퍼'
            && r.getAttribute('data-kind') === '학교 점퍼 제작'
            && !!radio
            && items.getAttribute('placeholder').indexOf('학교 점퍼 40벌') >= 0
            && size.closest('.form__row').innerText.indexOf('학교 점퍼') >= 0; }"""))
    report("jagjam_in_html", page.evaluate("() => (document.documentElement.outerHTML.match(/과잠/g) || []).length"))
    check("jagjam_removed", page.evaluate("""() => document.documentElement.outerHTML.indexOf('과잠') < 0
        && document.body.innerText.indexOf('과잠') < 0"""))
    # 2026-12-14 사용자 추가 지시: '학생들'이 아니라 '학교 행사에 함께 입는 옷'으로
    report("jacket_event_copy", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        return { lead: r.querySelector('.reel__lead').textContent.trim(),
                 c1: r.querySelector('.reel__detail .rd__list li').textContent.trim() }; }"""))
    check("jacket_event_wording", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        const lead = r.querySelector('.reel__lead').textContent;
        const c1 = r.querySelector('.reel__detail .rd__list li').textContent;
        return lead.indexOf('학교 행사') >= 0 && lead.indexOf('학생들') < 0
            && c1.indexOf('학교 행사') >= 0 && c1.indexOf('동아리') < 0; }"""))
    # 2026-12-14 사용자 요청: 6번째 카드 '상장케이스 · 학위기 · 상장내지 · 상패'
    # 2026-12-15: 카탈로그 플레이트('촬영본 준비 중')를 거두고 상패 실물 사진 두 장으로 바꿨다 (아래 cert_photo_card)
    cert = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[5];
        const radio = document.querySelector('input[name=\"kind\"][value=\"상장케이스 · 학위기 · 상장내지 · 상패 제작\"]');
        return { title: r.querySelector('.reel__h').innerText.trim(),
                 tag: r.querySelector('.reel__tag').innerText.trim(),
                 lead: r.querySelector('.reel__lead').textContent.trim(),
                 flag: r.querySelector('.reel__flag').innerText.trim(),
                 items: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 kind: r.getAttribute('data-kind'),
                 radio: !!radio }; }""")
    report("cert_card", cert)
    check("cert_card_ok", cert["title"] == "상장케이스 · 학위기 · 상장내지 · 상패"
          and cert["tag"] == "인쇄 · 맞춤 제작"
          and cert["lead"] == "수여식과 학위수여식에 어울리는 품격 있는 맞춤 제작."
          and cert["flag"] == "학교 로고 금박 · 내지 인쇄"
          and len(cert["items"]) == 4
          and "벨벳" in cert["items"][0] and "은박" in cert["items"][1]
          and "상장내지" in cert["items"][2] and "상패" in cert["items"][3]
          and cert["kind"] == "상장케이스 · 학위기 · 상장내지 · 상패 제작"
          and cert["radio"] is True)
    report("showcase_states", page.evaluate("() => Array.from(document.querySelectorAll('.reel')).map(r => (r.querySelector('.reel__open') || r.querySelector('.reel__plateS') || {}).innerText)"))
    # 2026-12-15 사용자 요청: 3번째 카드 '굿즈 각인 · 소량 굿즈'에 실제 제작 사례 사진 두 장
    # (구성 전체 goods-engraving-case / 포장 완료 goods-engraving-packed)을 3초씩 교차 전환
    goods_card = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[2];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const a = imgs[0] || null, b = imgs[1] || null;
        const btn = r.querySelector('.reel__media');
        const media = btn.getBoundingClientRect();
        const cells = imgs.map(img => {
          const x = img.getBoundingClientRect();
          return { src: (img.getAttribute('src') || ''),
                   natural: [img.naturalWidth, img.naturalHeight],
                   loaded: img.complete && img.naturalWidth > 0,
                   fit: getComputedStyle(img).objectFit,
                   label: img.getAttribute('data-label') || '',
                   alt: img.getAttribute('alt') || '',
                   box: [Math.round(x.width), Math.round(x.height)],
                   fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 };
        });
        /* 3초 간격 교차 전환인지 — 애니메이션 시간을 직접 옮겨 불투명도를 읽는다 */
        let swap = null;
        if (b) {
          const an = b.getAnimations();
          if (an.length) {
            const anim = an[0];
            const ps = anim.playState;
            anim.pause();
            anim.currentTime = 200;
            const off = parseFloat(getComputedStyle(b).opacity);
            anim.currentTime = 3100;
            const on = parseFloat(getComputedStyle(b).opacity);
            if (ps === 'running') anim.play();
            swap = { off: off, on: on,
                     name: getComputedStyle(b).animationName,
                     dur: getComputedStyle(b).animationDuration,
                     iter: getComputedStyle(b).animationIterationCount };
          }
        }
        const dots = r.querySelectorAll('.reel__dots i');
        return { photo: r.getAttribute('data-photo') || '',
                 live: r.classList.contains('reel--live'),
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 labelLive: !!r.querySelector('.reel__open.reel__open--live'),
                 plateGone: r.querySelector('.reel__plate') === null,
                 count: imgs.length,
                 cells: cells,
                 swap: swap,
                 dots: dots.length,
                 dotsAnimated: dots.length === 2 && Array.from(dots).every(d => d.getAnimations().length > 0),
                 aria: btn.getAttribute('aria-label') || '',
                 note: (r.querySelector('.rd__note') || {}).getAttribute ? r.querySelector('.rd__note').getAttribute('data-i18n') : '',
                 noteText: (r.querySelector('.rd__note') || {}).innerText || '',
                 title: r.querySelector('.reel__h').innerText.trim() }; }""")
    report("goods_photo_card", goods_card)
    gcells = goods_card["cells"]
    check("goods_photo_card_two", goods_card["count"] == 2
          and gcells[0]["src"].startswith("assets/img/goods-engraving-case.jpg")
          and gcells[1]["src"].startswith("assets/img/goods-engraving-packed.jpg")
          and all(c["loaded"] is True and c["natural"] == [1024, 1024] for c in gcells)
          and all(c["fit"] == "cover" and c["fills"] is True for c in gcells)
          and gcells[0]["label"] == "goods.shot.full" and gcells[1]["label"] == "goods.shot.packed"
          and all(c["alt"] for c in gcells))
    check("goods_photo_card_crossfade", goods_card["swap"] is not None
          and goods_card["swap"]["name"] == "reelPhotoSwap"
          and goods_card["swap"]["dur"] == "6s"
          and goods_card["swap"]["iter"] == "infinite"
          and goods_card["swap"]["off"] < 0.05 and goods_card["swap"]["on"] > 0.95
          and goods_card["dots"] == 2 and goods_card["dotsAnimated"] is True)
    check("goods_photo_card_ok", goods_card["live"] is True and goods_card["plateGone"] is True
          and goods_card["labelLive"] is True
          and goods_card["label"] == "실제 제작 사례 · 사진 2장 · 영상 1건"
          and goods_card["title"] == "굿즈 각인 · 소량 굿즈"
          and "사진 2장" in goods_card["aria"] and "영상 1건" in goods_card["aria"])
    # 움직임 줄이기(prefers-reduced-motion) 설정이면 사진은 바꾸지 않고 첫 장만 보여 준다
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_timeout(300)
    rm = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[2];
        const imgs = r.querySelectorAll('.reel__photo');
        return { bOpacity: parseFloat(getComputedStyle(imgs[1]).opacity),
                 bAnim: getComputedStyle(imgs[1]).animationName,
                 aOpacity: parseFloat(getComputedStyle(imgs[0]).opacity),
                 dots: Array.from(r.querySelectorAll('.reel__dots i')).map(d => getComputedStyle(d).animationName) }; }""")
    report("goods_photo_reduced_motion", rm)
    check("goods_photo_reduced_motion_ok", rm["bAnim"] == "none" and rm["bOpacity"] < 0.05
          and rm["aOpacity"] > 0.95 and rm["dots"] == ["none", "none"])
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_timeout(250)
    check("goods_photo_note_actual", goods_card["note"] == "rd.note.goods"
          and "실제 납품" in goods_card["noteText"])
    # 2026-12-17 사용자 요청: '굿즈 각인' 카드에 아이리버 칫솔 살균기 회전 영상을 두 번째 세부 제품으로 추가했다.
    # 영상은 카드 안 숨김 상자(.reel__clips)에만 두어 썸네일 위에 겹치지 않고, 모달에서만 보인다.
    goods_clip = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[2];
        const v = r.querySelector('.reel__clips .reel__clip');
        if (!v) return null;
        const wrap = v.closest('.reel__clips');
        const box = v.getBoundingClientRect();
        return { src: v.getAttribute('data-src') || '',
                 poster: v.getAttribute('data-poster') || '',
                 product: v.getAttribute('data-product') || '',
                 productEn: v.getAttribute('data-product-en') || '',
                 label: v.getAttribute('data-label') || '',
                 w: v.getAttribute('width'), h: v.getAttribute('height'),
                 wrapHidden: getComputedStyle(wrap).display === 'none',
                 inThumb: !!v.closest('.reel__media'),
                 cardBox: [Math.round(box.width), Math.round(box.height)] }; }""")
    report("goods_card_clip", goods_clip)
    check("goods_card_clip_ok", goods_clip is not None
          and goods_clip["src"].startswith("assets/video/goods-iriver-sterilizer.mp4")
          and goods_clip["poster"].startswith("assets/img/goods-iriver-sterilizer-poster.jpg")
          and goods_clip["product"] == "아이리버 칫솔 살균기"
          and goods_clip["productEn"] == "IRIVER toothbrush sterilizer"
          and goods_clip["label"] == "goods.shot.sterilizer"
          and goods_clip["w"] == "1280" and goods_clip["h"] == "1280"
          and goods_clip["wrapHidden"] is True and goods_clip["inThumb"] is False)
    # 2026-12-15 사용자 요청: 2번째 카드 '학교 점퍼'의 실제 제작 사진을 8장으로 늘렸다
    # (무지 착용 앞·뒷면 + 등판 자수 · 앞면 상세 · 가슴 와펜 · 소매 엠블럼 · 소매 자수 · 안감 마감).
    # 두 장짜리 카드의 CSS 교차 전환 대신 app.js 가 3초마다 다음 사진으로 넘기고 점도 같이 따라간다.
    # 카드별 문구·라벨은 카드에 적힌 값만 읽어 쓴다(하드코딩 없음).
    page.evaluate("() => document.querySelectorAll('.reel')[1].scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(600)
    jacket_card = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[1];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const btn = r.querySelector('.reel__media');
        const media = btn.getBoundingClientRect();
        const cells = imgs.map(img => {
          const x = img.getBoundingClientRect();
          return { src: (img.getAttribute('src') || '').split('?')[0],
                   natural: [img.naturalWidth, img.naturalHeight],
                   loaded: img.complete && img.naturalWidth > 0,
                   fit: getComputedStyle(img).objectFit,
                   label: img.getAttribute('data-label') || '',
                   alt: img.getAttribute('alt') || '',
                   i18nAlt: img.getAttribute('data-i18n-alt') || '',
                   on: img.classList.contains('is-on'),
                   transition: getComputedStyle(img).transitionProperty,
                   fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 };
        });
        const dots = Array.from(r.querySelectorAll('.reel__dots i'));
        return { photo: r.getAttribute('data-photo') || '',
                 orient: r.getAttribute('data-photo-orient') || '',
                 shotsLabel: r.getAttribute('data-shots-label') || '',
                 live: r.classList.contains('reel--live'),
                 photoCard: r.classList.contains('reel--photo'),
                 cycle: btn.classList.contains('reel__media--cycle'),
                 kicker: r.getAttribute('data-kicker') || '',
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 plateGone: r.querySelector('.reel__plate') === null,
                 count: imgs.length,
                 cells: cells,
                 dots: dots.length,
                 dotsCycle: !!r.querySelector('.reel__dots--cycle'),
                 dotsOn: dots.filter(d => d.classList.contains('is-on')).length,
                 dotsStill: dots.length > 0 && dots.every(d => getComputedStyle(d).animationName === 'none'),
                 aria: btn.getAttribute('aria-label') || '',
                 note: (r.querySelector('.rd__note') || {}).getAttribute ? r.querySelector('.rd__note').getAttribute('data-i18n') : '',
                 noteText: (r.querySelector('.rd__note') || {}).innerText || '',
                 items: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 title: r.querySelector('.reel__h').innerText.trim() }; }""")
    report("jacket_photo_card", jacket_card)
    jcells = jacket_card["cells"]
    check("jacket_photo_card_eight", jacket_card["count"] == 8
          and [c["src"] for c in jcells] == ["assets/img/jacket-front.jpg", "assets/img/jacket-back.jpg",
              "assets/img/jacket-embroidery.jpg", "assets/img/jacket-open-front.jpg", "assets/img/jacket-patch-p.jpg",
              "assets/img/jacket-sleeve-crest.jpg", "assets/img/jacket-sleeve-pnu.jpg", "assets/img/jacket-lining.jpg"]
          and all(c["loaded"] is True for c in jcells)
          and [c["natural"] for c in jcells] == [[1200, 1600], [1200, 1600]] + [[1024, 1024]] * 6
          and all(c["fit"] == "cover" and c["fills"] is True for c in jcells)
          and [c["label"] for c in jcells] == ["jacket.shot.front", "jacket.shot.back", "jacket.shot.embroidery",
              "jacket.shot.openFront", "jacket.shot.patch", "jacket.shot.crest", "jacket.shot.sleeve", "jacket.shot.lining"]
          and [c["i18nAlt"] for c in jcells] == ["jacket.photoAlt", "jacket.photoAlt2", "jacket.photoAlt3",
              "jacket.photoAlt4", "jacket.photoAlt5", "jacket.photoAlt6", "jacket.photoAlt7", "jacket.photoAlt8"])
    # 2026-12-15 사용자 요청: 사진 설명에는 학교 고유 이름(부산대·PNU)을 쓰지 않는다 — 금지어 검사와 같은 기준
    check("jacket_photo_alt_plain", all("학교 점퍼" in c["alt"] for c in jcells)
          and all(k not in c["alt"] for c in jcells
                  for k in ("PUSAN", "PNU", "부산대", "1946", "P 패치"))
          and "앞면" in jcells[0]["alt"] and "뒷면" in jcells[1]["alt"]
          and "자수" in jcells[2]["alt"] and "안감" in jcells[7]["alt"]
          and "네이비" in jcells[0]["alt"] and "네이비" in jcells[1]["alt"])
    # 8장 순환: 지금 보이는 사진과 점이 하나뿐이고, 3초마다 다음 사진으로 넘어간다(두 번 연속 확인).
    # 넘어가는 순간을 0.1초 간격으로 지켜봐 걸음 수가 한 칸씩인지 확인한다.
    start_on = [i for i, c in enumerate(jcells) if c["on"]]
    cycle_steps = []
    prev = start_on[0] if start_on else 0
    for _ in range(2):
        stepped = None
        for _ in range(45):
            page.wait_for_timeout(100)
            st = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
                const imgs = Array.from(r.querySelectorAll('.reel__photo'));
                const dots = Array.from(r.querySelectorAll('.reel__dots i'));
                return { on: imgs.findIndex(i => i.classList.contains('is-on')),
                         dot: dots.findIndex(d => d.classList.contains('is-on')),
                         visible: imgs.filter(i => parseFloat(getComputedStyle(i).opacity) > 0.5).length }; }""")
            if st["on"] != prev:
                stepped = st
                prev = st["on"]
                break
        if stepped is None:
            cycle_steps.append({"on": None, "dot": None, "visible": None})
        else:
            cycle_steps.append(stepped)
    report("jacket_photo_cycle", {"start": start_on, "steps": cycle_steps})
    check("jacket_photo_card_cycle", jacket_card["cycle"] is True and len(start_on) == 1
          and all(c["transition"] == "opacity" for c in jcells)
          and jacket_card["dots"] == 8 and jacket_card["dotsCycle"] is True
          and jacket_card["dotsOn"] == 1 and jacket_card["dotsStill"] is True
          and [x["on"] for x in cycle_steps] == [(start_on[0] + 1) % 8, (start_on[0] + 2) % 8]
          and all(x["dot"] == x["on"] and x["visible"] == 1 for x in cycle_steps))
    check("jacket_photo_card_ok", jacket_card["live"] is True and jacket_card["photoCard"] is True
          and jacket_card["plateGone"] is True and jacket_card["kicker"] == "rd.caseKick"
          and jacket_card["label"] == "실제 제작 사례 · 사진 8장"
          and jacket_card["shotsLabel"] == "photo.shots8"
          and jacket_card["title"] == "학교 점퍼"
          and jacket_card["orient"] == "portrait"
          and jacket_card["photo"].startswith("assets/img/jacket-front.jpg")
          and "사진 8장" in jacket_card["aria"])
    # 2026-12-15 사용자 요청: '간절기 야구복 점퍼' 사양을 모달 구성 항목에 담백하게 정리
    check("jacket_detail_spec", len(jacket_card["items"]) == 5
          and "간절기 야구복 점퍼" in jacket_card["items"][1]
          and "스냅" in jacket_card["items"][1]
          and "와펜" in jacket_card["items"][2] and "소매 엠블럼" in jacket_card["items"][2]
          and "안감" in jacket_card["items"][3] and "밴딩" in jacket_card["items"][3]
          and "이름표" in jacket_card["items"][4])
    check("jacket_photo_note_actual", jacket_card["note"] == "rd.note.jacket"
          and "학교 점퍼" in jacket_card["noteText"]
          and "8장" in jacket_card["noteText"]
          and "준비되는 대로" not in jacket_card["noteText"])
    # 움직임 줄이기 설정이면 8장 카드도 첫 장에 멈춘다
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_timeout(3300)
    jacket_rm = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        return { on: imgs.findIndex(i => i.classList.contains('is-on')),
                 visible: imgs.filter(i => parseFloat(getComputedStyle(i).opacity) > 0.5).length,
                 first: parseFloat(getComputedStyle(imgs[0]).opacity) }; }""")
    report("jacket_photo_reduced_motion", jacket_rm)
    check("jacket_photo_reduced_motion_ok",
          jacket_rm["on"] == 0 and jacket_rm["visible"] == 1 and jacket_rm["first"] > 0.95)
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_timeout(250)
    # 2026-12-15 사용자 요청: 6번째 카드 '상장케이스 · 학위기 · 상장내지 · 상패'에도 상패 실물 사진 두 장
    # (크리스탈 감사패 plaque-crystal / 원목 추대패 plaque-wood)을 같은 구조(3초 교차 전환 · 점 표시 · 모달 썸네일)로.
    cert_photo = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[5];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const b = imgs[1] || null;
        const btn = r.querySelector('.reel__media');
        const media = btn.getBoundingClientRect();
        const cells = imgs.map(img => {
          const x = img.getBoundingClientRect();
          return { src: (img.getAttribute('src') || '').split('?')[0],
                   natural: [img.naturalWidth, img.naturalHeight],
                   loaded: img.complete && img.naturalWidth > 0,
                   fit: getComputedStyle(img).objectFit,
                   label: img.getAttribute('data-label') || '',
                   alt: img.getAttribute('alt') || '',
                   i18nAlt: img.getAttribute('data-i18n-alt') || '',
                   fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 };
        });
        let swap = null;
        if (b) {
          const an = b.getAnimations();
          if (an.length) {
            const anim = an[0];
            const ps = anim.playState;
            anim.pause();
            anim.currentTime = 200;
            const off = parseFloat(getComputedStyle(b).opacity);
            anim.currentTime = 3100;
            const on = parseFloat(getComputedStyle(b).opacity);
            if (ps === 'running') anim.play();
            swap = { off: off, on: on,
                     name: getComputedStyle(b).animationName,
                     dur: getComputedStyle(b).animationDuration,
                     iter: getComputedStyle(b).animationIterationCount };
          }
        }
        const dots = r.querySelectorAll('.reel__dots i');
        return { photo: r.getAttribute('data-photo') || '',
                 orient: r.getAttribute('data-photo-orient') || '',
                 live: r.classList.contains('reel--live'),
                 photoCard: r.classList.contains('reel--photo'),
                 kicker: r.getAttribute('data-kicker') || '',
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 plateGone: r.querySelector('.reel__plate') === null,
                 plateText: r.innerText.indexOf('촬영본 준비 중') >= 0 || r.innerText.indexOf('구성 보기') >= 0,
                 count: imgs.length,
                 cells: cells,
                 swap: swap,
                 dots: dots.length,
                 dotsAnimated: dots.length === 2 && Array.from(dots).every(d => d.getAnimations().length > 0),
                 aria: btn.getAttribute('aria-label') || '',
                 note: (r.querySelector('.rd__note') || {}).getAttribute('data-i18n') || '',
                 noteText: (r.querySelector('.rd__note') || {}).innerText || '',
                 title: r.querySelector('.reel__h').innerText.trim() }; }""")
    report("cert_photo_card", cert_photo)
    ccells = cert_photo["cells"]
    check("cert_photo_card_two", cert_photo["count"] == 2
          and ccells[0]["src"] == "assets/img/plaque-crystal.jpg"
          and ccells[1]["src"] == "assets/img/plaque-wood.jpg"
          and all(c["loaded"] is True and c["natural"] == [1024, 1024] for c in ccells)
          and all(c["fit"] == "cover" and c["fills"] is True for c in ccells)
          and ccells[0]["label"] == "cert.shot.crystal" and ccells[1]["label"] == "cert.shot.wood"
          and ccells[0]["i18nAlt"] == "cert.photoAlt" and ccells[1]["i18nAlt"] == "cert.photoAlt2"
          and "크리스탈" in ccells[0]["alt"] and "원목" in ccells[1]["alt"])
    # 사진 설명에 학교 고유 이름(부산대·PNU)은 쓰지 않는다 — 금지어 검사와 같은 기준
    check("cert_photo_alt_plain", all(k not in c["alt"] for c in ccells for k in ("부산대", "PNU"))
          and all(c["alt"].strip() for c in ccells))
    check("cert_photo_card_crossfade", cert_photo["swap"] is not None
          and cert_photo["swap"]["name"] == "reelPhotoSwap"
          and cert_photo["swap"]["dur"] == "6s"
          and cert_photo["swap"]["iter"] == "infinite"
          and cert_photo["swap"]["off"] < 0.05 and cert_photo["swap"]["on"] > 0.95
          and cert_photo["dots"] == 2 and cert_photo["dotsAnimated"] is True)
    check("cert_photo_card_ok", cert_photo["live"] is True and cert_photo["photoCard"] is True
          and cert_photo["plateGone"] is True and cert_photo["plateText"] is False
          and cert_photo["kicker"] == "rd.caseKick"
          and cert_photo["label"] == "실제 제작 사례 · 사진 2장"
          and cert_photo["title"] == "상장케이스 · 학위기 · 상장내지 · 상패"
          and cert_photo["photo"].startswith("assets/img/plaque-crystal.jpg")
          and "사진 2장" in cert_photo["aria"])
    check("cert_photo_note_actual", cert_photo["note"] == "rd.note.cert"
          and "실제 제작" in cert_photo["noteText"]
          and "크리스탈" in cert_photo["noteText"] and "원목" in cert_photo["noteText"]
          and "준비되는 대로" not in cert_photo["noteText"]
          and "구성 안내입니다" not in cert_photo["noteText"])
    # 움직임 줄이기 설정이면 상패 사진도 첫 장만 고정
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_timeout(300)
    cert_rm = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[5];
        const imgs = r.querySelectorAll('.reel__photo');
        return { bOpacity: parseFloat(getComputedStyle(imgs[1]).opacity),
                 bAnim: getComputedStyle(imgs[1]).animationName,
                 aOpacity: parseFloat(getComputedStyle(imgs[0]).opacity) }; }""")
    report("cert_photo_reduced_motion", cert_rm)
    check("cert_photo_reduced_motion_ok", cert_rm["bAnim"] == "none" and cert_rm["bOpacity"] < 0.05
          and cert_rm["aOpacity"] > 0.95)
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_timeout(250)
    # 2026-12-14: '받는 분이 먼저 보는 것' 영역은 카드·모달 모두에서 삭제됨
    report("showcase_react_left", page.evaluate("""() => ({
        cards: document.querySelectorAll('.reel__pts, .reel__plabel').length,
        details: document.querySelectorAll('.reel__detail .rd__list--react').length })"""))
    check("react_blocks_removed", page.evaluate("""() => document.querySelectorAll('.reel__pts, .reel__plabel, .rd__list--react').length === 0
        && document.body.innerText.indexOf('받는 분이 먼저 보는 것') < 0"""))
    report("showcase_ctas", page.evaluate("""() => Array.from(document.querySelectorAll('.reel__cta'))
        .map(b => b.innerText.replace(/\\s+/g, ' ').trim())"""))
    check("showcase_cta_case_label", page.evaluate("""() => { const b = Array.from(document.querySelectorAll('.reel__cta'));
        return b.length === 7 && [0, 1, 2, 3, 5, 6].every(x => b[x].innerText.indexOf('실제 납품 사례 보기') >= 0)
            && b[4].innerText.indexOf('대여 · 기부 안내 보기') >= 0; }"""))
    # 2026-12-14 사용자 요청: '실제 납품 사례 보기' 옆 화살표 제거 (KO/EN 모두)
    report("showcase_cta_texts", page.evaluate("""() => Array.from(document.querySelectorAll('.reel__cta'))
        .map(b => b.innerText.replace(/\\s+/g, ' ').trim())"""))
    check("showcase_cta_no_arrow", page.evaluate("""() => Array.from(document.querySelectorAll('.reel__cta'))
        .every(b => !/[\\u2190-\\u21FF\\u25B6\\u25B8\\u203A\\u00BB\\u27A1\\u27F6]/.test(b.innerText))"""))
    report("showcase_frame_ratio", page.evaluate("""() => { const r = document.querySelector('.reel__media').getBoundingClientRect();
        return Math.round(r.width / r.height * 100) / 100; }"""))
    report("showcase_flags", page.evaluate("() => Array.from(document.querySelectorAll('.reel__flag')).map(e => e.innerText)"))
    report("showcase_calls", page.evaluate("() => Array.from(document.querySelectorAll('.reel__call')).map(a => a.innerText.trim() + ' ' + a.getAttribute('href'))"))
    # 2026-12-14 사용자 요청: 카드 안 '전화 상담' 링크는 모두 제거 (상담·문의 섹션과 모달의 전화 버튼은 유지)
    check("showcase_calls_removed", page.evaluate("() => document.querySelectorAll('.reel__call').length === 0")
          and page.evaluate("""() => !Array.from(document.querySelectorAll('.reel__acts'))
                .some(a => a.innerText.indexOf('전화 상담') >= 0)"""))
    check("showcase_case_cta_only", page.evaluate("""() => Array.from(document.querySelectorAll('.reel__acts'))
        .every(a => a.querySelectorAll('a,button').length === 1
                   && a.querySelector('.reel__cta') !== null)"""))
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

    # 05 산지니 탈인형 대여: 포스터·영상이 실제로 걸려 있고 카드에서 바로 재생되는지
    page.wait_for_function("""() => { const v = document.querySelector('.reel:nth-child(5) .reel__video');
        return v && v.readyState >= 1 && v.videoWidth > 0; }""", timeout=20000)
    sj = page.evaluate("""() => { const card = document.querySelector('.reel:nth-child(5)');
        const v = card.querySelector('.reel__video');
        const r = v.getBoundingClientRect(); const m = card.querySelector('.reel__media').getBoundingClientRect();
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, muted: v.muted, loop: v.loop, autoplay: v.autoplay,
                 src: (v.currentSrc || '').split('/').pop(),
                 poster: (v.poster || '').split('/').pop(),
                 box: [Math.round(r.width), Math.round(r.height)],
                 media: [Math.round(m.width), Math.round(m.height)],
                 title: card.querySelector('.reel__h').innerText.trim(),
                 tag: card.querySelector('.reel__tag').innerText.trim(),
                 flag: card.querySelector('.reel__flag').innerText.trim(),
                 label: card.querySelector('.reel__open').innerText.trim(),
                 cta: card.querySelector('.reel__cta').innerText.trim() }; }""")
    report("sanjini_card", sj)
    check("sanjini_card_video", sj["src"].startswith("sanjini-mascot.mp4")
          and sj["poster"].startswith("sanjini-mascot-poster.jpg")
          and sj["videoWidth"] == 720 and sj["videoHeight"] == 1280
          and sj["muted"] and sj["loop"] and sj["autoplay"])
    check("sanjini_card_copy", sj["title"] == "산지니 탈인형 대여" and sj["tag"] == "대여 · 발전재단 기부"
          and sj["cta"] == "대여 · 기부 안내 보기" and "발전재단" in sj["flag"]
          and sj["label"] == "대여 안내 영상")

    # 07 웰컴 기프트(2026-12-24 추가): 실제 제작한 회전 영상(1280×1280, 무음 루프)이 카드에서 바로 재생되는지
    page.wait_for_function("""() => { const v = document.querySelector('.reel:nth-child(7) .reel__video');
        return v && v.readyState >= 1 && v.videoWidth > 0; }""", timeout=20000)
    wg = page.evaluate("""() => { const card = document.querySelector('.reel:nth-child(7)');
        const v = card.querySelector('.reel__video');
        const r = v.getBoundingClientRect(); const m = card.querySelector('.reel__media').getBoundingClientRect();
        return { readyState: v.readyState, videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                 paused: v.paused, muted: v.muted, loop: v.loop, autoplay: v.autoplay,
                 src: (v.currentSrc || '').split('/').pop(),
                 poster: (v.poster || '').split('/').pop(),
                 box: [Math.round(r.width), Math.round(r.height)],
                 media: [Math.round(m.width), Math.round(m.height)],
                 item: card.getAttribute('data-item'),
                 title: card.querySelector('.reel__h').innerText.trim(),
                 tag: card.querySelector('.reel__tag').innerText.trim(),
                 flag: card.querySelector('.reel__flag').innerText.trim(),
                 aria: card.querySelector('.reel__media').getAttribute('aria-label'),
                 label: card.querySelector('.reel__open').innerText.trim(),
                 items: Array.from(card.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 note: card.querySelector('.reel__detail .rd__note').textContent.trim(),
                 cta: card.querySelector('.reel__cta').innerText.trim() }; }""")
    report("welcome_card", wg)
    check("welcome_card_video", wg["src"].startswith("welcome-gift-set.mp4")
          and wg["poster"].startswith("welcome-gift-set-poster.jpg")
          and wg["videoWidth"] == 1280 and wg["videoHeight"] == 1280
          and wg["muted"] and wg["loop"] and wg["autoplay"])
    check("welcome_card_copy", wg["title"] == "웰컴 기프트" and wg["tag"] == "방문객 선물 · 주문제작"
          and wg["item"] == "웰컴 기프트" and "웰컴 기프트" in wg["aria"]
          and wg["label"] == "실제 제작 사례" and wg["cta"] == "실제 납품 사례 보기"
          and len(wg["items"]) == 4 and "환영" in wg["items"][1] and "색상" in wg["note"])

    report("moq_text", page.inner_text(".moq h3"))

    # 진행 절차 · 결제 · 서류
    report("steps", page.evaluate("() => document.querySelectorAll('.step').length"))
    report("step_titles", page.evaluate("() => Array.from(document.querySelectorAll('.step h3')).map(e => e.innerText)"))
    report("step_cols", page.evaluate("() => getComputedStyle(document.querySelector('.steps')).gridTemplateColumns"))
    report("pay_docs", page.evaluate("() => Array.from(document.querySelectorAll('.pay__doclist li')).map(e => e.innerText.replace('\\n',' '))"))
    report("pay_heading", page.inner_text(".pay__main h3"))
    check("pay_in_process", page.evaluate("() => !!document.querySelector('#process .pay')"))
    check("pay_docs_in_process", page.evaluate("() => document.querySelectorAll('#process .pay__doclist li').length") == 6)
    check("pay_out_of_unimoney", page.evaluate("() => !document.querySelector('#unimoney .pay')"))

    # 유니머니: 기본은 접힌 한 줄 · 토글로 펼침 · 1단계 게이트 · 인증 후 2단계 공개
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
               && btn.indexOf('기관 담당자 인증') >= 0 && btn.indexOf('열기') >= 0
               && btn.indexOf('유니머니') < 0; }"""))
    check("um_bar_one_line_desktop", page.evaluate("""() => {
        const q = document.querySelector('.umquiet__q').getBoundingClientRect();
        const b = document.getElementById('umToggle').getBoundingClientRect();
        return Math.abs((q.top + q.height / 2) - (b.top + b.height / 2)) < 12; }"""))

    page.click("#umToggle")
    page.wait_for_timeout(700)
    unfolded = um_fold_state(page)
    report("um_after_click", unfolded)
    check("um_expands_on_click",
          unfolded["open"] is True and unfolded["expanded"] == "true" and unfolded["bodyH"] > 200
          and unfolded["visibility"] == "visible" and unfolded["inert"] is False)
    check("um_toggle_says_close", "접기" in unfolded["toggleText"])
    # 2026-12-15 사용자 요청: 접힌 바·인증 게이트에서 '유니머니' 글자를 지우고 '기관 담당자 인증'으로
    um_copy = page.evaluate("""() => { const sec = document.getElementById('unimoney');
        const gate = document.getElementById('umGate');
        const bar = sec.querySelector('.umquiet__bar');
        return { aria: sec.getAttribute('aria-label'),
                 openTxt: sec.querySelector('.umquiet__whenClosed').textContent.trim(),
                 closeTxt: sec.querySelector('.umquiet__whenOpen').textContent.trim(),
                 kick: gate.querySelector('.umgate__kick').textContent.trim(),
                 note: gate.querySelector('.umgate__note').textContent.trim(),
                 barText: bar.innerText,
                 gateText: gate.innerText }; }""")
    report("um_gate_copy", {k: um_copy[k] for k in ["aria", "openTxt", "closeTxt", "kick", "note"]})
    check("um_gate_copy_no_unimoney", um_copy["aria"] == "기관 담당자 인증"
          and um_copy["openTxt"] == "기관 담당자 인증 열기"
          and um_copy["closeTxt"] == "기관 담당자 인증 접기"
          and um_copy["kick"] == "기관 담당자 인증"
          and um_copy["note"] == "부여받은 학과 코드와 비밀번호를 입력하시면 학과에서 이용 중인 항목만 열립니다."
          and "유니머니" not in um_copy["barText"] and "유니머니" not in um_copy["gateText"])

    gate = um_gate_state(page)
    report("um_gate_state", gate)
    check("um_gate_only_before_auth",
          gate["gateVisible"] is True and gate["openVisible"] is False
          and gate["codeVisible"] is True and gate["pwVisible"] is True
          and gate["pwType"] == "password" and gate["barBottom"] < gate["codeTop"])
    check("um_scheme_hidden_before_auth",
          not any(w in gate["panelText"] for w in ["한도 부여", "보안 · 관리 원칙", "잔여 유니머니", "학위복 보유현황"])
          and gate["gownCards"] == 0 and gate["balanceNums"] == 0)
    check("um_gate_note_present", "부여받은 학과 코드와 비밀번호" in gate["text"])

    # 체험용 칩 3종: A101(둘 다) · B202(유니머니만) · C303(학위복만) — 한눈에 지저분하지 않게
    chips = page.evaluate("""() => {
        const demo = document.getElementById('umDemo').getBoundingClientRect();
        const chips = Array.from(document.querySelectorAll('#umDemo .umchip'));
        const boxes = chips.map(c => { const r = c.getBoundingClientRect();
          return { code: c.getAttribute('data-code'), pw: c.getAttribute('data-pw'),
                   label: c.innerText.replace(/\\s+/g, ' ').trim(),
                   top: Math.round(r.top), left: Math.round(r.left),
                   right: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height) }; });
        return { chips: boxes,
                 rows: Array.from(new Set(boxes.map(b => b.top))).length,
                 lefts: Array.from(new Set(boxes.map(b => b.left))).length,
                 widths: Array.from(new Set(boxes.map(b => b.w))).length,
                 demoLeft: Math.round(demo.left),
                 demoRight: Math.round(demo.right),
                 maxRight: boxes.length ? Math.max(...boxes.map(b => b.right)) : 0 };
    }""")
    report("um_chips", chips)
    check("um_chips_three", [c["code"] for c in chips["chips"]] == ["DEMO-A101", "DEMO-B202", "DEMO-C303"]
          and [c["pw"] for c in chips["chips"]] == ["1234", "5678", "9012"])
    check("um_chips_labels",
          all(w in c["label"] for c, w in zip(chips["chips"],
              ["DEMO-A101 / 1234", "DEMO-B202 / 5678", "DEMO-C303 / 9012"]))
          and all("학과" in c["label"] for c in chips["chips"]))
    check("um_chips_tidy", chips["rows"] == 3 and chips["lefts"] == 1 and chips["widths"] == 1
          and chips["maxRight"] <= chips["demoRight"] + 1 and chips["chips"][0]["h"] >= 28)


    # 틀린 비밀번호 · 거부, 제도 안내는 열리지 않음
    page.fill("#umCode", "DEMO-A101")
    page.fill("#umPw", "9999")
    page.click("#umSubmit")
    page.wait_for_timeout(350)
    wrong_pw = um_gate_state(page)
    report("um_wrong_pw", {k: wrong_pw[k] for k in ["errVisible", "openVisible", "gateVisible"]})
    check("um_wrong_pw_rejected",
          wrong_pw["errVisible"] is True and wrong_pw["openVisible"] is False
          and "코드 또는 비밀번호가 일치하지 않습니다" in wrong_pw["text"]
          and not any(w in wrong_pw["panelText"] for w in ["한도 부여", "보안 · 관리 원칙", "학위복 보유현황"]))
    check("um_wrong_pw_clears_pw", page.input_value("#umPw") == "" and page.input_value("#umCode") == "DEMO-A101")

    # 틀린 코드 · 같은 오류
    page.fill("#umCode", "DEMO-B202")
    page.fill("#umPw", "1234")
    page.click("#umSubmit")
    page.wait_for_timeout(300)
    wrong_code = um_gate_state(page)
    check("um_wrong_code_rejected", wrong_code["errVisible"] is True and wrong_code["openVisible"] is False)

    # 올바른 코드 + 비밀번호 · 잔여 한도 · 제도 안내 · 학위복 보유현황이 함께 열림
    page.fill("#umCode", "DEMO-A101")
    page.fill("#umPw", "1234")
    page.click("#umSubmit")
    page.wait_for_timeout(500)
    opened = um_gate_state(page)
    report("um_unlocked", {k: opened[k] for k in
        ["gateVisible", "openVisible", "errVisible", "gownCards", "gownRows", "balanceNums"]})
    check("um_auth_opens", opened["gateVisible"] is False and opened["openVisible"] is True
          and opened["errVisible"] is False)
    check("um_auth_shows_scheme", all(w in opened["text"] for w in
          ["잔여 유니머니", "한도 부여", "주문 시 자동 차감", "보안 · 관리 원칙"]))
    report("um_dept", page.inner_text(".umbal__dept"))
    report("um_remain", page.inner_text(".umbal__num") + " " + page.inner_text(".umbal__unit"))
    report("um_stats", page.inner_text(".umbal__stats").replace("\n", " | "))
    report("um_rows", page.evaluate("""() => Array.from(document.querySelectorAll('.umtable tbody tr'))
        .map(tr => Array.from(tr.children).map(td => td.innerText).join(' / '))"""))
    report("um_note", page.inner_text(".umbal__note")[:60])
    check("um_query_works", page.evaluate("""() => { const b = document.querySelector(".umbal__num");
        return !!b && b.innerText.trim() === "315"; }"""))
    check("um_lock_button", page.evaluate("""() => {
        const b = document.getElementById('umLock');
        return !!b && b.offsetHeight > 0 && b.innerText.indexOf('잠그기') >= 0; }"""))

    # ③ 학위복 보유현황 — 인증 후에만, 표 3개 × 사이즈 4줄 · 사이즈 | 보유 | 상태
    gown = page.evaluate("""() => {
        const box = document.getElementById('umGown');
        const cards = Array.from(document.querySelectorAll('.umg__card'));
        return {
          visible: !!box && !!box.offsetParent,
          title: (document.querySelector('.umgown__head h3') || {}).innerText || '',
          note: (document.querySelector('.umgown__note') || {}).innerText || '',
          types: cards.map(c => c.querySelector('h4').innerText),
          sums: cards.map(c => c.querySelector('.umg__sum').innerText.replace(/\\n/g, ' ')),
          heads: cards.length ? Array.from(cards[0].querySelectorAll('th')).map(t => t.innerText) : [],
          rows: cards.length ? cards[0].querySelectorAll('tbody tr').length : 0,
          cells: cards.length ? Array.from(cards[0].querySelectorAll('tbody tr'))
            .map(tr => tr.children.length) : [],
          firstRows: cards.length ? Array.from(cards[0].querySelectorAll('tbody tr'))
            .map(tr => Array.from(tr.children).map(td => td.innerText).join(' / ')) : [],
          states: cards.length ? Array.from(cards[0].querySelectorAll('.umg__st')).map(s => s.innerText) : [],
          text: box ? box.innerText : ''
        };
    }""")
    report("um_gown", gown)
    check("um_gown_visible_after_auth", gown["visible"] is True and len(gown["types"]) == 3)
    check("um_gown_types", gown["types"] == ["박사 학위복", "석사 학위복", "학사 학위복"])
    # 대여 중·잔여 열은 사라지고 사이즈 | 보유 | 상태 3열만 남습니다
    check("um_gown_headers", gown["heads"] == ["사이즈", "보유", "상태"])
    check("um_gown_rows", gown["rows"] == 4 and gown["cells"] == [3, 3, 3, 3])
    # 상단 합계도 현재 보유 수량만 — A101 박사 2+4+3+1 = 10벌
    check("um_gown_sum", gown["sums"][0] == "보유 10벌")
    # 상태는 보유 0일 때만 대여불가 — A101 박사는 네 사이즈 모두 보유가 있어 대여 가능
    check("um_gown_states_by_stock", gown["states"] == ["대여 가능"] * 4)
    check("um_gown_no_rent_words", not any(w in gown["text"] for w in ["대여 중", "잔여", "대여 마감"]))
    check("um_gown_note", "보유 수량" in gown["note"])
    check("um_gown_no_currency", not re.search(r"\d{1,3}(,\d{3})+\s*원", page.inner_text("#umGown")))

    # ③-1 석사 후드(공학 주황 · 자연 노랑) · 모자 — 석사 학위복 카드 안 배지 줄
    acc = page.evaluate("""() => {
        const cards = Array.from(document.querySelectorAll('.umg__card'));
        const bar = document.querySelector('.umg__acc');
        const tags = bar ? Array.from(bar.querySelectorAll('.umg__acc-tag')) : [];
        const color = t => { const s = getComputedStyle(t);
          return s.backgroundColor + ' / ' + s.color + ' / ' + s.borderTopColor; };
        const msCard = cards[1] || null;
        const table = msCard ? msCard.querySelector('.umg__table') : null;
        return {
          barsPerCard: cards.map(c => c.querySelectorAll('.umg__acc').length),
          inMsCard: !!(bar && msCard && msCard.contains(bar)),
          belowTable: !!(bar && table) &&
            bar.getBoundingClientRect().top >= table.getBoundingClientRect().bottom - 1,
          tags: tags.map(t => t.innerText.replace(/\\s+/g, ' ').trim()),
          classes: tags.map(t => t.className),
          colors: tags.map(color),
          role: bar ? bar.getAttribute('role') : '',
          aria: bar ? bar.getAttribute('aria-label') : '',
          text: bar ? bar.innerText : ''
        };
    }""")
    report("um_acc", {"barsPerCard": acc["barsPerCard"], "inMsCard": acc["inMsCard"],
                      "belowTable": acc["belowTable"], "tags": acc["tags"], "role": acc["role"]})
    check("um_acc_only_ms_card", acc["barsPerCard"] == [0, 1, 0] and acc["inMsCard"] is True
          and acc["belowTable"] is True)
    check("um_acc_tags", acc["tags"] == ["후드(주황) 22개", "후드(노랑) 8개", "모자 30개"])
    check("um_acc_tag_tones",
          ["is-orange" in c for c in acc["classes"]] == [True, False, False]
          and ["is-yellow" in c for c in acc["classes"]] == [False, True, False]
          and ["is-cap" in c for c in acc["classes"]] == [False, False, True]
          and len(set(acc["colors"])) == 3)
    check("um_acc_a11y", acc["role"] == "group" and acc["aria"] == "석사 후드 · 모자 수량")
    # 영어 화면에서도 자연스럽게 — Hood (Orange) 22 / Hood (Yellow) 8 / Cap 30
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(400)
    acc_en = page.evaluate("""() => {
        const bar = document.querySelector('.umg__acc');
        return { tags: bar ? Array.from(bar.querySelectorAll('.umg__acc-tag'))
                     .map(t => t.innerText.replace(/\\s+/g, ' ').trim()) : [],
                 aria: bar ? bar.getAttribute('aria-label') : '',
                 text: bar ? bar.innerText : '',
                 msCard: document.querySelectorAll('.umg__card')[1].innerText };
    }""")
    report("um_acc_en", acc_en)
    check("um_acc_en_copy", acc_en["tags"] == ["Hood (Orange) 22", "Hood (Yellow) 8", "Cap 30"]
          and acc_en["aria"] == "Master's hood and cap counts"
          and not re.search(r"[\uAC00-\uD7A3]", acc_en["msCard"]))
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(350)

    # 후드·모자가 모두 0이면 배지 줄 자체를 그리지 않는다 — 새로고침으로 다시 읽어 확인
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101')
          d.accessories = { hood_orange: 0, hood_yellow: 0, cap: 0 }; });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    page.wait_for_timeout(800)
    acc_zero = page.evaluate("""() => ({ bars: document.querySelectorAll('.umg__acc').length,
        gown: document.getElementById('umGown').innerText })""")
    report("um_acc_zero", {"bars": acc_zero["bars"]})
    check("um_acc_hidden_when_zero", acc_zero["bars"] == 0
          and "후드" not in acc_zero["gown"] and "모자" not in acc_zero["gown"])
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101')
          d.accessories = { hood_orange: 22, hood_yellow: 8, cap: 30 }; });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    page.wait_for_timeout(800)
    acc_back = page.evaluate("""() => Array.from(document.querySelectorAll('.umg__acc-tag'))
        .map(t => t.innerText.replace(/\\s+/g, ' ').trim())""")
    report("um_acc_back", acc_back)
    check("um_acc_restores", acc_back == ["후드(주황) 22개", "후드(노랑) 8개", "모자 30개"])


    # ④ 새로고침 — 다시 로그인하지 않고 최신 수량·유니머니를 서버에서 다시 받아 즉시 갱신
    rbar = page.evaluate("""() => {
        const acts = document.querySelector('#umOpen .umopen__acts');
        const r = document.getElementById('umRefresh');
        const l = document.getElementById('umLock');
        const head = document.querySelector('#umOpen .umopen__head');
        const rr = r ? r.getBoundingClientRect() : null;
        const lr = l ? l.getBoundingClientRect() : null;
        const ab = acts ? acts.getBoundingClientRect() : null;
        const svg = r ? r.querySelector('svg') : null;
        return {
          actsInBar: !!acts && acts.parentElement.classList.contains('umopen__bar'),
          ids: acts ? Array.from(acts.children).map(c => c.id) : [],
          text: r ? r.innerText.trim() : '',
          i18nKey: r ? (r.querySelector('span') || {}).getAttribute('data-i18n') : '',
          lockText: l ? l.innerText.trim() : '',
          size: rr ? [Math.round(rr.width), Math.round(rr.height)] : [0, 0],
          lockSize: lr ? [Math.round(lr.width), Math.round(lr.height)] : [0, 0],
          gap: rr && lr ? Math.round(lr.left - rr.right) : -1,
          sameLine: !!rr && !!lr && Math.abs((rr.top + rr.height / 2) - (lr.top + lr.height / 2)) < 4,
          clearOfHead: !!rr && !!head && rr.left >= Math.round(head.getBoundingClientRect().right) - 4,
          svgPath: svg ? (svg.querySelector('path') || {}).getAttribute('d') : '',
          visible: !!ab && ab.width > 0 && ab.height > 0 && !!rr && rr.width > 0
        };
    }""")
    report("um_refresh_bar", rbar)
    check("um_refresh_button",
          rbar["actsInBar"] is True and rbar["ids"] == ["umRefresh", "umLock"]
          and rbar["text"] == "새로고침" and rbar["i18nKey"] == "um.refresh"
          and rbar["lockText"].find("잠그기") >= 0 and rbar["visible"] is True
          and rbar["size"][1] >= 34 and rbar["sameLine"] is True and rbar["gap"] >= 4)
    check("um_refresh_icon", rbar["svgPath"].startswith("M21.5 2v6h-6"))

    # 인증 요청을 세어 두면 '다시 로그인하지 않았다'를 증명할 수 있다 (응답도 조금 늦춰 로딩 상태를 본다)
    page.evaluate("""() => {
        window.__authCalls = [];
        window.__origAuth = window.SJStore.deptAuth;
        window.SJStore.deptAuth = function (code, pw) {
          window.__authCalls.push([code, pw]);
          const orig = window.__origAuth;
          return new Promise(function (res) { window.setTimeout(function () { res(orig(code, pw)); }, 350); });
        };
    }""")
    # 관리자가 관리자 화면에서 수량을 바꾼 상황: 부여 한도 480→900, 박사 S 2→7벌
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') { d.granted = 900;
          d.gowns.forEach(function (g) { if (g.kind === 'phd') g.sizes[0].have = 7; }); } });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    busy = page.evaluate("""() => {
        const r = document.getElementById('umRefresh');
        const svg = r.querySelector('svg');
        return { ariaBusy: r.getAttribute('aria-busy'), cls: r.className, disabled: r.disabled,
                 anim: getComputedStyle(svg).animationName,
                 msgHidden: document.getElementById('umRefreshMsg').hidden };
    }""")
    report("um_refresh_busy", busy)
    check("um_refresh_busy_state", busy["ariaBusy"] == "true" and "is-busy" in busy["cls"]
          and busy["disabled"] is True and busy["anim"] == "umSpin")
    page.wait_for_timeout(900)
    fresh = page.evaluate("""() => ({
        remain: document.querySelector('.umbal__num').innerText.trim(),
        stats: Array.from(document.querySelectorAll('.umbal__stats b')).map(b => b.innerText.trim()),
        gownSum: document.querySelector('.umg__sum').innerText.trim(),
        gateVisible: !document.getElementById('umGate').hidden,
        openVisible: !document.getElementById('umOpen').hidden,
        errVisible: !document.getElementById('umErr').hidden,
        ariaBusy: document.getElementById('umRefresh').getAttribute('aria-busy'),
        disabled: document.getElementById('umRefresh').disabled,
        msg: document.getElementById('umRefreshMsg').innerText.trim(),
        msgErr: document.getElementById('umRefreshMsg').className.indexOf('is-err') >= 0,
        msgShown: !document.getElementById('umRefreshMsg').hidden
    })""")
    report("um_refresh_result", fresh)
    check("um_refresh_refetches", page.evaluate("() => window.__authCalls.length") == 1
          and page.evaluate("() => window.__authCalls[0]") == ["DEMO-A101", "1234"])
    check("um_refresh_updates", fresh["remain"] == "735" and fresh["stats"] == ["900", "165", "735"]
          and fresh["gownSum"] == "보유 15벌")
    check("um_refresh_stays_open", fresh["gateVisible"] is False and fresh["openVisible"] is True
          and fresh["errVisible"] is False and fresh["ariaBusy"] is None and fresh["disabled"] is False)
    check("um_refresh_message", fresh["msgShown"] is True and fresh["msgErr"] is False
          and "갱신했습니다" in fresh["msg"])
    # 안내는 몇 초 뒤 스스로 사라진다
    page.wait_for_timeout(4400)
    check("um_refresh_message_autohide",
          page.evaluate("() => document.getElementById('umRefreshMsg').hidden") is True)

    # 권한(이용 항목)이 바뀌어도 새로고침 한 번으로 화면 구성이 따라온다 — 학위복 끄기 → 켜기
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') d.features = { unimoney: true, gown: false }; });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    page.wait_for_timeout(800)
    off = um_feature_state(page)
    report("um_refresh_permissions", {k: off[k] for k in
        ["single", "tracks", "gownInDom", "gownCards", "balVisible", "titleKey"]})
    check("um_refresh_applies_permissions",
          off["gownInDom"] is False and off["gownCards"] == 0 and off["single"] is True
          and off["balVisible"] is True and off["titleKey"] == "um.title")
    # 원래대로 돌려 놓고 새로고침 — 둘 다 · 부여 480 · 박사 S 2벌
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') { d.granted = 480;
          d.features = { unimoney: true, gown: true };
          d.gowns.forEach(function (g) { if (g.kind === 'phd') g.sizes[0].have = 2; }); } });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    page.wait_for_timeout(800)
    back = um_feature_state(page)
    check("um_refresh_restores", back["gownVisible"] is True and back["gownCards"] == 3
          and back["single"] is False and back["titleKey"] == "um.titleBoth"
          and page.inner_text(".umbal__num").strip() == "315")

    # 연결이 끊긴 경우 — 보던 내용은 지우지 않고 안내만 남긴다
    page.evaluate("""() => { window.SJStore.deptAuth = function () {
        return Promise.reject(new Error('NETWORK')); }; }""")
    page.click("#umRefresh")
    page.wait_for_timeout(500)
    net = page.evaluate("""() => ({
        gateVisible: !document.getElementById('umGate').hidden,
        openVisible: !document.getElementById('umOpen').hidden,
        remain: document.querySelector('.umbal__num').innerText.trim(),
        msg: document.getElementById('umRefreshMsg').innerText.trim(),
        msgErr: document.getElementById('umRefreshMsg').className.indexOf('is-err') >= 0,
        ariaBusy: document.getElementById('umRefresh').getAttribute('aria-busy'),
        disabled: document.getElementById('umRefresh').disabled
    })""")
    report("um_refresh_network", net)
    check("um_refresh_network_keeps_view",
          net["openVisible"] is True and net["gateVisible"] is False and net["remain"] == "315"
          and net["msgErr"] is True and "새로고침하지 못했습니다" in net["msg"]
          and net["ariaBusy"] is None and net["disabled"] is False)
    page.evaluate("() => { window.SJStore.deptAuth = window.__origAuth; }")

    # 발급 정보가 폐기·재발급되어 더 이상 통하지 않으면 그때만 게이트로 돌아간다
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') d.pw = '9999'; });
        return window.SJStore.replaceAll(list); })""")
    page.click("#umRefresh")
    page.wait_for_timeout(600)
    revoked = um_gate_state(page)
    report("um_refresh_revoked", {k: revoked[k] for k in
        ["gateVisible", "openVisible", "errVisible", "codeValue", "gownCards", "balanceNums"]})
    check("um_refresh_revoked_returns_gate",
          revoked["gateVisible"] is True and revoked["openVisible"] is False
          and revoked["errVisible"] is True and revoked["codeValue"] == ""
          and revoked["gownCards"] == 0 and revoked["balanceNums"] == 0)
    # 원래 비밀번호로 되돌리고 다시 인증 — 이후 검사는 잠금 해제된 A101 상태에서 이어진다
    page.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') d.pw = '1234'; });
        return window.SJStore.replaceAll(list); })""")
    page.fill("#umCode", "DEMO-A101")
    page.fill("#umPw", "1234")
    page.click("#umSubmit")
    page.wait_for_timeout(500)
    check("um_reauth_after_revoked", page.evaluate("() => !document.getElementById('umOpen').hidden")
          and page.inner_text(".umbal__num").strip() == "315")

    # ③-b 금액 천 단위 콤마 — 부여 한도를 12,500 으로 잠깐 올려 다시 열면 12,500 / 12,335
    cpage = ctx.new_page()
    cpage.goto(URL, wait_until="load")
    cpage.wait_for_timeout(500)
    cpage.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') d.granted = 12500; });
        return window.SJStore.replaceAll(list);
    })""")
    cpage.goto(URL, wait_until="load")
    cpage.wait_for_timeout(500)
    um_open(cpage)
    cpage.fill("#umCode", "DEMO-A101")
    cpage.fill("#umPw", "1234")
    cpage.click("#umSubmit")
    cpage.wait_for_timeout(500)
    money = cpage.evaluate("""() => ({
        remain: document.querySelector('.umbal__num').innerText.trim(),
        stats: Array.from(document.querySelectorAll('.umbal__stats b')).map(b => b.innerText.trim()),
        row: Array.from(document.querySelectorAll('.umtable tbody tr')[0].children).map(td => td.innerText.trim())
    })""")
    report("um_money_commas", money)
    check("um_money_commas", money["remain"] == "12,335"
          and money["stats"] == ["12,500", "165", "12,335"]
          and money["row"][2] == "-30" and money["row"][3] == "12,335")
    # 시연 데이터는 원래 값(480)으로 되돌려 둔다
    cpage.evaluate("""() => window.SJStore.listDepartments().then(function (list) {
        list.forEach(function (d) { if (d.code === 'DEMO-A101') d.granted = 480; });
        return window.SJStore.replaceAll(list);
    })""")
    cpage.close()

    # 케이스 1 · DEMO-A101(유니머니 + 학위복): 두 패널이 2단으로 모두 열린다
    a_feat = um_feature_state(page)
    report("um_feat_a101", {k: a_feat[k] for k in
        ["single", "tracks", "children", "gownInDom", "gownVisible", "gownCards",
         "balVisible", "balanceNums", "guideInDom", "title", "titleKey"]})
    check("um_a101_shows_both",
          a_feat["single"] is False and a_feat["tracks"] == 2
          and a_feat["gownVisible"] is True and a_feat["gownCards"] == 3
          and a_feat["balVisible"] is True and a_feat["balanceNums"] == 1
          and a_feat["guideVisible"] is True)
    check("um_a101_title", a_feat["titleKey"] == "um.titleBoth"
          and "유니머니" in a_feat["title"] and "학위복" in a_feat["title"])

    # 잠그기 · 다시 게이트만, 내용은 모두 지워짐
    page.click("#umLock")
    page.wait_for_timeout(400)
    locked = um_gate_state(page)
    report("um_after_lock", {k: locked[k] for k in ["gateVisible", "openVisible", "gownCards", "balanceNums"]})
    check("um_lock_works", locked["gateVisible"] is True and locked["openVisible"] is False
          and locked["gownCards"] == 0 and locked["balanceNums"] == 0
          and locked["codeValue"] == "" and locked["pwValue"] == "")
    check("um_lock_hides_scheme", not any(w in locked["panelText"] for w in
          ["한도 부여", "보안 · 관리 원칙", "학위복 보유현황", "잔여 유니머니"]))
    # 잠그면 새로고침용으로 들고 있던 코드·비밀번호도 지운다 — 숨은 버튼을 눌러도 아무 요청도 없어야 한다
    page.evaluate("""() => { window.__lockCalls = 0; const o = window.__origAuth;
        window.SJStore.deptAuth = function (c, p) { window.__lockCalls++; return o(c, p); };
        document.getElementById('umRefresh').click(); }""")
    page.wait_for_timeout(450)
    after_lock = page.evaluate("""() => ({ calls: window.__lockCalls,
        gate: !document.getElementById('umGate').hidden,
        open: !document.getElementById('umOpen').hidden,
        msgHidden: document.getElementById('umRefreshMsg').hidden })""")
    report("um_refresh_after_lock", after_lock)
    check("um_refresh_cleared_after_lock", after_lock["calls"] == 0 and after_lock["gate"] is True
          and after_lock["open"] is False and after_lock["msgHidden"] is True)
    page.evaluate("() => { window.SJStore.deptAuth = window.__origAuth; }")

    # 체험용 칩: 코드·비번 자동 입력 후 바로 열림
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(400)
    chip = um_gate_state(page)
    check("um_chip_opens", chip["openVisible"] is True and chip["gateVisible"] is False)
    check("um_chip_remain", page.inner_text(".umbal__num").strip() == "315")

    # 다른 학과 코드
    page.click("#umLock")
    page.wait_for_timeout(300)
    page.fill("#umCode", "demo-b202")
    page.fill("#umPw", "5678")
    page.click("#umSubmit")
    page.wait_for_timeout(400)
    report("um_b", page.inner_text(".umbal__dept") + " / " + page.inner_text(".umbal__num"))
    report("um_b_rows", page.evaluate("() => document.querySelectorAll('.umtable tbody tr').length"))
    report("um_b_gowns", page.evaluate("""() => Array.from(document.querySelectorAll('.umg__sum'))
        .map(e => e.innerText.replace(/\\n/g, ' '))"""))
    check("um_b_unlocked", page.inner_text(".umbal__num").strip() == "180")

    # 케이스 2 · DEMO-B202(유니머니만): 학위복 보유현황은 DOM에도 화면에도 없다 · 1단
    b_feat = um_feature_state(page)
    report("um_feat_b202", {k: b_feat[k] for k in
        ["single", "tracks", "children", "gownInDom", "gownVisible", "gownCards", "gownTables",
         "balVisible", "balanceNums", "guideInDom", "title", "titleKey", "childBoxes"]})
    check("um_b202_gown_absent",
          b_feat["gownInDom"] is False and b_feat["gownVisible"] is False
          and b_feat["gownCards"] == 0 and b_feat["gownTables"] == 0 and b_feat["gownHeads"] == 0
          and "학위복 보유현황" not in b_feat["text"])
    check("um_b202_um_shown",
          b_feat["balVisible"] is True and b_feat["balanceNums"] == 1
          and b_feat["guideVisible"] is True
          and all(w in b_feat["text"] for w in ["한도 부여", "주문 시 자동 차감", "보안 · 관리 원칙"]))
    check("um_b202_single_column",
          b_feat["single"] is True and b_feat["tracks"] == 1 and len(b_feat["children"]) == 1)
    check("um_b202_single_fills_row", centered_in_single(b_feat))
    check("um_b202_title", b_feat["titleKey"] == "um.title" and "유니머니" in b_feat["title"])
    page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(250)
    page.locator("#umOpen").screenshot(path=OUT + "/verify-um-b202.png")

    # 케이스 3 · DEMO-C303(학위복만): 유니머니 잔여·제도 안내는 DOM에도 화면에도 없다 · 1단
    page.click("#umLock")
    page.wait_for_timeout(300)
    page.fill("#umCode", "DEMO-C303")
    page.fill("#umPw", "9012")
    page.click("#umSubmit")
    page.wait_for_timeout(500)
    c_feat = um_feature_state(page)
    report("um_feat_c303", {k: c_feat[k] for k in
        ["single", "tracks", "children", "gownInDom", "gownVisible", "gownCards",
         "balInDom", "balVisible", "balanceNums", "guideInDom", "colInDom", "title", "titleKey", "childBoxes"]})
    check("um_c303_um_absent",
          c_feat["balInDom"] is False and c_feat["balVisible"] is False
          and c_feat["colInDom"] is False and c_feat["guideInDom"] is False
          and c_feat["balanceNums"] == 0
          and not any(w in c_feat["text"] for w in ["유니머니", "한도 부여", "선결제", "보안 · 관리 원칙", "제도 안내"]))
    check("um_c303_gown_shown",
          c_feat["gownVisible"] is True and c_feat["gownCards"] == 3
          and "학위복 보유현황" in c_feat["text"])
    check("um_c303_dept_name", "자연계열 C학과" in page.inner_text("#umGown"))
    check("um_c303_single_column",
          c_feat["single"] is True and c_feat["tracks"] == 1 and len(c_feat["children"]) == 1)
    check("um_c303_single_fills_row", centered_in_single(c_feat))
    check("um_c303_title", c_feat["titleKey"] == "um.titleGown" and "학위복" in c_feat["title"])
    # 보유 0인 사이즈(C303 박사 XL)만 대여불가 — 나머지는 대여 가능
    c_gown = page.evaluate("""() => ({
        lots: Array.from(document.querySelectorAll('.umg__sum')).map(e => e.innerText.trim()),
        states: Array.from(document.querySelectorAll('.umg__st')).map(s => s.innerText),
        zeroRows: Array.from(document.querySelectorAll('.umg__card'))[0]
          ? Array.from(Array.from(document.querySelectorAll('.umg__card'))[0].querySelectorAll('tbody tr'))
            .filter(tr => tr.children[1].innerText.trim() === '0')
            .map(tr => tr.children[2].innerText.trim()) : []
    })""")
    report("um_c303_gown", c_gown)
    check("um_c303_zero_unavailable", "대여불가" in c_gown["states"]
          and c_gown["zeroRows"] == ["대여불가"])
    check("um_c303_sum", c_gown["lots"] == ["보유 4벌", "보유 14벌", "보유 27벌"])
    page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(250)
    page.locator("#umOpen").screenshot(path=OUT + "/verify-um-c303.png")

    # C303는 영문에서도 학위복 제목/문구만 영문으로 나온다
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(350)
    c_en = um_feature_state(page)
    report("um_c303_en", {k: c_en[k] for k in ["title", "titleKey", "text"]})
    check("um_c303_en_title", "Gown inventory" in c_en["title"] and "UniMoney" not in c_en["text"])
    check("um_c303_en_no_hangul", not re.search(r"[\uAC00-\uD7A3]", c_en["text"]))
    en_gown = page.evaluate("""() => ({
        lots: Array.from(document.querySelectorAll('.umg__sum')).map(e => e.innerText.trim()),
        heads: Array.from(document.querySelectorAll('.umg__table th')).map(t => t.innerText),
        states: Array.from(document.querySelectorAll('.umg__st')).map(s => s.innerText)
    })""")
    report("um_c303_en_gown", en_gown)
    check("um_c303_en_gown_copy", en_gown["lots"] == ["In stock 4", "In stock 14", "In stock 27"]
          and en_gown["heads"][:3] == ["Size", "In stock", "Status"]
          and "Unavailable" in en_gown["states"] and "Available" in en_gown["states"])
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

    page.click("#umLock")
    page.wait_for_timeout(300)
    page.click("#umToggle")
    page.wait_for_timeout(700)
    refolded = um_fold_state(page)
    report("um_after_second_click", refolded)
    check("um_collapses_again", refolded["open"] is False and refolded["bodyH"] <= 1
          and refolded["visibility"] == "hidden" and "열기" in refolded["toggleText"])
    check("um_still_on_screen_after_fold", page.evaluate("""() => {
        const r = document.querySelector('.umquiet__bar').getBoundingClientRect();
        return r.height > 0 && r.width > 0; }"""))
    report("um_section_bg", page.evaluate("() => getComputedStyle(document.getElementById('unimoney')).backgroundColor"))
    report("um_gate_bg", page.evaluate("() => getComputedStyle(document.querySelector('.umgate__card')).backgroundColor"))
    report("um_currency_shown", page.evaluate("() => /\\d{1,3}(,\\d{3})+\\s*원/.test(document.getElementById('unimoney').innerText)"))

    # 상담·문의
    report("contact_info_rows", page.evaluate("() => document.querySelectorAll('.cinfo tbody tr').length"))
    # 2026-12-14 사용자 요청: '온라인 주문' 행도 첫 화면 '상품 안내 바로가기'와 같은 세 쇼핑몰로 연결
    cstore = page.evaluate("""() => {
        const row = Array.from(document.querySelectorAll('.cinfo tbody tr'))
          .find(tr => tr.querySelector('th') && tr.querySelector('th').innerText.trim() === '온라인 주문');
        if (!row) return null;
        const links = Array.from(row.querySelectorAll('a'));
        const sc = Array.from(document.querySelectorAll('.hero__shortcuts a.shortcut'));
        const cell = row.querySelector('td');
        const cr = cell.getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        return {
          count: links.length,
          names: links.map(a => a.innerText.trim()),
          hrefs: links.map(a => a.getAttribute('href')),
          targets: links.map(a => a.getAttribute('target')),
          rels: links.map(a => a.getAttribute('rel')),
          heroHrefs: sc.map(a => a.getAttribute('href')),
          heroNames: sc.map(a => a.querySelector('.shortcut__name').innerText.trim()),
          heights: links.map(a => Math.round(a.getBoundingClientRect().height)),
          rows: Array.from(new Set(links.map(a => Math.round(a.getBoundingClientRect().top)))).length,
          fits: cr.right <= w + 1 && cr.width > 0,
          oldCopyGone: row.innerText.indexOf('스마트스토어에서도 구매할 수 있습니다') < 0
        };
    }""")
    report("contact_store_links", cstore)
    check("contact_store_three_links",
          cstore is not None and cstore["count"] == 3
          and cstore["hrefs"] == ["https://univgoods.kr/shop/list.php?cate=902",
                                  "https://univgoods.kr",
                                  "https://smartstore.naver.com/univgoods"]
          and cstore["hrefs"] == cstore["heroHrefs"]
          and cstore["names"] == cstore["heroNames"]
          and all(t == "_blank" for t in cstore["targets"])
          and all("noopener" in (r or "") for r in cstore["rels"]))
    check("contact_store_links_tidy",
          cstore is not None and cstore["fits"] is True and cstore["oldCopyGone"] is True
          and all(h >= 18 for h in cstore["heights"]) and cstore["rows"] <= 2)
    report("contact_info_head", page.inner_text(".cinfo").replace("\n", " | ")[:120])

    # 2026-12-14 사용자 요청: 문의 구분에 7번째 '그 외 기타 문의' 추가 — 마지막 줄 전체 폭
    kinds = page.evaluate("""() => {
        const seg = document.querySelector('#quoteForm .seg');
        const opts = Array.from(seg.querySelectorAll('.seg__opt'));
        const last = opts[opts.length - 1];
        const r = last.getBoundingClientRect(), s = seg.getBoundingClientRect();
        const rows = {};
        opts.forEach(o => { const t = Math.round(o.getBoundingClientRect().top);
            (rows[t] = rows[t] || []).push(Math.round(o.getBoundingClientRect().width)); });
        const checked = document.querySelector('#quoteForm input[name=\"kind\"]:checked');
        return { count: opts.length,
                 labels: opts.map(o => o.querySelector('span').innerText.trim()),
                 values: opts.map(o => o.querySelector('input[name=\"kind\"]').value),
                 lastLabelKey: last.querySelector('span').getAttribute('data-i18n'),
                 lastIsWide: last.classList.contains('seg__opt--wide'),
                 lastFullWidth: Math.abs(Math.round(r.width) - Math.round(s.width)) <= 1,
                 lastBottom: Math.abs(Math.round(r.bottom) - Math.round(s.bottom)) <= 1,
                 overflow: Math.round(r.right) > Math.round(s.right) + 1,
                 rows: Object.values(rows),
                 defaultChecked: checked ? checked.value : '' };
    }""")
    report("form_kind_options", kinds)
    check("form_kind_seven", kinds["count"] == 7
          and kinds["values"][-1] == "그 외 기타 문의" and kinds["labels"][-1] == "그 외 기타 문의"
          and kinds["labels"][:6] == ["학사 · 석사 · 박사 학위복 제작·대여", "학교 점퍼 제작",
                                     "굿즈 각인 · 소량 구매", "행사 선물세트 제작",
                                     "산지니 탈인형 대여", "상장케이스 · 학위기 · 상장내지 · 상패 제작"])
    check("form_kind_default_first", kinds["defaultChecked"] == "학사 · 석사 · 박사 학위복 제작·대여")
    check("form_kind7_last_full_width", kinds["lastLabelKey"] == "f.kind7"
          and kinds["lastIsWide"] is True and kinds["lastFullWidth"] is True
          and kinds["lastBottom"] is True and kinds["overflow"] is False)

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
        settlement: document.querySelector('#umOpen .um__title').innerText.replace(/\\n/g, ' / '),
        umPanel: document.querySelector('.umgown__head h3').innerText,
        pay: document.querySelector('.pay__main h3').innerText,
        showcase: Array.from(document.querySelectorAll('.reel__h')).map(e => e.innerText),
        itemsTitle: document.querySelector('#items .h2').innerText,
        process: Array.from(document.querySelectorAll('.step h3')).map(e => e.innerText),
        contact: document.querySelector('#contact .h2').innerText.replace(/\\n/g, ' / '),
        submit: document.querySelector('#submitBtn').innerText.trim(),
        nav: Array.from(document.querySelectorAll('.nav a')).map(a => a.innerText.trim())
      })"""))
    report("en_hangul_left", page.evaluate("() => (document.body.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length"))
    # 2026-12-14 사용자 추가 지시: 영문도 '학교 행사에 함께 입는' 취지로
    report("en_jacket_copy", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        return { lead: r.querySelector('.reel__lead').innerText.trim(),
                 c1: r.querySelector('.reel__detail .rd__list li').textContent.trim() }; }"""))
    check("en_jacket_event_wording", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        return r.querySelector('.reel__lead').innerText.indexOf('university events') >= 0
            && r.querySelector('.reel__detail .rd__list li').textContent.indexOf('University events') >= 0; }"""))
    # 2026-12-14 사용자 요청: 6번째 카드 상장·학위기·상패 EN 문구
    report("en_cert_copy", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[5];
        const k6 = document.querySelector('[data-i18n=\"f.kind6\"]');
        return { title: r.querySelector('.reel__h').innerText.trim(),
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 tag: r.querySelector('.reel__tag').innerText.trim(),
                 items: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 kind6: k6 ? k6.innerText.trim() : '' }; }"""))
    check("en_cert_copy_ok", page.evaluate("""() => { const r = document.querySelectorAll('.reel')[5];
        const k6 = document.querySelector('[data-i18n=\"f.kind6\"]');
        const t = r.querySelector('.reel__h').innerText.trim();
        return t === 'Certificate case · diploma · inserts · plaques'
            && r.querySelector('.reel__tag').innerText.trim() === 'Printing · made to order'
            && r.querySelectorAll('.reel__detail .rd__list li').length === 4
            && !!k6 && k6.innerText.indexOf('plaque') >= 0; }"""))
    # 2026-12-24: 7번째 카드 웰컴 기프트 EN 문구
    en_welcome = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[6];
        return { title: r.querySelector('.reel__h').innerText.trim(),
                 tag: r.querySelector('.reel__tag').innerText.trim(),
                 label: r.querySelector('.reel__open').innerText.trim(),
                 aria: r.querySelector('.reel__media').getAttribute('aria-label'),
                 items: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 note: r.querySelector('.reel__detail .rd__note').textContent.trim(),
                 hangul: (r.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length }; }""")
    report("en_welcome_copy", en_welcome)
    check("en_welcome_copy_ok", en_welcome["title"] == "Welcome gift"
          and en_welcome["tag"] == "Visitor gift · made to order"
          and en_welcome["label"] == "Actual production footage"
          and en_welcome["aria"] == "Open the welcome gift production video"
          and len(en_welcome["items"]) == 4 and en_welcome["hangul"] == 0)
    # 2026-12-15: 사진 두 장 갤러리 문구도 영문으로 (카드 라벨 · 모달 썸네일 구성 전체 / 포장 완료)
    en_gallery_card = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[2];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        return { label: r.querySelector('.reel__open').innerText.trim(),
                 aria: r.querySelector('.reel__media').getAttribute('aria-label'),
                 alts: imgs.map(i => i.getAttribute('alt')),
                 hangul: (r.innerText.match(/[\uAC00-\uD7A3]/g) || []).length }; }""")
    report("en_goods_gallery_card", en_gallery_card)
    check("en_goods_gallery_card_ok", en_gallery_card["label"] == "Actual set · 2 photos · 1 video"
          and "two" in en_gallery_card["aria"] and "video" in en_gallery_card["aria"]
          and all(a and not re.search(r"[\uAC00-\uD7A3]", a) for a in en_gallery_card["alts"]))
    # 2026-12-15: 학교 점퍼 실제 제작 사진 8장도 영문 라벨·사진 설명·안내 문구로
    en_jacket_gallery = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        return { label: r.querySelector('.reel__open').innerText.trim(),
                 aria: r.querySelector('.reel__media').getAttribute('aria-label'),
                 alts: imgs.map(i => i.getAttribute('alt')),
                 labels: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 note: (r.querySelector('.rd__note') || {}).innerText || '',
                 hangul: (r.innerText.match(/[\uAC00-\uD7A3]/g) || []).length }; }""")
    report("en_jacket_gallery_card", en_jacket_gallery)
    check("en_jacket_gallery_card_ok", en_jacket_gallery["label"] == "Actual set · 8 photos"
          and "eight" in en_jacket_gallery["aria"]
          and len(en_jacket_gallery["alts"]) == 8
          and all(a and not re.search(r"[\uAC00-\uD7A3]", a) for a in en_jacket_gallery["alts"])
          and all(k not in a for a in en_jacket_gallery["alts"] for k in ("PUSAN", "PNU"))
          and "class jacket" in en_jacket_gallery["note"].lower()
          and len(en_jacket_gallery["labels"]) == 5
          and "varsity jacket" in en_jacket_gallery["labels"][1]
          and "lining" in en_jacket_gallery["labels"][3])
    page.click(".reel:nth-child(2) .reel__cta")
    page.wait_for_timeout(500)
    en_jacket_modal = page.evaluate("""() => {
        const group = document.querySelector('#reelMedia .mgallery__thumbs');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        return {
          open: !document.getElementById('reelModal').hidden,
          title: document.getElementById('reelTitle').innerText.trim(),
          kicker: document.querySelector('#reelModal .modal__kicker').innerText.trim(),
          labels: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
          group: group ? group.getAttribute('aria-label') : '',
          mainAlt: img ? img.getAttribute('alt') || '' : '',
          note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '',
          hangul: (document.querySelector('#reelMedia').innerText.match(/[\uAC00-\uD7A3]/g) || []).length };
    }""")
    report("en_jacket_gallery_modal", en_jacket_modal)
    check("en_jacket_gallery_modal_ok", en_jacket_modal["open"] is True
          and en_jacket_modal["title"] == "Class jacket"
          and en_jacket_modal["labels"] == ["Front view", "Back view", "Back embroidery", "Front detail",
                                           "Chest patch", "Sleeve crest", "Sleeve lettering", "Inner lining"]
          and en_jacket_modal["kicker"] == "Delivered case"
          and en_jacket_modal["group"] == "Choose one of 8 photos"
          and en_jacket_modal["hangul"] == 0
          and not re.search(r"[\uAC00-\uD7A3]", en_jacket_modal["mainAlt"] or "x"))
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    page.click(".reel:nth-child(3) .reel__cta")
    page.wait_for_timeout(500)
    en_gallery_modal = page.evaluate("""() => {
        const group = document.querySelector('#reelMedia .mgallery__thumbs');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        return {
          open: !document.getElementById('reelModal').hidden,
          kicker: document.querySelector('#reelModal .modal__kicker').innerText.trim(),
          labels: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
          group: group ? group.getAttribute('aria-label') : '',
          mainAlt: img ? img.getAttribute('alt') || '' : '',
          hangul: (document.querySelector('#reelMedia').innerText.match(/[\uAC00-\uD7A3]/g) || []).length };
    }""")
    report("en_goods_gallery_modal", en_gallery_modal)
    check("en_goods_gallery_modal_ok", en_gallery_modal["open"] is True
          and en_gallery_modal["labels"] == ["Full set", "Packed box"]
          and en_gallery_modal["kicker"] == "Delivered case"
          and not re.search(r"[\uAC00-\uD7A3]", en_gallery_modal["mainAlt"] or "x"))
    # 2026-12-15: 상장·상패 카드의 상패 사진 두 장(크리스탈 · 원목)도 영문 라벨·사진 설명·안내 문구로
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    en_cert_gallery = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[5];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        return { label: r.querySelector('.reel__open').innerText.trim(),
                 aria: r.querySelector('.reel__media').getAttribute('aria-label'),
                 alts: imgs.map(i => i.getAttribute('alt')),
                 note: (r.querySelector('.rd__note') || {}).innerText || '',
                 hangul: (r.innerText.match(/[\uAC00-\uD7A3]/g) || []).length }; }""")
    report("en_cert_gallery_card", en_cert_gallery)
    check("en_cert_gallery_card_ok", en_cert_gallery["label"] == "Actual set · 2 photos"
          and "two" in en_cert_gallery["aria"]
          and len(en_cert_gallery["alts"]) == 2
          and all(a and not re.search(r"[\uAC00-\uD7A3]", a) for a in en_cert_gallery["alts"])
          and "plaque" in en_cert_gallery["note"].lower())
    page.click(".reel:nth-child(6) .reel__cta")
    page.wait_for_timeout(600)
    en_cert_modal = page.evaluate("""() => {
        const group = document.querySelector('#reelMedia .mgallery__thumbs');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        return { open: !document.getElementById('reelModal').hidden,
                 title: document.getElementById('reelTitle').innerText.trim(),
                 kicker: document.querySelector('#reelModal .modal__kicker').innerText.trim(),
                 labels: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.innerText.trim()),
                 group: group ? group.getAttribute('aria-label') : '',
                 tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''}).getAttribute('aria-label'),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 mainAlt: img ? img.getAttribute('alt') || '' : '',
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '',
                 hangul: (document.querySelector('#reelMedia').innerText.match(/[\uAC00-\uD7A3]/g) || []).length };
    }""")
    report("en_cert_gallery_modal", en_cert_modal)
    check("en_cert_gallery_modal_ok", en_cert_modal["open"] is True
          and en_cert_modal["title"] == "Certificate case · diploma · inserts · plaques"
          # 2026-12-16: 상패는 제품 탭으로 나뉘어 탭 이름이 영문으로 나온다(탭마다 사진 한 장)
          and en_cert_modal["labels"] == ["Crystal plaque", "Wooden plaque"]
          and en_cert_modal["tablist"] == "Products"
          and en_cert_modal["cap"] == "Crystal plaque"
          and en_cert_modal["kicker"] == "Delivered case"
          and en_cert_modal["group"] == ""
          and en_cert_modal["hangul"] == 0
          and not re.search(r"[\uAC00-\uD7A3]", en_cert_modal["mainAlt"] or "x"))
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    # 모달을 연 채로는 상단 언어 버튼이 가려지므로(배경막), 닫은 뒤 언어를 바꿔 모달 문구를 다시 본다
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(400)
    page.click(".reel:nth-child(3) .reel__cta")
    page.wait_for_timeout(500)
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(400)
    switched = page.evaluate("""() => ({ labels: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
        src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    report("gallery_reopen_ko", switched)
    check("gallery_reopens_first_photo_ko", switched["labels"] == ["구성 전체", "포장 완료"]
          and switched["src"] == "goods-engraving-packed.jpg"
          and switched["pressed"] == ["false", "true"])
    # 다시 열 때는 늘 첫 장(구성 전체)부터 보여 준다
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    page.click(".reel:nth-child(3) .reel__cta")
    page.wait_for_timeout(500)
    reopened = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    report("gallery_reopen_first", reopened)
    check("gallery_reopens_from_first", reopened["src"] == "goods-engraving-case.jpg"
          and reopened["pressed"] == ["true", "false"])
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(400)
    # 2026-12-14 사용자 요청: 7번째 '그 외 기타 문의' 영문 표기
    en_kind7 = page.evaluate("""() => { const k = document.querySelector('[data-i18n=\"f.kind7\"]');
        const inputs = Array.from(document.querySelectorAll('#quoteForm input[name=\"kind\"]'));
        return { text: k ? k.innerText.trim() : '',
                 hangul: k ? (k.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length : -1,
                 value: inputs.length ? inputs[inputs.length - 1].value : '' }; }""")
    report("en_kind7", en_kind7)
    check("en_kind7_ok", en_kind7["text"] == "Other enquiries" and en_kind7["hangul"] == 0
          and en_kind7["value"] == "그 외 기타 문의")
    report("en_hangul_outside_footer", page.evaluate("""() => { const f = document.querySelector('.footer').innerText;
        const rest = document.body.innerText.replace(f, '');
        return (rest.match(/[\\uAC00-\\uD7A3]/g) || []).length; }"""))
    report("en_hangul_sample", page.evaluate("() => (document.body.innerText.match(/[^\\n]*[\\uAC00-\\uD7A3][^\\n]*/g) || []).slice(0, 8)"))
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)
    report("ko_back", page.evaluate("() => document.querySelector('#umOpen .um__title').innerText.replace(/\\n/g, ' / ')"))

    # 영문에서도 바로가기 카드 문구가 모두 영문으로 (한글 남김 없이)
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(400)
    sc_en = page.evaluate("""() => {
        const box = document.querySelector('.hero__shortcuts');
        return { title: box.querySelector('.shortcuts__title').innerText.trim(),
                 names: Array.from(box.querySelectorAll('.shortcut__name')).map(e => e.innerText.trim()),
                 keycaps: Array.from(box.querySelectorAll('.keycap')).map(e => e.innerText.trim()),
                 imgs: Array.from(box.querySelectorAll('.keycap__box')).map(e => e.getAttribute('src').split('/').pop()),
                 hangul: (box.innerText.match(/[\uAC00-\uD7A3]/g) || []).length };
    }""")
    report("hero_shortcuts_en", sc_en)
    check("hero_shortcuts_en_ok",
          sc_en["title"] == "Product guide shortcuts"
          and sc_en["names"] == ["Office supplies", "Promotional goods", "School Mall (Naver Smart Store)"]
          and sc_en["keycaps"] == ["", "", ""]
          and sc_en["imgs"] == ["box-blue.png", "box-orange.png", "box-yellow.png"]
          and sc_en["hangul"] == 0)
    cta_en = page.evaluate("""() => Array.from(document.querySelectorAll('.reel__cta'))
        .map(b => b.innerText.replace(/\\s+/g, ' ').trim())""")
    report("showcase_cta_texts_en", cta_en)
    check("showcase_cta_no_arrow_en", len(cta_en) == 7
          and cta_en.count("See delivery cases") == 6
          and cta_en[-3] == "See rental & donation details")
    arrow_en = page.evaluate("""() => {
        const re = /[\u2190-\u21FF\u25B6\u25B8\u203A\u00BB\u27A1\u27F6]/;
        const t = document.body.innerText;
        return { count: (t.match(new RegExp(re.source, 'g')) || []).length,
                 sample: t.split('\\n').filter(l => re.test(l)).slice(0, 6) }; }""")
    report("arrows_in_page_en", arrow_en)
    check("no_text_arrows_sitewide_en", arrow_en["count"] == 0)
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

    # EN view
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(300)
    report("en_h1", page.inner_text("h1").replace("\n", " / "))
    report("en_nav", page.inner_text(".nav").replace("\n", " | "))
    report("en_process_note", page.inner_text("#process .sec__note")[:120])
    report("en_pay", page.inner_text(".pay__main h3"))
    report("en_docs", page.inner_text(".pay__doclist").replace("\n", " | "))
    report("en_submit", page.inner_text("#submitBtn").strip())
    # 2026-12-15: 접힌 바·인증 게이트 문구도 영문으로('유니머니' 삭제)
    en_um_copy = page.evaluate("""() => { const sec = document.getElementById('unimoney');
        return { aria: sec.getAttribute('aria-label'),
                 openTxt: sec.querySelector('.umquiet__whenClosed').textContent.trim(),
                 closeTxt: sec.querySelector('.umquiet__whenOpen').textContent.trim(),
                 kick: sec.querySelector('.umgate__kick').textContent.trim(),
                 note: sec.querySelector('.umgate__note').textContent.trim(),
                 barText: sec.querySelector('.umquiet__bar').innerText }; }""")
    report("en_um_gate_copy", en_um_copy)
    check("en_um_gate_copy_ok", en_um_copy["aria"] == "Institution contact sign-in"
          and en_um_copy["openTxt"] == "Institution contact sign-in"
          and en_um_copy["closeTxt"] == "Close contact sign-in"
          and en_um_copy["kick"] == "Institution contact sign-in"
          and en_um_copy["note"] == "Enter the department code and password you were issued to see only the items your department uses."
          and "UniMoney" not in en_um_copy["barText"])
    um_open(page)
    page.click('.umchip[data-code="DEMO-A101"]')
    page.wait_for_timeout(300)
    report("en_um_title", page.inner_text("#umOpen .um__title").replace("\n", " / "))
    report("en_um_toggle", page.inner_text("#umToggle").strip())
    report("en_um_dept", page.inner_text(".umbal__dept"))
    report("en_um_stats", page.inner_text(".umbal__stats").replace("\n", " | "))
    report("en_um_headers", page.inner_text(".umtable thead").replace("\n", " | "))
    report("en_contact", page.inner_text(".cinfo").replace("\n", " | ")[:110])
    en_body = page.inner_text("body")
    # 2026-12-14: 산지니 탈인형 대여 카드가 밝히는 고유 이름만 영문에서도 허용
    for ok_phrase in ["Pusan National University Development Fund", "Pusan National University sponsor house",
                      "Sanjini mascot"]:
        en_body = en_body.replace(ok_phrase, "")
    report("en_forbidden", [w for w in ["PNU", "Pusan National", "Sponsor House"] if w in en_body] +
           (["Sanjini(character)"] if re.search(r"Sanjini(?!\s*Mall)", en_body, re.I) else []))
    report("en_sanjinimall", "Sanjini Mall" in page.title())
    page.evaluate("() => window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + "/verify-desktop-en.png")
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(300)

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
    page.fill("#f-items", "학교 점퍼 40벌")
    page.fill("#f-due", "2월 셋째 주")
    page.fill("#f-size", "M·L 각 10벌")
    page.fill("#f-memo", "로고 AI 파일 보유, 가슴 자수 희망")
    page.check('input[name="agree"]')
    page.wait_for_timeout(200)
    href = page.get_attribute("#mailtoBtn", "href")
    report("mailto_href_head", href[:90])
    report("mailto_has_body", "body=" in href and "%ED%95%99%EA%B5%90%20%EC%A0%90%ED%8D%BC" in href)

    err_before = len(errors)
    net_before = len(issues)
    # ① 접수 실패 — 서버(저장소)가 실패를 돌려주면 오류 안내가 뜨고 입력 내용은 그대로 남는다
    page.evaluate("""() => {
        window.__origSubmitInquiry = window.SJStore.submitInquiry;
        window.SJStore.submitInquiry = function () { return Promise.resolve({ ok: false, code: 'NETWORK' }); };
    }""")
    page.click("#submitBtn")
    page.wait_for_timeout(800)
    report("status_on_failure", page.inner_text("#formStatus").strip()[:60])
    report("fields_kept_on_failure", page.input_value("#f-org"))
    check("form_error_on_store_failure", "접수하지 못했습니다" in page.inner_text("#formStatus"))
    check("form_keeps_fields_on_failure", page.input_value("#f-org") == "○○대학교 ○○학과")
    page.evaluate("() => { window.SJStore.submitInquiry = window.__origSubmitInquiry; }")
    del errors[err_before:]
    del issues[net_before:]
    page.screenshot(path=OUT + "/verify-form-fallback.png")

    # ② 접수 성공 — DB 저장(localStorage)이 기준. 이메일 사본(formsubmit)은 뒤에서 조용히 나가고 결과에 영향 없음
    mails = []

    def _mail_copy(route):
        mails.append({"url": route.request.url,
                      "body": urllib.parse.unquote_plus(route.request.post_data or "")})
        route.fulfill(status=200, content_type="text/html", body="<html><body>ok</body></html>")

    page.unroute("https://formsubmit.co/**")
    page.route("https://formsubmit.co/**", _mail_copy)
    page.evaluate("() => localStorage.removeItem('sanjinimall.inquiries.v1')")
    err_before = len(errors)
    net_before = len(issues)
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    report("status_on_success", page.inner_text("#formStatus").strip()[:60])
    report("form_reset_after_success", page.input_value("#f-org") == "")
    saved = page.evaluate("() => JSON.parse(localStorage.getItem('sanjinimall.inquiries.v1') || '[]')")
    report("inquiry_saved_local", saved)
    check("form_ok_after_db_save", "정상 접수" in page.inner_text("#formStatus"))
    check("form_reset_after_success", page.input_value("#f-org") == "")
    check("inquiry_saved_local", len(saved) == 1
          and saved[0]["name"] == "김교직" and saved[0]["org"] == "○○대학교 ○○학과"
          and saved[0]["phone"] == "010-1234-5678" and saved[0]["items"] == "학교 점퍼 40벌"
          and saved[0]["status"] == "new" and bool(saved[0]["created_at"]))
    check("inquiry_mail_copy_background", len(mails) == 1
          and "김교직" in mails[0]["body"] and "formsubmit.co/univgoods@naver.com" in mails[0]["url"]
          and "학교 점퍼 40벌" in mails[0]["body"])
    del errors[err_before:]
    del issues[net_before:]
    page.unroute("https://formsubmit.co/**")
    page.screenshot(path=OUT + "/verify-form-saved.png")

    # 상품 카드 · 구성 모달 · 문의 폼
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
    check("modal_no_ask_button", page.evaluate("() => !document.getElementById('reelAsk')"))
    report("modal_actions", page.evaluate("""() => Array.from(document.querySelectorAll('.modal__actions a, .modal__actions button'))
        .map(el => el.innerText.trim() + ' ' + (el.getAttribute('href') || ''))"""))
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

    # 05 산지니 탈인형 대여 모달: 기부 취지 · 요금 · 픽업/반납 · 전화·공지 링크가 한눈에
    page.click(".reel:nth-child(5) .reel__media")
    page.wait_for_timeout(800)
    sj_modal = page.evaluate("""() => {
        const card = document.querySelector('#reelDetail');
        const link = card.querySelector('a[href*="smartstore.naver.com"]');
        const v = document.querySelector('#reelMedia video');
        return { open: !document.getElementById('reelModal').hidden,
                 title: document.getElementById('reelTitle').innerText.trim(),
                 tag: document.getElementById('reelTag').innerText.trim(),
                 heading: card.querySelector('.rd__h') ? card.querySelector('.rd__h').innerText.trim() : '',
                 items: Array.from(card.querySelectorAll('.rd__list li')).map(li => li.innerText.trim()),
                 notice: link ? link.getAttribute('href') : '',
                 actions: Array.from(document.querySelectorAll('.modal__actions a, .modal__actions button'))
                    .map(el => el.innerText.trim() + ' ' + (el.getAttribute('href') || '')),
                 video: v ? { w: v.videoWidth, h: v.videoHeight, controls: v.controls,
                              src: (v.currentSrc || '').split('/').pop() } : null }; }""")
    report("sanjini_modal", sj_modal)
    sj_text = " ".join(sj_modal["items"])
    check("sanjini_modal_content", sj_modal["open"] is True
          and sj_modal["title"] == "산지니 탈인형 대여"
          and sj_modal["heading"] == "대여 · 기부 안내"
          and len(sj_modal["items"]) == 6
          and "발전재단" in sj_text and "50,000원" in sj_text and "09:30" in sj_text
          and "대중교통" in sj_text and "85cm" in sj_text
          and "5003184297" in sj_modal["notice"]
          and any("1688-0147" in a for a in sj_modal["actions"]))
    check("sanjini_modal_video", sj_modal["video"] is not None
          and sj_modal["video"]["src"].startswith("sanjini-mascot.mp4")
          and sj_modal["video"]["w"] == 720 and sj_modal["video"]["controls"] is True)
    page.screenshot(path=OUT + "/verify-showcase-modal-sanjini.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 07 웰컴 기프트 모달: 영상이 컨트롤·음소거로 재생되고 구성 4줄·안내문이 보이는지
    page.click(".reel:nth-child(7) .reel__media")
    page.wait_for_timeout(800)
    wg_modal = page.evaluate("""() => {
        const card = document.querySelector('#reelDetail');
        const v = document.querySelector('#reelMedia video');
        return { open: !document.getElementById('reelModal').hidden,
                 title: document.getElementById('reelTitle').innerText.trim(),
                 tag: document.getElementById('reelTag').innerText.trim(),
                 items: Array.from(card.querySelectorAll('.rd__list li')).map(li => li.innerText.trim()),
                 note: card.querySelector('.rd__note') ? card.querySelector('.rd__note').innerText.trim() : '',
                 video: v ? { readyState: v.readyState, w: v.videoWidth, h: v.videoHeight,
                              controls: v.controls, muted: v.muted, paused: v.paused,
                              src: (v.currentSrc || '').split('/').pop() } : null }; }""")
    report("welcome_modal", wg_modal)
    check("welcome_modal_content", wg_modal["open"] is True and wg_modal["title"] == "웰컴 기프트"
          and wg_modal["tag"] == "방문객 선물 · 주문제작" and len(wg_modal["items"]) == 4
          and "환영" in wg_modal["items"][1] and "색상" in wg_modal["note"])
    check("welcome_modal_video", wg_modal["video"] is not None
          and wg_modal["video"]["src"].startswith("welcome-gift-set.mp4")
          and wg_modal["video"]["w"] == 1280 and wg_modal["video"]["h"] == 1280
          and wg_modal["video"]["controls"] is True and wg_modal["video"]["readyState"] >= 1)
    page.screenshot(path=OUT + "/verify-showcase-modal-welcome.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    page.click(".reel:nth-child(2) .reel__media")
    page.wait_for_timeout(400)
    report("modal_placeholder_plate", page.inner_text("#reelMedia").replace("\n", " / "))
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 2026-12-14 상장케이스 · 학위기 · 상장내지 · 상패 모달
    # 2026-12-15: 모달도 상패 실물 사진 두 장(크리스탈 · 원목)을 비율 그대로 보여 주고 썸네일로 바꿔 본다
    page.click(".reel:nth-child(6) .reel__media")
    page.wait_for_timeout(500)
    cert_modal = page.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        return { open: !modal.hidden,
                 title: document.getElementById('reelTitle').innerText.trim(),
                 tag: document.getElementById('reelTag').innerText.trim(),
                 kicker: document.querySelector('#reelModal .modal__kicker').innerText.trim(),
                 items: Array.from(document.querySelectorAll('#reelDetail .rd__list li')).map(li => li.innerText.trim()),
                 plate: document.querySelector('#reelMedia .mmedia__plate') ? document.querySelector('#reelMedia .mmedia__plate').innerText.trim() : '',
                 photoClass: modal.classList.contains('modal--photo'),
                 videoClass: modal.classList.contains('modal--video'),
                 video: !!document.querySelector('#reelMedia video'),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 natural: img ? [img.naturalWidth, img.naturalHeight] : null,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inside: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 mainAlt: img ? img.getAttribute('alt') || '' : '',
                 thumbs: shots.map(b => ({ label: b.querySelector('span').innerText.trim(),
                                           pressed: b.getAttribute('aria-pressed'),
                                           src: (b.querySelector('img').getAttribute('src') || '').split('/').pop().split('?')[0],
                                           imgLoaded: b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0 })),
                 group: document.querySelector('#reelMedia .mgallery__thumbs')
                        ? document.querySelector('#reelMedia .mgallery__thumbs').getAttribute('aria-label') : '',
                 tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => ({
                         label: b.innerText.trim(), sel: b.getAttribute('aria-selected'),
                         role: b.getAttribute('role') })),
                 tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''})
                        .getAttribute('aria-label'),
                 filters: Array.from(document.querySelectorAll('#reelMedia .mfilter')).map(b => b.innerText.trim()),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '' }; }""")
    report("cert_modal", cert_modal)
    check("cert_modal_ok", cert_modal["open"] is True
          and cert_modal["title"] == "상장케이스 · 학위기 · 상장내지 · 상패"
          and cert_modal["tag"] == "인쇄 · 맞춤 제작"
          and len(cert_modal["items"]) == 4
          and "상장내지" in " ".join(cert_modal["items"])
          and "상패" in " ".join(cert_modal["items"]))
    check("cert_modal_photo", cert_modal["photoClass"] is True
          and cert_modal["videoClass"] is False and cert_modal["video"] is False
          and cert_modal["plate"] == ""
          and cert_modal["src"] == "plaque-crystal.jpg"
          and cert_modal["loaded"] is True and cert_modal["natural"] == [1024, 1024]
          and cert_modal["fit"] == "contain" and cert_modal["inside"] is True
          and cert_modal["drawn"] is not None
          and abs(cert_modal["drawn"][0] - cert_modal["drawn"][1]) <= 1
          and cert_modal["drawn"][0] >= 300
          and cert_modal["kicker"] == "실제 납품 사례"
          and "크리스탈" in cert_modal["mainAlt"])
    # 2026-12-16 사용자 요청: 상장·상패는 '전체' 탭 없이 제품별로 — 크리스탈 감사패 · 원목 추대패 두 탭을
    # 차례로 크게 보고, 탭마다 사진이 한 장이라 아래 썸네일과 보기 필터 없이 설명만 붙는다.
    check("cert_modal_tabs", len(cert_modal["tabs"]) == 2
          and [x["label"] for x in cert_modal["tabs"]] == ["크리스탈 감사패", "원목 추대패"]
          and [x["sel"] for x in cert_modal["tabs"]] == ["true", "false"]
          and all(x["role"] == "tab" for x in cert_modal["tabs"])
          and cert_modal["tablist"] == "세부 제품"
          # 전체 탭이 없다 — 탭 이름이 곧 제품
          and not any("전체" in x["label"] for x in cert_modal["tabs"])
          and cert_modal["thumbs"] == [] and cert_modal["filters"] == []
          and cert_modal["cap"] == "크리스탈 상패")
    check("cert_modal_note_actual", "실제 제작" in cert_modal["note"]
          and "크리스탈" in cert_modal["note"] and "원목" in cert_modal["note"]
          and "구성 안내입니다" not in cert_modal["note"])
    page.screenshot(path=OUT + "/verify-showcase-modal-cert.png")
    page.click('#reelMedia .mgtab[data-prod="1"]')
    page.wait_for_timeout(600)
    cert_wood = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        const tabs = Array.from(document.querySelectorAll('#reelMedia .mgtab'));
        return { open: !document.getElementById('reelModal').hidden,
                 src: (img && (img.currentSrc || img.src) || '').split('/').pop().split('?')[0],
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 tabs: tabs.map(b => b.getAttribute('aria-selected')),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 focus: document.activeElement ? document.activeElement.getAttribute('data-prod') : null,
                 mainAlt: img ? img.getAttribute('alt') || '' : '' }; }""")
    report("cert_modal_wood", cert_wood)
    check("cert_modal_switch_wood", cert_wood["open"] is True
          and cert_wood["src"] == "plaque-wood.jpg" and cert_wood["loaded"] is True
          and cert_wood["fit"] == "contain" and cert_wood["drawn"] is not None
          and abs(cert_wood["drawn"][0] - cert_wood["drawn"][1]) <= 1
          and cert_wood["tabs"] == ["false", "true"] and cert_wood["focus"] == "1"
          and cert_wood["cap"] == "원목 추대패"
          and "원목" in cert_wood["mainAlt"])
    page.screenshot(path=OUT + "/verify-showcase-modal-cert-wood.png")
    # 탭마다 사진이 한 장이므로 좌우 화살표는 다른 제품 사진을 꺼내지 않고 그 탭 안에 머문다
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(400)
    cert_cycle = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')) })""")
    report("cert_modal_arrow", cert_cycle)
    check("cert_modal_arrow_stays_in_product", cert_cycle["src"] == "plaque-wood.jpg"
          and cert_cycle["tabs"] == ["false", "true"])
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    # 카드 하단 '실제 납품 사례 보기' · 해당 카드의 사례 모달이 열린다
    page.click(".reel:nth-child(3) .reel__cta")
    page.wait_for_timeout(500)
    report("cta_opens_modal", {"open": page.evaluate("() => !document.getElementById('reelModal').hidden"),
                               "title": page.inner_text("#reelTitle")})
    check("cta_case_opens_modal", page.evaluate("() => !document.getElementById('reelModal').hidden")
          and page.inner_text("#reelTitle").strip() == "굿즈 각인 · 소량 굿즈")
    # 2026-12-15 사용자 요청: 굿즈 각인 모달은 영상 대신 실제 제작 사례 사진을 비율 그대로 보여 준다
    goods_modal = page.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        const v = document.querySelector('#reelMedia video');
        /* object-fit: contain 은 요소 상자를 다 채우므로, 실제로 그려지는 그림 크기를 따로 계산한다 */
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 videoClass: modal.classList.contains('modal--video'),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 natural: img ? [img.naturalWidth, img.naturalHeight] : null,
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 box: ib ? [Math.round(ib.width), Math.round(ib.height)] : null,
                 media: [Math.round(media.width), Math.round(media.height)],
                 drawn: drawn,
                 inside: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 video: !!v,
                 thumbs: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => ({
                   label: b.querySelector('span').innerText.trim(),
                   pressed: b.getAttribute('aria-pressed'),
                   src: (b.querySelector('img').getAttribute('src') || '').split('/').pop().split('?')[0],
                   imgLoaded: b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0 })),
                 group: document.querySelector('#reelMedia .mgallery__thumbs')
                        ? document.querySelector('#reelMedia .mgallery__thumbs').getAttribute('aria-label') : '',
                 mainAlt: img ? img.getAttribute('alt') || '' : '',
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '' }; }""")
    report("goods_modal", goods_modal)
    check("goods_modal_photo", goods_modal["open"] is True
          and goods_modal["photoClass"] is True and goods_modal["videoClass"] is False
          and goods_modal["src"] == "goods-engraving-case.jpg"
          and goods_modal["loaded"] is True
          and goods_modal["natural"] == [1024, 1024]
          and goods_modal["fit"] == "contain"
          and goods_modal["video"] is False
          and goods_modal["inside"] is True
          and goods_modal["drawn"] is not None
          # 1:1 사진이므로 가로·세로가 같게 그려져야 한다 (비율 왜곡 없음)
          and abs(goods_modal["drawn"][0] - goods_modal["drawn"][1]) <= 1
          and goods_modal["drawn"][0] >= 300
          and "구성 전체" in goods_modal["mainAlt"])
    check("goods_modal_thumbs", len(goods_modal["thumbs"]) == 2
          and [x["label"] for x in goods_modal["thumbs"]] == ["구성 전체", "포장 완료"]
          and [x["src"] for x in goods_modal["thumbs"]] == ["goods-engraving-case.jpg", "goods-engraving-packed.jpg"]
          and all(x["imgLoaded"] for x in goods_modal["thumbs"])
          and [x["pressed"] for x in goods_modal["thumbs"]] == ["true", "false"])
    check("goods_modal_note_actual", "실제 납품" in goods_modal["note"] and "구성 안내입니다" not in goods_modal["note"])
    # 2026-12-16: 굿즈 각인은 제품별 탭으로 구조화했다 —
    # 2026-12-17: 둘째 탭 '아이리버 칫솔 살균기'가 회전 영상 1건으로 붙었다(묶음이 하나뿐이라 보기 필터는 없다).
    gtab = page.evaluate("""() => ({ tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.innerText.trim()),
        sel: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
        filters: document.querySelectorAll('#reelMedia .mfilter').length,
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''}).getAttribute('aria-label') })""")
    report("goods_modal_tabs", gtab)
    check("goods_modal_product_tabs", gtab["tabs"] == ["자수 타월 · 텀블러 세트", "아이리버 칫솔 살균기"]
          and gtab["sel"] == ["true", "false"] and gtab["filters"] == 0
          and gtab["cap"] == "구성 전체" and gtab["tablist"] == "세부 제품")
    page.screenshot(path=OUT + "/verify-showcase-modal-goods.png")
    # 썸네일 두 번째(포장 완료)를 눌러 큰 사진이 바뀌는지
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(500)
    goods_modal_2 = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        return { open: !document.getElementById('reelModal').hidden,
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 natural: img ? [img.naturalWidth, img.naturalHeight] : null,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 pressed: shots.map(b => b.getAttribute('aria-pressed')),
                 focus: document.activeElement ? document.activeElement.getAttribute('data-shot') : null,
                 mainAlt: img ? img.getAttribute('alt') || '' : '',
                 video: !!document.querySelector('#reelMedia video') }; }""")
    report("goods_modal_second", goods_modal_2)
    check("goods_modal_switch_packed", goods_modal_2["open"] is True
          and goods_modal_2["src"] == "goods-engraving-packed.jpg"
          and goods_modal_2["loaded"] is True and goods_modal_2["natural"] == [1024, 1024]
          and goods_modal_2["fit"] == "contain" and goods_modal_2["video"] is False
          and goods_modal_2["drawn"] is not None
          and abs(goods_modal_2["drawn"][0] - goods_modal_2["drawn"][1]) <= 1
          and goods_modal_2["drawn"][0] >= 300
          and goods_modal_2["pressed"] == ["false", "true"]
          and goods_modal_2["focus"] == "1"
          and "포장 완료" in goods_modal_2["mainAlt"])
    page.screenshot(path=OUT + "/verify-showcase-modal-goods-packed.png")
    # 2026-12-17: 둘째 탭 '아이리버 칫솔 살균기' — 회전 영상이 비율 그대로, 컨트롤과 함께 재생되는지
    page.click('#reelMedia .mgtab[data-prod="1"]')
    page.wait_for_timeout(900)
    goods_video = page.evaluate("""() => {
        const v = document.querySelector('#reelMedia .mgallery__clip');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const vb = v ? v.getBoundingClientRect() : null;
        let drawn = null;
        if (v && v.videoWidth) {
          const s = Math.min(vb.width / v.videoWidth, vb.height / v.videoHeight);
          drawn = [Math.round(v.videoWidth * s), Math.round(v.videoHeight * s)];
        }
        return { src: v ? (v.getAttribute('src') || '').split('/').pop().split('?')[0] : '',
                 poster: v ? (v.getAttribute('poster') || '').split('/').pop().split('?')[0] : '',
                 controls: v ? v.controls : false,
                 loop: v ? v.loop : false,
                 muted: v ? v.muted : false,
                 paused: v ? v.paused : null,
                 size: v ? [v.videoWidth, v.videoHeight] : null,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 fit: v ? getComputedStyle(v).objectFit : '',
                 photoGone: document.querySelector('#reelMedia .mmedia__photo') === null,
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 thumbs: document.querySelectorAll('#reelMedia .mshot').length,
                 tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')) }; }""")
    report("goods_modal_video", goods_video)
    check("goods_modal_sterilizer_video", goods_video["src"] == "goods-iriver-sterilizer.mp4"
          and goods_video["poster"] == "goods-iriver-sterilizer-poster.jpg"
          and goods_video["controls"] is True and goods_video["loop"] is True
          and goods_video["muted"] is True and goods_video["paused"] is False
          and goods_video["size"] == [1280, 1280]
          and goods_video["fit"] == "contain" and goods_video["photoGone"] is True
          and goods_video["cap"] == "회전 영상" and goods_video["thumbs"] == 0
          and goods_video["tabs"] == ["false", "true"]
          and goods_video["drawn"] is not None
          and abs(goods_video["drawn"][0] - goods_video["drawn"][1]) <= 1
          and goods_video["drawn"][0] >= 300)
    page.screenshot(path=OUT + "/verify-showcase-modal-goods-sterilizer.png")
    # 첫 탭 · 둘째 사진(포장 완료)으로 되돌려 사진 전환·화살표 검사가 이어지게 한다
    page.click('#reelMedia .mgtab[data-prod="0"]')
    page.wait_for_timeout(400)
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(500)
    # 키보드 좌우 화살표로도 사진이 바뀌고, 한 바퀴 돌아 첫 장으로 돌아오는지
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(400)
    back_first = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    report("goods_modal_arrow", back_first)
    check("goods_modal_arrow_cycles", back_first["src"] == "goods-engraving-case.jpg"
          and back_first["pressed"] == ["true", "false"])
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 2026-12-15 사용자 요청: '학교 점퍼' 모달에서도 실제 제작 사진 8장을 한 장씩 전환해 본다.
    # 데스크톱은 썸네일을 4열 두 줄로 접어 두고(그림 위 · 라벨 아래), 라벨이 잘리거나 겹치지 않아야 한다.
    page.evaluate("() => document.querySelectorAll('.reel')[1].scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(400)
    page.click(".reel:nth-child(2) .reel__cta")
    page.wait_for_timeout(900)
    jacket_modal = page.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        const g = document.querySelector('#reelMedia .mgallery__thumbs');
        const gb = g.getBoundingClientRect();
        const rowTops = shots.map(b => Math.round(b.getBoundingClientRect().top));
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 vertClass: modal.classList.contains('modal--photo-vert'),
                 videoClass: modal.classList.contains('modal--video'),
                 kicker: document.querySelector('#reelModal .modal__kicker').innerText.trim(),
                 title: document.getElementById('reelTitle').innerText.trim(),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 natural: img ? [img.naturalWidth, img.naturalHeight] : null,
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 /* object-fit: contain — 그림이 사진 칸을 벗어나지 않는지 */
                 inside: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 mainAlt: img ? img.getAttribute('alt') || '' : '',
                 thumbs: shots.map(b => ({ label: b.querySelector('span').innerText.trim(),
                                           pressed: b.getAttribute('aria-pressed'),
                                           src: (b.querySelector('img').getAttribute('src') || '').split('/').pop().split('?')[0],
                                           imgLoaded: b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0,
                                           labelClipped: b.querySelector('span').scrollWidth > b.querySelector('span').clientWidth + 1,
                                           box: (() => { const r = b.getBoundingClientRect();
                                             return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })() })),
                 rows: rowTops,
                 gridCols: getComputedStyle(g).gridTemplateColumns.split(' ').length,
                 groupBox: [Math.round(gb.left), Math.round(gb.top), Math.round(gb.right), Math.round(gb.bottom)],
                 mediaBox: [Math.round(media.left), Math.round(media.top), Math.round(media.right), Math.round(media.bottom)],
                 group: g.getAttribute('aria-label'),
                 many: g.classList.contains('mgallery__thumbs--many'),
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '',
                 items: Array.from(document.querySelectorAll('#reelDetail .rd__list li')).map(li => li.textContent.trim()),
                 video: !!document.querySelector('#reelMedia video') }; }""")
    report("jacket_modal", jacket_modal)
    jthumbs = jacket_modal["thumbs"]
    check("jacket_modal_photo", jacket_modal["open"] is True
          and jacket_modal["title"] == "학교 점퍼"
          and jacket_modal["kicker"] == "실제 납품 사례"
          and jacket_modal["photoClass"] is True and jacket_modal["vertClass"] is True
          and jacket_modal["videoClass"] is False and jacket_modal["video"] is False
          and jacket_modal["src"] == "jacket-front.jpg"
          and jacket_modal["loaded"] is True and jacket_modal["natural"] == [1200, 1600]
          and jacket_modal["fit"] == "contain" and jacket_modal["inside"] is True
          and jacket_modal["drawn"] is not None
          # 세로(3:4) 사진이므로 세로가 가로의 4/3 으로 그려지고, 데스크톱에서 가로 300px 이상
          and abs(jacket_modal["drawn"][0] * 4 - jacket_modal["drawn"][1] * 3) <= 6
          and jacket_modal["drawn"][0] >= 300
          and "앞면" in jacket_modal["mainAlt"])
    check("jacket_modal_thumbs", len(jthumbs) == 8
          and [x["label"] for x in jthumbs] == ["착용 앞면", "착용 뒷면", "등판 자수", "앞면 상세",
                                               "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"]
          and [x["src"] for x in jthumbs] == ["jacket-front.jpg", "jacket-back.jpg", "jacket-embroidery.jpg",
              "jacket-open-front.jpg", "jacket-patch-p.jpg", "jacket-sleeve-crest.jpg", "jacket-sleeve-pnu.jpg",
              "jacket-lining.jpg"]
          and all(x["imgLoaded"] is True for x in jthumbs)
          and [x["pressed"] for x in jthumbs] == ["true"] + ["false"] * 7
          and jacket_modal["many"] is True and jacket_modal["gridCols"] == 4
          # 4열 두 줄로 접히고, 썸네일·라벨이 사진 칸 안에서 잘리지 않는다
          and len(set(jacket_modal["rows"][:4])) == 1 and len(set(jacket_modal["rows"][4:])) == 1
          and jacket_modal["rows"][0] != jacket_modal["rows"][4]
          and all(not x["labelClipped"] for x in jthumbs)
          and all(x["box"][0] >= jacket_modal["mediaBox"][0] - 1 and x["box"][2] <= jacket_modal["mediaBox"][2] + 1
                  and x["box"][3] <= jacket_modal["mediaBox"][3] + 1 for x in jthumbs)
          and jacket_modal["group"] == "사진 8장 중 선택")
    check("jacket_modal_note_actual", "학교 점퍼" in jacket_modal["note"]
          and "8장" in jacket_modal["note"]
          and "준비되는 대로" not in jacket_modal["note"]
          and len(jacket_modal["items"]) == 5 and "간절기 야구복 점퍼" in jacket_modal["items"][1])
    page.screenshot(path=OUT + "/verify-showcase-modal-jacket.png")
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(600)
    jacket_back = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        return { open: !document.getElementById('reelModal').hidden,
                 src: (img && (img.currentSrc || img.src) || '').split('/').pop().split('?')[0],
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
                 focus: document.activeElement ? document.activeElement.getAttribute('data-shot') : null,
                 mainAlt: img ? img.getAttribute('alt') || '' : '' }; }""")
    report("jacket_modal_back", jacket_back)
    check("jacket_modal_switch_back", jacket_back["open"] is True
          and jacket_back["src"] == "jacket-back.jpg" and jacket_back["loaded"] is True
          and jacket_back["fit"] == "contain"
          and jacket_back["pressed"] == ["false", "true"] + ["false"] * 6
          and jacket_back["focus"] == "1"
          and "뒷면" in jacket_back["mainAlt"])
    # 등판 자수(3번째) 사진도 같은 방식으로 열린다 — 라이브 캡처에 쓰는 동작
    page.click('#reelMedia .mshot[data-shot="2"]')
    page.wait_for_timeout(600)
    jacket_emb = page.evaluate("""() => { const img = document.querySelector('#reelMedia .mmedia__photo');
        const ib = img.getBoundingClientRect();
        const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
        return { src: (img.currentSrc || img.src || '').split('/').pop().split('?')[0],
                 loaded: img.complete && img.naturalWidth > 0,
                 fit: getComputedStyle(img).objectFit,
                 drawn: [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)],
                 box: [Math.round(ib.width), Math.round(ib.height)],
                 pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
                 mainAlt: img.getAttribute('alt') || '' }; }""")
    report("jacket_modal_embroidery", jacket_emb)
    check("jacket_modal_switch_embroidery", jacket_emb["src"] == "jacket-embroidery.jpg"
          and jacket_emb["loaded"] is True and jacket_emb["fit"] == "contain"
          and jacket_emb["pressed"] == ["false", "false", "true"] + ["false"] * 5
          and abs(jacket_emb["drawn"][0] - jacket_emb["drawn"][1]) <= 2
          and "자수" in jacket_emb["mainAlt"])
    page.screenshot(path=OUT + "/verify-showcase-modal-jacket-embroidery.png")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(400)
    jacket_arrow = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    report("jacket_modal_arrow", jacket_arrow)
    check("jacket_modal_arrow_cycles", jacket_arrow["src"] == "jacket-open-front.jpg"
          and jacket_arrow["pressed"] == ["false", "false", "false", "true"] + ["false"] * 4)
    page.screenshot(path=OUT + "/verify-showcase-modal-jacket-back.png")

    # 2026-12-16 사용자 요청: 한 상품 안을 세부 제품 탭으로 나누고, 같은 제품 안에서는
    # 보기 필터(전체 8 · 착용샷 2 · 자수·디테일 6)로 골라 본다.
    jgal = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const tabs = Array.from(document.querySelectorAll('#reelMedia .mgtab'));
        const filters = Array.from(document.querySelectorAll('#reelMedia .mfilter'));
        const main = document.querySelector('#reelMedia .mgallery__main').getBoundingClientRect();
        const cap = document.querySelector('#reelMedia .mgallery__cap');
        return { tabs: tabs.map(b => [b.innerText.trim(), b.getAttribute('aria-selected')]),
                 tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''}).getAttribute('aria-label'),
                 tabsAbove: tabs.length > 0 && Math.round(tabs[0].getBoundingClientRect().bottom) <= Math.round(main.top) + 1,
                 filters: filters.map(b => [b.innerText.trim(), b.getAttribute('aria-pressed')]),
                 filterGroup: (document.querySelector('#reelMedia .mgallery__filters') || {getAttribute: () => ''}).getAttribute('aria-label'),
                 cap: cap ? cap.innerText.trim() : '',
                 src: img ? (img.src || '').split('/').pop().split('?')[0] : '',
                 shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()) }; }""")
    report("jacket_gallery_tabs", jgal)
    check("jacket_gallery_tabs", [x[0] for x in jgal["tabs"]] == ["간절기 야구복 점퍼"]
          and jgal["tabs"][0][1] == "true" and jgal["tablist"] == "세부 제품"
          and jgal["tabsAbove"] is True and jgal["cap"] == "앞면 상세"
          and jgal["filterGroup"] == "보기"
          and [x[0] for x in jgal["filters"]] == ["전체 (8)", "착용샷 (2)", "자수·디테일 (6)"]
          and [x[1] for x in jgal["filters"]] == ["true", "false", "false"])
    page.click('#reelMedia .mfilter[data-grp="1"]')
    page.wait_for_timeout(500)
    worn = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mfilter')).map(b => b.getAttribute('aria-pressed')),
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        group: (document.querySelector('#reelMedia .mgallery__thumbs') || {getAttribute: () => ''}).getAttribute('aria-label') }) """)
    report("jacket_gallery_worn", worn)
    check("jacket_gallery_filter_worn", worn["shots"] == ["착용 앞면", "착용 뒷면"]
          and worn["src"] == "jacket-front.jpg" and worn["cap"] == "착용 앞면"
          and worn["pressed"] == ["false", "true", "false"] and worn["group"] == "사진 선택")
    # 필터로 걸러 본 상태에서도 좌우 화살표는 그 묶음 안에서만 돈다
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(400)
    worn2 = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    report("jacket_gallery_worn_arrow", worn2)
    check("jacket_gallery_arrow_within_filter", worn2["src"] == "jacket-back.jpg"
          and worn2["pressed"] == ["false", "true"])
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(400)
    worn3 = page.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')) })""")
    check("jacket_gallery_arrow_wraps_in_filter", worn3["src"] == "jacket-front.jpg"
          and worn3["pressed"] == ["true", "false"])
    page.click('#reelMedia .mfilter[data-grp="2"]')
    page.wait_for_timeout(500)
    emb = page.evaluate("""() => ({ shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
        src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mfilter')).map(b => b.getAttribute('aria-pressed')),
        rows: Array.from(new Set(Array.from(document.querySelectorAll('#reelMedia .mshot'))
              .map(b => Math.round(b.getBoundingClientRect().top)))).length }) """)
    report("jacket_gallery_detail", emb)
    check("jacket_gallery_filter_detail", emb["shots"] == ["등판 자수", "앞면 상세", "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"]
          and emb["src"] == "jacket-embroidery.jpg"
          and emb["pressed"] == ["false", "false", "true"] and emb["rows"] <= 2)
    page.click('#reelMedia .mfilter[data-grp="0"]')
    page.wait_for_timeout(400)
    allagain = page.evaluate("""() => ({ n: document.querySelectorAll('#reelMedia .mshot').length,
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        group: (document.querySelector('#reelMedia .mgallery__thumbs') || {getAttribute: () => ''}).getAttribute('aria-label') }) """)
    report("jacket_gallery_all_back", allagain)
    check("jacket_gallery_back_to_all", allagain["n"] == 8 and allagain["cap"] == "착용 앞면"
          and allagain["group"] == "사진 8장 중 선택")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 제품이 늘어나고 영상(.mp4)을 넣을 때도 같은 구조로 붙는지 — 카드에 항목을 잠시 더해 본다.
    page.evaluate("""() => {
        const card = document.querySelectorAll('.reel')[1];
        const box = document.createElement('div');
        box.className = 'reel__clips';
        box.hidden = true;
        const im = card.querySelector('.reel__photo').cloneNode(true);
        im.setAttribute('data-product', '바람막이');
        im.setAttribute('data-product-en', 'Windbreaker');
        im.setAttribute('data-label', 'jacket.shot.front');
        im.removeAttribute('data-group');
        const vid = document.createElement('video');
        vid.className = 'reel__clip';
        vid.setAttribute('data-src', 'assets/video/gift-set.mp4');
        vid.setAttribute('data-poster', 'assets/img/gift-set-poster.jpg');
        vid.setAttribute('width', '720'); vid.setAttribute('height', '1280');
        vid.setAttribute('data-product', '바람막이');
        vid.setAttribute('data-product-en', 'Windbreaker');
        vid.setAttribute('data-label', 'gal.clip');
        box.appendChild(im); box.appendChild(vid);
        card.appendChild(box);
    }""")
    page.evaluate("() => document.querySelectorAll('.reel')[1].scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.click(".reel:nth-child(2) .reel__cta")
    page.wait_for_timeout(600)
    future = page.evaluate("""() => ({ tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.innerText.trim()),
        sel: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
        shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()) })""")
    report("gallery_extra_product", future)
    check("gallery_new_product_tab", future["tabs"] == ["간절기 야구복 점퍼", "바람막이"]
          and future["sel"] == ["true", "false"] and len(future["shots"]) == 8)
    page.click('#reelMedia .mgtab[data-prod="1"]')
    page.wait_for_timeout(500)
    future0 = page.evaluate("""() => ({ tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
        shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
        kinds: Array.from(document.querySelectorAll('#reelMedia .mshot__kind')).map(e => e.innerText.trim()),
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        src: (document.querySelector('#reelMedia .mmedia__photo') || {}).src || '' })""")
    report("gallery_clip_product", future0)
    check("gallery_clip_product_tab", future0["tabs"] == ["false", "true"]
          and future0["shots"] == ["착용 앞면", "영상"] and future0["kinds"] == ["영상"]
          and future0["cap"] == "착용 앞면")
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(900)
    future2 = page.evaluate("""() => {
        const v = document.querySelector('#reelMedia .mgallery__clip');
        const im = document.querySelector('#reelMedia .mmedia__photo');
        return { clip: !!v, ready: v ? v.readyState : -1, paused: v ? v.paused : null,
                 imgGone: !im,
                 pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '' }; }""")
    report("gallery_clip_playing", future2)
    check("gallery_clip_in_tab", future2["clip"] is True and future2["imgGone"] is True
          and future2["ready"] >= 2 and future2["pressed"] == ["false", "true"])
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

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

    # 유니머니: 접힌 모습 · 펼친 모습
    page.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(400)
    report("um_folded_after_reload", um_fold_state(page))
    check("um_folded_after_reload_state", um_fold_state(page)["open"] is False)
    page.screenshot(path=OUT + "/verify-sec-unimoney.png")
    page.click("#umToggle")
    page.wait_for_timeout(700)
    page.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=OUT + "/verify-gate.png")
    page.locator("#umGate").screenshot(path=OUT + "/verify-um-gate.png")

    # 인증 후 모습 (잔여 유니머니 · 학위복 보유현황 · 제도 안내)
    page.fill("#umCode", "DEMO-A101")
    page.fill("#umPw", "1234")
    page.click("#umSubmit")
    page.wait_for_timeout(600)
    page.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=OUT + "/verify-sec-unimoney-open.png")
    page.locator("#umOpen").screenshot(path=OUT + "/verify-um-open.png")
    page.locator("#umGown").screenshot(path=OUT + "/verify-um-gown.png")
    page.click("#umLock")
    page.wait_for_timeout(300)

    # URL 해시(#unimoney)로 들어오면 자동으로 펼쳐진다
    page.goto(URL + "#unimoney", wait_until="load")
    page.wait_for_timeout(900)
    hash_state = um_fold_state(page)
    report("um_hash_state", hash_state)
    check("um_opens_from_hash", hash_state["open"] is True and hash_state["expanded"] == "true")
    hash_gate = um_gate_state(page)
    report("um_hash_gate", {k: hash_gate[k] for k in ["gateVisible", "openVisible", "gownCards", "balanceNums"]})
    check("um_hash_gate_only", hash_gate["gateVisible"] is True and hash_gate["openVisible"] is False
          and hash_gate["gownCards"] == 0
          and not any(w in hash_gate["panelText"] for w in ["한도 부여", "보안 · 관리 원칙", "학위복 보유현황"]))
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
    m.add_init_script(LOCAL_MODE_JS)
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

    # 상단 바: 390px에서 글이 잘리지 않고 전화번호와 겹치지 않는지
    mtop = mp.evaluate("""() => {
        const tb = document.querySelector('.topbar__brand');
        const tc = document.querySelector('.topbar__contact');
        const n = document.querySelector('.brand__name');
        const logo = document.querySelector('.brand__logo');
        const tools = document.querySelector('.header__tools');
        const r = n ? n.getBoundingClientRect() : null;
        const l = logo.getBoundingClientRect(), t = tools.getBoundingClientRect();
        return { text: tb.innerText,
                 cut: tb.scrollWidth - tb.clientWidth,
                 gap: Math.round(tc.getBoundingClientRect().left - tb.getBoundingClientRect().right),
                 tagInDom: !!document.querySelector('.brand__tag'),
                 brandName: n ? { text: n.innerText.trim(), w: Math.round(r.width), h: Math.round(r.height),
                                  display: getComputedStyle(n).display,
                                  fontSize: getComputedStyle(n).fontSize,
                                  rightOfLogo: Math.round(r.left - l.right),
                                  clearOfTools: Math.round(t.left - r.right),
                                  clipped: n.scrollWidth - n.clientWidth } : null };
    }""")
    report("mobile_topbar", mtop)
    check("mobile_topbar_fits",
          mtop["cut"] <= 0 and mtop["gap"] >= 4 and mtop["tagInDom"] is False
          and mtop["text"] == "대학 굿즈 전문 기업 · 학과·행사 담당자를 위한 공간")
    bn = mtop["brandName"]
    report("mobile_brand_name", bn)
    check("mobile_brand_name_ok",
          bn is not None and bn["text"] == "유니브굿즈" and bn["display"] != "none"
          and bn["w"] > 0 and bn["h"] > 0 and bn["rightOfLogo"] >= 2
          and bn["clearOfTools"] >= 4 and bn["clipped"] <= 0)
    check("mobile_no_hscroll", mp.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"))

    # 모바일: 문의 구분 7개가 한 줄씩 쌓이고, 7번째 '그 외 기타 문의'도 화면 안에 들어온다
    mkinds = mp.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        const seg = document.querySelector('#quoteForm .seg');
        const opts = Array.from(seg.querySelectorAll('.seg__opt'));
        return { count: opts.length,
                 labels: opts.map(o => o.querySelector('span').innerText.trim()),
                 fullWidth: opts.map(o => Math.round(o.getBoundingClientRect().width)),
                 inside: opts.every(o => o.getBoundingClientRect().left >= -1
                                        && o.getBoundingClientRect().right <= w + 1),
                 oneLine: new Set(opts.map(o => Math.round(o.getBoundingClientRect().top))).size === opts.length,
                 h: opts.map(o => Math.round(o.getBoundingClientRect().height)) };
    }""")
    report("mobile_form_kind_options", mkinds)
    check("mobile_form_kind_seven", mkinds["count"] == 7
          and mkinds["labels"][-1] == "그 외 기타 문의"
          and mkinds["inside"] is True and mkinds["oneLine"] is True
          and len(set(mkinds["fullWidth"])) == 1
          and all(h >= 34 for h in mkinds["h"]))

    # 모바일: 바로가기 카드는 인사글 아래로 자연스럽게 쌓이고, 키캡도 그대로 누를 수 있게 남는다
    msc = mp.evaluate("""() => {
        const box = document.querySelector('.hero__shortcuts');
        const text = document.querySelector('.hero__text');
        const rows = Array.from(box.querySelectorAll('a.shortcut'));
        const rb = box.getBoundingClientRect(), tb = text.getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        return {
          stacked: rb.top >= tb.bottom - 2,
          cols: getComputedStyle(document.querySelector('.hero__in')).gridTemplateColumns.split(' ').filter(Boolean).length,
          title: box.querySelector('.shortcuts__title').innerText.trim(),
          names: rows.map(a => a.querySelector('.shortcut__name').innerText.trim()),
          keycaps: Array.from(box.querySelectorAll('.keycap')).map(k => {
            const r = k.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }),
          imgs: Array.from(box.querySelectorAll('.keycap__box')).map(im => {
            const r = im.getBoundingClientRect(); const k = im.closest('.keycap').getBoundingClientRect();
            return { src: (im.getAttribute('src') || '').split('/').pop(),
                     loaded: im.complete && im.naturalWidth > 0,
                     w: Math.round(r.width), h: Math.round(r.height),
                     inside: r.left >= k.left - 1 && r.right <= k.right + 1 }; }),
          rowsFit: rows.every(a => a.getBoundingClientRect().right <= w + 1),
          width: Math.round(rb.width),
          overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
        };
    }""")
    report("mobile_hero_shortcuts", msc)
    check("mobile_hero_shortcuts_ok",
          msc["stacked"] is True and msc["cols"] == 1 and msc["title"] == "상품 안내 바로가기"
          and len(msc["names"]) == 3 and msc["rowsFit"] is True
          and all(w >= 34 and h >= 34 for w, h in msc["keycaps"])
          and [i["src"] for i in msc["imgs"]] == ["box-blue.png", "box-orange.png", "box-yellow.png"]
          and all(i["loaded"] and i["w"] >= 20 and i["h"] >= 18 and i["inside"] for i in msc["imgs"])
          and msc["overflow"] <= 0)

    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    mp.screenshot(path=OUT + "/verify-mobile.png")
    mp.screenshot(path=OUT + "/verify-hero-390.png",
                  clip={"x": 0, "y": 0, "width": 390, "height": 844})
    mp.screenshot(path=OUT + "/verify-header-390.png",
                  clip={"x": 0, "y": 0, "width": 390, "height": 130})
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
    # 모바일(390px) 굿즈 각인 모달: 두 장 썸네일이 한 줄에 들어가고, 눌러서 바로 전환되는지
    mp.evaluate("() => document.querySelectorAll('.reel')[2].scrollIntoView({block: 'center', behavior: 'instant'})")
    mp.wait_for_timeout(400)
    mp.click(".reel:nth-child(3) .reel__cta")
    mp.wait_for_timeout(600)
    mgal = mp.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        const panel = document.querySelector('.modal__panel').getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 thumbs: shots.map(b => ({ label: b.querySelector('span').innerText.trim(),
                                           right: Math.round(b.getBoundingClientRect().right) })),
                 sameRow: shots.length === 2
                          && Math.round(shots[0].getBoundingClientRect().top) == Math.round(shots[1].getBoundingClientRect().top),
                 noOverflow: panel.right <= w + 1 && shots.every(b => b.getBoundingClientRect().right <= w + 1),
                 panel: [Math.round(panel.width), Math.round(panel.height)] }; }""")
    report("mobile_goods_gallery", mgal)
    check("mobile_goods_gallery_ok", mgal["open"] is True and mgal["photoClass"] is True
          and mgal["src"] == "goods-engraving-case.jpg" and mgal["loaded"] is True
          and mgal["drawn"] is not None
          and abs(mgal["drawn"][0] - mgal["drawn"][1]) <= 1
          and mgal["inMedia"] is True
          and [x["label"] for x in mgal["thumbs"]] == ["구성 전체", "포장 완료"]
          and mgal["sameRow"] is True and mgal["noOverflow"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-goods-390.png")
    mp.tap('#reelMedia .mshot[data-shot="1"]')
    mp.wait_for_timeout(500)
    mgal2 = mp.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("mobile_goods_gallery_second", mgal2)
    check("mobile_goods_gallery_switch", mgal2["src"] == "goods-engraving-packed.jpg"
          and mgal2["pressed"] == ["false", "true"] and mgal2["loaded"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-goods-packed-390.png")
    mp.click(".modal__x")
    mp.wait_for_timeout(300)
    # 모바일(390px) 학교 점퍼 모달: 사진 8장 썸네일이 4열 두 줄로 접히고(그림·라벨 한 줄 배치),
    # 겹치거나 잘리지 않으며 사진이 칸을 넘지 않는지
    mp.evaluate("() => document.querySelectorAll('.reel')[1].scrollIntoView({block: 'center', behavior: 'instant'})")
    mp.wait_for_timeout(400)
    mp.click(".reel:nth-child(2) .reel__cta")
    mp.wait_for_timeout(900)
    mj = mp.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        const panel = document.querySelector('.modal__panel').getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        const rowTops = shots.map(b => Math.round(b.getBoundingClientRect().top));
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 vertClass: modal.classList.contains('modal--photo-vert'),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 thumbs: shots.map(b => { const r = b.getBoundingClientRect();
                   const sp = b.querySelector('span');
                   return { label: sp.innerText.trim(),
                            top: Math.round(r.top), left: Math.round(r.left),
                            right: Math.round(r.right), bottom: Math.round(r.bottom),
                            labelClipped: sp.scrollWidth > sp.clientWidth + 1 }; }),
                 rows: rowTops,
                 photoBottom: ib ? Math.round(ib.bottom) : 0,
                 noOverflow: panel.right <= w + 1 && shots.every(b => b.getBoundingClientRect().right <= w + 1),
                 panel: [Math.round(panel.width), Math.round(panel.height)] }; }""")
    report("mobile_jacket_gallery", mj)
    mt = mj["thumbs"]
    check("mobile_jacket_gallery_ok", mj["open"] is True and mj["photoClass"] is True
          and mj["vertClass"] is True
          and mj["src"] == "jacket-front.jpg" and mj["loaded"] is True
          and mj["drawn"] is not None and mj["inMedia"] is True
          and abs(mj["drawn"][0] * 4 - mj["drawn"][1] * 3) <= 6
          and [x["label"] for x in mt] == ["착용 앞면", "착용 뒷면", "등판 자수", "앞면 상세",
                                           "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"]
          # 좁은 화면에서는 3열(3·3·2)로 접히고, 썸네일이 사진 아래에서 서로 겹치지 않으며 화면을 넘지 않는다
          and grid_rows_ok(mj["rows"], [3, 3, 2])
          and grid_cells_ok(mt, [3, 3, 2])
          and all(x["top"] >= mj["photoBottom"] - 1 for x in mt)
          and all(not x["labelClipped"] for x in mt)
          and mj["noOverflow"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-jacket-390.png")
    mp.tap('#reelMedia .mshot[data-shot="1"]')
    mp.wait_for_timeout(600)
    mj2 = mp.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("mobile_jacket_gallery_second", mj2)
    check("mobile_jacket_gallery_switch", mj2["src"] == "jacket-back.jpg"
          and mj2["pressed"] == ["false", "true"] + ["false"] * 6 and mj2["loaded"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-jacket-back-390.png")
    mp.click(".modal__x")
    mp.wait_for_timeout(300)
    # 모바일(390px) 상장·상패 모달: 제품 탭 두 개가 한 줄에 들어가고, 탭을 누르면 그 제품 사진만 크게 바뀌는지
    mp.evaluate("() => document.querySelectorAll('.reel')[5].scrollIntoView({block: 'center', behavior: 'instant'})")
    mp.wait_for_timeout(400)
    mp.click(".reel:nth-child(6) .reel__cta")
    mp.wait_for_timeout(700)
    mc = mp.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        const tabs = Array.from(document.querySelectorAll('#reelMedia .mgtab'));
        const panel = document.querySelector('.modal__panel').getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 src: img ? (img.currentSrc || img.src || '').split('/').pop().split('?')[0] : '',
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 tabs: tabs.map(b => ({ label: b.innerText.trim(), sel: b.getAttribute('aria-selected'),
                                        top: Math.round(b.getBoundingClientRect().top),
                                        right: Math.round(b.getBoundingClientRect().right) })),
                 thumbs: shots.length,
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 photoBottom: ib ? Math.round(ib.bottom) : 0,
                 noOverflow: panel.right <= w + 1
                          && tabs.every(b => b.getBoundingClientRect().right <= w + 1),
                 tabsAbovePhoto: tabs.length > 0 && Math.round(tabs[0].getBoundingClientRect().bottom) <= (ib ? Math.round(ib.top) : 0) + 1 }; }""")
    report("mobile_cert_gallery", mc)
    check("mobile_cert_gallery_ok", mc["open"] is True and mc["photoClass"] is True
          and mc["src"] == "plaque-crystal.jpg" and mc["loaded"] is True
          and mc["drawn"] is not None and mc["inMedia"] is True
          and abs(mc["drawn"][0] - mc["drawn"][1]) <= 1
          and [x["label"] for x in mc["tabs"]] == ["크리스탈 감사패", "원목 추대패"]
          and [x["sel"] for x in mc["tabs"]] == ["true", "false"]
          and len(set(x["top"] for x in mc["tabs"])) == 1
          and mc["tabsAbovePhoto"] is True and mc["thumbs"] == 0
          and mc["cap"] == "크리스탈 상패"
          and mc["noOverflow"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-cert-390.png")
    mp.tap('#reelMedia .mgtab[data-prod="1"]')
    mp.wait_for_timeout(600)
    mc2 = mp.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('/').pop().split('?')[0],
        tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("mobile_cert_gallery_second", mc2)
    check("mobile_cert_gallery_switch", mc2["src"] == "plaque-wood.jpg"
          and mc2["tabs"] == ["false", "true"] and mc2["cap"] == "원목 추대패"
          and mc2["loaded"] is True)
    mp.screenshot(path=OUT + "/verify-showcase-modal-cert-wood-390.png")
    mp.click(".modal__x")
    mp.wait_for_timeout(300)
    mp.evaluate("() => window.scrollTo(0,0)")
    mp.wait_for_timeout(200)
    # 모바일 유니머니: 접힌 상태 · 탭으로 펼침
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
    check("mobile_um_opens_on_tap", mopen["open"] is True and mopen["bodyH"] > 200)
    mgate = um_gate_state(mp)
    report("mobile_um_gate", {k: mgate[k] for k in ["gateVisible", "openVisible", "gownCards"]})
    check("mobile_um_gate_only", mgate["gateVisible"] is True and mgate["openVisible"] is False
          and mgate["gownCards"] == 0
          and not any(w in mgate["panelText"] for w in ["한도 부여", "학위복 보유현황"]))
    check("mobile_um_no_overflow", mp.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('#unimoney *'))
          .every(el => el.getBoundingClientRect().right <= w + 1); }"""))
    mp.screenshot(path=OUT + "/verify-mobile-unimoney-open.png")

    # 모바일: 인증 후 학위복 보유현황까지 열림
    mp.fill("#umCode", "DEMO-A101")
    mp.fill("#umPw", "1234")
    mp.tap("#umSubmit")
    mp.wait_for_timeout(600)
    mauth = um_gate_state(mp)
    report("mobile_um_auth", {k: mauth[k] for k in ["gateVisible", "openVisible", "gownCards", "gownRows"]})
    check("mobile_um_auth_opens", mauth["openVisible"] is True and mauth["gownCards"] == 3
          and "학위복 보유현황" in mauth["text"])
    check("mobile_um_gown_no_overflow", mp.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        return Array.from(document.querySelectorAll('#unimoney .umgown, #unimoney .umg__card, #unimoney .umopen__top'))
          .every(el => el.getBoundingClientRect().right <= w + 1); }"""))
    # 모바일에서도 석사 후드·모자 배지가 카드 안에서 줄바꿈되어 깨지지 않는다
    macc = mp.evaluate("""() => {
        const bar = document.querySelector('#unimoney .umg__acc');
        const card = bar ? bar.closest('.umg__card') : null;
        const w = document.documentElement.clientWidth;
        const cb = card ? card.getBoundingClientRect() : null;
        const bb = bar ? bar.getBoundingClientRect() : null;
        const tags = bar ? Array.from(bar.querySelectorAll('.umg__acc-tag')) : [];
        return {
          present: !!bar,
          texts: tags.map(t => t.innerText.replace(/\\s+/g, ' ').trim()),
          insideCard: !!cb && !!bb && bb.left >= cb.left - 1 && bb.right <= cb.right + 1
            && bb.top >= cb.top - 1 && bb.bottom <= cb.bottom + 1,
          fits: !!bb && bb.left >= -1 && bb.right <= w + 1,
          tagFits: tags.every(t => t.getBoundingClientRect().right <= w + 1),
          heights: tags.map(t => Math.round(t.getBoundingClientRect().height)),
          rows: Array.from(new Set(tags.map(t => Math.round(t.getBoundingClientRect().top)))).length
        };
    }""")
    report("mobile_um_acc", macc)
    check("mobile_um_acc_shown", macc["present"] is True
          and macc["texts"] == ["후드(주황) 22개", "후드(노랑) 8개", "모자 30개"])
    check("mobile_um_acc_fits", macc["insideCard"] is True and macc["fits"] is True
          and macc["tagFits"] is True
          and all(h >= 18 for h in macc["heights"]))
    mp.locator("#unimoney .umg__card").nth(1).screenshot(path=OUT + "/verify-mobile-um-acc-390.png")
    # 모바일에서도 새로고침 · 로그아웃이 한 줄에 나란히, 누를 수 있는 크기로 남는다
    mrf = mp.evaluate("""() => {
        const acts = document.querySelector('#umOpen .umopen__acts');
        const r = document.getElementById('umRefresh').getBoundingClientRect();
        const l = document.getElementById('umLock').getBoundingClientRect();
        const w = document.documentElement.clientWidth;
        return { ids: Array.from(acts.children).map(c => c.id),
                 refresh: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)],
                 lock: [Math.round(l.left), Math.round(l.top), Math.round(l.width), Math.round(l.height)],
                 sameLine: Math.abs((r.top + r.height / 2) - (l.top + l.height / 2)) < 4,
                 gap: Math.round(l.left - r.right),
                 fits: r.left >= -1 && l.right <= w + 1 && r.width >= 80 && l.width >= 100,
                 text: document.getElementById('umRefresh').innerText.trim() };
    }""")
    report("mobile_um_refresh_bar", mrf)
    check("mobile_um_refresh_bar_ok", mrf["ids"] == ["umRefresh", "umLock"]
          and mrf["sameLine"] is True and mrf["gap"] >= 4 and mrf["fits"] is True
          and mrf["refresh"][3] >= 30 and mrf["lock"][3] >= 30 and mrf["text"] == "새로고침")
    mp.tap("#umRefresh")
    mp.wait_for_timeout(700)
    mrr = mp.evaluate("""() => ({
        open: !document.getElementById('umOpen').hidden,
        gate: !document.getElementById('umGate').hidden,
        msg: document.getElementById('umRefreshMsg').innerText.trim(),
        msgErr: document.getElementById('umRefreshMsg').className.indexOf('is-err') >= 0,
        busy: document.getElementById('umRefresh').getAttribute('aria-busy'),
        gownCards: document.querySelectorAll('#umOpen .umg__card').length
    })""")
    report("mobile_um_refresh", mrr)
    check("mobile_um_refresh_works", mrr["open"] is True and mrr["gate"] is False
          and mrr["msgErr"] is False and "갱신했습니다" in mrr["msg"]
          and mrr["busy"] is None and mrr["gownCards"] == 3)
    mp.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    mp.wait_for_timeout(300)
    mp.locator("#umOpen .umopen__bar").screenshot(path=OUT + "/verify-mobile-um-refresh.png")
    mp.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
    mp.wait_for_timeout(400)
    mp.screenshot(path=OUT + "/verify-mobile-unimoney-auth.png")
    mp.click("#umLock")
    mp.wait_for_timeout(300)
    mp.evaluate("() => document.getElementById('unimoney').scrollIntoView({block: 'center', behavior: 'instant'})")
    mp.wait_for_timeout(300)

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
    report("mobile_en_title", mp.evaluate("() => document.querySelector('#umOpen .um__title').innerText.replace(/\\n/g, ' / ')"))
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

    # 360px (갤럭시/중저가 안드로이드): 로고 옆 '유니브굿즈'가 KO/EN·햄버거와 겹치지 않는지
    s360 = browser.new_context(viewport={"width": 360, "height": 800}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale="ko-KR")
    s360.add_init_script(LOCAL_MODE_JS)
    sp = s360.new_page()
    sp.goto(URL, wait_until="load")
    sp.wait_for_timeout(700)
    h360 = sp.evaluate("""() => {
        const n = document.querySelector('.brand__name');
        const l = document.querySelector('.brand__logo').getBoundingClientRect();
        const t = document.querySelector('.header__tools').getBoundingClientRect();
        const r = n.getBoundingClientRect();
        const ko = document.querySelector('.lang__btn[data-lang=\"ko\"]').getBoundingClientRect();
        return { text: n.innerText.trim(), w: Math.round(r.width), h: Math.round(r.height),
                 fontSize: getComputedStyle(n).fontSize,
                 rightOfLogo: Math.round(r.left - l.right),
                 clearOfTools: Math.round(t.left - r.right),
                 clearOfLang: Math.round(ko.left - r.right),
                 clipped: n.scrollWidth - n.clientWidth,
                 sameLine: Math.abs((r.top + r.bottom) / 2 - (l.top + l.bottom) / 2) < 22,
                 hscroll: document.documentElement.scrollWidth - document.documentElement.clientWidth };
    }""")
    report("brand_name_360", h360)
    check("brand_name_360_ok",
          h360["text"] == "유니브굿즈" and h360["w"] > 0 and h360["h"] > 0
          and h360["rightOfLogo"] >= 2 and h360["clearOfLang"] >= 4 and h360["clipped"] <= 0
          and h360["sameLine"] and h360["hscroll"] <= 1)
    sp.screenshot(path=OUT + "/verify-header-360.png",
                  clip={"x": 0, "y": 0, "width": 360, "height": 110})
    sp.tap('.lang__btn[data-lang="en"]')
    sp.wait_for_timeout(400)
    report("brand_name_360_en", sp.evaluate("() => document.querySelector('.brand__name').innerText.trim()"))
    s360.close()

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
