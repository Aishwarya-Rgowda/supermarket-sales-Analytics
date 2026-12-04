# SmartShop — Business Management & Analytics

A multi-business shop management MVP for grocery stores, fashion shops, electronics retailers, pharmacies, cafés and other small businesses.

## Included
- Email/password registration and login through Supabase Auth
- A separate private shop workspace for each owner
- Product catalogue and stock tracking
- Sale entry with stock reduction
- Sales history and CSV export
- Revenue, estimated gross-profit and low-stock overview
- Business reports and CSV export

## One-time cloud setup
The app needs a Supabase project before registration/login can work. It does not store passwords or secret keys in GitHub.

1. Create a free project at https://supabase.com/.
2. Open **SQL Editor → New query**.
3. Copy all of schema.sql into the editor and click **Run**.
4. Open **Project Settings → API** and copy the Project URL and **anon/public** key. Do not use the service-role key.
5. In Streamlit Community Cloud, open this app's **Settings → Secrets** and add:

   SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
   SUPABASE_ANON_KEY = "YOUR-ANON-PUBLIC-KEY"

6. Save and reboot the app. If email confirmation is enabled in Supabase Auth, users must verify their email before logging in.

## Deploy
- Repository: Aishwarya-Rgowda/supermarket-sales-Analytics
- Branch: smartshop-multi-store
- Main file: app.py

## Security and MVP limitations
- Supabase Auth handles passwords.
- Row Level Security policies in schema.sql isolate each shop's records by authenticated owner.
- Only the Supabase anon/public key belongs in Streamlit secrets. Never commit keys to GitHub.
- Sale recording and stock reduction use the `record_sale` PostgreSQL function in `schema.sql`, so both changes happen in one database transaction and insufficient stock is rejected.
- This is still an MVP, not a certified production POS/accounting system. Before commercial use, add audit logs, automated backups, invoice/tax rules for the relevant jurisdiction, role management, monitoring and operational testing.
- Gross profit is estimated from recorded item cost prices and excludes overheads such as rent, wages and taxes.
