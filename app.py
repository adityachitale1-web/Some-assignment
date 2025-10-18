import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Lulu Insights Dashboard (Matplotlib)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df

@st.cache_data(show_spinner=False)
def to_csv_download(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")

DATA_PATH = "lulu_all_combined_dataset.csv"

# --- LOAD DATA ---
try:
    df = load_data(DATA_PATH)
except Exception as e:
    st.error(f"Failed to load dataset at {DATA_PATH}: {e}")
    st.stop()

# --- HELPERS ---
def col_exists(name: str) -> bool:
    return name in df.columns

def nonempty_series(s: pd.Series) -> bool:
    try:
        return s is not None and not s.dropna().empty
    except Exception:
        return False

def counts_df(series: pd.Series, top: int | None = None):
    if series is None:
        return None
    try:
        s = series.dropna().astype(str)
    except Exception:
        return None
    if s.empty:
        return None
    vc = s.value_counts()
    if top:
        vc = vc.head(top)
    out = vc.reset_index()
    out.columns = ["label", "count"]
    return out

has_customer = any(c.startswith("customer_") for c in df.columns)
has_product = any(c.startswith("product_") for c in df.columns)
has_transaction = any(c.startswith("transaction_") for c in df.columns)
has_business = any(c.startswith("business_") for c in df.columns)

seg_col = "business_segment" if col_exists("business_segment") else ("customer_customer_segment" if col_exists("customer_customer_segment") else None)
cat_col = "product_category" if col_exists("product_category") else ("transaction_category" if col_exists("transaction_category") else None)
brand_col = "product_brand" if col_exists("product_brand") else None
tier_col = "customer_loyalty_tier" if col_exists("customer_loyalty_tier") else None
spend_col = "customer_total_spent" if col_exists("customer_total_spent") else None
gender_col = "customer_gender" if col_exists("customer_gender") else None

# --- STYLES ---
st.markdown(
    """
    <style>
        .kpi {
            background: #000000;
            border: 1px solid #222;
            padding: 16px;
            border-radius: 16px;
            box-shadow: 0 2px 10px rgba(0,0,0,.3);
            color: #ffffff;
        }
        .kpi h2 {
            color: #ffffff !important;
        }
        .smallcaps {
            letter-spacing: 0.08em;
            text-transform: uppercase;
            font-size: 0.78rem;
            color: #cccccc;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR FILTERS ---
st.sidebar.title("🔎 Filters")
st.sidebar.caption("Filters apply to all charts and KPIs.")

def unique_vals(col):
    if col and col in df.columns:
        return sorted([x for x in df[col].dropna().unique()])
    return []

seg_sel = st.sidebar.multiselect("Segment", unique_vals(seg_col)) if seg_col else []
cat_sel = st.sidebar.multiselect("Category", unique_vals(cat_col)) if cat_col else []
brand_sel = st.sidebar.multiselect("Brand", unique_vals(brand_col)) if brand_col else []
tier_sel = st.sidebar.multiselect("Loyalty Tier", unique_vals(tier_col)) if tier_col else []
gender_sel = st.sidebar.multiselect("Gender", unique_vals(gender_col)) if gender_col else []

filt = df.copy()
if seg_col and seg_sel:
    filt = filt[filt[seg_col].isin(seg_sel)]
if cat_col and cat_sel:
    filt = filt[filt[cat_col].isin(cat_sel)]
if brand_col and brand_sel:
    filt = filt[filt[brand_col].isin(brand_sel)]
if tier_col and tier_sel:
    filt = filt[filt[tier_col].isin(tier_sel)]
if gender_col and gender_sel:
    filt = filt[filt[gender_col].isin(gender_sel)]

# --- HEADER & KPIs ---
st.title("📊 Lulu Insights Dashboard (Matplotlib)")
st.caption("Unified view from transactions, business insights, customer and product masters.")

c1, c2, c3, c4 = st.columns(4)
with c1:
    n_rows = len(filt)
    st.markdown('<div class="kpi"><div class="smallcaps">Rows (after filters)</div><h2 style="margin:4px 0;">{:,}</h2></div>'.format(n_rows), unsafe_allow_html=True)
with c2:
    unique_customers = filt["customer_customer_id"].nunique() if col_exists("customer_customer_id") else 0
    st.markdown('<div class="kpi"><div class="smallcaps">Unique Customers</div><h2 style="margin:4px 0;">{:,}</h2></div>'.format(unique_customers), unsafe_allow_html=True)
with c3:
    unique_products = filt["product_product_id"].nunique() if col_exists("product_product_id") else 0
    st.markdown('<div class="kpi"><div class="smallcaps">Unique Products</div><h2 style="margin:4px 0;">{:,}</h2></div>'.format(unique_products), unsafe_allow_html=True)
with c4:
    total_spend = float(filt[spend_col].sum()) if spend_col and pd.api.types.is_numeric_dtype(filt[spend_col]) else 0.0
    st.markdown('<div class="kpi"><div class="smallcaps">Total Spend (from customer table)</div><h2 style="margin:4px 0;">{:,.2f}</h2></div>'.format(total_spend), unsafe_allow_html=True)

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🧑‍🤝‍🧑 Customers", "📦 Products", "📝 Insight Cards"])

# --- OVERVIEW TAB ---
with tab1:
    left, right = st.columns([2, 1])

    if cat_col and cat_col in filt.columns and nonempty_series(filt[cat_col]):
        cat_counts = counts_df(filt[cat_col])
        if cat_counts is not None and not cat_counts.empty:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.barh(cat_counts["label"], cat_counts["count"])
            ax.set_xlabel("Count")
            ax.set_ylabel("Category")
            ax.set_title("Records by Category")
            left.pyplot(fig, use_container_width=True)
        else:
            left.info("No category data after filters.")
    else:
        left.info("No category column or no values to plot.")

    if seg_col and seg_col in filt.columns and nonempty_series(filt[seg_col]):
        seg_counts = counts_df(filt[seg_col])
        if seg_counts is not None and not seg_counts.empty:
            fig2, ax2 = plt.subplots(figsize=(6, 6))
            ax2.pie(seg_counts["count"].values, labels=seg_counts["label"].values, autopct="%1.1f%%", startangle=90)
            ax2.set_title("Records by Segment")
            right.pyplot(fig2, use_container_width=True)
        else:
            right.info("No segment data after filters.")
    else:
        right.info("No segment column or no values to plot.")

    st.markdown("### 🔍 Quick Peek (Filtered Data)")
    st.dataframe(filt.head(100), use_container_width=True, height=300)

    st.download_button(
        label="⬇️ Download Filtered CSV",
        data=to_csv_download(filt),
        file_name="lulu_filtered_view.csv",
        mime="text/csv",
    )

# --- CUSTOMERS TAB ---
with tab2:
    if has_customer:
        cols = [c for c in df.columns if c.startswith("customer_")]
        cust = filt[cols] if cols else filt
        st.subheader("Customer Snapshot")
        st.dataframe(cust.head(200), use_container_width=True, height=320)

        if tier_col and tier_col in filt.columns and nonempty_series(filt[tier_col]):
            tier_counts = counts_df(filt[tier_col])
            if tier_counts is not None and not tier_counts.empty:
                fig3, ax3 = plt.subplots(figsize=(8, 4))
                ax3.bar(tier_counts["label"], tier_counts["count"])
                ax3.set_xlabel("Loyalty Tier")
                ax3.set_ylabel("Count")
                ax3.set_title("Loyalty Tier Distribution")
                ax3.tick_params(axis='x', rotation=15)
                st.pyplot(fig3, use_container_width=True)

        if spend_col and seg_col and col_exists(spend_col) and col_exists(seg_col):
            tmp = filt[[seg_col, spend_col]].dropna()
            if not tmp.empty and pd.api.types.is_numeric_dtype(tmp[spend_col]):
                by_seg = tmp.groupby(seg_col, as_index=False)[spend_col].sum().sort_values(spend_col, ascending=False)
                fig4, ax4 = plt.subplots(figsize=(8, 4))
                ax4.bar(by_seg[seg_col].astype(str), by_seg[spend_col].astype(float))
                ax4.set_xlabel("Segment")
                ax4.set_ylabel("Total Spend")
                ax4.set_title("Total Spend by Segment")
                ax4.tick_params(axis='x', rotation=20)
                st.pyplot(fig4, use_container_width=True)
    else:
        st.info("No customer columns detected.")

# --- PRODUCTS TAB ---
with tab3:
    if has_product:
        cols = [c for c in df.columns if c.startswith("product_")]
        prod = filt[cols] if cols else filt
        st.subheader("Product Snapshot")
        st.dataframe(prod.head(200), use_container_width=True, height=320)

        if brand_col and brand_col in filt.columns and nonempty_series(filt[brand_col]):
            top_brands = counts_df(filt[brand_col], top=15)
            if top_brands is not None and not top_brands.empty:
                fig5, ax5 = plt.subplots(figsize=(8, 6))
                ax5.barh(top_brands["label"], top_brands["count"])
                ax5.set_xlabel("Count")
                ax5.set_ylabel("Brand")
                ax5.set_title("Top Brands (by record count)")
                st.pyplot(fig5, use_container_width=True)

        if cat_col and cat_col in filt.columns and nonempty_series(filt[cat_col]):
            top_cats = counts_df(filt[cat_col], top=10)
            if top_cats is not None and not top_cats.empty:
                fig6, ax6 = plt.subplots(figsize=(8, 4))
                ax6.bar(top_cats["label"], top_cats["count"])
                ax6.set_xlabel("Category")
                ax6.set_ylabel("Count")
                ax6.set_title("Category Mix (Top 10)")
                ax6.tick_params(axis='x', rotation=20)
                st.pyplot(fig6, use_container_width=True)
    else:
        st.info("No product columns detected.")

# --- INSIGHTS TAB ---
with tab4:
    st.subheader("Insight Cards")
    tcols = [c for c in df.columns if c.startswith("transaction_")]
    bcols = [c for c in df.columns if c.startswith("business_")]
    if tcols:
        st.markdown("**Transaction Insights**")
        tshow = df[tcols].rename(columns=lambda c: c.replace("transaction_", ""))
        st.dataframe(tshow.head(100), use_container_width=True, height=280)
    if bcols:
        st.markdown("**Business Insights**")
        bshow = df[bcols].rename(columns=lambda c: c.replace("business_", ""))
        st.dataframe(bshow.head(100), use_container_width=True, height=280)

    if not tcols and not bcols:
        st.info("No insight columns detected.")

st.caption("Tip: Use the filters in the sidebar to slice the view. Export the filtered CSV from the Overview tab.")
