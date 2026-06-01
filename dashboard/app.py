from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "retail.db"

PAGE_OPTIONS = [
    "Business Overview",
    "Sales Analysis",
    "Inventory",
    "Reorder Recommendations",
    "Profit Analysis",
    "AI Assistant",
]

EXAMPLE_AI_QUESTIONS = [
    "Which products should I reorder this week?",
    "Which products are slow-moving?",
    "Which category is most profitable?",
    "Why is profit low?",
    "What should I do with damaged goods?",
    "Draft a supplier order message.",
]


st.set_page_config(
    page_title="Myanmar Stationary Retail Dashboard",
    page_icon="",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_table(table_name: str) -> pd.DataFrame:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")

    with sqlite3.connect(DATABASE_PATH) as connection:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)


@st.cache_data(show_spinner=False)
def load_dashboard_data() -> dict[str, pd.DataFrame]:
    return {
        "products": load_table("dim_products"),
        "suppliers": load_table("dim_suppliers"),
        "customers": load_table("dim_customers"),
        "sales": load_table("fact_sales"),
        "purchases": load_table("fact_purchases"),
        "expenses": load_table("fact_expenses"),
        "inventory": load_table("inventory_summary"),
        "product_profit": load_table("product_profit_summary"),
        "category_profit": load_table("category_profit_summary"),
        "business_summary": load_table("business_summary"),
        "reorder": load_table("reorder_recommendations"),
    }


def format_mmk(value: float) -> str:
    return f"{value:,.0f} MMK"


def show_metric_grid(metrics: list[tuple[str, str]]) -> None:
    columns = st.columns(4)
    for index, (label, value) in enumerate(metrics):
        with columns[index % 4]:
            st.metric(label, value)


def prepare_sales_data(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    sales = data["sales"].copy()
    products = data["products"][["product_id", "product_name", "category"]].copy()
    sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
    sales["quantity"] = pd.to_numeric(sales["quantity"], errors="coerce").fillna(0)
    sales["selling_price"] = pd.to_numeric(sales["selling_price"], errors="coerce").fillna(0)
    if "revenue" not in sales.columns:
        sales["revenue"] = sales["quantity"] * sales["selling_price"]
    else:
        sales["revenue"] = pd.to_numeric(sales["revenue"], errors="coerce").fillna(
            sales["quantity"] * sales["selling_price"]
        )
    return sales.merge(products, on="product_id", how="left")


def business_overview(data: dict[str, pd.DataFrame]) -> None:
    st.title("Business Overview")

    summary = data["business_summary"].iloc[0]
    inventory = data["inventory"]
    reorder = data["reorder"]

    metrics = [
        ("Total Revenue", format_mmk(summary["total_revenue"])),
        ("Gross Profit", format_mmk(summary["total_gross_profit"])),
        ("Total Expenses", format_mmk(summary["total_expenses"])),
        ("Estimated Net Profit", format_mmk(summary["estimated_net_profit"])),
        ("Total Products", f"{len(data['products']):,}"),
        ("Low-Stock Products", f"{(inventory['stock_status'] == 'LOW_STOCK').sum():,}"),
        ("Out-of-Stock Products", f"{(inventory['stock_status'] == 'OUT_OF_STOCK').sum():,}"),
        ("High-Priority Reorders", f"{(reorder['priority'] == 'HIGH').sum():,}"),
    ]
    show_metric_grid(metrics)

    st.subheader("Category Revenue and Profit")
    category_profit = data["category_profit"].copy()
    chart_data = category_profit.melt(
        id_vars="category",
        value_vars=["total_revenue", "gross_profit"],
        var_name="metric",
        value_name="amount",
    )
    fig = px.bar(chart_data, x="category", y="amount", color="metric", barmode="group")
    st.plotly_chart(fig, use_container_width=True)


def sales_analysis(data: dict[str, pd.DataFrame]) -> None:
    st.title("Sales Analysis")
    sales = prepare_sales_data(data)

    daily_revenue = sales.groupby("date", as_index=False)["revenue"].sum()
    fig_daily = px.line(daily_revenue, x="date", y="revenue", markers=True, title="Daily Revenue Trend")
    st.plotly_chart(fig_daily, use_container_width=True)

    left, right = st.columns(2)
    with left:
        top_products = (
            sales.groupby("product_name", as_index=False)
            .agg(quantity=("quantity", "sum"), revenue=("revenue", "sum"))
            .sort_values("quantity", ascending=False)
            .head(10)
        )
        fig_top = px.bar(top_products, x="quantity", y="product_name", orientation="h", title="Top 10 Selling Products")
        fig_top.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_top, use_container_width=True)

    with right:
        category_sales = sales.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        fig_category = px.bar(category_sales, x="category", y="revenue", title="Sales by Category")
        st.plotly_chart(fig_category, use_container_width=True)

    payment_sales = sales.groupby("payment_method", as_index=False)["revenue"].sum()
    fig_payment = px.pie(payment_sales, names="payment_method", values="revenue", title="Payment Method Breakdown")
    st.plotly_chart(fig_payment, use_container_width=True)


def inventory_page(data: dict[str, pd.DataFrame]) -> None:
    st.title("Inventory")
    inventory = data["inventory"].copy()

    statuses = ["All"] + sorted(inventory["stock_status"].dropna().unique().tolist())
    selected_status = st.sidebar.selectbox("Stock status", statuses)
    filtered_inventory = inventory if selected_status == "All" else inventory[inventory["stock_status"] == selected_status]

    st.subheader("Inventory Table")
    st.dataframe(filtered_inventory, use_container_width=True, hide_index=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Low-Stock Products")
        low_stock = inventory[inventory["stock_status"].isin(["LOW_STOCK", "OUT_OF_STOCK"])]
        st.dataframe(low_stock, use_container_width=True, hide_index=True)

    with right:
        st.subheader("Slow-Moving Products")
        slow_moving = inventory[inventory["slow_moving"].astype("string").str.lower().eq("true")]
        st.dataframe(slow_moving, use_container_width=True, hide_index=True)

    stock_value = inventory.groupby("category", as_index=False)["stock_value"].sum().sort_values("stock_value", ascending=False)
    fig_stock_value = px.bar(stock_value, x="category", y="stock_value", title="Stock Value by Category")
    st.plotly_chart(fig_stock_value, use_container_width=True)


def reorder_page(data: dict[str, pd.DataFrame]) -> None:
    st.title("Reorder Recommendations")
    reorder = data["reorder"].copy()

    priorities = ["All"] + sorted(reorder["priority"].dropna().unique().tolist())
    selected_priority = st.sidebar.selectbox("Priority", priorities)
    filtered_reorder = reorder if selected_priority == "All" else reorder[reorder["priority"] == selected_priority]

    st.subheader("Reorder List")
    st.dataframe(filtered_reorder, use_container_width=True, hide_index=True)

    total_recommended_qty = filtered_reorder["recommended_order_qty"].sum()
    st.metric("Recommended Order Quantity", f"{total_recommended_qty:,.0f}")

    csv_data = filtered_reorder.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Reorder CSV",
        data=csv_data,
        file_name="reorder_recommendations.csv",
        mime="text/csv",
    )


def profit_analysis_page(data: dict[str, pd.DataFrame]) -> None:
    st.title("Profit Analysis")

    product_profit = data["product_profit"].copy()
    category_profit = data["category_profit"].copy()

    left, right = st.columns(2)
    with left:
        st.subheader("Category Profit Summary")
        st.dataframe(category_profit, use_container_width=True, hide_index=True)

    with right:
        fig_margin = px.bar(
            category_profit.sort_values("gross_margin_percent", ascending=False),
            x="category",
            y="gross_margin_percent",
            title="Gross Margin by Category",
        )
        st.plotly_chart(fig_margin, use_container_width=True)

    st.subheader("Top Profitable Products")
    top_profit = product_profit.sort_values("gross_profit", ascending=False).head(10)
    fig_top_profit = px.bar(top_profit, x="gross_profit", y="product_name", orientation="h")
    fig_top_profit.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_top_profit, use_container_width=True)

    st.subheader("Product Profit Table")
    st.dataframe(product_profit, use_container_width=True, hide_index=True)


def load_ai_modules():
    ai_path = PROJECT_ROOT / "ai"
    if str(ai_path) not in sys.path:
        sys.path.insert(0, str(ai_path))

    from business_context import build_full_business_context
    from rag_assistant import generate_answer, retrieve_context

    return retrieve_context, generate_answer, build_full_business_context


def set_example_question(question: str) -> None:
    st.session_state["ai_question"] = question


def ai_assistant_page() -> None:
    st.title("AI Assistant")
    st.warning("AI answers should be checked against real business records before making decisions.")

    st.subheader("Example Questions")
    example_columns = st.columns(2)
    for index, question in enumerate(EXAMPLE_AI_QUESTIONS):
        with example_columns[index % 2]:
            st.button(question, on_click=set_example_question, args=(question,), use_container_width=True)

    question = st.text_input(
        "Ask a business question",
        key="ai_question",
        placeholder="Example: Which products should I reorder this week?",
    )

    ask_clicked = st.button("Ask Assistant", type="primary")
    if not ask_clicked:
        return

    if not question.strip():
        st.info("Enter a question or choose an example.")
        return

    try:
        retrieve_context, generate_answer, build_full_business_context = load_ai_modules()
    except ImportError as error:
        st.error("Please run document ingestion and embedding scripts first.")
        st.caption(str(error))
        return

    try:
        with st.spinner("Searching shop documents and analytics data..."):
            retrieved_context = retrieve_context(question)
            business_context = build_full_business_context(question)
            answer = generate_answer(question, retrieved_context, business_context)
    except FileNotFoundError as error:
        st.error("Please run document ingestion and embedding scripts first.")
        st.caption(str(error))
        return
    except Exception as error:
        st.error("The AI assistant could not load its retrieval context.")
        st.info("Please run document ingestion and embedding scripts first.")
        st.caption(str(error))
        return

    st.subheader("Answer")
    st.write(answer)

    with st.expander("Retrieved document context and sources"):
        if not retrieved_context:
            st.info("No document context was retrieved.")
        for item in retrieved_context:
            st.markdown(f"**{item['file_name']}** | `{item['chunk_id']}`")
            st.caption(item["source_path"])
            st.write(item["text"])
            st.divider()

    with st.expander("Structured business context"):
        st.text(business_context)


def main() -> None:
    st.sidebar.title("Navigation")
    selected_page = st.sidebar.radio("Page", PAGE_OPTIONS)

    try:
        data = load_dashboard_data()
    except (FileNotFoundError, sqlite3.DatabaseError, pd.errors.DatabaseError) as error:
        st.error(str(error))
        st.stop()

    if selected_page == "Business Overview":
        business_overview(data)
    elif selected_page == "Sales Analysis":
        sales_analysis(data)
    elif selected_page == "Inventory":
        inventory_page(data)
    elif selected_page == "Reorder Recommendations":
        reorder_page(data)
    elif selected_page == "Profit Analysis":
        profit_analysis_page(data)
    else:
        ai_assistant_page()


if __name__ == "__main__":
    main()
