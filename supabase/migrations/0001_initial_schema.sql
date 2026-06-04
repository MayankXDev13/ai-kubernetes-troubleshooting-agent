create extension if not exists pgcrypto;

create table if not exists public.investigations (
    id uuid primary key default gen_random_uuid (),
    user_id uuid not null references auth.users (id) on delete cascade,
    namespace text,
    status text not null default 'running' check (
        status in (
            'running',
            'completed',
            'failed'
        )
    ),
    root_cause text,
    explanation text,
    suggested_fix text,
    kubectl_command text,
    confidence numeric,
    created_at timestamptz not null default now()
);

create table if not exists public.investigation_events (
    id uuid primary key default gen_random_uuid (),
    investigation_id uuid not null references public.investigations (id) on delete cascade,
    step text not null,
    status text not null,
    created_at timestamptz not null default now()
);

alter table public.investigations enable row level security;

alter table public.investigation_events enable row level security;

do $$
begin
  if not exists (
    select 1 from pg_policies where schemaname = 'public' and tablename = 'investigations' and policyname = 'investigations_select_own'
  ) then
    create policy investigations_select_own on public.investigations
      for select using (auth.uid() = user_id);
  end if;

  if not exists (
    select 1 from pg_policies where schemaname = 'public' and tablename = 'investigations' and policyname = 'investigations_insert_own'
  ) then
    create policy investigations_insert_own on public.investigations
      for insert with check (auth.uid() = user_id);
  end if;

  if not exists (
    select 1 from pg_policies where schemaname = 'public' and tablename = 'investigations' and policyname = 'investigations_update_own'
  ) then
    create policy investigations_update_own on public.investigations
      for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
  end if;

  if not exists (
    select 1 from pg_policies where schemaname = 'public' and tablename = 'investigation_events' and policyname = 'investigation_events_select_own'
  ) then
    create policy investigation_events_select_own on public.investigation_events
      for select using (
        exists (
          select 1 from public.investigations
          where investigations.id = investigation_events.investigation_id
            and investigations.user_id = auth.uid()
        )
      );
  end if;

  if not exists (
    select 1 from pg_policies where schemaname = 'public' and tablename = 'investigation_events' and policyname = 'investigation_events_insert_own'
  ) then
    create policy investigation_events_insert_own on public.investigation_events
      for insert with check (
        exists (
          select 1 from public.investigations
          where investigations.id = investigation_events.investigation_id
            and investigations.user_id = auth.uid()
        )
      );
  end if;
end $$;

create index if not exists investigations_user_created_at_idx on public.investigations (user_id, created_at desc);

create index if not exists investigation_events_investigation_created_at_idx on public.investigation_events (
    investigation_id,
    created_at asc
);