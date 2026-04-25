-- DealRadar AI initial MVP schema for Supabase Postgres.
-- Apply this file in order when a database connection is configured.

create extension if not exists pgcrypto;

create or replace function set_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  email text unique,
  telegram_chat_id text unique,
  display_name text not null default 'Default User',
  timezone text not null default 'America/New_York',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint users_contact_required check (
    email is not null or telegram_chat_id is not null
  )
);

create trigger users_set_updated_at
before update on users
for each row execute function set_updated_at();

create table if not exists watchlist (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  name text not null,
  raw_query text not null,
  search_query text not null,
  max_price numeric(12, 2) not null,
  currency char(3) not null default 'USD',
  desired_condition text,
  min_seller_feedback_percent numeric(5, 2) not null default 98.00,
  min_seller_feedback_count integer not null default 100,
  is_active boolean not null default true,
  last_checked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint watchlist_name_not_blank check (length(trim(name)) > 0),
  constraint watchlist_raw_query_not_blank check (length(trim(raw_query)) > 0),
  constraint watchlist_search_query_not_blank check (length(trim(search_query)) > 0),
  constraint watchlist_max_price_positive check (max_price > 0),
  constraint watchlist_currency_uppercase check (currency = upper(currency)),
  constraint watchlist_condition_known check (
    desired_condition is null
    or desired_condition in ('new', 'open_box', 'certified_refurbished', 'seller_refurbished', 'used', 'parts_only')
  ),
  constraint watchlist_feedback_percent_range check (
    min_seller_feedback_percent >= 0
    and min_seller_feedback_percent <= 100
  ),
  constraint watchlist_feedback_count_non_negative check (min_seller_feedback_count >= 0),
  constraint watchlist_user_name_unique unique (user_id, name)
);

create index if not exists watchlist_user_active_idx
on watchlist (user_id, is_active);

create trigger watchlist_set_updated_at
before update on watchlist
for each row execute function set_updated_at();

create table if not exists listings_seen (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  watchlist_id uuid not null references watchlist(id) on delete cascade,
  ebay_item_id text not null,
  title text not null,
  listing_url text not null,
  price numeric(12, 2) not null,
  currency char(3) not null default 'USD',
  condition text,
  seller_username text not null,
  seller_feedback_percent numeric(5, 2) not null,
  seller_feedback_count integer not null,
  listing_status text not null default 'active',
  first_seen_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now(),
  last_price_change_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint listings_seen_item_not_blank check (length(trim(ebay_item_id)) > 0),
  constraint listings_seen_title_not_blank check (length(trim(title)) > 0),
  constraint listings_seen_url_not_blank check (length(trim(listing_url)) > 0),
  constraint listings_seen_price_non_negative check (price >= 0),
  constraint listings_seen_currency_uppercase check (currency = upper(currency)),
  constraint listings_seen_feedback_percent_range check (
    seller_feedback_percent >= 0
    and seller_feedback_percent <= 100
  ),
  constraint listings_seen_feedback_count_non_negative check (seller_feedback_count >= 0),
  constraint listings_seen_status_known check (
    listing_status in ('active', 'ended', 'unavailable', 'unknown')
  ),
  constraint listings_seen_watchlist_item_unique unique (watchlist_id, ebay_item_id)
);

create index if not exists listings_seen_user_idx
on listings_seen (user_id);

create index if not exists listings_seen_ebay_item_idx
on listings_seen (ebay_item_id);

create index if not exists listings_seen_watchlist_last_seen_idx
on listings_seen (watchlist_id, last_seen_at desc);

create trigger listings_seen_set_updated_at
before update on listings_seen
for each row execute function set_updated_at();

create table if not exists alerts_sent (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  watchlist_id uuid not null references watchlist(id) on delete cascade,
  listing_seen_id uuid not null references listings_seen(id) on delete cascade,
  alert_type text not null,
  price_at_alert numeric(12, 2) not null,
  currency char(3) not null default 'USD',
  score numeric(5, 2),
  explanation text,
  telegram_message_id text,
  delivery_status text not null default 'sent',
  error_message text,
  sent_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  constraint alerts_sent_type_known check (
    alert_type in ('new_listing', 'better_price', 'stronger_listing', 'reappeared')
  ),
  constraint alerts_sent_price_non_negative check (price_at_alert >= 0),
  constraint alerts_sent_currency_uppercase check (currency = upper(currency)),
  constraint alerts_sent_score_range check (
    score is null
    or (score >= 0 and score <= 100)
  ),
  constraint alerts_sent_delivery_status_known check (
    delivery_status in ('sent', 'failed', 'skipped')
  ),
  constraint alerts_sent_dedupe unique (
    watchlist_id,
    listing_seen_id,
    alert_type,
    price_at_alert
  )
);

create index if not exists alerts_sent_user_sent_at_idx
on alerts_sent (user_id, sent_at desc);

create index if not exists alerts_sent_listing_idx
on alerts_sent (listing_seen_id);
