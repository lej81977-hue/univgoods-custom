# 산지니몰 관리자 화면 · 실데이터 연결 안내

> 대상: 유니브굿즈 대표(관리자) · 최종 수정 2026-12-14
> 관리자 화면: `https://sanjinimall.com/admin.html`
> 담당자 화면: `https://sanjinimall.com/#unimoney`

산지니몰은 GitHub Pages로 열리는 **정적 사이트**입니다. 그래서 학과 코드·유니머니·학위복 수량을
실제로 보관하려면 **바깥 저장소(서버)** 가 하나 필요합니다. 이 문서는

1. 지금 바로 쓸 수 있는 **시연(로컬) 모드** 사용법,
2. 저장소를 만든 뒤 **10분 안에 실서버로 바꾸는 방법**,
3. Supabase용 **SQL 전체**와 Google Apps Script용 **코드 전체**

를 담고 있습니다. 화면 코드는 이미 두 모드를 모두 지원하므로, **`assets/js/config.js` 세 줄만 채우면** 전환됩니다.

---

## 1. 지금 구조

```
[관리자 브라우저]  admin.html
      │  관리자 비밀번호
      ▼
   assets/js/admin.js ──┐
                        ├──► assets/js/store.js ──► ① 시연 모드: localStorage (seed-data.js 기본값)
[담당자 브라우저]        │                       └─► ② 서버 모드: API_URL 로 fetch
   index.html ─ app.js ─┘                              · Supabase RPC  또는
                                                        · Google Apps Script 웹앱
```

| 파일 | 역할 |
| --- | --- |
| `admin.html` | 관리자 화면(잠금 게이트 + 학과·유니머니·학위복 편집) |
| `assets/css/admin.css` | 관리자 화면 전용 스타일 (style.css의 민트·화이트 토큰 사용) |
| `assets/js/admin.js` | 관리자 화면 동작 (편집·계산·복사·백업) |
| `assets/js/store.js` | **데이터 연결층** — 화면은 모두 이 파일만 거쳐 읽고 씁니다 |
| `assets/js/config.js` | **설정 한 곳** — `API_URL`을 채우면 실서버 모드 |
| `assets/js/seed-data.js` | 시연용 기본 학과 3곳 (서버 모드에서는 읽지 않음) |
| `assets/js/app.js` | 담당자 화면. `UMDATA` 하드코딩을 없애고 `SJStore.deptAuth()` 사용 |
| `docs/admin-backend.md` | 이 문서 |
| `tools/verify_admin.py` | 관리자 화면 자동 검증 + 스크린샷 |

**중요 원칙**

- 관리자 화면은 잠금 전에 학과 이름·수량을 **화면에도 DOM에도 만들지 않습니다.** 비밀번호를 모르면 빈 화면만 보입니다.
- 담당자 화면은 학과 코드 + 비밀번호를 통과해야 **그 학과 자료 한 건만** 받습니다(서버 모드에서는 서버가 강제).
- 권한이 `학위복만` 이면 유니머니 영역은 담당자 화면에서 **DOM에서 아예 빠집니다**(반대도 같음).

---

## 2. 시연(로컬) 모드 — 지금 바로

1. `https://sanjinimall.com/admin.html` 을 엽니다. (지금은 잠금 화면)
2. 시연용 관리자 비밀번호: **`sanjini2026`** ( `assets/js/config.js` 의 `ADMIN_PASSWORD` )
   - 이 비밀번호는 파일을 열면 누구나 볼 수 있습니다. 시연용이며 **실제 운영에는 쓰지 마세요.**
3. 학과를 고르고 값을 고친 뒤 **저장**을 누릅니다. → 이 브라우저의 `localStorage` 에만 저장됩니다.
4. 같은 브라우저에서 `/#unimoney` 를 열고 그 학과 코드·비밀번호를 넣으면 **방금 고친 값이 그대로** 보입니다.

**시연 모드의 한계 — 이 상태로 담당자에게 보내면 안 됩니다.**

- 대표님 컴퓨터(브라우저)에만 저장됩니다. 담당자 휴대폰에서는 보이지 않습니다.
- 브라우저 데이터를 지우면 사라집니다. → 그래서 **JSON 백업** 버튼이 있습니다.
- 사이트에 접속한 다른 사람도 각자 자기 브라우저에서 시연 데이터만 보게 됩니다(실제 자료 없음).

> 그래서 순서는 이렇게 하시면 됩니다:
> **시연 모드에서 학과·수량을 먼저 입력 → JSON 백업 → 서버 연결 → 불러오기** 로 실제 서버에 옮깁니다.
> (`JSON 백업` / `불러오기` 는 두 모드 모두에서 동작합니다.)

---

## 3. 실서버로 바꾸기 (config 3줄)

`assets/js/config.js` 에서 아래 세 줄만 채웁니다.

```js
API_URL: "https://<프로젝트>.supabase.co/rest/v1",  // 또는 Apps Script 웹앱 주소
API_MODE: "supabase",                               // 또는 "apps-script"
API_KEY: "<Supabase anon public 키>",               // Apps Script면 ""
```

- `API_URL` 이 비어 있으면 → 시연 모드
- 채워져 있으면 → 서버 모드 (체험용 코드 칩이 담당자 화면에서 자동으로 숨겨집니다)
- 관리자 비밀번호는 **서버가 검증**합니다. `config.js` 의 `ADMIN_PASSWORD` 는 시연 모드에서만 쓰입니다.

### 서버와 주고받는 약속(API 계약)

`store.js` 는 아래 5가지만 씁니다. SQL/Apps Script 코드도 이 모양 그대로입니다.

| 동작 | Supabase (`POST {API_URL}/rpc/<함수>`) | Apps Script (`POST {API_URL}`) | 응답 |
| --- | --- | --- | --- |
| 담당자 인증 | `dept_auth` `{p_code, p_pw}` | `{action:"dept_auth", code, pw}` | `{ok:true, dept:{…}}` / `{ok:false}` |
| 관리자 로그인 | `admin_login` `{p_pw}` | `{action:"admin_login", pw}` | `{ok:true, token}` / `{ok:false}` |
| 학과 목록 | `admin_list` `{p_token}` | `{action:"admin_list", token}` | `{ok:true, departments:[…]}` |
| 학과 저장 | `admin_save` `{p_token, p_dept}` | `{action:"admin_save", token, dept}` | `{ok:true, dept}` |
| 학과 삭제 | `admin_delete` `{p_token, p_code}` | `{action:"admin_delete", token, code}` | `{ok:true}` |

학과 한 건의 모양(JSON):

```json
{
  "code": "GTECH-01",
  "pw": "2024",
  "name": { "ko": "기술창업대학원", "en": "Graduate School of Technology Entrepreneurship" },
  "features": { "unimoney": false, "gown": true },
  "granted": 0,
  "rows": [
    { "id": "r1", "d": "2026.12.14", "ko": "박사 학위복 대여 2벌", "en": "…", "amt": 80, "ok": true }
  ],
  "gowns": [
    { "kind": "phd", "sizes": [{ "size": "S", "have": 3, "rent": 0 }, { "size": "M", "have": 4, "rent": 0 }] }
  ],
  "accessories": { "hood_orange": 35, "hood_yellow": 9, "cap": 44 }
}
```

`accessories` 는 **석사 학위복의 후드 색상(공학 주황 · 자연 노랑)과 모자 수량**입니다. 실서버에는 `sj_departments.accessories`(jsonb) 컬럼으로 있고, `sj_dept_json`·`admin_save` 가 이 모양 그대로 읽고 저장합니다. 학과가 후드·모자를 한 벌도 받지 않았으면 세 값이 모두 0이고, 담당자 화면에는 배지가 나오지 않습니다.

`features` 가 사용 항목(권한)입니다. 관리자 화면에서는 라디오 3종 대신 **항목별 체크박스**로 켜고 끕니다(항목이 늘면 FEAT_LABEL 에 한 줄만 더하면 됩니다).

| 체크박스 | features | 담당자 화면 |
| --- | --- | --- |
| 학위복만 켜 둠 | `{unimoney:false, gown:true}` | 학위복 보유현황만 |
| 유니머니만 켜 둠 | `{unimoney:true, gown:false}` | 잔여 한도·차감 내역만 |
| 둘 다 켜 둠 | `{unimoney:true, gown:true}` | 둘 다 |
| 둘 다 끔 | — 저장이 막힙니다(“최소 1개 이상의 사용 항목을 선택해 주세요.”) | — |

---

## 4. Supabase로 연결하기 (권장)

### 4-1. 준비

1. https://supabase.com → GitHub 계정으로 로그인 → **New project**
2. 이름 `sanjinimall`, 리전 `Northeast Asia (Seoul)` → 비밀번호는 DB 비밀번호(따로 보관)
3. 프로젝트가 열리면 **Settings → API** 에서 두 값을 복사
   - `Project URL` → 예: `https://abcdefghijk.supabase.co`
   - `anon public` 키 → 아주 긴 문자열
4. **SQL Editor** 를 열고 아래 4-2의 SQL을 **한 번에** 붙여 넣고 RUN

### 4-2. 표·함수 만들기 (SQL 전체)

> **알아두실 점 (2026-12-14 추가)** — 아래 SQL은 학과 담당자·회계담당자·메모 컬럼이 들어가기 **전** 판본입니다.
> 현재 실서버(Supabase `sanjinimall`)에는 이미 반영되어 있고, 화면(`admin.html`)도 그 값을 읽고 저장합니다.
> 새로 구축할 때는 아래 SQL에 이어서 다음을 실행하고, `sj_dept_json`·`admin_save` 의 JSON 부분에도
> `'contact', jsonb_build_object('name', d.contact_name, 'phone', d.contact_phone, 'email', d.contact_email)`,
> `'acct', jsonb_build_object('name', d.acct_name, 'phone', d.acct_phone, 'email', d.acct_email)`,
> `'memo', d.memo`, `'accessories', coalesce(d.accessories, '{}'::jsonb)` 를 넣고, 저장 시 `p_dept->'contact'->>'name'`, `p_dept->'accessories'` 같은 값으로 되돌려 넣습니다.
>
> ```sql
> alter table public.sj_departments
>   add column if not exists contact_name  text not null default '',
>   add column if not exists contact_phone text not null default '',
>   add column if not exists contact_email text not null default '',
>   add column if not exists acct_name     text not null default '',
>   add column if not exists acct_phone    text not null default '',
>   add column if not exists acct_email    text not null default '',
>   add column if not exists memo          text not null default '';
>
> -- 석사 후드 색상(공학 주황 · 자연 노랑)과 모자 수량 (2026-12-14 추가)
> alter table public.sj_departments
>   add column if not exists accessories jsonb not null default '{}'::jsonb;
> ```

```sql
-- ============================================================
-- 산지니몰 스키마 (Supabase SQL Editor 에 그대로 붙여 넣기)
-- ============================================================
create extension if not exists pgcrypto;

-- 설정(관리자 비밀번호 해시)
create table if not exists public.sj_settings (
  key   text primary key,
  value text not null
);

-- 학과
create table if not exists public.sj_departments (
  code          text primary key,
  pw            text not null default '',
  name_ko       text not null default '',
  name_en       text not null default '',
  feat_unimoney boolean not null default true,
  feat_gown     boolean not null default true,
  granted       int  not null default 0,
  updated_at    timestamptz not null default now()
);

-- 유니머니 출고·차감 내역
create table if not exists public.sj_unimoney_rows (
  id        uuid primary key default gen_random_uuid(),
  dept_code text not null references public.sj_departments(code) on delete cascade,
  d         text not null default '',
  item_ko   text not null default '',
  item_en   text not null default '',
  amt       int  not null default 0,
  ok        boolean not null default true,
  created_at timestamptz not null default now()
);
create index if not exists sj_rows_dept on public.sj_unimoney_rows(dept_code);

-- 학위복 수량 (학과 × 종류 × 사이즈)
create table if not exists public.sj_gowns (
  dept_code text not null references public.sj_departments(code) on delete cascade,
  kind      text not null check (kind in ('phd','ms','bs')),
  size      text not null check (size in ('S','M','L','XL')),
  have      int  not null default 0,
  rent      int  not null default 0,
  primary key (dept_code, kind, size)
);

-- 관리자 로그인 토큰
create table if not exists public.sj_admin_sessions (
  token      text primary key,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '12 hours'
);

-- 표를 직접 열지 못하게 막는다(정책을 만들지 않으면 anon 은 전부 거부).
-- 아래 security definer 함수만 표에 접근한다.
alter table public.sj_settings       enable row level security;
alter table public.sj_departments    enable row level security;
alter table public.sj_unimoney_rows  enable row level security;
alter table public.sj_gowns          enable row level security;
alter table public.sj_admin_sessions enable row level security;

-- ------------------------------------------------------------
-- 관리자 비밀번호 설정  ← 여기만 바꿔서 한 번 실행하세요
-- ------------------------------------------------------------
insert into public.sj_settings(key, value)
values ('admin_pw_hash', encode(digest('여기에_관리자_비밀번호', 'sha256'), 'hex'))
on conflict (key) do update set value = excluded.value;

-- ------------------------------------------------------------
-- 학과 한 건을 JSON 으로
-- ------------------------------------------------------------
create or replace function public.sj_dept_json(p_code text)
returns jsonb
language sql
security definer
set search_path = public
as $$
  select jsonb_build_object(
    'code', d.code,
    'pw',   d.pw,
    'name', jsonb_build_object('ko', d.name_ko, 'en', d.name_en),
    'features', jsonb_build_object('unimoney', d.feat_unimoney, 'gown', d.feat_gown),
    'granted', d.granted,
    'rows', coalesce((
      select jsonb_agg(jsonb_build_object(
        'id', r.id, 'd', r.d, 'ko', r.item_ko, 'en', r.item_en, 'amt', r.amt, 'ok', r.ok)
        order by r.d desc, r.created_at desc)
      from public.sj_unimoney_rows r where r.dept_code = d.code), '[]'::jsonb),
    'gowns', (
      select jsonb_agg(jsonb_build_object('kind', k.kind, 'sizes', (
        select coalesce(jsonb_agg(jsonb_build_object('size', s.size, 'have', s.have, 'rent', s.rent)
          order by array_position(array['S','M','L','XL'], s.size)), '[]'::jsonb)
        from public.sj_gowns s where s.dept_code = d.code and s.kind = k.kind))
        order by array_position(array['phd','ms','bs'], k.kind))
      from (values ('phd'),('ms'),('bs')) as k(kind))
  )
  from public.sj_departments d
  where d.code = upper(trim(p_code));
$$;

-- ------------------------------------------------------------
-- 담당자 인증 — 코드 + 비밀번호가 맞을 때만 그 학과 한 건
-- ------------------------------------------------------------
create or replace function public.dept_auth(p_code text, p_pw text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v jsonb;
begin
  perform pg_sleep(0.15);  -- 무작위 대입 지연
  select public.sj_dept_json(d.code) into v
    from public.sj_departments d
   where d.code = upper(trim(p_code)) and d.pw = coalesce(p_pw, '');
  if v is null then
    return jsonb_build_object('ok', false);
  end if;
  return jsonb_build_object('ok', true, 'dept', v);
end;
$$;

-- ------------------------------------------------------------
-- 관리자 로그인 / 토큰 확인
-- ------------------------------------------------------------
create or replace function public.admin_login(p_pw text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v_hash text; v_token text;
begin
  perform pg_sleep(0.2);
  select value into v_hash from public.sj_settings where key = 'admin_pw_hash';
  if v_hash is null or encode(digest(coalesce(p_pw,''), 'sha256'), 'hex') <> v_hash then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  v_token := encode(gen_random_bytes(24), 'hex');
  insert into public.sj_admin_sessions(token) values (v_token);
  delete from public.sj_admin_sessions where expires_at < now();
  return jsonb_build_object('ok', true, 'token', v_token);
end;
$$;

create or replace function public.sj_token_ok(p_token text)
returns boolean
language sql
security definer
set search_path = public
as $$
  select exists (select 1 from public.sj_admin_sessions
                  where token = coalesce(p_token,'') and expires_at > now());
$$;

-- ------------------------------------------------------------
-- 관리자: 목록
-- ------------------------------------------------------------
create or replace function public.admin_list(p_token text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v jsonb;
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  select coalesce(jsonb_agg(public.sj_dept_json(d.code) order by d.name_ko), '[]'::jsonb)
    into v
    from public.sj_departments d;
  return jsonb_build_object('ok', true, 'departments', v);
end;
$$;

-- ------------------------------------------------------------
-- 관리자: 저장(추가·수정) — 학과 + 내역 + 학위복을 한 번에
-- ------------------------------------------------------------
create or replace function public.admin_save(p_token text, p_dept jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_code text := upper(trim(coalesce(p_dept->>'code','')));
  v_feat jsonb := coalesce(p_dept->'features', '{}'::jsonb);
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  if v_code !~ '^[A-Z0-9][A-Z0-9_-]{3,23}$' then
    return jsonb_build_object('ok', false, 'code', 'BAD_CODE');
  end if;

  insert into public.sj_departments(code, pw, name_ko, name_en, feat_unimoney, feat_gown, granted, updated_at)
  values (
    v_code,
    coalesce(p_dept->>'pw',''),
    coalesce(p_dept->'name'->>'ko',''),
    coalesce(p_dept->'name'->>'en',''),
    coalesce((v_feat->>'unimoney')::boolean, true),
    coalesce((v_feat->>'gown')::boolean, true),
    greatest(coalesce((p_dept->>'granted')::int, 0), 0),
    now())
  on conflict (code) do update set
    pw = excluded.pw,
    name_ko = excluded.name_ko,
    name_en = excluded.name_en,
    feat_unimoney = excluded.feat_unimoney,
    feat_gown = excluded.feat_gown,
    granted = excluded.granted,
    updated_at = now();

  delete from public.sj_unimoney_rows where dept_code = v_code;
  insert into public.sj_unimoney_rows(id, dept_code, d, item_ko, item_en, amt, ok)
  select coalesce(nullif(r->>'id','')::uuid, gen_random_uuid()),
         v_code,
         coalesce(r->>'d',''),
         coalesce(r->>'ko', r->>'name', ''),
         coalesce(r->>'en', r->>'ko', ''),
         greatest(coalesce((r->>'amt')::int, 0), 0),
         coalesce((r->>'ok')::boolean, true)
    from jsonb_array_elements(coalesce(p_dept->'rows', '[]'::jsonb)) r;

  insert into public.sj_gowns(dept_code, kind, size, have, rent)
  select v_code, g->>'kind', s->>'size',
         greatest(coalesce((s->>'have')::int, 0), 0),
         greatest(coalesce((s->>'rent')::int, 0), 0)
    from jsonb_array_elements(coalesce(p_dept->'gowns', '[]'::jsonb)) g,
         jsonb_array_elements(coalesce(g->'sizes', '[]'::jsonb)) s
  on conflict (dept_code, kind, size) do update
    set have = excluded.have, rent = excluded.rent;

  return jsonb_build_object('ok', true, 'dept', public.sj_dept_json(v_code));
end;
$$;

-- ------------------------------------------------------------
-- 관리자: 삭제
-- ------------------------------------------------------------
create or replace function public.admin_delete(p_token text, p_code text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  delete from public.sj_departments where code = upper(trim(coalesce(p_code,'')));
  return jsonb_build_object('ok', true);
end;
$$;

-- 브라우저(anon 키)가 함수를 부를 수 있게 허용
grant execute on function
  public.dept_auth(text, text),
  public.admin_login(text),
  public.admin_list(text),
  public.admin_save(text, jsonb),
  public.admin_delete(text, text),
  public.sj_dept_json(text),
  public.sj_token_ok(text)
to anon;
```

### 4-3. 첫 학과 넣기 — 기술창업대학원(학위복만)

관리자 화면에서 직접 만들어도 되고, 아래 SQL을 실행해도 됩니다.

```sql
insert into public.sj_departments(code, pw, name_ko, name_en, feat_unimoney, feat_gown, granted)
values ('GTECH-01', '2024', '기술창업대학원',
        'Graduate School of Technology Entrepreneurship', false, true, 0)
on conflict (code) do update set name_ko = excluded.name_ko, pw = excluded.pw,
  feat_unimoney = excluded.feat_unimoney, feat_gown = excluded.feat_gown;

-- 박사 학위복 예시 수량 (원하는 값으로 바꾸세요)
insert into public.sj_gowns(dept_code, kind, size, have, rent) values
  ('GTECH-01','phd','S', 3, 0), ('GTECH-01','phd','M', 4, 0),
  ('GTECH-01','phd','L', 2, 0), ('GTECH-01','phd','XL', 1, 0),
  ('GTECH-01','ms','S', 0, 0), ('GTECH-01','ms','M', 6, 0),
  ('GTECH-01','ms','L', 0, 0), ('GTECH-01','ms','XL', 0, 0),
  ('GTECH-01','bs','S', 0, 0), ('GTECH-01','bs','M', 0, 0),
  ('GTECH-01','bs','L', 8, 0), ('GTECH-01','bs','XL', 0, 0)
on conflict (dept_code, kind, size) do update set have = excluded.have, rent = excluded.rent;
```

### 4-4. config.js 채우기

```js
API_URL: "https://abcdefghijk.supabase.co/rest/v1",
API_MODE: "supabase",
API_KEY: "eyJhbGciOi...",        // anon public 키 (공개되어도 되는 키)
```

### 4-5. 확인

```bash
# 담당자 인증 (ok:true 와 dept 가 나오면 성공)
curl -s -X POST "https://abcdefghijk.supabase.co/rest/v1/rpc/dept_auth" \
  -H "apikey: <anon키>" -H "Authorization: Bearer <anon키>" \
  -H "Content-Type: application/json" \
  -d '{"p_code":"GTECH-01","p_pw":"2024"}'
```

브라우저에서 `admin.html` → 관리자 비밀번호 → 학과가 보이면 연결 완료입니다.

---

## 5. Google Apps Script로 연결하기 (대안)

구글 계정이 더 편하면 이쪽을 쓰세요. 스프레드시트 하나를 데이터베이스로 씁니다.

### 5-1. 시트 만들기

새 스프레드시트 → 파일 이름 `산지니몰 DB` → 아래 이름으로 **탭 4개**를 만들고 1행에 제목을 넣습니다.

| 탭 | 1행 (A1부터) |
| --- | --- |
| `settings` | `key` · `value` |
| `departments` | `code` · `pw` · `name_ko` · `name_en` · `feat_unimoney` · `feat_gown` · `granted` |
| `unimoney` | `id` · `dept_code` · `d` · `item_ko` · `item_en` · `amt` · `ok` |
| `gowns` | `dept_code` · `kind` · `size` · `have` · `rent` |

`settings` 탭 2행: `admin_pw_hash` | (아래 5-3의 해시 값)
`departments` 2행: `GTECH-01` | `2024` | `기술창업대학원` | `Graduate School of Technology Entrepreneurship` | `FALSE` | `TRUE` | `0`

### 5-2. 코드 넣기

확장 프로그램 → **Apps Script** → `Code.gs` 전체를 아래로 교체합니다.

```javascript
/** 산지니몰 — Google Apps Script 백엔드 (2026-12) */

var SS = SpreadsheetApp.getActiveSpreadsheet();
var TTL_HOURS = 12;

function doPost(e) {
  var out = { ok: false };
  try {
    var body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    var action = body.action;
    if (action === 'dept_auth')      out = deptAuth(body.code, body.pw);
    else if (action === 'admin_login')  out = adminLogin(body.pw);
    else if (action === 'admin_list')   out = adminList(body.token);
    else if (action === 'admin_save')   out = adminSave(body.token, body.dept);
    else if (action === 'admin_delete') out = adminDelete(body.token, body.code);
    else out = { ok: false, code: 'UNKNOWN' };
  } catch (err) {
    out = { ok: false, code: 'ERROR', message: String(err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out))
    .setMimeType(ContentService.MimeType.JSON);
}

/* ---------------------------------------------------------------- 도우미 */
function sheet_(name) { return SS.getSheetByName(name); }

function rows_(name) {
  var sh = sheet_(name);
  var values = sh.getDataRange().getValues();
  if (values.length < 2) return [];
  var head = values.shift();
  return values.filter(function (r) { return String(r[0]).length; }).map(function (r) {
    var o = {};
    head.forEach(function (h, i) { o[String(h)] = r[i]; });
    return o;
  });
}

function norm_(v) {
  if (v === true || v === 'TRUE' || v === 'true') return true;
  if (v === false || v === 'FALSE' || v === 'false') return false;
  return Boolean(v);
}

function sha_(s) {
  var raw = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(s), Utilities.Charset.UTF_8);
  return raw.map(function (b) { return ('0' + (b & 0xff).toString(16)).slice(-2); }).join('');
}

function deptJson_(code) {
  var c = String(code).trim().toUpperCase();
  var d = rows_('departments').filter(function (x) { return String(x.code).toUpperCase() === c; })[0];
  if (!d) return null;
  var rows = rows_('unimoney').filter(function (r) { return String(r.dept_code).toUpperCase() === c; })
    .map(function (r) {
      return { id: String(r.id), d: String(r.d), ko: String(r.item_ko),
               en: String(r.item_en || r.item_ko), amt: Number(r.amt) || 0, ok: norm_(r.ok) };
    });
  var gowns = ['phd', 'ms', 'bs'].map(function (k) {
    var sizes = ['S', 'M', 'L', 'XL'].map(function (s) {
      var g = rows_('gowns').filter(function (x) {
        return String(x.dept_code).toUpperCase() === c && String(x.kind) === k && String(x.size) === s;
      })[0];
      return { size: s, have: g ? Number(g.have) || 0 : 0, rent: g ? Number(g.rent) || 0 : 0 };
    });
    return { kind: k, sizes: sizes };
  });
  return {
    code: c, pw: String(d.pw || ''),
    name: { ko: String(d.name_ko || ''), en: String(d.name_en || '') },
    features: { unimoney: norm_(d.feat_unimoney), gown: norm_(d.feat_gown) },
    granted: Number(d.granted) || 0, rows: rows, gowns: gowns
  };
}

/* ---------------------------------------------------------------- 인증 */
function deptAuth(code, pw) {
  Utilities.sleep(150);
  var d = deptJson_(code);
  if (!d || String(d.pw) !== String(pw == null ? '' : pw)) return { ok: false };
  return { ok: true, dept: d };
}

function tokenOk_(token) {
  var p = PropertiesService.getScriptProperties();
  var saved = p.getProperty('admin_token');
  var until = Number(p.getProperty('admin_token_until') || 0);
  return !!token && token === saved && Date.now() < until;
}

function adminLogin(pw) {
  Utilities.sleep(200);
  var hash = PropertiesService.getScriptProperties().getProperty('admin_pw_hash');
  if (!hash || sha_(pw == null ? '' : pw) !== hash) return { ok: false, code: 'AUTH' };
  var token = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '');
  var p = PropertiesService.getScriptProperties();
  p.setProperty('admin_token', token);
  p.setProperty('admin_token_until', String(Date.now() + TTL_HOURS * 3600 * 1000));
  return { ok: true, token: token };
}

function adminList(token) {
  if (!tokenOk_(token)) return { ok: false, code: 'AUTH' };
  var codes = rows_('departments').map(function (d) { return String(d.code).toUpperCase(); });
  return { ok: true, departments: codes.map(deptJson_).filter(Boolean) };
}

function adminSave(token, dept) {
  if (!tokenOk_(token)) return { ok: false, code: 'AUTH' };
  var lock = LockService.getScriptLock();
  lock.waitLock(15000);
  try {
    var code = String(dept.code || '').trim().toUpperCase();
    if (!/^[A-Z0-9][A-Z0-9_-]{3,23}$/.test(code)) return { ok: false, code: 'BAD_CODE' };
    var f = dept.features || {};
    var name = dept.name || {};

    /* 학과 행: 있으면 고치고, 없으면 추가 */
    var sh = sheet_('departments');
    var values = sh.getDataRange().getValues();
    var target = -1;
    for (var i = 1; i < values.length; i++) {
      if (String(values[i][0]).toUpperCase() === code) { target = i + 1; break; }
    }
    var row = [code, String(dept.pw || ''), String(name.ko || ''), String(name.en || ''),
               f.unimoney ? 'TRUE' : 'FALSE', f.gown ? 'TRUE' : 'FALSE',
               Number(dept.granted) || 0];
    if (target > 0) sh.getRange(target, 1, 1, row.length).setValues([row]);
    else sh.appendRow(row);

    /* 내역·학위복: 이 학과 것만 지우고 다시 넣는다 */
    replaceRows_('unimoney', code, (dept.rows || []).map(function (r) {
      return [String(r.id || Utilities.getUuid()), code, String(r.d || ''),
              String(r.ko || ''), String(r.en || ''), Number(r.amt) || 0, r.ok === false ? 'FALSE' : 'TRUE'];
    }));
    var gownRows = [];
    (dept.gowns || []).forEach(function (g) {
      (g.sizes || []).forEach(function (s) {
        gownRows.push([code, String(g.kind), String(s.size), Number(s.have) || 0, Number(s.rent) || 0]);
      });
    });
    replaceRows_('gowns', code, gownRows);

    return { ok: true, dept: deptJson_(code) };
  } finally {
    lock.releaseLock();
  }
}

function replaceRows_(sheetName, code, newRows) {
  var sh = sheet_(sheetName);
  var values = sh.getDataRange().getValues();
  for (var i = values.length - 1; i >= 1; i--) {
    if (String(values[i][1]).toUpperCase() === code) sh.deleteRow(i + 1);
  }
  if (newRows.length) {
    sh.getRange(sh.getLastRow() + 1, 1, newRows.length, newRows[0].length).setValues(newRows);
  }
}

function adminDelete(token, code) {
  if (!tokenOk_(token)) return { ok: false, code: 'AUTH' };
  var c = String(code || '').trim().toUpperCase();
  replaceRows_('unimoney', c, []);
  replaceRows_('gowns', c, []);
  var sh = sheet_('departments');
  var values = sh.getDataRange().getValues();
  for (var i = values.length - 1; i >= 1; i--) {
    if (String(values[i][0]).toUpperCase() === c) sh.deleteRow(i + 1);
  }
  return { ok: true };
}
```

### 5-3. 관리자 비밀번호 해시 넣기

Apps Script 편집기에서 **한 번만** 실행:

1. `Code.gs` 맨 아래에 임시 함수를 붙입니다.
   ```javascript
   function setAdminPassword() {
     PropertiesService.getScriptProperties()
       .setProperty('admin_pw_hash', sha_('여기에_관리자_비밀번호'));
   }
   ```
2. 저장 → 함수 선택 `setAdminPassword` → **실행** → 권한 승인
3. 실행 로그가 끝나면 그 임시 함수는 지워도 됩니다. (또는 `settings` 시트 2행에 같은 값을 넣어 두세요 — 코드는 Properties를 먼저 봅니다.)

### 5-4. 웹앱으로 배포

1. 오른쪽 위 **배포 → 새 배포 → 웹 앱**
2. 설명 `산지니몰 API`, 실행 계정 **나**, 액세스 **모든 사용자**
3. **배포** → 나오는 `https://script.google.com/macros/s/…/exec` 주소를 복사

### 5-5. config.js

```js
API_URL: "https://script.google.com/macros/s/AKfy…/exec",
API_MODE: "apps-script",
API_KEY: "",
```

> Apps Script는 사전요청(CORS preflight)을 지원하지 않아서 `store.js`가 `text/plain` 으로 보냅니다.
> 그래도 안 되면 Supabase 쪽을 권합니다(둘 다 같은 화면 코드를 씁니다).

---

## 6. 실제 운영 순서 (기술창업대학원 예시)

1. **서버 연결** (4번 또는 5번) — `config.js` 세 줄
2. `admin.html` → 관리자 비밀번호 → **+ 학과 추가**
3. 학과명 `기술창업대학원`, 코드 `GTECH-01`, 비밀번호 정하기
4. 권한 **학위복만 관리** 선택 (유니머니 영역이 사라지는 것을 확인)
5. 박사·석사·학사 × S·M·L·XL **보유 수량**만 입력 (대여 중 칸은 없습니다 — 저장할 때 `rent: 0` 으로 보냅니다)
6. **저장** → 상단 `담당자에게 보낼 안내` 에서 **안내 문구 전체 복사**
7. 담당자에게 문자·카톡으로 붙여 넣어 전달
   ```
   [유니브굿즈 산지니몰] 학과 담당자 인증 정보
   · 학과: 기술창업대학원
   · 학과 코드: GTECH-01
   · 비밀번호: 2024
   https://sanjinimall.com/#unimoney 에서 …
   ```
8. 담당자가 `/#unimoney` 에서 코드·비밀번호를 넣으면 **학위복 보유현황(사이즈·보유·상태)만** 보입니다.
9. 학위복이 나가고 돌아올 때마다 관리자 화면에서 **보유 수량**을 고치고 저장합니다.
   보유가 0인 사이즈는 담당자 화면에 **대여불가**, 1벌 이상이면 **대여 가능**으로 나옵니다.
10. 학기·행사가 끝나면 **JSON 백업**으로 그 시점 자료를 남겨 둡니다.

**유니머니(선결제) 학과**는 3번에서 권한을 `유니머니만` 또는 `모두`로 두고,
`부여 한도`를 입력한 뒤 출고 때마다 `+ 내역 추가`(일자·품목·차감)로 한 줄씩 쌓습니다.
잔여는 자동 계산되고, 담당자 화면에서는 `확인 완료 / 확인 대기` 로 보입니다.

---

## 7. 보안 · 주의

- **관리자 비밀번호**
  - 시연 모드: `config.js` 의 `ADMIN_PASSWORD` (파일을 보면 알 수 있음 — 시연 전용)
  - 서버 모드: Supabase는 `sj_settings.admin_pw_hash`(SHA-256), Apps Script는 스크립트 속성. **화면 코드에는 남지 않습니다.**
  - 비밀번호를 바꾸려면 SQL/스크립트의 해시 값만 새로 넣으면 됩니다. 기존에 로그인해 둔 화면은 12시간 뒤 만료됩니다.
- **학과 비밀번호**는 담당자에게 다시 알려 줄 수 있도록 서버에 그대로 보관합니다(관리자만 조회 가능).
  담당자가 바뀌면 `새로 발급` 으로 바꾸고 새 값을 전달하세요.
- **anon 키**는 공개되어도 되는 키입니다. 실제 보호는 RLS(표 직접 접근 차단)와 함수가 합니다.
  **service_role 키는 절대 `config.js` 에 넣지 마세요.**
- `admin.html` 은 `noindex` + `robots.txt` 차단이지만 **주소를 아는 사람은 열 수 있습니다.** 잠금은 비밀번호가 합니다.
- GitHub Pages는 공개 저장소 내용이 모두 공개됩니다. **실제 학과 자료는 저장소 파일에 넣지 마세요** — 자료는 서버에만 있습니다.
- 백업 JSON에는 학과 비밀번호가 들어 있습니다. 카톡·메일로 아무에게나 보내지 말고 대표님만 보관하세요.

---

## 8. 문제가 생기면

| 증상 | 원인 / 해결 |
| --- | --- |
| 관리자 화면이 안 열린다 | 주소가 `…/admin.html` 인지 확인. `index.html` 이 아닙니다. |
| "비밀번호가 맞지 않습니다" | 시연 모드는 `config.js` 의 값, 서버 모드는 서버에 넣은 해시와 비교됩니다. |
| 담당자 화면에 학과가 안 열린다 | ① 코드 대소문자(자동 대문자) ② 서버 모드에서 저장했는지 ③ `API_URL` 오타 |
| 값이 저장되지 않는다 | 서버 모드에서 401 → 관리자 인증 만료. **잠그기 → 다시 열기** |
| 담당자 화면이 예전 값을 보인다 | `index.html` 의 `app.js?v=` 숫자를 올려 캐시를 갱신 |
| Supabase에서 404 | `API_URL` 끝이 `/rest/v1` 인지, 함수 이름(`dept_auth` 등)이 그대로인지 |
| CORS 오류 | Supabase는 기본 허용. Apps Script면 배포 액세스가 **모든 사용자**인지 확인 |

---

## 9. 상담 문의 (2026-12-14 추가)

사이트의 **상담 · 문의** 폼은 이제 이메일(formsubmit)뿐 아니라 **Supabase 표에 먼저 저장**됩니다.
관리자 화면 위쪽의 **`📩 문의 내역`** 탭에서 접수된 문의를 보고, 확인 완료 표시나 삭제를 할 수 있습니다.

| 동작 | 화면 | Supabase RPC | 응답 |
| --- | --- | --- | --- |
| 문의 접수 (누구나) | `index.html` 상담 · 문의 폼 | `submit_inquiry` `{p_data}` | `{ok, id}` |
| 문의 목록 (관리자) | `admin.html` → `📩 문의 내역` | `admin_inquiries` `{p_token}` | `{ok, inquiries[…]}` |
| 확인 완료/대기/삭제 | 각 문의 카드의 버튼 | `admin_inquiry_status` `{p_token, p_id, p_status}` | `{ok}` |

- `p_status` 값은 `'new'`(확인 대기) · `'done'`(확인 완료) · `'delete'`(삭제) 세 가지입니다.
- 접수 성공은 **표에 저장됐을 때**만 성공으로 안내합니다(`문의가 정상 접수되었습니다. 확인 후 빠르게 연락드리겠습니다.`).
- 이메일 사본(formsubmit → univgoods@naver.com)은 저장 성공 뒤 **숨은 iframe POST로 조용히** 나가며, 그 요청이 실패해도 접수 결과에는 영향을 주지 않습니다.
  · FormSubmit이 활성화 전이거나 외부 페이지 호출을 막으면(CORS·X-Frame-Options) 메일은 오지 않을 수 있습니다. 그때도 접수 내용은 `sj_inquiries`에 남아 **`📩 문의 내역` 탭**에서 볼 수 있습니다.
- 잠금 전에는 문의 내역이 화면에도 DOM에도 없습니다. **잠그기**를 누르면 문의 목록도 함께 지워집니다.
- 새 문의가 있으면 상단 `📩 문의 내역` 옆에 **미확인 건수**가 표시됩니다.
- 표를 직접 열 수는 없고(RLS), 위 세 함수만 표에 접근합니다.

실서버에 이미 적용된 SQL (새로 구축할 때만 실행):

```sql
create table if not exists public.sj_inquiries (
  id         uuid primary key default gen_random_uuid(),
  kind       text not null default '',
  org        text not null default '',
  name       text not null default '',
  phone      text not null default '',
  email      text not null default '',
  items      text not null default '',
  due        text not null default '',
  size       text not null default '',
  memo       text not null default '',
  status     text not null default 'new',
  created_at timestamptz not null default now()
);
alter table public.sj_inquiries enable row level security;

create or replace function public.submit_inquiry(p_data jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_id uuid;
begin
  if trim(coalesce(p_data->>'name','')) = '' or trim(coalesce(p_data->phone','')) = '' then
    return jsonb_build_object('ok', false, 'code', 'REQUIRED');
  end if;
  insert into public.sj_inquiries(kind, org, name, phone, email, items, due, size, memo)
  values (coalesce(p_data->>'kind',''), coalesce(p_data->>'org',''), coalesce(p_data->>'name',''),
          coalesce(p_data->>'phone',''), coalesce(p_data->>'email',''), coalesce(p_data->>'items',''),
          coalesce(p_data->>'due',''), coalesce(p_data->>'size',''), coalesce(p_data->>'memo',''))
  returning id into v_id;
  return jsonb_build_object('ok', true, 'id', v_id);
end; $$;

create or replace function public.admin_inquiries(p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare v jsonb;
begin
  if not public.sj_token_ok(p_token) then return jsonb_build_object('ok', false, 'code', 'AUTH'); end if;
  select coalesce(jsonb_agg(jsonb_build_object(
    'id', i.id, 'kind', i.kind, 'org', i.org, 'name', i.name, 'phone', i.phone, 'email', i.email,
    'items', i.items, 'due', i.due, 'size', i.size, 'memo', i.memo,
    'status', i.status, 'created_at', i.created_at) order by i.created_at desc), '[]'::jsonb)
  into v from public.sj_inquiries i;
  return jsonb_build_object('ok', true, 'inquiries', v);
end; $$;

create or replace function public.admin_inquiry_status(p_token text, p_id uuid, p_status text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not public.sj_token_ok(p_token) then return jsonb_build_object('ok', false, 'code', 'AUTH'); end if;
  if p_status = 'delete' then
    delete from public.sj_inquiries where id = p_id;
  else
    update public.sj_inquiries set status = coalesce(nullif(trim(p_status),''), 'done') where id = p_id;
  end if;
  return jsonb_build_object('ok', true);
end; $$;

grant execute on function public.submit_inquiry(jsonb), public.admin_inquiries(text),
  public.admin_inquiry_status(text, uuid, text) to anon;
```

---

## 10. 자동 검증

```bash
# 정적 서버 + 모의 API를 스스로 띄우고 관리자 화면 전체를 확인합니다
LD_LIBRARY_PATH=/workspace/tools-libs python3 tools/verify_admin.py
```

확인 항목: 잠금 전 자료 비노출, 비밀번호 오류/성공, 유니머니·학위복 계산, 저장 지속,
권한별 영역 분리, 담당자 화면 반영, 서버 모드(fetch) 동작, 모바일 가로 스크롤 없음.
스크린샷은 `verify-admin-*.png` 로 저장됩니다.

---

## 11. 학과별 납품 자료 (2026-12-17 추가)

관리자가 학과별 **납품 사진·납품서·영상**을 올리고, 그 학과 담당자가 학과 코드·비밀번호로 들어왔을 때만
**올린 날부터 7일** 동안 봅니다. 기간이 지나면 담당자 화면에서는 자동으로 사라지고 관리자 화면에만 남아
연장·미리보기·삭제할 수 있습니다.

### 11-1. 서버 자원

적용한 SQL 원문: [`docs/sql/deliveries_setup.sql`](sql/deliveries_setup.sql) (Supabase SQL Editor 에서 한 번 실행)

| 자원 | 이름 | 설명 |
| --- | --- | --- |
| 표 | `public.sj_deliveries` | 납품 자료 한 건(학과 코드 · 제목 · 메모 · 주문일 · 공개 기간) |
| 표 | `public.sj_delivery_files` | 그 건의 파일(photo·note·video / 저장 경로·원본 이름·크기) |
| 표 | `public.sj_upload_tickets` | 업로드 허가증(30분) |
| 표 | `public.sj_admin_views` | 기간 지난 자료의 관리자 열람 허가(10분) |
| 버킷 | `sj-deliveries` | **비공개** · 파일 하나 100MB |

### 11-2. API (RPC)

```
POST {API_URL}/rpc/<함수>   + apikey 헤더
```

| 함수 | 인자 | 돌려주는 값 |
| --- | --- | --- |
| `admin_delivery_list` | token | `{ok, deliveries[]}` 관리자 — 기간 지난 것 포함 |
| `admin_delivery_save` | token, delivery | `{ok, delivery}` 새로 만들기(`dept_code,title,memo,order_date,visible_days`) / 고치기(`id,...`), `files` 를 주면 파일 목록을 통째로 교체 |
| `admin_delivery_delete` | token, id | `{ok}` |
| `admin_delivery_extend` | token, id, days | `{ok, delivery}` 지났으면 지금부터 N일, 남았으면 그 뒤로 N일 추가 |
| `admin_delivery_hide` | token, id | `{ok, delivery}` **송출 중지** — `visible_until` 을 1초 전으로 당겨 바로 비공개(파일은 그대로, `기간 연장`으로 복구) |
| `admin_delivery_preview` | token, id | `{ok, delivery}` 그 파일들에 10분 열람 허가 |
| `admin_upload_ticket` | token, path | `{ok}` 이 경로에 30분간 업로드 허가 (없으면 RLS 로 403) |
| `dept_deliveries` | code, pw | `{ok, deliveries[]}` 담당자 — 공개 기간이 남은 것만, 비밀번호가 틀리면 `{ok:false}` |

### 11-3. 파일 올리기·읽기

```js
// 올리기 (허가증 → 업로드)
POST {HOST}/storage/v1/object/sj-deliveries/{path}     // body = 파일(Blob)
// 읽기 (서명 주소, 1시간)
POST {HOST}/storage/v1/object/sign/sj-deliveries/{path} // body {"expiresIn":3600}
```

* `path` 규칙: `{학과코드}/{납품자료 id}/{랜덤}.{확장자}` — 영문·숫자만. 원본 파일명은 `orig_name` 에만 담습니다.
* 서명 주소는 **공개 기간 중이거나 관리자 미리보기 중일 때만** 발급됩니다.
* 화면 쪽 구현은 `assets/js/store.js` 의 `deptDeliveries` · `adminDelivery*` · `uploadDeliveryFile` · `deliverySignedUrl` 입니다.

### 11-4. 화면

* 관리자 `admin.html` → `📦 납품 자료` 탭: 목록(공개 중 / 기간 만료 · D-n 표시) · `+ 납품 자료 추가` · `수정` · `송출 중지`(공개 중일 때만) · `기간 연장 +7일` · `관리자 미리보기` · `삭제`
  * `송출 중지`는 확인 한 번 뒤 `admin_delivery_hide` 로 바로 비공개로 돌립니다. 파일은 남으므로 `기간 연장 +7일` 로 다시 송출합니다.
  * `수정`은 추가 폼을 수정 모드로 열어 `id` + `dept_code,title,memo,order_date` 만 보냅니다(`visible_days` 는 무시됨). 파일을 더할 때는 기존 파일 목록 뒤에 새 파일을 붙여 `files` 로 한 번에 보냅니다.
* 담당자 `index.html` → `#unimoney` 인증 후 `📦 납품 자료` 블록: 사진 그리드 · 영상 재생 · 납품서 링크, `새로고침` 때 함께 갱신
  * 블록 위에 **도용 금지 안내** 문구, 사진·영상 위에 **학과 코드 워터마크**를 옅게 올립니다.
  * 사진·영상 영역은 우클릭·`dragstart`·길게 눌러 저장을 막고(`user-select:none`, `-webkit-touch-callout:none`, 이미지 `pointer-events:none`), 영상은 `controlsList="nodownload" disablePictureInPicture` 입니다. **납품서 링크는 막지 않습니다.**

### 11-5. 주의

* 서명 주소는 1시간이면 만료됩니다 — 화면에서 안내하고 `새로고침`으로 다시 받습니다.
* 워터마크·우클릭 차단은 브라우저 화면에서의 억제입니다(서명 주소·화면 캡처까지 막지는 못합니다). 담당자에게는 확인용이라는 안내로 머물게 하는 장치입니다.
* 납품 자료를 지워도 Storage 안의 파일은 남습니다(표만 지웁니다).
* 삭제·연장은 되돌릴 수 없습니다.
