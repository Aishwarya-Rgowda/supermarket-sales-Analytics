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


-- Atomic point-of-sale operation: stock reduction and sale insertion succeed or fail together.
-- Runs with the caller's permissions so Row Level Security remains in force.
create or replace function public.record_sale(
 p_shop_id uuid,
 p_product_id uuid,
 p_quantity integer,
 p_unit_price numeric,
 p_payment_method text,
 p_customer_name text default ''
)
returns uuid
language plpgsql
security invoker
set search_path = public
as $$
declare
 v_product public.products%rowtype;
 v_sale_id uuid;
begin
 if auth.uid() is null or p_quantity <= 0 or p_unit_price <= 0 then
   raise exception 'Invalid sale details';
 end if;

 if not exists (
   select 1 from public.shops
   where id = p_shop_id and owner_id = auth.uid()
 ) then
   raise exception 'Shop access denied';
 end if;

 update public.products
 set stock = stock - p_quantity
 where id = p_product_id
   and shop_id = p_shop_id
   and stock >= p_quantity
 returning * into v_product;

 if not found then
   raise exception 'Product not found or insufficient stock';
 end if;

 insert into public.sales (
   shop_id, product_id, product_name, category, quantity,
   unit_price, total, cost_total, payment_method, customer_name
 ) values (
   p_shop_id, v_product.id, v_product.name, v_product.category, p_quantity,
   p_unit_price, round(p_quantity * p_unit_price, 2),
   round(p_quantity * v_product.cost_price, 2),
   coalesce(nullif(p_payment_method, ''), 'Other'),
   coalesce(p_customer_name, '')
 )
 returning id into v_sale_id;

 return v_sale_id;
end;
$$;

revoke all on function public.record_sale(uuid, uuid, integer, numeric, text, text) from public, anon;
grant execute on function public.record_sale(uuid, uuid, integer, numeric, text, text) to authenticated;
