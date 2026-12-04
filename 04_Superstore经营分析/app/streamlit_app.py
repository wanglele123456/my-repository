import pandas as pd
import streamlit as st

st.set_page_config(page_title="Superstore 经营看板", layout="wide")
st.title("Superstore 经营看板")


@st.cache_data
def load_data(path: str = "data/superstore_clean.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error("找不到 data/superstore_clean.csv，请先运行 notebooks/01_数据清洗.ipynb。")
    st.stop()

# ---- 侧边栏筛选 ----
region = st.sidebar.multiselect("地区", sorted(df["Region"].dropna().unique()))
category = st.sidebar.multiselect("品类", sorted(df["Category"].dropna().unique()))

view = df.copy()
if region:
    view = view[view["Region"].isin(region)]
if category:
    view = view[view["Category"].isin(category)]

# ---- 指标卡 ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("总销售额", f"${view['Sales'].sum():,.0f}")
c2.metric("总利润", f"${view['Profit'].sum():,.0f}")
margin = view["Profit"].sum() / view["Sales"].sum() if view["Sales"].sum() else 0
c3.metric("利润率", f"{margin:.1%}")
c4.metric("订单数", f"{view['Order ID'].nunique():,}")

# ---- 月度趋势 ----
st.subheader("月度销售与利润")
monthly = (
    view.groupby(view["Order Date"].dt.to_period("M"))[["Sales", "Profit"]]
    .sum()
    .reset_index()
)
monthly["Order Date"] = monthly["Order Date"].astype(str)
st.line_chart(monthly.set_index("Order Date"))

# ---- 品类利润率 ----
st.subheader("品类利润率")
by_cat = view.groupby("Category")[["Sales", "Profit"]].sum()
by_cat["利润率"] = by_cat["Profit"] / by_cat["Sales"]
st.bar_chart(by_cat["利润率"])

st.caption("TODO：继续加入折扣-利润散点图、地区对比、亏损商品排行。")
