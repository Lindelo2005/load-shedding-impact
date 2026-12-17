import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
import pandas as pd
from cost_model import stage_table, backup_is_cheaper
from load_data import load_eskom
from predict import build_daily_features, train_model

st.set_page_config(
    page_title="Load-Shedding Impact & Forecast",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.title("⚡ Load-Shedding Impact & Forecast")
st.markdown("Predict tomorrow's load-shedding risk and estimate the cost to your business.")

# ---------- Load data + train model once ----------
@st.cache_data
def get_data():
    _, hourly = load_eskom()
    daily = build_daily_features(hourly)
    model, features, acc, auc, X_test, y_test = train_model(daily)
    return hourly, daily, model, features, acc, auc

hourly, daily, model, features, acc, auc = get_data()

# ---------- Sidebar inputs ----------
st.sidebar.header("Your business")
daily_revenue = st.sidebar.number_input("Daily revenue (R)", min_value=0, value=50000, step=1000)
backup_cost = st.sidebar.number_input("Backup power cost per hour (R)", min_value=0, value=800, step=50)
backup_available = st.sidebar.checkbox("Backup power available", value=True)

# ---------- Section 0: Tomorrow's prediction ----------
st.subheader("0. Will there be load-shedding tomorrow?")

col1, col2 = st.columns(2)
col1.metric("Model accuracy", f"{acc:.1%}")
col2.metric("AUC", f"{auc:.3f}")

if st.button("🔮 Predict tomorrow", use_container_width=True, type="primary"):
    latest = daily.iloc[-1]
    X_latest = latest[features].to_frame().T
    prob = model.predict_proba(X_latest)[0, 1]

    st.metric("P(load-shedding tomorrow)", f"{prob:.1%}")

    if prob >= 0.6:
        st.error(f"🔴 High risk ({prob:.0%}) — plan for load-shedding tomorrow.")
    elif prob >= 0.3:
        st.warning(f"🟡 Moderate risk ({prob:.0%}) — keep backup power ready.")
    else:
        st.success(f"🟢 Low risk ({prob:.0%}) — no load-shedding likely tomorrow.")

    st.caption(
        f"Based on the latest data point ({latest['date'].date()}): "
        f"max stage {latest['max_stage']:.0f}, "
        f"mean stage {latest['mean_stage']:.2f}, "
        f"7-day rolling max {latest['rolling7_max']:.2f}."
    )
else:
    st.info("Click the button to predict whether load-shedding is likely tomorrow.")

# ---------- Section 1: Cost by stage ----------
rows = stage_table(daily_revenue, backup_cost, backup_available)
df = pd.DataFrame(rows)

st.subheader("1. Cost by load-shedding stage")
display = df[["stage", "outage_hours", "lost_revenue", "backup_cost", "total_cost"]].copy()
display.columns = ["Stage", "Outage hours/day", "Lost revenue (R)", "Backup cost (R)", "Total cost (R)"]
st.dataframe(display, width="stretch", hide_index=True)

# ---------- Section 2: Recommendations ----------
st.subheader("2. What should you do at each stage?")
for r in rows:
    if r["stage"] == 0:
        continue
    st.markdown(f"**Stage {r['stage']} ({r['outage_hours']}h/day):** {r['recommendation']}")

# ---------- Section 3: Bar chart ----------
st.subheader("3. Lost revenue vs backup cost by stage")
chart_df = df[df["stage"] > 0].set_index("stage")[["lost_revenue", "backup_cost"]]
chart_df.columns = ["Lost revenue", "Backup cost"]
st.bar_chart(chart_df)

# ---------- Section 4: Break-even ----------
st.subheader("4. Is backup power worth it?")
if backup_is_cheaper(daily_revenue, backup_cost):
    st.success(
        f"✅ Yes — at R{daily_revenue:,.0f}/day revenue (R{daily_revenue/24:,.0f}/hour), "
        f"backup at R{backup_cost:,.0f}/hour is cheaper than losing revenue."
    )
else:
    st.warning(
        f"⚠️ No — at R{daily_revenue:,.0f}/day revenue (R{daily_revenue/24:,.0f}/hour), "
        f"backup at R{backup_cost:,.0f}/hour costs more than the revenue you'd lose."
    )

# ---------- Section 5: Historical context ----------
st.subheader("5. Historical context (2014–2024)")
hist = hourly["stage"].value_counts().sort_index().rename_axis("stage").reset_index(name="hours")
hist["days"] = (hist["hours"] / 24).round(1)
st.dataframe(hist, width="stretch", hide_index=True)

st.caption(
    "Outage hours per stage are an assumption (Stage 1 ≈ 2h/day … Stage 6 ≈ 12h/day). "
    "Revenue is assumed evenly spread across the day. Prediction uses a Random Forest on daily features. "
    "Portfolio project — not financial advice."
)