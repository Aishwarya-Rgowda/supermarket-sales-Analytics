import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

st.set_page_config(page_title="SmartShop | Business Hub", page_icon="🛍️", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');
:root{--ink:#172b25;--muted:#718078;--green:#16845b}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:linear-gradient(180deg,#f3faf5 0%,#f8faf9 60%,#f2f7f3 100%);color:var(--ink)}
.block-container{max-width:1420px!important;padding:1.5rem 2rem 3rem!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#102f27,#174638)}
[data-testid="stSidebar"] *{color:#f1fff7!important}
.hero{background:linear-gradient(115deg,#103c30,#167653 58%,#42aa76);padding:34px 38px;border-radius:24px;color:white;margin:4px 0 24px;box-shadow:0 18px 42px #18694822}
.hero h1{color:white!important;font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(2rem,4vw,3rem);margin:0}
.hero p{color:#dcf8e8;margin:8px 0 0;font-size:1rem}
.kpi{background:white;border:1px solid #e5eee8;border-radius:18px;padding:20px;box-shadow:0 7px 22px #1b43310b;min-height:112px}
.kpi small{color:#718078;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.kpi h2{color:#176b4c;font-family:Manrope,sans-serif;margin:8px 0 0;font-size:1.8rem}
.stButton>button{border-radius:11px;font-weight:700;min-height:2.7rem}
h1,h2,h3{font-family:Manrope,sans-serif} footer{visibility:hidden}
</style>
""",unsafe_allow_html=True)

def connect():
    try:
        return create_client(st.secrets["SUPABASE_URL"],st.secrets["SUPABASE_ANON_KEY"])
    except Exception:
        return None

def rupees(v):
    return f"₹{float(v or 0):,.2f}"

def login_page(sb):
    st.markdown('<div class="hero"><h1>🛍️ SmartShop</h1><p>One simple business hub for every shop. Sales, stock and insights — together.</p></div>',unsafe_allow_html=True)
    left,right=st.columns([1.1,.9],gap="large")
    with left:
        st.subheader("Run your shop with clarity.")
        st.write("A practical workspace for grocery stores, fashion shops, electronics, pharmacies, cafés and more.")
        st.markdown("✓ Track products and stock  \\n✓ Record sales and monitor revenue  \\n✓ Understand profit and business trends  \\n✓ Your shop data stays private")
        st.caption("Secure email sign-in. Each shop has its own private workspace.")
    with right:
        st.subheader("Welcome")
        a,b=st.tabs(["Log in","Create account"])
        with a:
            with st.form("login"):
                email=st.text_input("Email address")
                password=st.text_input("Password",type="password")
                go=st.form_submit_button("Log in",use_container_width=True)
            if go:
                try:
                    res=sb.auth.sign_in_with_password({"email":email,"password":password})
                    st.session_state.user=res.user
                    st.rerun()
                except Exception:
                    st.error("Login failed. Check your email and password.")
        with b:
            with st.form("signup"):
                shop=st.text_input("Shop / business name")
                kind=st.selectbox("Business type",["Grocery & Supermarket","Clothing & Fashion","Electronics","Pharmacy","Restaurant & Café","Beauty & Personal Care","Stationery & Books","Hardware","Other"])
                owner=st.text_input("Owner name")
                email=st.text_input("Email address",key="new_email")
                password=st.text_input("Create password (minimum 6 characters)",type="password",key="new_password")
                go=st.form_submit_button("Create my shop account",use_container_width=True)
            if go:
                if not all([shop.strip(),owner.strip(),email.strip(),password]) or len(password)<6:
                    st.error("Complete every field and use a password of at least 6 characters.")
                else:
                    try:
                        res=sb.auth.sign_up({"email":email,"password":password,"options":{"data":{"shop_name":shop.strip(),"shop_type":kind,"owner_name":owner.strip()}}})
                        if res.session:
                            st.session_state.user=res.user
                            st.rerun()
                        else:
                            st.success("Account created. Verify your email, then log in.")
                    except Exception:
                        st.error("Could not create account. This email may already be registered.")
    st.caption("SmartShop MVP · Authentication powered by Supabase")

def workspace(sb,user):
    uid=user.id
    try:
        rows=sb.table("shops").select("*").eq("owner_id",uid).limit(1).execute().data or []
        shop=rows[0] if rows else None
        if not shop:
            meta=user.user_metadata or {}
            shop=sb.table("shops").insert({"owner_id":uid,"shop_name":meta.get("shop_name","My Shop"),"shop_type":meta.get("shop_type","Other"),"owner_name":meta.get("owner_name","Owner")}).execute().data[0]
    except Exception:
        st.error("Shop profile setup failed. Run schema.sql in your Supabase SQL Editor, then log in again.")
        st.stop()

    st.sidebar.markdown("## 🛍️ SmartShop")
    st.sidebar.caption(shop["shop_name"])
    page=st.sidebar.radio("WORKSPACE",["Overview","Products & Stock","Record a Sale","Sales History","Business Reports","Shop Settings"])
    st.sidebar.divider()
    st.sidebar.caption(user.email)
    if st.sidebar.button("Log out",use_container_width=True):
        sb.auth.sign_out()
        st.session_state.user=None
        st.rerun()
    st.markdown(f'<div class="hero"><h1>Welcome, {shop["shop_name"]}</h1><p>{shop["shop_type"]} · Your business, all in one place.</p></div>',unsafe_allow_html=True)

    try:
        products=sb.table("products").select("*").eq("shop_id",shop["id"]).execute().data or []
        sales=sb.table("sales").select("*").eq("shop_id",shop["id"]).order("sold_at",desc=True).execute().data or []
    except Exception:
        st.error("Could not load shop data. Check the database setup in schema.sql.")
        st.stop()
    p=pd.DataFrame(products)
    s=pd.DataFrame(sales)
    if not s.empty:
        s["sold_at"]=pd.to_datetime(s["sold_at"],errors="coerce")
        for c in ["quantity","unit_price","total","cost_total"]:
            s[c]=pd.to_numeric(s[c],errors="coerce").fillna(0)

    if page=="Overview":
        revenue=float(s["total"].sum()) if not s.empty else 0
        cost=float(s["cost_total"].sum()) if not s.empty else 0
        stock=int(pd.to_numeric(p["stock"],errors="coerce").fillna(0).sum()) if not p.empty else 0
        low=int((pd.to_numeric(p["stock"],errors="coerce").fillna(0)<=5).sum()) if not p.empty else 0
        cols=st.columns(4)
        for col,label,value in zip(cols,["Total sales","Estimated gross profit","Products listed","Low-stock items"],[rupees(revenue),rupees(revenue-cost),str(len(p)),str(low)]):
            col.markdown(f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)
        st.subheader("Your business at a glance")
        if not s.empty:
            daily=s.groupby(s["sold_at"].dt.date,dropna=True)["total"].sum().reset_index()
            daily.columns=["Date","Sales"]
            st.plotly_chart(px.area(daily,x="Date",y="Sales",title="Sales over time"),use_container_width=True)
            cat=s.groupby("category")["total"].sum().reset_index()
            c1,c2=st.columns(2)
            c1.plotly_chart(px.pie(cat,names="category",values="total",hole=.5,title="Sales by category"),use_container_width=True)
            c2.markdown("#### ⚠️ Low-stock watch")
            lowp=p[pd.to_numeric(p["stock"],errors="coerce").fillna(0)<=5] if not p.empty else p
            if lowp.empty: c2.success("No low-stock items right now.")
            else: c2.dataframe(lowp[["name","stock","unit"]],use_container_width=True,hide_index=True)
        else:
            st.info("Your dashboard is ready. Add products and record your first sale to see live insights.")
    elif page=="Products & Stock":
        st.subheader("Products & inventory")
        with st.form("add_product",clear_on_submit=True):
            c1,c2=st.columns(2)
            name=c1.text_input("Product name")
            category=c2.text_input("Category",placeholder="Beverages, Shirts, Accessories…")
            c3,c4,c5=st.columns(3)
            sku=c3.text_input("SKU / code")
            unit=c4.selectbox("Unit",["pcs","kg","g","litre","ml","pack","box","pair"])
            quantity=c5.number_input("Opening stock",min_value=0,step=1)
            c6,c7=st.columns(2)
            price=c6.number_input("Selling price (₹)",min_value=0.0,step=1.0)
            cost_price=c7.number_input("Cost price (₹)",min_value=0.0,step=1.0)
            add=st.form_submit_button("＋ Add product",use_container_width=True)
        if add:
            if not name.strip() or price<=0: st.error("Enter a product name and a selling price greater than zero.")
            else:
                try:
                    sb.table("products").insert({"shop_id":shop["id"],"name":name.strip(),"category":category.strip() or "General","sku":sku.strip(),"unit":unit,"stock":int(quantity),"price":price,"cost_price":cost_price}).execute()
                    st.success("Product added.")
                    st.rerun()
                except Exception: st.error("Could not add product. Check for a duplicate SKU.")
        if not p.empty: st.dataframe(p[["name","category","sku","stock","unit","price","cost_price"]],use_container_width=True,hide_index=True)
        else: st.info("No products yet. Add your first product above.")
    elif page=="Record a Sale":
        st.subheader("Record a sale")
        if p.empty: st.info("Add products before recording a sale.")
        else:
            choices={f'{x["name"]} · {x["stock"]} {x["unit"]} available':x for x in products}
            with st.form("sale",clear_on_submit=True):
                selected=choices[st.selectbox("Choose product",list(choices.keys()))]
                qty=st.number_input("Quantity sold",min_value=1,max_value=max(1,int(selected["stock"])),step=1)
                price=st.number_input("Selling price per unit (₹)",min_value=.01,value=float(selected["price"]),step=1.0)
                payment=st.selectbox("Payment method",["Cash","UPI","Card","Bank transfer","Other"])
                customer=st.text_input("Customer name (optional)")
                submit=st.form_submit_button("Save sale",use_container_width=True)
            if submit:
                if int(selected["stock"])<qty: st.error("Not enough stock.")
                else:
                    try:
                        # One database transaction records the sale and reduces stock together.
                        sb.rpc("record_sale", {
                            "p_shop_id": shop["id"],
                            "p_product_id": selected["id"],
                            "p_quantity": int(qty),
                            "p_unit_price": price,
                            "p_payment_method": payment,
                            "p_customer_name": customer.strip()
                        }).execute()
                        st.success(f"Sale saved: {rupees(qty*price)}. Stock updated.")
                        st.rerun()
                    except Exception as exc:
                        st.error("Sale could not be saved. Check available stock and database setup, then retry.")
    elif page=="Sales History":
        st.subheader("Sales history")
        if s.empty: st.info("No sales recorded yet.")
        else:
            st.dataframe(s[["sold_at","product_name","category","quantity","unit_price","total","payment_method","customer_name"]],use_container_width=True,hide_index=True)
            st.download_button("Download sales CSV",s.to_csv(index=False).encode("utf-8"),"smartshop-sales.csv","text/csv")
    elif page=="Business Reports":
        st.subheader("Business reports")
        if s.empty: st.info("Record sales to generate reports.")
        else:
            c1,c2=st.columns(2)
            c1.metric("Revenue",rupees(s["total"].sum()))
            c2.metric("Estimated gross profit",rupees((s["total"]-s["cost_total"]).sum()))
            report=s.groupby("product_name",as_index=False).agg(Units=("quantity","sum"),Revenue=("total","sum"),Cost=("cost_total","sum"))
            report["Gross profit"]=report["Revenue"]-report["Cost"]
            st.dataframe(report.sort_values("Revenue",ascending=False),use_container_width=True,hide_index=True)
            st.download_button("Download business report",report.to_csv(index=False).encode("utf-8"),"smartshop-report.csv","text/csv")
            st.caption("Gross profit is an estimate from item cost prices. It excludes rent, wages, taxes and other overheads.")
    elif page=="Shop Settings":
        st.subheader("Shop settings")
        kinds=["Grocery & Supermarket","Clothing & Fashion","Electronics","Pharmacy","Restaurant & Café","Beauty & Personal Care","Stationery & Books","Hardware","Other"]
        with st.form("settings"):
            name=st.text_input("Business name",value=shop["shop_name"])
            kind=st.selectbox("Business type",kinds,index=kinds.index(shop["shop_type"]) if shop["shop_type"] in kinds else len(kinds)-1)
            save=st.form_submit_button("Save shop details")
        if save:
            sb.table("shops").update({"shop_name":name.strip(),"shop_type":kind}).eq("id",shop["id"]).eq("owner_id",uid).execute()
            st.success("Shop details updated.")
            st.rerun()

st.session_state.setdefault("user",None)
# Keep one Supabase client in the Streamlit session so its auth token survives reruns.
if "supabase" not in st.session_state:
    st.session_state.supabase=connect()
sb=st.session_state.supabase
if sb is None:
    st.markdown('<div class="hero"><h1>🛍️ SmartShop</h1><p>One simple business hub for every shop.</p></div>',unsafe_allow_html=True)
    st.error("Secure login is ready in the app, but it needs a Supabase connection before anyone can register.")
    st.markdown("Create a free Supabase project, run schema.sql, then add SUPABASE_URL and SUPABASE_ANON_KEY in Streamlit Cloud → App settings → Secrets.")
    st.code('[secrets]\\nSUPABASE_URL = "https://YOUR-PROJECT.supabase.co"\\nSUPABASE_ANON_KEY = "YOUR-ANON-PUBLIC-KEY"',language="toml")
    st.warning("Never put the Supabase service-role key or database password in GitHub.")
    st.stop()
st.session_state.supabase=sb
if st.session_state.user is None:
    login_page(sb)
else:
    workspace(sb,st.session_state.user)
