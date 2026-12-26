import core_analytics
import streamlit as st
import repository as repo

DB_PATH = "variance.db"

#Title and description for the Streamlit app
st.title("📊 Financial Cost Variance Calculator")
st.markdown("Compare your budgeted expenses against actual costs.")

# 1. Period selector & persisted read path
period = st.text_input("Accounting Period (YYYY-MM)", value="2026-12").strip()
if not period:
    st.warning("Enter an accounting period such as 2026-12.")
    st.stop()

saved_rows = repo.fetch_variance_rows(period, db_path=DB_PATH)

# 2. Form to insert or update a standard budget row (upsert)
st.subheader("Save or Update Budget Standard")
with st.form("standard_form", clear_on_submit=False):
    col1, col2, col3 = st.columns(3)
    with col1:
        category = st.selectbox(
            "Category",
            options=["Materials", "Labor", "Overhead"],
            key="std_category",
        )
    with col2:
        standard_qty = st.number_input(
            "Standard Quantity",
            min_value=0.0,
            value=100.0,
            step=1.0,
            key="std_qty",
        )
    with col3:
        standard_unit_cost = st.number_input(
            "Standard Unit Cost",
            min_value=0.0,
            value=10.0,
            step=0.5,
            key="std_unit_cost",
        )

    submitted = st.form_submit_button("Save Standard")
    if submitted:
        if standard_qty <= 0 or standard_unit_cost <= 0:
            st.error("Standard quantity and unit cost must both be greater than 0.")
        else:
            standard_id = repo.upsert_standard(
                period=period,
                category=category,
                standard_qty=standard_qty,
                standard_unit_cost=standard_unit_cost,
                db_path=DB_PATH,
            )
            st.success(f"Saved {category} standard for {period} (ID: {standard_id}).")
            st.rerun()

# 3. Variance report built from SQLite rows
st.subheader(f"Variance Report — {period}")

if not saved_rows:
    st.info("No budget standards found for this period yet. Use the form above to add one.")
else:
    categories = [row["category"] for row in saved_rows]
    actual_costs = [float(row["actual_total"]) for row in saved_rows]
    budgeted_costs = [float(row["standard_total"]) for row in saved_rows]

    results = core_analytics.process_all_categories(
        categories,
        actual_costs,
        budgeted_costs,
    )

    st.dataframe(results, width="stretch")

    with st.expander("Raw SQLite Rows"):
        st.dataframe(saved_rows, width="stretch")