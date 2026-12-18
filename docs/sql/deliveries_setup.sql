-- ============================================================
-- 산지니몰 · 학과별 납품 자료 (사진·납품서·영상 / 7일 공개)
-- 2026-12-17
-- ============================================================

create table if not exists public.sj_deliveries (
  id uuid primary key default gen_random_uuid(),
  dept_code text not null references public.sj_departments(code) on delete cascade,
  title text not null default '',
  memo text not null default '',
  order_date text not null default '',
  created_at timestamptz not null default now(),
  visible_from timestamptz not null default now(),
  visible_until timestamptz not null default now() + interval '7 days',
  updated_at timestamptz not null default now()
);
create index if not exists sj_deliveries_dept on public.sj_deliveries(dept_code);

create table if not exists public.sj_delivery_files (
  id uuid primary key default gen_random_uuid(),
  delivery_id uuid not null references public.sj_deliveries(id) on delete cascade,
  kind text not null default 'photo' check (kind in ('photo','note','video')),
  storage_path text not null unique,
  orig_name text not null default '',
  mime text not null default '',
  size bigint not null default 0,
  sort int not null default 0,
  created_at timestamptz not null default now()
);
create index if not exists sj_delivery_files_del on public.sj_delivery_files(delivery_id);

create table if not exists public.sj_upload_tickets (
  path text primary key,
  expires_at timestamptz not null
);

create table if not exists public.sj_admin_views (
  path text primary key,
  expires_at timestamptz not null
);

alter table public.sj_deliveries enable row level security;
alter table public.sj_delivery_files enable row level security;
alter table public.sj_upload_tickets enable row level security;
alter table public.sj_admin_views enable row level security;

-- 납품 자료 한 건을 JSON으로
create or replace function public.sj_delivery_json(p_id uuid)
returns jsonb
language sql
security definer
set search_path = public
as $$
  select jsonb_build_object(
    'id', d.id,
    'dept_code', d.dept_code,
    'title', d.title,
    'memo', d.memo,
    'order_date', d.order_date,
    'created_at', d.created_at,
    'visible_from', d.visible_from,
    'visible_until', d.visible_until,
    'expired', (d.visible_until <= now()),
    'files', coalesce((
      select jsonb_agg(jsonb_build_object(
        'id', f.id,
        'kind', f.kind,
        'storage_path', f.storage_path,
        'orig_name', f.orig_name,
        'mime', f.mime,
        'size', f.size,
        'sort', f.sort
      ) order by f.sort, f.created_at)
      from public.sj_delivery_files f
      where f.delivery_id = d.id), '[]'::jsonb)
  )
  from public.sj_deliveries d
  where d.id = p_id;
$$;

-- 관리자: 전체 납품 자료 목록 (기간 지난 것 포함)
create or replace function public.admin_delivery_list(p_token text)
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
  select coalesce(jsonb_agg(public.sj_delivery_json(d.id) order by d.created_at desc), '[]'::jsonb)
    into v
    from public.sj_deliveries d;
  return jsonb_build_object('ok', true, 'deliveries', v);
end;
$$;

-- 관리자: 납품 자료 저장 (새로 만들기 / 고치기). 'files' 배열이 있으면 파일 목록을 통째로 교체
create or replace function public.admin_delivery_save(p_token text, p_delivery jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_id uuid := nullif(coalesce(p_delivery->>'id',''), '')::uuid;
  v_dept text := upper(trim(coalesce(p_delivery->>'dept_code','')));
  v_days int := greatest(least(coalesce((p_delivery->>'visible_days')::int, 7), 365), 1);
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;

  if v_id is null then
    if v_dept = '' then
      return jsonb_build_object('ok', false, 'code', 'BAD_DEPT');
    end if;
    insert into public.sj_deliveries(dept_code, title, memo, order_date, visible_from, visible_until)
    values (v_dept, coalesce(p_delivery->>'title',''), coalesce(p_delivery->>'memo',''),
            coalesce(p_delivery->>'order_date',''), now(), now() + (v_days || ' days')::interval)
    returning id into v_id;
  else
    update public.sj_deliveries set
      dept_code = case when v_dept <> '' then v_dept else dept_code end,
      title = coalesce(p_delivery->>'title', title),
      memo = coalesce(p_delivery->>'memo', memo),
      order_date = coalesce(p_delivery->>'order_date', order_date),
      updated_at = now()
    where id = v_id;
    if not found then
      return jsonb_build_object('ok', false, 'code', 'NOT_FOUND');
    end if;
  end if;

  if p_delivery ? 'files' then
    delete from public.sj_delivery_files where delivery_id = v_id;
    insert into public.sj_delivery_files(delivery_id, kind, storage_path, orig_name, mime, size, sort)
    select v_id,
           case when f->>'kind' in ('photo','note','video') then f->>'kind' else 'photo' end,
           f->>'storage_path',
           coalesce(f->>'orig_name',''),
           coalesce(f->>'mime',''),
           greatest(coalesce((f->>'size')::bigint, 0), 0),
           coalesce((f->>'sort')::int, 0)
      from jsonb_array_elements(coalesce(p_delivery->'files', '[]'::jsonb)) f
     where coalesce(f->>'storage_path','') <> '';
  end if;

  return jsonb_build_object('ok', true, 'delivery', public.sj_delivery_json(v_id));
end;
$$;

-- 관리자: 납품 자료 삭제
create or replace function public.admin_delivery_delete(p_token text, p_id text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  delete from public.sj_deliveries where id = nullif(coalesce(p_id,''),'')::uuid;
  return jsonb_build_object('ok', true);
end;
$$;

-- 관리자: 공개 기간 연장 (이미 지났으면 지금부터 N일)
create or replace function public.admin_delivery_extend(p_token text, p_id text, p_days int default 7)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v uuid := nullif(coalesce(p_id,''),'')::uuid;
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  update public.sj_deliveries
     set visible_until = greatest(now(), visible_until)
                        + (greatest(least(coalesce(p_days, 7), 365), 1) || ' days')::interval,
         updated_at = now()
   where id = v;
  if not found then
    return jsonb_build_object('ok', false, 'code', 'NOT_FOUND');
  end if;
  return jsonb_build_object('ok', true, 'delivery', public.sj_delivery_json(v));
end;
$$;

-- 관리자: 송출 중지 (지금 바로 비공개 — visible_until 을 1초 전으로 당깁니다).
--   파일은 그대로 두고 기간만 끝내므로, '기간 연장'으로 언제든 다시 송출할 수 있습니다.
create or replace function public.admin_delivery_hide(p_token text, p_id text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v uuid := nullif(coalesce(p_id,''),'')::uuid;
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  update public.sj_deliveries
     set visible_until = now() - interval '1 second',
         updated_at = now()
   where id = v;
  if not found then
    return jsonb_build_object('ok', false, 'code', 'NOT_FOUND');
  end if;
  return jsonb_build_object('ok', true, 'delivery', public.sj_delivery_json(v));
end;
$$;

-- 관리자: 업로드 허가증 (30분 동안 그 경로로 Storage에 올릴 수 있음)
create or replace function public.admin_upload_ticket(p_token text, p_path text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v text := trim(coalesce(p_path,''));
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  if v = '' or length(v) > 300 then
    return jsonb_build_object('ok', false, 'code', 'BAD_PATH');
  end if;
  insert into public.sj_upload_tickets(path, expires_at) values (v, now() + interval '30 minutes')
  on conflict (path) do update set expires_at = excluded.expires_at;
  return jsonb_build_object('ok', true);
end;
$$;

create or replace function public.sj_upload_ok(p_name text)
returns boolean
language sql
security definer
set search_path = public
as $$
  select exists (select 1 from public.sj_upload_tickets t where t.path = p_name and t.expires_at > now());
$$;

-- 관리자: 기간 지난 자료 미리보기 (10분짜리 임시 열람 허가)
create or replace function public.admin_delivery_preview(p_token text, p_id text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v uuid := nullif(coalesce(p_id,''),'')::uuid;
begin
  if not public.sj_token_ok(p_token) then
    return jsonb_build_object('ok', false, 'code', 'AUTH');
  end if;
  insert into public.sj_admin_views(path, expires_at)
    select f.storage_path, now() + interval '10 minutes'
      from public.sj_delivery_files f
     where f.delivery_id = v
  on conflict (path) do update set expires_at = excluded.expires_at;
  return jsonb_build_object('ok', true, 'delivery', public.sj_delivery_json(v));
end;
$$;

create or replace function public.sj_admin_view_ok(p_name text)
returns boolean
language sql
security definer
set search_path = public
as $$
  select exists (select 1 from public.sj_admin_views t where t.path = p_name and t.expires_at > now());
$$;

-- 담당자: 학과 코드·비번이 맞을 때만, 공개 기간이 남은 납품 자료만
create or replace function public.dept_deliveries(p_code text, p_pw text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare v_code text := upper(trim(coalesce(p_code,'')));
        v jsonb;
begin
  perform pg_sleep(0.15);
  if not exists (select 1 from public.sj_departments d where d.code = v_code and d.pw = coalesce(p_pw,'')) then
    return jsonb_build_object('ok', false);
  end if;
  select coalesce(jsonb_agg(public.sj_delivery_json(d.id) order by d.created_at desc), '[]'::jsonb)
    into v
    from public.sj_deliveries d
   where d.dept_code = v_code
     and d.visible_from <= now()
     and d.visible_until > now();
  return jsonb_build_object('ok', true, 'deliveries', v);
end;
$$;

-- Storage 읽기 정책에 쓰는 함수: 공개 기간 중이거나 관리자 미리보기 중일 때만 true
create or replace function public.sj_delivery_file_visible(p_name text)
returns boolean
language sql
security definer
set search_path = public
as $$
  select exists (
    select 1
      from public.sj_delivery_files f
      join public.sj_deliveries d on d.id = f.delivery_id
     where f.storage_path = p_name
       and d.visible_from <= now()
       and d.visible_until > now());
$$;

-- 비공개 버킷
insert into storage.buckets (id, name, public, file_size_limit)
values ('sj-deliveries', 'sj-deliveries', false, 104857600)
on conflict (id) do update set public = false, file_size_limit = 104857600;

-- Storage 정책
drop policy if exists "sj_deliveries_public_read" on storage.objects;
create policy "sj_deliveries_public_read" on storage.objects
  for select to anon
  using (bucket_id = 'sj-deliveries' and (public.sj_delivery_file_visible(name) or public.sj_admin_view_ok(name)));

drop policy if exists "sj_deliveries_admin_insert" on storage.objects;
create policy "sj_deliveries_admin_insert" on storage.objects
  for insert to anon
  with check (bucket_id = 'sj-deliveries' and public.sj_upload_ok(name));

grant execute on function
  public.sj_delivery_json(uuid),
  public.admin_delivery_list(text),
  public.admin_delivery_save(text, jsonb),
  public.admin_delivery_delete(text, text),
  public.admin_delivery_extend(text, text, int),
  public.admin_delivery_hide(text, text),
  public.admin_upload_ticket(text, text),
  public.admin_delivery_preview(text, text),
  public.dept_deliveries(text, text),
  public.sj_upload_ok(text),
  public.sj_admin_view_ok(text),
  public.sj_delivery_file_visible(text)
to anon;

select 'sj_deliveries_setup_ok' as result;
