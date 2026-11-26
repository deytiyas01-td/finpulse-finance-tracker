"""
FinPulse — Automated Personal Finance Intelligence & Budget Analytics System.
An interactive, modular personal finance platform written in 100% pure Python.
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
import matplotlib.pyplot as plt

from finpulse.config import (
    APP_NAME,
    DEFAULT_CURRENCY,
    INCOME_CATEGORIES,
    EXPENSE_CATEGORIES,
    PAYMENT_METHODS,
)
from finpulse.core.models import Transaction, Budget, SavingsGoal
from finpulse.core.financial_math import calculate_compound_interest
from finpulse.services.finance_service import FinanceService
from finpulse.services.exporter import export_transactions_to_csv, export_transactions_to_json

# Set page layout and branding
st.set_page_config(
    page_title="FinPulse — Finance Intelligence",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize service
service = FinanceService()
service.seed_initial_demo_data()

# Custom Styling
st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.3rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #0284c7, #10b981);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    .sub-title {
        color: #64748b;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown(f'<div class="main-title">{APP_NAME}</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Deterministic Financial Intelligence, Budget Allocation & Non-ML Statistical Anomaly Auditing</div>',
    unsafe_allow_html=True,
)

# Sidebar Navigation
st.sidebar.image("https://img.icons8.com/isometric/100/money-box.png", width=70)
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Modules",
    [
        "📊 Executive Dashboard",
        "💸 Transaction Ledger",
        "🎯 Budget Envelopes",
        "🔍 Statistical Anomaly Audit",
        "📈 Wealth & Goal Projections",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption("⚡ **FinPulse Engine v1.0.0**")
st.sidebar.caption("Pure Python Architecture (Zero ML)")
st.sidebar.caption("Author: Tiyas Dey (`@deytiyas01-td`)")

# ----------------- 1. Executive Dashboard -----------------
if menu == "📊 Executive Dashboard":
    st.subheader("Financial Health & Metrics Overview")
    
    # Month selector
    current_month_str = date.today().strftime("%Y-%m")
    selected_month = st.selectbox(
        "Reporting Period",
        options=["All Time", current_month_str],
        index=0,
    )
    filter_month = None if selected_month == "All Time" else selected_month
    summary = service.get_financial_summary(filter_month)

    # Metric Row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Income", f"${summary['total_income']:,.2f}")
    c2.metric("Total Expenses", f"${summary['total_expense']:,.2f}")
    c3.metric(
        "Net Cash Flow",
        f"${summary['net_cash_flow']:,.2f}",
        delta=f"${summary['net_cash_flow']:,.2f}",
    )
    c4.metric("Savings Rate", f"{summary['savings_rate_pct']}%")
    c5.metric("Emergency Runway", f"{summary['emergency_runway_months']} Months")

    st.markdown("---")

    col_chart1, col_chart2 = st.columns([1, 1])

    with col_chart1:
        st.markdown("##### 🛒 Expense Breakdown by Category")
        cat_data = summary["category_breakdown"]
        if cat_data:
            df_cat = pd.DataFrame(list(cat_data.items()), columns=["Category", "Amount"])
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.pie(
                df_cat["Amount"],
                labels=df_cat["Category"],
                autopct="%1.1f%%",
                startangle=140,
                colors=plt.cm.Paired.colors,
            )
            ax.axis("equal")
            st.pyplot(fig)
        else:
            st.info("No expense data recorded for this period.")

    with col_chart2:
        st.markdown("##### 📅 Cash Flow Trend")
        txs = service.list_transactions()
        if txs:
            df_txs = pd.DataFrame([
                {"Date": t.transaction_date, "Type": t.transaction_type, "Amount": t.amount}
                for t in txs
            ])
            df_txs["Date"] = pd.to_datetime(df_txs["Date"])
            df_grouped = df_txs.groupby(["Date", "Type"])["Amount"].sum().unstack(fill_value=0).reset_index()
            df_grouped = df_grouped.sort_values("Date")
            st.line_chart(df_grouped.set_index("Date"))
        else:
            st.info("No transaction records available.")


# ----------------- 2. Transaction Ledger -----------------
elif menu == "💸 Transaction Ledger":
    st.subheader("Transaction Ledger & Records")

    with st.expander("➕ Add New Transaction", expanded=False):
        with st.form("new_transaction_form", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns(3)
            tx_date = fc1.date_input("Transaction Date", value=date.today())
            tx_type = fc2.selectbox("Type", ["EXPENSE", "INCOME"])
            categories = INCOME_CATEGORIES if tx_type == "INCOME" else EXPENSE_CATEGORIES
            tx_category = fc3.selectbox("Category", categories)

            fc4, fc5, fc6 = st.columns(3)
            tx_amount = fc4.number_input("Amount ($)", min_value=0.01, step=1.0, value=25.0)
            tx_payment = fc5.selectbox("Payment Method", PAYMENT_METHODS)
            tx_tags = fc6.text_input("Tags (comma separated)", value="essentials")

            tx_desc = st.text_input("Description / Notes", value="Routine transaction")
            submit_btn = st.form_submit_button("Record Transaction")

            if submit_btn:
                new_tx = Transaction(
                    transaction_date=tx_date.isoformat(),
                    transaction_type=tx_type,
                    category=tx_category,
                    amount=tx_amount,
                    description=tx_desc,
                    payment_method=tx_payment,
                    tags=tx_tags,
                )
                service.record_transaction(new_tx)
                st.success(f"Successfully recorded {tx_type}: ${tx_amount:,.2f} ({tx_category})")
                st.rerun()

    # View Transactions Table
    transactions = service.list_transactions()
    if transactions:
        df = pd.DataFrame([
            {
                "ID": t.id,
                "Date": t.transaction_date,
                "Type": t.transaction_type,
                "Category": t.category,
                "Amount ($)": t.amount,
                "Description": t.description,
                "Payment Method": t.payment_method,
                "Tags": t.tags,
            }
            for t in transactions
        ])

        # Filters
        f1, f2 = st.columns(2)
        filter_type = f1.multiselect("Filter Type", ["INCOME", "EXPENSE"], default=["INCOME", "EXPENSE"])
        search_query = f2.text_input("Search Description or Category", "")

        filtered_df = df[df["Type"].isin(filter_type)]
        if search_query:
            filtered_df = filtered_df[
                filtered_df["Description"].str.contains(search_query, case=False, na=False)
                | filtered_df["Category"].str.contains(search_query, case=False, na=False)
            ]

        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        # Export controls
        st.markdown("##### 📥 Data Export")
        c_csv, c_json = st.columns(2)
        csv_data = export_transactions_to_csv(transactions)
        json_data = export_transactions_to_json(transactions)

        c_csv.download_button(
            label="Download CSV (RFC 4180)",
            data=csv_data,
            file_name="finpulse_transactions.csv",
            mime="text/csv",
        )
        c_json.download_button(
            label="Download JSON (Structured)",
            data=json_data,
            file_name="finpulse_transactions.json",
            mime="application/json",
        )
    else:
        st.info("No transactions logged yet.")


# ----------------- 3. Budget Envelopes -----------------
elif menu == "🎯 Budget Envelopes":
    st.subheader("Envelope Budgeting & Variance Monitoring")
    current_month_str = date.today().strftime("%Y-%m")
    
    with st.expander("⚙️ Set / Update Monthly Category Budget", expanded=False):
        with st.form("set_budget_form"):
            bc1, bc2, bc3 = st.columns(3)
            b_month = bc1.text_input("Month (YYYY-MM)", value=current_month_str)
            b_category = bc2.selectbox("Category", EXPENSE_CATEGORIES)
            b_limit = bc3.number_input("Monthly Limit ($)", min_value=1.0, value=500.0, step=50.0)
            if st.form_submit_button("Save Budget"):
                service.upsert_budget(Budget(category=b_category, month=b_month, monthly_limit=b_limit))
                st.success(f"Budget for '{b_category}' ({b_month}) set to ${b_limit:,.2f}")
                st.rerun()

    health = service.get_budget_health(current_month_str)
    reports = health["reports"]
    variance = health["variance"]

    # Overall variance bar
    v1, v2, v3 = st.columns(3)
    v1.metric("Total Budgeted", f"${variance['total_budgeted']:,.2f}")
    v2.metric("Total Actual Spent", f"${variance['total_spent']:,.2f}")
    v3.metric(
        "Net Variance",
        f"${variance['net_variance']:,.2f}",
        delta=f"{'Under Budget' if variance['is_under_budget'] else 'Over Budget'}",
    )

    st.markdown("---")
    st.markdown("##### Category Budget Utilization")

    if reports:
        for r in reports:
            col_b1, col_b2, col_b3 = st.columns([2, 3, 1])
            with col_b1:
                st.write(f"**{r['category']}**")
                st.caption(f"Limit: ${r['monthly_limit']:,.2f} | Spent: ${r['actual_spend']:,.2f}")
            with col_b2:
                pct = min(100.0, r["utilization_pct"]) / 100.0
                st.progress(pct)
            with col_b3:
                if r["status"] == "ON_TRACK":
                    st.success(f"✅ {r['utilization_pct']}%")
                elif r["status"] == "NEAR_LIMIT":
                    st.warning(f"⚠️ {r['utilization_pct']}%")
                else:
                    st.error(f"🚨 {r['utilization_pct']}% (Exceeded)")
    else:
        st.info(f"No budgets configured for {current_month_str}. Use the form above to allocate envelope limits.")


# ----------------- 4. Statistical Anomaly Audit -----------------
elif menu == "🔍 Statistical Anomaly Audit":
    st.subheader("Statistical Anomaly & Spending Outlier Audit")
    st.markdown(
        """
        FinPulse audits transaction patterns using **pure algorithmic mathematical models** (Interquartile Range and Z-Score Standard Deviation).
        No machine learning or opaque black-box models are involved — every flagged item contains exact statistical thresholds.
        """
    )

    if st.button("🚀 Execute Statistical Audit", type="primary"):
        audit_results = service.run_anomaly_audit()
        iqr_outliers = audit_results["iqr_outliers"]
        zscore_outliers = audit_results["zscore_outliers"]

        st.metric("Total Suspicious Anomalies Flagged", audit_results["total_anomalies_flagged"])

        tab_iqr, tab_z = st.tabs(["📦 Interquartile Range (IQR) Audit", "📐 Z-Score Deviation Audit"])

        with tab_iqr:
            st.markdown("##### IQR Outlier Audit (Threshold: Q3 + 1.5 * IQR)")
            if iqr_outliers:
                df_iqr = pd.DataFrame(iqr_outliers)
                st.dataframe(df_iqr, use_container_width=True)
            else:
                st.success("No statistical outliers detected via IQR.")

        with tab_z:
            st.markdown("##### Z-Score Outlier Audit (Threshold: |Z| ≥ 2.5)")
            if zscore_outliers:
                df_z = pd.DataFrame(zscore_outliers)
                st.dataframe(df_z, use_container_width=True)
            else:
                st.success("No extreme standard deviation outliers detected via Z-score.")
    else:
        st.info("Click 'Execute Statistical Audit' to run the mathematical outlier detector over your transactions.")


# ----------------- 5. Wealth & Goal Projections -----------------
elif menu == "📈 Wealth & Goal Projections":
    st.subheader("Actuarial Growth & Savings Goal Projections")

    tab_calc, tab_goals = st.tabs(["🧮 Compound Growth Calculator", "🎯 Savings Goal Tracker"])

    with tab_calc:
        st.markdown("##### Compound Wealth Accumulation Model")
        c_c1, c_c2, c_c3, c_c4 = st.columns(4)
        p = c_c1.number_input("Initial Principal ($)", min_value=0.0, value=5000.0, step=500.0)
        r = c_c2.number_input("Annual Expected Return (%)", min_value=0.1, max_value=30.0, value=8.0, step=0.5)
        t = c_c3.slider("Investment Horizon (Years)", min_value=1, max_value=40, value=10)
        pmt = c_c4.number_input("Annual Added Contribution ($)", min_value=0.0, value=2400.0, step=200.0)

        result = calculate_compound_interest(p, r, t, compounding_frequency=12, annual_contribution=pmt)

        m1, m2, m3 = st.columns(3)
        m1.metric("Projected Portfolio Value", f"${result['final_balance']:,.2f}")
        m2.metric("Total Principal & Contributions", f"${result['total_principal'] + result['total_contributions']:,.2f}")
        m3.metric("Accumulated Compound Interest", f"${result['total_interest']:,.2f}")

        df_sched = pd.DataFrame(result["yearly_schedule"])
        st.area_chart(df_sched.set_index("year")[["future_value", "total_invested"]])

    with tab_goals:
        st.markdown("##### Active Savings Goals")
        goals = service.list_goals()
        if goals:
            for g in goals:
                gc1, gc2, gc3 = st.columns([2, 3, 1])
                gc1.write(f"**{g.goal_name}** ({g.category})")
                gc1.caption(f"Target: ${g.target_amount:,.2f} | Current: ${g.current_amount:,.2f} | Deadline: {g.target_date}")
                gc2.progress(min(1.0, g.progress_percentage / 100.0))
                gc3.write(f"**{g.progress_percentage}%**")
        else:
            st.info("No savings goals added yet.")
