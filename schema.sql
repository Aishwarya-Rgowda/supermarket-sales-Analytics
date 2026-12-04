-- SmartShop database setup. Run in Supabase -> SQL Editor.
create extension if not exists pgcrypto;
create table if not exists public.shops (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null unique references auth.users(id) on delete cascade,
 shop_name text not null,
 shop_type text not null default 'Other',
 owner_name text not null default 'Owner',
 created_at timestamptz not null default now()
);
create table if not exists public.products (
 id uuid primary key default gen_random_uuid(),
 shop_id uuid not null references public.shops(id) on delete cascade,
 name text not null,
 category text not null default 'General',
 sku text not null default '',
 unit text not null default 'pcs',
 stock integer not null default 0 check(stock>=0),
 price numeric(12,2) not null default 0 check(price>=0),
 cost_price numeric(12,2) not null default 0 check(cost_price>=0),
 created_at timestamptz not null default now()
);
create unique index if not exists products_shop_sku_unique on public.products(shop_id,sku) where sku<>'';
create table if not exists public.sales (
 id uuid primary key default gen_random_uuid(),
 shop_id uuid not null references public.shops(id) on delete cascade,
 product_id uuid references public.products(id) on delete set null,
 product_name text not null,
 category text not null default 'General',
 quantity integer not null check(quantity>0),
 unit_price numeric(12,2) not null check(unit_price>=0),
 total numeric(12,2) not null check(total>=0),
 cost_total numeric(12,2) not null default 0 check(cost_total>=0),
 payment_method text not null default 'Other',
 customer_name text not null default '',
 sold_at timestamptz not null default now()
);
alter table public.shops enable row level security;
alter table public.products enable row level security;
alter table public.sales enable row level security;
drop policy if exists "Owners manage their shop" on public.shops;
create policy "Owners manage their shop" on public.shops for all to authenticated
using(owner_id=auth.uid()) with check(owner_id=auth.uid());
drop policy if exists "Owners manage their products" on public.products;
create policy "Owners manage their products" on public.products for all to authenticated
using(exists(select 1 from public.shops s where s.id=products.shop_id and s.owner_id=auth.uid()))
with check(exists(select 1 from public.shops s where s.id=products.shop_id and s.owner_id=auth.uid()));
drop policy if exists "Owners manage their sales" on public.sales;
create policy "Owners manage their sales" on public.sales for all to authenticated
using(exists(select 1 from public.shops s where s.id=sales.shop_id and s.owner_id=auth.uid()))
with check(exists(select 1 from public.shops s where s.id=sales.shop_id and s.owner_id=auth.uid()));
