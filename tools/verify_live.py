#!/usr/bin/env python3
"""Live check of https://sanjinimall.com — 배포본이 실서버(Supabase)에 붙어 있는지 확인.

    LD_LIBRARY_PATH=/workspace/.libs2 python3 tools/verify_live.py
    # 관리자 문의 내역까지 확인:  SJ_ADMIN_PW=... python3 tools/verify_live.py
    # 실제 폼 접수→관리자 확인→삭제 1회:  SJ_ADMIN_PW=... SJ_LIVE_INQUIRY=1 python3 tools/verify_live.py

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
CACHE_VERSION = "?v=20261217a"
# 이번 배포(굿즈 각인 카드에 아이리버 칫솔 살균기 회전 영상 탭 추가)에서 올린 캐시 버전
CSS_VERSION = "20261217b"   # 2026-12-16: 모달 세부 제품 탭·보기 필터 / 2026-12-17: 굿즈 각인 영상 탭
JS_VERSION = "20261217b"
DEPT_CODE = os.environ.get("SJ_DEPT_CODE", "")
DEPT_PW = os.environ.get("SJ_DEPT_PW", "")
# 관리자 비밀번호는 저장소에 두지 않는다. 문의 내역 화면까지 라이브에서 확인할 때만 환경변수로 넘긴다.
ADMIN_PW = os.environ.get("SJ_ADMIN_PW", "")
# SJ_LIVE_INQUIRY=1 이면 실제 사이트 폼으로 시험 문의를 한 건 넣고, 관리자에서 확인한 뒤 지운다(기본값은 꺼짐).
LIVE_INQUIRY = os.environ.get("SJ_LIVE_INQUIRY", "") == "1"


def grid_rows_ok(tops, expect):
    """썸네일 줄 묶음이 expect(줄별 개수)와 같은지."""
    if len(tops) != sum(expect):
        return False
    i = 0
    for n in expect:
        if len(set(tops[i:i + n])) != 1:
            return False
        i += n
    return True


def grid_cells_ok(cells, expect):
    """줄별 썸네일이 왼쪽부터 놓이고 서로(줄 사이도) 겹치지 않는지."""
    if len(cells) != sum(expect):
        return False
    rows, i = [], 0
    for n in expect:
        row = cells[i:i + n]
        for a, b in zip(row, row[1:]):
            if a["right"] > b["left"] + 1:
                return False
        rows.append(row)
        i += n
    for upper, lower in zip(rows, rows[1:]):
        if max(c["bottom"] for c in upper) > min(c["top"] for c in lower) + 1:
            return False
    return True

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

    def _console(m):
        if m.type != "error":
            return
        try:
            where = (m.location or {}).get("url", "")
        except Exception:
            where = ""
        errors.append(f"{m.type}: {m.text}" + (" @ " + where if where else ""))

    page.on("console", _console)
    # 담당자 화면 새로고침이 서버(dept_auth)를 다시 부르는지 요청 기록으로 본다
    auth_requests = []
    page.on("request", lambda r: auth_requests.append(r.url) if "dept_auth" in r.url else None)

    page.goto(BASE + "?live=" + str(int(time.time())) + "#unimoney", wait_until="load")
    page.wait_for_timeout(900)

    assets = page.evaluate("""() => ({
        css: (document.querySelector('link[rel="stylesheet"]') || {}).href || '',
        js: (document.querySelector('script[src*="app.js"]') || {}).src || '',
        config: (document.querySelector('script[src*="config.js"]') || {}).src || '' })""")
    report("live_assets", assets)
    check("live_cache_version", "?v=" in assets["css"] and "?v=" in assets["js"])
    check("live_asset_version", CSS_VERSION in assets["css"] and JS_VERSION in assets["js"])
    check("live_config_version", CACHE_VERSION in assets["config"])

    cfg = page.evaluate("() => ({ url: window.SJ_CONFIG.API_URL, mode: window.SJ_CONFIG.API_MODE,"
                        " pw: window.SJ_CONFIG.ADMIN_PASSWORD, store: window.SJStore.mode() })")
    report("live_config", {k: cfg[k] for k in ["url", "mode", "store"]})
    check("live_server_mode", cfg["store"] == "server" and "supabase.co" in cfg["url"]
          and cfg["mode"] == "supabase")
    check("live_no_demo_password", cfg["pw"] == "")

    # Hero 오른쪽 버튼 — '대표 상품 안내'가 이 페이지의 #items 로 바로 연결되는지
    hcta = page.evaluate("""() => {
        const b = document.querySelector('.hero__cta a[data-i18n="hero.cta2"]');
        return b ? { text: b.innerText.trim(), href: b.getAttribute('href'),
                     target: b.getAttribute('target'), rel: b.getAttribute('rel'),
                     items: !!document.getElementById('items') } : null;
    }""")
    report("live_hero_cta2", hcta)
    check("live_hero_cta2_items", hcta is not None and hcta["text"] == "대표 상품 안내"
          and hcta["href"] == "#items" and hcta["target"] is None and hcta["rel"] is None
          and hcta["items"] is True)

    # 상단 메뉴 — '학과 안내 · 상담 · 문의' 두 개만 (진행 절차·상품 안내 삭제)
    lnv = page.evaluate("""() => {
        const links = Array.from(document.querySelectorAll('.nav a'));
        return { labels: links.map(a => a.innerText.trim()),
                 hrefs: links.map(a => a.getAttribute('href')) };
    }""")
    report("live_nav", lnv)
    check("live_nav_two_items", lnv["labels"] == ["학과 안내", "상담 · 문의"]
          and lnv["hrefs"] == ["#unimoney", "#contact"])

    # 상품 안내 바로가기 키캡 — 유니브굿즈 포장상자 로고(파랑·주황·노랑 리본)
    lkc = page.evaluate("""() => {
        const box = document.querySelector('.hero__shortcuts');
        if (!box) return null;
        const imgs = Array.from(box.querySelectorAll('.keycap__box'));
        return { srcs: imgs.map(im => (im.getAttribute('src') || '').split('/').pop()),
                 loaded: imgs.map(im => im.complete && im.naturalWidth > 0),
                 sized: imgs.map(im => { const r = im.getBoundingClientRect();
                   return Math.round(r.width) >= 20 && Math.round(r.height) >= 18; }),
                 numbers: Array.from(box.querySelectorAll('.keycap')).map(k => k.innerText.trim()) };
    }""")
    report("live_keycap_boxes", lkc)
    check("live_keycap_boxes",
          lkc is not None
          and lkc["srcs"] == ["box-blue.png", "box-orange.png", "box-yellow.png"]
          and all(lkc["loaded"]) and all(lkc["sized"])
          and lkc["numbers"] == ["", "", ""])

    # 2026-12-15 사용자 요청: '굿즈 각인 · 소량 굿즈' 카드에 실제 제작 사례 사진 두 장
    # (구성 전체, 포장 완료)이 3초씩 교차 전환
    lgp = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[2];
        if (!r) return null;
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const btn = r.querySelector('.reel__media');
        const media = btn.getBoundingClientRect();
        const cells = imgs.map(img => {
          const x = img.getBoundingClientRect();
          return { src: (img.currentSrc || img.src || '').split('?')[0].split('/').pop(),
                   natural: [img.naturalWidth, img.naturalHeight],
                   loaded: img.complete && img.naturalWidth > 0,
                   fit: getComputedStyle(img).objectFit,
                   label: img.getAttribute('data-label') || '',
                   fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 };
        });
        const b = imgs[1] || null;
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
            swap = { off: off, on: on, name: getComputedStyle(b).animationName,
                     dur: getComputedStyle(b).animationDuration,
                     iter: getComputedStyle(b).animationIterationCount };
          }
        }
        const dots = r.querySelectorAll('.reel__dots i');
        return { photo: r.getAttribute('data-photo') || '',
                 live: r.classList.contains('reel--live'),
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 plateGone: r.querySelector('.reel__plate') === null,
                 count: imgs.length,
                 cells: cells,
                 swap: swap,
                 dots: dots.length,
                 dotsAnimated: dots.length === 2 && Array.from(dots).every(d => d.getAnimations().length > 0),
                 aria: btn.getAttribute('aria-label') || '',
                 note: (r.querySelector('.rd__note') || {}).innerText || '',
                 title: r.querySelector('.reel__h').innerText.trim() };
    }""")
    report("live_goods_photo_card", lgp)
    lgcells = lgp["cells"] if lgp else []
    check("live_goods_photo_card_ok", lgp is not None
          and lgp["live"] is True and lgp["plateGone"] is True
          and lgp["label"] == "실제 제작 사례 · 사진 2장 · 영상 1건"
          and lgp["title"] == "굿즈 각인 · 소량 굿즈"
          and lgp["count"] == 2
          and lgcells[0]["src"] == "goods-engraving-case.jpg"
          and lgcells[1]["src"] == "goods-engraving-packed.jpg"
          and all(c["loaded"] is True and c["natural"] == [1024, 1024] for c in lgcells)
          and all(c["fit"] == "cover" and c["fills"] is True for c in lgcells)
          and lgcells[0]["label"] == "goods.shot.full" and lgcells[1]["label"] == "goods.shot.packed"
          and lgp["swap"] is not None and lgp["swap"]["name"] == "reelPhotoSwap"
          and lgp["swap"]["dur"] == "6s" and lgp["swap"]["iter"] == "infinite"
          and lgp["swap"]["off"] < 0.05 and lgp["swap"]["on"] > 0.95
          and lgp["dots"] == 2 and lgp["dotsAnimated"] is True
          and "사진 2장" in lgp["aria"] and "영상 1건" in lgp["aria"]
          and "실제 납품" in lgp["note"])
    page.evaluate("() => document.getElementById('items').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(500)
    page.locator("#showcase").screenshot(path=ROOT + "/verify-live-goods-items-1440.png")
    # 카드의 '실제 납품 사례 보기' → 모달에 사진이 비율 그대로 뜨는지
    page.click(".reel:nth-child(3) .reel__cta")
    page.wait_for_timeout(700)
    lgm = page.evaluate("""() => {
        const modal = document.getElementById('reelModal');
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { open: !modal.hidden,
                 photoClass: modal.classList.contains('modal--photo'),
                 video: !!document.querySelector('#reelMedia video'),
                 title: document.getElementById('reelTitle').innerText.trim(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 thumbs: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => ({
                   label: b.querySelector('span').innerText.trim(),
                   pressed: b.getAttribute('aria-pressed'),
                   imgLoaded: b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0 })),
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '' };
    }""")
    report("live_goods_photo_modal", lgm)
    check("live_goods_photo_modal_ok", lgm["open"] is True
          and lgm["photoClass"] is True and lgm["video"] is False
          and lgm["title"] == "굿즈 각인 · 소량 굿즈"
          and lgm["loaded"] is True and lgm["fit"] == "contain"
          and lgm["drawn"] is not None
          and abs(lgm["drawn"][0] - lgm["drawn"][1]) <= 1
          and lgm["drawn"][0] >= 300
          and lgm["src"] == "goods-engraving-case.jpg"
          and [x["label"] for x in lgm["thumbs"]] == ["구성 전체", "포장 완료"]
          and [x["pressed"] for x in lgm["thumbs"]] == ["true", "false"]
          and all(x["imgLoaded"] for x in lgm["thumbs"])
          and "실제 납품" in lgm["note"])
    page.screenshot(path=ROOT + "/verify-live-goods-modal-1440.png")
    # 두 번째 사진(포장 완료)으로 전환 — 썸네일 버튼 클릭
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(600)
    lgm2 = page.evaluate("""() => {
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
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 pressed: shots.map(b => b.getAttribute('aria-pressed')),
                 labelsRaw: shots.map(b => b.querySelector('span').innerText.trim()),
                 video: !!document.querySelector('#reelMedia video') };
    }""")
    report("live_goods_modal_second", lgm2)
    check("live_goods_modal_switch_packed", lgm2["open"] is True
          and lgm2["src"] == "goods-engraving-packed.jpg"
          and lgm2["loaded"] is True and lgm2["fit"] == "contain" and lgm2["video"] is False
          and lgm2["drawn"] is not None
          and abs(lgm2["drawn"][0] - lgm2["drawn"][1]) <= 1
          and lgm2["drawn"][0] >= 300
          and lgm2["pressed"] == ["false", "true"]
          and lgm2["labelsRaw"] == ["구성 전체", "포장 완료"])
    page.screenshot(path=ROOT + "/verify-live-goods-modal-packed-1440.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 2026-12-15 사용자 요청: '학교 점퍼' 카드에 실제 제작·납품 사진 8장(무지 착용 앞·뒷면 + 등판 자수·
    # 앞면 상세·가슴 와펜·소매 엠블럼·소매 자수·안감 마감)을 3초마다 순환
    page.evaluate("() => document.getElementById('items').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(500)
    page.locator("#items").screenshot(path=ROOT + "/verify-live-items-1440.png")
    page.locator(".reel:nth-child(2)").screenshot(path=ROOT + "/verify-live-jacket-card-1440.png")
    ljc = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[1];
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const media = r.querySelector('.reel__media').getBoundingClientRect();
        return { title: r.querySelector('.reel__h').innerText.trim(),
                 live: r.classList.contains('reel--live'), plateGone: r.querySelector('.reel__plate') === null,
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 count: imgs.length,
                 cycle: r.querySelector('.reel__media').classList.contains('reel__media--cycle'),
                 on: imgs.filter(i => i.classList.contains('is-on')).length,
                 cells: imgs.map(i => { const x = i.getBoundingClientRect();
                   return { src: (i.currentSrc || i.src || '').split('?')[0].split('/').pop(),
                            natural: [i.naturalWidth, i.naturalHeight],
                            loaded: i.complete && i.naturalWidth > 0,
                            fit: getComputedStyle(i).objectFit,
                            label: i.getAttribute('data-label') || '',
                            fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 }; }),
                 dots: r.querySelectorAll('.reel__dots i').length,
                 dotsOn: Array.from(r.querySelectorAll('.reel__dots i')).filter(d => d.classList.contains('is-on')).length,
                 items: Array.from(r.querySelectorAll('.reel__detail .rd__list li')).map(li => li.textContent.trim()),
                 note: (r.querySelector('.rd__note') || {}).innerText || '' };
    }""")
    report("live_jacket_card", ljc)
    check("live_jacket_card_ok", ljc["title"] == "학교 점퍼" and ljc["live"] is True
          and ljc["plateGone"] is True and ljc["label"] == "실제 제작 사례 · 사진 8장"
          and ljc["count"] == 8 and ljc["dots"] == 8 and ljc["cycle"] is True
          and ljc["on"] == 1 and ljc["dotsOn"] == 1
          and [c["src"] for c in ljc["cells"]] == ["jacket-front.jpg", "jacket-back.jpg", "jacket-embroidery.jpg",
              "jacket-open-front.jpg", "jacket-patch-p.jpg", "jacket-sleeve-crest.jpg", "jacket-sleeve-pnu.jpg",
              "jacket-lining.jpg"]
          and all(c["loaded"] is True for c in ljc["cells"])
          and [c["natural"] for c in ljc["cells"]] == [[1200, 1600], [1200, 1600]] + [[1024, 1024]] * 6
          and all(c["fit"] == "cover" and c["fills"] is True for c in ljc["cells"])
          and [c["label"] for c in ljc["cells"]] == ["jacket.shot.front", "jacket.shot.back", "jacket.shot.embroidery",
              "jacket.shot.openFront", "jacket.shot.patch", "jacket.shot.crest", "jacket.shot.sleeve", "jacket.shot.lining"]
          and len(ljc["items"]) == 5 and "간절기 야구복 점퍼" in ljc["items"][1]
          and "학교 점퍼" in ljc["note"] and "8장" in ljc["note"])
    # 실제 배포본에서도 3초마다 다음 사진으로 넘어가는지(한 칸)
    live_step = None
    live_prev = page.evaluate("""() => { const imgs = Array.from(document.querySelectorAll('.reel')[1].querySelectorAll('.reel__photo'));
        return imgs.findIndex(i => i.classList.contains('is-on')); }""")
    for _ in range(45):
        page.wait_for_timeout(100)
        now_on = page.evaluate("""() => { const r = document.querySelectorAll('.reel')[1];
            const imgs = Array.from(r.querySelectorAll('.reel__photo'));
            return { on: imgs.findIndex(i => i.classList.contains('is-on')),
                     dot: Array.from(r.querySelectorAll('.reel__dots i')).findIndex(d => d.classList.contains('is-on')) }; }""")
        if now_on["on"] != live_prev:
            live_step = now_on
            break
    report("live_jacket_cycle", {"from": live_prev, "to": live_step})
    check("live_jacket_cycle_ok", live_step is not None
          and live_step["on"] == (live_prev + 1) % 8 and live_step["dot"] == live_step["on"])
    page.click(".reel:nth-child(2) .reel__cta")
    page.wait_for_timeout(800)
    ljm = page.evaluate("""() => {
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
                 photoClass: modal.classList.contains('modal--photo'),
                 vertClass: modal.classList.contains('modal--photo-vert'),
                 title: document.getElementById('reelTitle').innerText.trim(),
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inside: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 labels: shots.map(b => b.querySelector('span').innerText.trim()),
                 pressed: shots.map(b => b.getAttribute('aria-pressed')),
                 loadedThumbs: shots.map(b => b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0),
                 labelClipped: shots.map(b => b.querySelector('span').scrollWidth > b.querySelector('span').clientWidth + 1),
                 rows: shots.map(b => Math.round(b.getBoundingClientRect().top)),
                 many: !!document.querySelector('#reelMedia .mgallery__thumbs--many'),
                 gridCols: document.querySelector('#reelMedia .mgallery__thumbs')
                   ? getComputedStyle(document.querySelector('#reelMedia .mgallery__thumbs')).gridTemplateColumns.split(' ').length : 0,
                 group: document.querySelector('#reelMedia .mgallery__thumbs')
                   ? document.querySelector('#reelMedia .mgallery__thumbs').getAttribute('aria-label') : '',
                 video: !!document.querySelector('#reelMedia video') };
    }""")
    report("live_jacket_modal", ljm)
    check("live_jacket_modal_ok", ljm["open"] is True and ljm["title"] == "학교 점퍼"
          and ljm["photoClass"] is True and ljm["vertClass"] is True and ljm["video"] is False
          and ljm["src"] == "jacket-front.jpg"
          and ljm["loaded"] is True and ljm["fit"] == "contain" and ljm["inside"] is True
          and ljm["drawn"] is not None
          and abs(ljm["drawn"][0] * 4 - ljm["drawn"][1] * 3) <= 6
          and ljm["drawn"][0] >= 300
          and ljm["labels"] == ["착용 앞면", "착용 뒷면", "등판 자수", "앞면 상세",
                               "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"]
          and ljm["pressed"] == ["true"] + ["false"] * 7
          and all(ljm["loadedThumbs"])
          and ljm["many"] is True and ljm["gridCols"] == 4
          and len(set(ljm["rows"][:4])) == 1 and len(set(ljm["rows"][4:])) == 1
          and all(not c for c in ljm["labelClipped"]))
    page.screenshot(path=ROOT + "/verify-live-jacket-modal-1440.png")
    page.click('#reelMedia .mshot[data-shot="1"]')
    page.wait_for_timeout(700)
    ljm2 = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        const shots = Array.from(document.querySelectorAll('#reelMedia .mshot'));
        return { src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 pressed: shots.map(b => b.getAttribute('aria-pressed')),
                 labels: shots.map(b => b.querySelector('span').innerText.trim()) };
    }""")
    report("live_jacket_modal_back", ljm2)
    check("live_jacket_modal_switch_back", ljm2["src"] == "jacket-back.jpg"
          and ljm2["loaded"] is True and ljm2["drawn"] is not None
          and abs(ljm2["drawn"][0] * 4 - ljm2["drawn"][1] * 3) <= 6
          and ljm2["pressed"] == ["false", "true"] + ["false"] * 6
          and ljm2["labels"] == ["착용 앞면", "착용 뒷면", "등판 자수", "앞면 상세",
                                 "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"])
    page.screenshot(path=ROOT + "/verify-live-jacket-modal-back-1440.png")
    # 3번째 사진(등판 자수, 1:1)도 왜곡 없이 칸에 들어가는지 + 캡처
    page.click('#reelMedia .mshot[data-shot="2"]')
    page.wait_for_timeout(700)
    ljm3 = page.evaluate("""() => { const img = document.querySelector('#reelMedia .mmedia__photo');
        const media = document.getElementById('reelMedia').getBoundingClientRect();
        const ib = img.getBoundingClientRect();
        const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
        return { src: (img.currentSrc || img.src || '').split('?')[0].split('/').pop(),
                 loaded: img.complete && img.naturalWidth > 0,
                 fit: getComputedStyle(img).objectFit,
                 drawn: [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)],
                 inside: Math.round(img.naturalWidth * s) <= Math.round(media.width) + 1
                         && Math.round(img.naturalHeight * s) <= Math.round(media.height) + 1,
                 pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
                 alt: img.getAttribute('alt') || '' }; }""")
    report("live_jacket_modal_embroidery", ljm3)
    check("live_jacket_modal_switch_embroidery", ljm3["src"] == "jacket-embroidery.jpg"
          and ljm3["loaded"] is True and ljm3["fit"] == "contain" and ljm3["inside"] is True
          and abs(ljm3["drawn"][0] - ljm3["drawn"][1]) <= 2
          and ljm3["pressed"] == ["false", "false", "true"] + ["false"] * 5
          and "자수" in ljm3["alt"])
    page.screenshot(path=ROOT + "/verify-live-jacket-modal-embroidery-1440.png")
    # 2026-12-16: 모달 세부 제품 탭 — 간절기 야구복 점퍼 1탭 + 보기 필터 전체 (8) · 착용샷 (2) · 자수·디테일 (6)
    ljt = page.evaluate("""() => ({
        tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => [b.innerText.trim(), b.getAttribute('aria-selected')]),
        tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''}).getAttribute('aria-label'),
        filters: Array.from(document.querySelectorAll('#reelMedia .mfilter')).map(b => [b.innerText.trim(), b.getAttribute('aria-pressed')]),
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        shots: document.querySelectorAll('#reelMedia .mshot').length })""")
    report("live_jacket_gallery_tabs", ljt)
    check("live_jacket_gallery_tabs_ok", ljt["tabs"] == [["간절기 야구복 점퍼", "true"]]
          and ljt["tablist"] == "세부 제품"
          and [x[0] for x in ljt["filters"]] == ["전체 (8)", "착용샷 (2)", "자수·디테일 (6)"]
          and ljt["cap"] == "등판 자수" and ljt["shots"] == 8)
    page.click('#reelMedia .mfilter[data-grp="1"]')
    page.wait_for_timeout(600)
    ljt2 = page.evaluate("""() => ({
        src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        shots: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.querySelector('span').innerText.trim()),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mfilter')).map(b => b.getAttribute('aria-pressed')) })""")
    report("live_jacket_gallery_worn", ljt2)
    check("live_jacket_gallery_filter_worn", ljt2["shots"] == ["착용 앞면", "착용 뒷면"]
          and ljt2["src"] == "jacket-front.jpg"
          and ljt2["pressed"] == ["false", "true", "false"])
    page.screenshot(path=ROOT + "/verify-live-jacket-modal-tabs-1440.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 2026-12-15 사용자 요청: 6번째 카드 '상장케이스 · 학위기 · 상장내지 · 상패'에 상패 실물 사진 두 장
    # (크리스탈 감사패 · 원목 추대패) — 카탈로그 플레이트 대신 같은 구조(교차 전환 · 점 · 모달 썸네일)
    page.locator(".reel:nth-child(6)").screenshot(path=ROOT + "/verify-live-cert-card-1440.png")
    lcc = page.evaluate("""() => {
        const r = document.querySelectorAll('.reel')[5];
        if (!r) return null;
        const imgs = Array.from(r.querySelectorAll('.reel__photo'));
        const media = r.querySelector('.reel__media').getBoundingClientRect();
        const b = imgs[1] || null;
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
            swap = { off: off, on: on, name: getComputedStyle(b).animationName,
                     dur: getComputedStyle(b).animationDuration };
          }
        }
        return { title: r.querySelector('.reel__h').innerText.trim(),
                 live: r.classList.contains('reel--live'),
                 plateGone: r.querySelector('.reel__plate') === null,
                 plateText: r.innerText.indexOf('촬영본 준비 중') >= 0 || r.innerText.indexOf('구성 보기') >= 0,
                 label: (r.querySelector('.reel__open') || {}).innerText || '',
                 aria: r.querySelector('.reel__media').getAttribute('aria-label') || '',
                 count: imgs.length,
                 cells: imgs.map(i => { const x = i.getBoundingClientRect();
                   return { src: (i.currentSrc || i.src || '').split('?')[0].split('/').pop(),
                            natural: [i.naturalWidth, i.naturalHeight],
                            loaded: i.complete && i.naturalWidth > 0,
                            fit: getComputedStyle(i).objectFit,
                            label: i.getAttribute('data-label') || '',
                            alt: i.getAttribute('alt') || '',
                            fills: Math.abs(x.width - media.width) <= 4 && Math.abs(x.height - media.height) <= 4 }; }),
                 swap: swap,
                 dots: r.querySelectorAll('.reel__dots i').length,
                 note: (r.querySelector('.rd__note') || {}).innerText || '' };
    }""")
    report("live_cert_card", lcc)
    check("live_cert_card_ok", lcc is not None
          and lcc["title"] == "상장케이스 · 학위기 · 상장내지 · 상패"
          and lcc["live"] is True and lcc["plateGone"] is True and lcc["plateText"] is False
          and lcc["label"] == "실제 제작 사례 · 사진 2장" and "사진 2장" in lcc["aria"]
          and lcc["count"] == 2 and lcc["dots"] == 2
          and lcc["cells"][0]["src"] == "plaque-crystal.jpg"
          and lcc["cells"][1]["src"] == "plaque-wood.jpg"
          and all(c["loaded"] is True and c["natural"] == [1024, 1024] for c in lcc["cells"])
          and all(c["fit"] == "cover" and c["fills"] is True for c in lcc["cells"])
          and lcc["cells"][0]["label"] == "cert.shot.crystal"
          and lcc["cells"][1]["label"] == "cert.shot.wood"
          and all(c["alt"] for c in lcc["cells"])
          and lcc["swap"] is not None and lcc["swap"]["name"] == "reelPhotoSwap"
          and lcc["swap"]["dur"] == "6s"
          and lcc["swap"]["off"] < 0.05 and lcc["swap"]["on"] > 0.95
          and "크리스탈" in lcc["note"] and "원목" in lcc["note"])
    # 데스크톱(1440px) #items 전체 — 6장 카드가 모두 실제 사진·영상으로 채워진 화면
    # 요소 캐프처에 끼어드는 sticky 상단 바·건너뛰기 링크·플로팅 버튼은 잠시 숨기고 찍은 뒤 되돌린다
    page.evaluate("""() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
        ['#header', '.skip', '.fab'].forEach(sel => {
        const el = document.querySelector(sel);
        if (el) { el.dataset.shotDisplay = el.style.display || ''; el.style.display = 'none'; } }); }""")
    page.wait_for_timeout(250)
    page.locator("#items").screenshot(path=ROOT + "/verify-live-items-1440.png")
    page.locator("#showcase").screenshot(path=ROOT + "/verify-live-showcase-1440.png")
    page.evaluate("""() => { ['#header', '.skip', '.fab'].forEach(sel => {
        const el = document.querySelector(sel);
        if (el) { el.style.display = el.dataset.shotDisplay || ''; delete el.dataset.shotDisplay; } }); }""")
    page.wait_for_timeout(200)
    page.click(".reel:nth-child(6) .reel__cta")
    page.wait_for_timeout(800)
    lcm = page.evaluate("""() => {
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
                 photoClass: modal.classList.contains('modal--photo'),
                 video: !!document.querySelector('#reelMedia video'),
                 title: document.getElementById('reelTitle').innerText.trim(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 fit: img ? getComputedStyle(img).objectFit : '',
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inside: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 labels: shots.map(b => b.querySelector('span').innerText.trim()),
                 pressed: shots.map(b => b.getAttribute('aria-pressed')),
                 loadedThumbs: shots.map(b => b.querySelector('img').complete && b.querySelector('img').naturalWidth > 0),
                 tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => [b.innerText.trim(), b.getAttribute('aria-selected')]),
                 tablist: (document.querySelector('#reelMedia .mgallery__tabs') || {getAttribute: () => ''}).getAttribute('aria-label'),
                 filters: document.querySelectorAll('#reelMedia .mfilter').length,
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 note: (document.querySelector('#reelDetail .rd__note') || {}).innerText || '' };
    }""")
    report("live_cert_modal", lcm)
    check("live_cert_modal_ok", lcm["open"] is True
          and lcm["photoClass"] is True and lcm["video"] is False
          and lcm["title"] == "상장케이스 · 학위기 · 상장내지 · 상패"
          and lcm["loaded"] is True and lcm["fit"] == "contain" and lcm["inside"] is True
          and lcm["drawn"] is not None and abs(lcm["drawn"][0] - lcm["drawn"][1]) <= 1
          and lcm["drawn"][0] >= 300
          and lcm["src"] == "plaque-crystal.jpg"
          # 2026-12-16: 상패는 '전체' 없이 제품 탭으로 나뉘었다(탭마다 사진 한 장 → 썸네일·필터 없음)
          and [x[0] for x in lcm["tabs"]] == ["크리스탈 감사패", "원목 추대패"]
          and [x[1] for x in lcm["tabs"]] == ["true", "false"]
          and lcm["tablist"] == "세부 제품" and lcm["filters"] == 0
          and lcm["labels"] == [] and lcm["cap"] == "크리스탈 상패"
          and "크리스탈" in lcm["note"] and "원목" in lcm["note"])
    page.screenshot(path=ROOT + "/verify-live-cert-modal-1440.png")
    page.click('#reelMedia .mgtab[data-prod="1"]')
    page.wait_for_timeout(700)
    lcm2 = page.evaluate("""() => {
        const img = document.querySelector('#reelMedia .mmedia__photo');
        const ib = img ? img.getBoundingClientRect() : null;
        let drawn = null;
        if (img && img.naturalWidth) {
          const s = Math.min(ib.width / img.naturalWidth, ib.height / img.naturalHeight);
          drawn = [Math.round(img.naturalWidth * s), Math.round(img.naturalHeight * s)];
        }
        return { src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '' };
    }""")
    report("live_cert_modal_wood", lcm2)
    check("live_cert_modal_switch_wood", lcm2["src"] == "plaque-wood.jpg"
          and lcm2["loaded"] is True and lcm2["drawn"] is not None
          and abs(lcm2["drawn"][0] - lcm2["drawn"][1]) <= 1
          and lcm2["tabs"] == ["false", "true"]
          and lcm2["cap"] == "원목 추대패")
    page.screenshot(path=ROOT + "/verify-live-cert-modal-wood-1440.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    # 라이브 모바일(390px): 굿즈 각인 모달에서 두 장 썸네일이 한 줄에 들어가고, 눈으로 바꿔 볼 수 있는지
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale="ko-KR")
    mob = mctx.new_page()
    mob.goto(BASE + "?live=" + str(int(time.time())), wait_until="load")
    mob.wait_for_timeout(1000)
    mob.evaluate("() => document.getElementById('items').scrollIntoView({block: 'start', behavior: 'instant'})")
    mob.wait_for_timeout(500)
    mob.locator("#showcase").screenshot(path=ROOT + "/verify-live-goods-items-390.png")
    mob.tap(".reel:nth-child(3) .reel__cta")
    mob.wait_for_timeout(800)
    mgal = mob.evaluate("""() => {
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
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 labels: shots.map(b => b.querySelector('span').innerText.trim()),
                 sameRow: shots.length === 2
                          && Math.round(shots[0].getBoundingClientRect().top) == Math.round(shots[1].getBoundingClientRect().top),
                 noOverflow: panel.right <= w + 1 && shots.every(b => b.getBoundingClientRect().right <= w + 1),
                 panel: [Math.round(panel.width), Math.round(panel.height)] };
    }""")
    report("live_mobile_goods_gallery", mgal)
    check("live_mobile_goods_gallery_ok", mgal["open"] is True and mgal["photoClass"] is True
          and mgal["src"] == "goods-engraving-case.jpg" and mgal["loaded"] is True
          and mgal["drawn"] is not None and abs(mgal["drawn"][0] - mgal["drawn"][1]) <= 1
          and mgal["inMedia"] is True
          and mgal["labels"] == ["구성 전체", "포장 완료"]
          and mgal["sameRow"] is True and mgal["noOverflow"] is True)
    mob.screenshot(path=ROOT + "/verify-live-goods-modal-390.png")
    mob.tap('#reelMedia .mshot[data-shot="1"]')
    mob.wait_for_timeout(600)
    mgal2 = mob.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("live_mobile_goods_gallery_second", mgal2)
    check("live_mobile_goods_gallery_switch", mgal2["src"] == "goods-engraving-packed.jpg"
          and mgal2["pressed"] == ["false", "true"] and mgal2["loaded"] is True)
    mob.screenshot(path=ROOT + "/verify-live-goods-modal-packed-390.png")
    # 라이브 모바일(390px): 학교 점퍼 모달 — 사진 8장 썸네일이 4열 두 줄로 접히고 사진이 칸을 넘지 않는지
    mob.click(".modal__x")
    mob.wait_for_timeout(300)
    mob.tap(".reel:nth-child(2) .reel__cta")
    mob.wait_for_timeout(900)
    mjm = mob.evaluate("""() => {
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
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 labels: shots.map(b => b.querySelector('span').innerText.trim()),
                 boxes: shots.map(b => { const r = b.getBoundingClientRect();
                   const sp = b.querySelector('span');
                   return { top: Math.round(r.top), left: Math.round(r.left), right: Math.round(r.right),
                            bottom: Math.round(r.bottom),
                            clipped: sp.scrollWidth > sp.clientWidth + 1 }; }),
                 rows: shots.map(b => Math.round(b.getBoundingClientRect().top)),
                 photoBottom: ib ? Math.round(ib.bottom) : 0,
                 noOverflow: panel.right <= w + 1 && shots.every(b => b.getBoundingClientRect().right <= w + 1) };
    }""")
    report("live_mobile_jacket_gallery", mjm)
    mjb = mjm["boxes"]
    check("live_mobile_jacket_gallery_ok", mjm["open"] is True and mjm["photoClass"] is True
          and mjm["src"] == "jacket-front.jpg" and mjm["loaded"] is True
          and mjm["drawn"] is not None and mjm["inMedia"] is True
          and abs(mjm["drawn"][0] * 4 - mjm["drawn"][1] * 3) <= 6
          and mjm["labels"] == ["착용 앞면", "착용 뒷면", "등판 자수", "앞면 상세",
                                "가슴 와펜", "소매 엠블럼", "소매 자수", "안감 마감"]
          and grid_rows_ok(mjm["rows"], [3, 3, 2])
          and grid_cells_ok(mjb, [3, 3, 2])
          and all(x["top"] >= mjm["photoBottom"] - 1 for x in mjb)
          and all(not x["clipped"] for x in mjb)
          and mjm["noOverflow"] is True)
    mob.screenshot(path=ROOT + "/verify-live-jacket-modal-390.png")
    mob.tap('#reelMedia .mshot[data-shot="1"]')
    mob.wait_for_timeout(700)
    mjm2 = mob.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        pressed: Array.from(document.querySelectorAll('#reelMedia .mshot')).map(b => b.getAttribute('aria-pressed')),
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("live_mobile_jacket_second", mjm2)
    check("live_mobile_jacket_switch", mjm2["src"] == "jacket-back.jpg"
          and mjm2["pressed"] == ["false", "true"] + ["false"] * 6 and mjm2["loaded"] is True)
    mob.screenshot(path=ROOT + "/verify-live-jacket-modal-back-390.png")
    # 라이브 모바일(390px): 상장·상패 모달 — 크리스탈·원목 두 장이 한 줄에 들어가고 사진이 칸을 넘지 않는지
    mob.click(".modal__x")
    mob.wait_for_timeout(300)
    mob.tap(".reel:nth-child(6) .reel__cta")
    mob.wait_for_timeout(900)
    mcm = mob.evaluate("""() => {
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
                 src: (img && (img.currentSrc || img.src) || '').split('?')[0].split('/').pop(),
                 loaded: !!img && img.complete && img.naturalWidth > 0,
                 drawn: drawn,
                 media: [Math.round(media.width), Math.round(media.height)],
                 inMedia: drawn ? drawn[0] <= Math.round(media.width) + 1 && drawn[1] <= Math.round(media.height) + 1 : false,
                 labels: shots.map(b => b.querySelector('span').innerText.trim()),
                 tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => [b.innerText.trim(), b.getAttribute('aria-selected')]),
                 cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
                 noOverflow: panel.right <= w + 1
                          && Array.from(document.querySelectorAll('#reelMedia .mgtab'))
                               .every(b => b.getBoundingClientRect().right <= w + 1) };
    }""")
    report("live_mobile_cert_gallery", mcm)
    check("live_mobile_cert_gallery_ok", mcm["open"] is True and mcm["photoClass"] is True
          and mcm["src"] == "plaque-crystal.jpg" and mcm["loaded"] is True
          and mcm["drawn"] is not None and mcm["inMedia"] is True
          and abs(mcm["drawn"][0] - mcm["drawn"][1]) <= 1
          and [x[0] for x in mcm["tabs"]] == ["크리스탈 감사패", "원목 추대패"]
          and mcm["labels"] == [] and mcm["cap"] == "크리스탈 상패"
          and mcm["noOverflow"] is True)
    mob.screenshot(path=ROOT + "/verify-live-cert-modal-390.png")
    mob.tap('#reelMedia .mgtab[data-prod="1"]')
    mob.wait_for_timeout(700)
    mcm2 = mob.evaluate("""() => ({ src: (document.querySelector('#reelMedia .mmedia__photo').src || '').split('?')[0].split('/').pop(),
        tabs: Array.from(document.querySelectorAll('#reelMedia .mgtab')).map(b => b.getAttribute('aria-selected')),
        cap: (document.querySelector('#reelMedia .mgallery__cap') || {}).innerText || '',
        loaded: (() => { const i = document.querySelector('#reelMedia .mmedia__photo'); return i.complete && i.naturalWidth > 0; })() })""")
    report("live_mobile_cert_second", mcm2)
    check("live_mobile_cert_switch", mcm2["src"] == "plaque-wood.jpg"
          and mcm2["tabs"] == ["false", "true"]
          and mcm2["cap"] == "원목 추대패" and mcm2["loaded"] is True)
    mob.screenshot(path=ROOT + "/verify-live-cert-modal-wood-390.png")
    mctx.close()

    # 문의 표 '온라인 주문' — 상품 안내 바로가기와 같은 세 쇼핑몰 링크가 모두 걸려 있는지
    cstore = page.evaluate("""() => {
        const row = Array.from(document.querySelectorAll('.cinfo tbody tr'))
          .find(tr => tr.querySelector('th') && tr.querySelector('th').innerText.trim() === '온라인 주문');
        if (!row) return null;
        const links = Array.from(row.querySelectorAll('a'));
        return { names: links.map(a => a.innerText.trim()),
                 hrefs: links.map(a => a.getAttribute('href')),
                 targets: links.map(a => a.getAttribute('target')),
                 rels: links.map(a => a.getAttribute('rel')) };
    }""")
    report("live_contact_store", cstore)
    check("live_contact_store_links", cstore is not None and cstore["hrefs"] == [
        "https://univgoods.kr/shop/list.php?cate=902", "https://univgoods.kr",
        "https://smartstore.naver.com/univgoods"]
          and all(t == "_blank" for t in cstore["targets"])
          and all("noopener" in (r or "") for r in cstore["rels"]))

    # 문의 구분 7개 — 2026-12-14 사용자 요청으로 마지막 '그 외 기타 문의'가 전체 폭으로 붙었는지
    lk = page.evaluate("""() => {
        const seg = document.querySelector('#quoteForm .seg');
        const opts = Array.from(seg.querySelectorAll('.seg__opt'));
        const last = opts[opts.length - 1];
        const r = last.getBoundingClientRect(), s = seg.getBoundingClientRect();
        return { count: opts.length,
                 labels: opts.map(o => o.querySelector('span').innerText.trim()),
                 values: opts.map(o => o.querySelector('input[name=\"kind\"]').value),
                 lastWide: last.classList.contains('seg__opt--wide'),
                 lastFullWidth: Math.abs(Math.round(r.width) - Math.round(s.width)) <= 1,
                 overflow: Math.round(s.right) > document.documentElement.clientWidth + 1 };
    }""")
    report("live_form_kinds", lk)
    check("live_form_kind_seven", lk["count"] == 7
          and lk["labels"][-1] == "그 외 기타 문의" and lk["values"][-1] == "그 외 기타 문의"
          and lk["lastWide"] is True and lk["lastFullWidth"] is True and lk["overflow"] is False)
    page.evaluate("() => document.querySelector('#contact .seg').scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(350)
    page.locator("#quoteForm").screenshot(path=ROOT + "/verify-live-form-other-1440.png")
    # 새 app.js가 실제로 내려왔는지는 영문 라벨로 확인한다
    page.click('.lang__btn[data-lang="en"]')
    page.wait_for_timeout(400)
    en_k7 = page.evaluate("""() => { const k = document.querySelector('[data-i18n=\"f.kind7\"]');
        return { text: k ? k.innerText.trim() : '',
                 hangul: k ? (k.innerText.match(/[\\uAC00-\\uD7A3]/g) || []).length : -1 }; }""")
    report("live_en_kind7", en_k7)
    check("live_en_kind7_ok", en_k7["text"] == "Other enquiries" and en_k7["hangul"] == 0)
    page.click('.lang__btn[data-lang="ko"]')
    page.wait_for_timeout(350)

    fold = page.evaluate("() => document.getElementById('unimoney').classList.contains('is-open')")
    check("live_opens_from_hash", fold is True)

    # 2026-12-15 사용자 요청: 접힌 바·인증 게이트에서 '유니머니' 글자를 지우고 '기관 담당자 인증'으로
    page.click("#umToggle")
    page.wait_for_timeout(700)
    lbar = page.evaluate("""() => { const sec = document.getElementById('unimoney');
        const bar = sec.querySelector('.umquiet__bar');
        const t = document.getElementById('umToggle');
        return { open: sec.classList.contains('is-open'),
                 text: t.innerText.trim(),
                 sectionAria: sec.getAttribute('aria-label'),
                 hasUni: bar.innerText.indexOf('유니머니') >= 0,
                 oneLine: Math.round(bar.getBoundingClientRect().height) < 120 }; }""")
    report("live_um_bar", lbar)
    check("live_um_bar_copy", lbar["open"] is False and lbar["text"] == "기관 담당자 인증 열기"
          and lbar["sectionAria"] == "기관 담당자 인증"
          and lbar["hasUni"] is False and lbar["oneLine"] is True)
    page.locator("#unimoney .umquiet__bar").screenshot(path=ROOT + "/verify-live-unimoney-bar-1440.png")
    page.click("#umToggle")
    page.wait_for_timeout(800)
    lgate = page.evaluate("""() => { const sec = document.getElementById('unimoney');
        const gate = document.getElementById('umGate');
        return { open: sec.classList.contains('is-open'),
                 gateVisible: !!gate && !gate.hidden && gate.getBoundingClientRect().height > 0,
                 kick: gate ? gate.querySelector('.umgate__kick').innerText.trim() : '',
                 note: gate ? gate.querySelector('.umgate__note').innerText.trim() : '',
                 hasUni: gate ? gate.innerText.indexOf('유니머니') >= 0 : true }; }""")
    report("live_um_gate", lgate)
    check("live_um_gate_copy", lgate["open"] is True and lgate["gateVisible"] is True
          and lgate["kick"] == "기관 담당자 인증"
          and lgate["note"] == "부여받은 학과 코드와 비밀번호를 입력하시면 학과에서 이용 중인 항목만 열립니다."
          and lgate["hasUni"] is False)
    # 접힌 바와 인증 게이트가 함께 보이도록 두 요소를 감싸는 구간을 문서 기준으로 잘라 담는다
    page.evaluate("() => document.querySelector('#unimoney').scrollIntoView({block: 'start', behavior: 'instant'})")
    page.wait_for_timeout(400)
    gate_box = page.evaluate("""() => {
        const bar = document.querySelector('#unimoney .umquiet__bar').getBoundingClientRect();
        const gate = document.getElementById('umGate').getBoundingClientRect();
        const y = bar.top + window.scrollY - 10;
        return { x: 0, y: Math.round(y), width: document.documentElement.clientWidth,
                 height: Math.round(gate.bottom + window.scrollY - y) + 32 };
    }""")
    page.screenshot(path=ROOT + "/verify-live-unimoney-gate-1440.png", clip=gate_box, full_page=True)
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
        # 석사 학위복 후드(주황·노랑) · 모자 수량 — 학과가 후드·모자를 받은 경우에만 배지가 붙는다
        acc_tags = page.evaluate("""() => Array.from(document.querySelectorAll('#umGown .umg__acc-tag'))
            .map(t => t.innerText.replace(/\\s+/g, ' ').trim())""")
        report("live_dept_acc", acc_tags)
        check("live_dept_acc_tags",
              all(re.fullmatch(r"(후드\(주황\)|후드\(노랑\)|모자) \d+개", x) for x in acc_tags)
              and len(set(acc_tags)) == len(acc_tags))
        page.evaluate("() => document.getElementById('umOpen').scrollIntoView({block: 'start', behavior: 'instant'})")
        page.wait_for_timeout(300)
        page.locator("#umOpen").screenshot(path=ROOT + "/verify-live-um-dept.png")

        # 담당자 화면 '새로고침' — 다시 로그인하지 않고 서버에서 잡값을 다시 받아 갱신
        rbtn = page.evaluate("""() => {
            const acts = document.querySelector('#umOpen .umopen__acts');
            const r = document.getElementById('umRefresh');
            const l = document.getElementById('umLock');
            const rr = r ? r.getBoundingClientRect() : null;
            const lr = l ? l.getBoundingClientRect() : null;
            return {
              inBar: !!acts && acts.parentElement.classList.contains('umopen__bar'),
              ids: acts ? Array.from(acts.children).map(c => c.id) : [],
              text: r ? r.innerText.trim() : '',
              i18nKey: r ? (r.querySelector('span') || {}).getAttribute('data-i18n') : '',
              lockText: l ? l.innerText.trim() : '',
              size: rr ? [Math.round(rr.width), Math.round(rr.height)] : [0, 0],
              sameLine: !!rr && !!lr && Math.abs((rr.top + rr.height / 2) - (lr.top + lr.height / 2)) < 4
            };
        }""")
        report("live_refresh_bar", rbtn)
        check("live_refresh_button", rbtn["inBar"] is True and rbtn["ids"] == ["umRefresh", "umLock"]
              and rbtn["text"] == "새로고침" and rbtn["i18nKey"] == "um.refresh"
              and rbtn["lockText"].find("잠그기") >= 0 and rbtn["sameLine"] is True
              and rbtn["size"][1] >= 34)
        before = len(auth_requests)
        page.click("#umRefresh")
        page.wait_for_timeout(3000)
        rf = page.evaluate("""() => ({
            gate: !document.getElementById('umGate').hidden,
            open: !document.getElementById('umOpen').hidden,
            err: !document.getElementById('umErr').hidden,
            busy: document.getElementById('umRefresh').getAttribute('aria-busy'),
            disabled: document.getElementById('umRefresh').disabled,
            msg: document.getElementById('umRefreshMsg').innerText.trim(),
            msgErr: document.getElementById('umRefreshMsg').className.indexOf('is-err') >= 0,
            gownCards: document.querySelectorAll('#umOpen .umg__card').length,
            balance: (document.querySelector('#umOpen .umbal__num') || {}).innerText || ''
        })""")
        report("live_refresh_result", {**rf, "auth_requests": len(auth_requests) - before})
        check("live_refresh_refetches_server", len(auth_requests) - before >= 1)
        check("live_refresh_stays_open", rf["open"] is True and rf["gate"] is False
              and rf["err"] is False and rf["busy"] is None and rf["disabled"] is False
              and rf["gownCards"] == 3)
        check("live_refresh_message", rf["msgErr"] is False and "갱신했습니다" in rf["msg"])
        page.locator("#umOpen .umopen__bar").screenshot(path=ROOT + "/verify-live-um-refresh.png")

    # 사이트 자체 콘솔 오류 — 문의 폼 시험 전에 본다
    # (FormSubmit 메일 사본은 외부 서비스가 CORS·X-Frame-Options 로 막아 콘솔에 경고를 남깁니다)
    real_errors = [e for e in errors if "formsubmit.co" not in e]
    report("live_console_errors", real_errors)
    check("live_no_console_errors", not real_errors)

    # 관리자 화면 — 비밀번호는 저장소에 두지 않는다(서버 모드 표시만 확인)
    adm = ctx.new_page()
    adm.goto(BASE + "admin.html?live=" + str(int(time.time())), wait_until="load")
    adm.wait_for_timeout(700)
    report("live_admin_mode", adm.inner_text("#admMode").strip())
    report("live_admin_hint", adm.inner_text("#admHint").strip())
    check("live_admin_server_chip", "서버" in adm.inner_text("#admMode"))
    check("live_admin_no_demo_hint", "sanjini2026" not in adm.inner_text("#admHint"))

    # 화면 전환 탭은 잠금 전에는 숨고, 문의 내역은 DOM에도 비어 있어야 한다
    adm_locked = adm.evaluate("""() => ({
        tabs: !!document.getElementById('admTabs'),
        tabsShown: !!document.getElementById('admTabs') && document.getElementById('admTabs').offsetParent !== null,
        inq: !!document.getElementById('admInq'),
        inqShown: !!document.getElementById('admInq') && !document.getElementById('admInq').hidden,
        cards: document.getElementById('admInqList') ? document.getElementById('admInqList').children.length : -1
    })""")
    report("live_admin_tabs_locked", adm_locked)
    check("live_admin_tabs_locked", adm_locked["tabs"] is True and adm_locked["tabsShown"] is False
          and adm_locked["inq"] is True and adm_locked["inqShown"] is False and adm_locked["cards"] == 0)

    test_name = ""
    if ADMIN_PW:
        adm.fill("#admPw", ADMIN_PW)
        adm.click("#admGateBtn")
        adm.wait_for_timeout(2600)
        unlocked = adm.evaluate("""() => ({
            app: !document.getElementById('admApp').hidden,
            gate: !document.getElementById('admGate').hidden,
            tabsShown: !!document.getElementById('admTabs') && document.getElementById('admTabs').offsetParent !== null,
            labels: Array.from(document.querySelectorAll('#admTabs .adm-tabs__btn')).map(b => b.innerText.trim())
        })""")
        report("live_admin_unlock", unlocked)
        check("live_admin_unlock_tabs", unlocked["app"] is True and unlocked["gate"] is False
              and unlocked["tabsShown"] is True
              and unlocked["labels"][0] == "학과 관리" and "문의 내역" in unlocked["labels"][1])

        adm.click("#admTabInq")
        adm.wait_for_timeout(2200)
        iq = adm.evaluate("""() => ({
            inq: !document.getElementById('admInq').hidden,
            appHidden: document.getElementById('admApp').hidden,
            count: document.getElementById('admInqCount').innerText.trim(),
            cards: document.querySelectorAll('#admInqList .admi-card').length,
            badge: document.getElementById('admInqBadge').hidden ? '' : document.getElementById('admInqBadge').innerText.trim()
        })""")
        report("live_admin_inquiry_tab", iq)
        check("live_admin_inquiry_tab", iq["inq"] is True and iq["appHidden"] is True
              and ("문의" in iq["count"] or "접수된 문의가 없습니다" in iq["count"]))
        adm.screenshot(path=ROOT + "/verify-live-inquiry-admin-1440.png")

        if LIVE_INQUIRY:
            test_name = "현장검증" + time.strftime("%m%d%H%M%S")
            try:
                # ① 실제 사이트 폼으로 접수
                page.goto(BASE + "?live=" + str(int(time.time())) + "#contact", wait_until="load")
                page.wait_for_timeout(900)
                page.fill("#f-name", test_name)
                page.fill("#f-org", "검증용 학과")
                page.fill("#f-phone", "010-0000-0000")
                page.fill("#f-email", "verify@example.com")
                page.fill("#f-items", "검증용 1건")
                page.fill("#f-due", "검증")
                page.fill("#f-size", "-")
                page.fill("#f-memo", "자동 검증용 문의입니다. 확인 후 삭제됩니다.")
                page.check('input[name="agree"]')
                page.click("#submitBtn")
                page.wait_for_timeout(4500)
                saved = page.evaluate("""() => ({
                    status: document.getElementById('formStatus').innerText.trim(),
                    org: document.getElementById('f-org').value
                })""")
                report("live_form_submit", saved)
                check("live_form_submit_ok", "정상 접수" in saved["status"] and saved["org"] == "")

                # ② 관리자 문의 내역에 그대로 뜨는지
                adm.click("#admInqReload")
                adm.wait_for_timeout(2600)
                card = adm.evaluate("""(name) => {
                    const c = Array.from(document.querySelectorAll('#admInqList .admi-card'))
                        .find(x => x.innerText.indexOf(name) >= 0);
                    if (!c) return null;
                    return { id: c.getAttribute('data-id'), st: (c.querySelector('.admi-card__st') || {}).innerText || '',
                             text: c.innerText.replace(/\\n/g, ' | ') };
                }""", test_name)
                report("live_inquiry_in_admin", card)
                check("live_inquiry_in_admin", card is not None and "확인 대기" in card["st"]
                      and "검증용 학과" in card["text"] and "010-0000-0000" in card["text"])
                adm.screenshot(path=ROOT + "/verify-live-inquiry-admin-new-1440.png")

                # ③ 확인 완료 표시
                if card:
                    adm.click('#admInqList .admi-card[data-id="%s"] [data-act="inq-toggle"]' % card["id"])
                    adm.wait_for_timeout(2200)
                    done = adm.evaluate("""(id) => {
                        const c = document.querySelector('#admInqList .admi-card[data-id="' + id + '"]');
                        return c ? (c.querySelector('.admi-card__st') || {}).innerText || '' : '';
                    }""", card["id"])
                    report("live_inquiry_done", done)
                    check("live_inquiry_toggle_done", done == "확인 완료")

                    # ④ 시험 문의 삭제 (시험 데이터는 남기지 않는다)
                    adm.on("dialog", lambda d: d.accept())
                    adm.click('#admInqList .admi-card[data-id="%s"] [data-act="inq-del"]' % card["id"])
                    adm.wait_for_timeout(2600)
                    left = adm.evaluate("""(name) => document.querySelectorAll('#admInqList .admi-card').length === 0
                        ? 0 : Array.from(document.querySelectorAll('#admInqList .admi-card'))
                            .filter(x => x.innerText.indexOf(name) >= 0).length""", test_name)
                    report("live_inquiry_deleted", left)
                    check("live_inquiry_deleted", left == 0)
            finally:
                # 어떤 이유로든 남았다면 서버에서 직접 지운다
                if test_name:
                    removed = adm.evaluate("""async (name) => {
                        const t = sessionStorage.getItem('sanjinimall.admin.token');
                        const u = window.SJ_CONFIG.API_URL + '/rpc/';
                        const h = { 'Content-Type': 'application/json',
                                    apikey: window.SJ_CONFIG.API_KEY,
                                    Authorization: 'Bearer ' + window.SJ_CONFIG.API_KEY };
                        const res = await fetch(u + 'admin_inquiries', { method: 'POST', headers: h,
                            body: JSON.stringify({ p_token: t }) });
                        const list = await res.json();
                        const hits = (list.inquiries || []).filter(q => q.name === name);
                        for (const q of hits) {
                            await fetch(u + 'admin_inquiry_status', { method: 'POST', headers: h,
                                body: JSON.stringify({ p_token: t, p_id: q.id, p_status: 'delete' }) });
                        }
                        return hits.length;
                    }""", test_name)
                    report("live_inquiry_cleanup_remaining", removed)
                    check("live_inquiry_clean", removed == 0)

    # 문의 폼 제출 뒤에는 FormSubmit(외부 서비스)이 프레임 표시를 거부하며 남기는 경고가 섞일 수 있어
    # 참고용으로만 적습니다. 사이트 자체 오류 검사는 위(live_no_console_errors)에서 이미 마쳤습니다.
    report("live_after_inquiry_console", errors[-4:])
    ctx.close()
    browser.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        run(pw)
    if FAILURES:
        print("[FAILED] " + ", ".join(FAILURES))
        sys.exit(1)
    print("[LIVE CHECKS PASSED]")
