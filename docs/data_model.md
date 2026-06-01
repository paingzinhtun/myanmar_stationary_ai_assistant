# Data Model

## Overview

This project uses a simple retail analytics data model built around dimension tables, fact tables, and analytics tables.

The model is stored in SQLite at `database/retail.db`. It is designed for a small stationary shop and supports dashboard reporting, inventory monitoring, reorder recommendations, profit analysis, and AI assistant context.

## Model Structure

```text
Dimension Tables
  dim_products
  dim_suppliers
  dim_customers

Fact Tables
  fact_sales
  fact_purchases
  fact_expenses

Analytics Tables
  inventory_summary
  product_profit_summary
  category_profit_summary
  business_summary
  reorder_recommendations
```

## Dimension Tables

### dim_products

Purpose:

Stores product master data. This table describes what the shop sells and provides product-level attributes used across sales, purchases, inventory, profit, and reorder logic.

Important columns:

| Column | Description |
| --- | --- |
| product_id | Unique product identifier |
| product_name | Cleaned product name |
| category | Product category such as Writing, Paper, or School Supplies |
| brand | Product brand |
| unit | Selling or purchase unit such as each, pack, box, ream, or set |
| cost_price | Estimated product cost paid by the shop |
| selling_price | Current or generated selling price |
| supplier_id | Supplier linked to the product |
| reorder_level | Minimum stock level before reorder review |
| opening_stock | Starting stock quantity |
| estimated_margin | Selling price minus cost price |
| margin_percentage | Estimated product margin percentage |

Example business questions:

- Which products belong to the Writing category?
- What is the reorder level for A4 paper?
- Which products have the highest estimated margin?
- Which supplier provides a specific product?

### dim_suppliers

Purpose:

Stores supplier information. This table supports purchase tracking, supplier lead time checks, and reorder planning.

Important columns:

| Column | Description |
| --- | --- |
| supplier_id | Unique supplier identifier |
| supplier_name | Supplier business name |
| contact_phone | Supplier phone number |
| city | Supplier city |
| payment_terms | Supplier payment terms such as cash, 7 days, 14 days, or 30 days |
| lead_time_days | Estimated delivery lead time |

Example business questions:

- Which supplier has the shortest lead time?
- Which products are linked to a supplier?
- Which suppliers allow 30-day payment terms?
- Should we reorder earlier because supplier lead time is long?

### dim_customers

Purpose:

Stores basic customer segmentation data. This supports sales analysis by customer type and location.

Important columns:

| Column | Description |
| --- | --- |
| customer_id | Unique customer identifier |
| customer_type | Customer segment such as walk-in, student, teacher, office, school, or small business |
| township | Customer township |

Example business questions:

- Which customer types buy most often?
- Which townships do customers come from?
- How much sales volume comes from walk-in customers?

## Fact Tables

### fact_sales

Purpose:

Stores sales transaction lines. This is the main table for revenue, product movement, customer behavior, and demand analysis.

Important columns:

| Column | Description |
| --- | --- |
| sale_id | Unique sales transaction line ID |
| date | Sale date |
| product_id | Product sold |
| customer_id | Customer who bought the product, or WALK_IN |
| quantity | Quantity sold |
| selling_price | Selling price used in the sale |
| payment_method | Cash, mobile payment, bank transfer, or credit |
| revenue | Quantity multiplied by selling price |

Example business questions:

- What was daily revenue?
- Which products sold the most?
- Which payment methods are most common?
- What categories generate the most sales?

### fact_purchases

Purpose:

Stores purchase records from suppliers. This table supports stock-in calculations and supplier purchase analysis.

Important columns:

| Column | Description |
| --- | --- |
| purchase_id | Unique purchase line ID |
| date | Purchase date |
| product_id | Product purchased |
| supplier_id | Supplier used for the purchase |
| quantity | Quantity purchased |
| cost_price | Cost price at purchase |
| total_cost | Quantity multiplied by cost price |

Example business questions:

- How much stock came in for each product?
- Which suppliers were used most often?
- What was the total purchase cost?
- Which products were recently replenished?

### fact_expenses

Purpose:

Stores shop operating expenses. This table is used to estimate net profit after expenses.

Important columns:

| Column | Description |
| --- | --- |
| expense_id | Unique expense record ID |
| date | Expense date |
| expense_type | Rent, electricity, transport, packaging, staff, internet, or miscellaneous |
| amount | Expense amount in MMK |
| note | Short explanation of the expense |

Example business questions:

- How much did the shop spend on rent, staff, or electricity?
- What are total expenses for the period?
- How does gross profit compare with operating expenses?

## Analytics Tables

### inventory_summary

Purpose:

Summarizes current stock and stock health by product. This table is the main source for inventory dashboard views and reorder logic.

Important columns:

| Column | Description |
| --- | --- |
| product_id | Product identifier |
| product_name | Product name |
| category | Product category |
| opening_stock | Starting stock |
| stock_in | Total purchased quantity |
| stock_out | Total sold quantity |
| current_stock | Opening stock plus stock in minus stock out |
| reorder_level | Minimum stock level |
| stock_status | HEALTHY, LOW_STOCK, or OUT_OF_STOCK |
| avg_daily_sales_30d | Average daily sales over the last 30 days |
| days_of_stock_remaining | Estimated remaining stock coverage |
| slow_moving | Flag for low recent sales |
| fast_moving | Flag for strong recent sales |
| stock_value | Current stock multiplied by cost price |

Example business questions:

- Which products are low in stock?
- Which products are out of stock?
- Which products are slow-moving?
- What is the stock value by category?

### product_profit_summary

Purpose:

Calculates estimated profit by product. This table helps identify profitable products and products that sell but may not contribute enough margin.

Important columns:

| Column | Description |
| --- | --- |
| product_id | Product identifier |
| product_name | Product name |
| category | Product category |
| total_quantity_sold | Total units sold |
| total_revenue | Total sales revenue |
| estimated_total_cost | Quantity sold multiplied by product cost price |
| gross_profit | Revenue minus estimated total cost |
| gross_margin_percent | Gross profit divided by revenue |

Example business questions:

- Which products generate the most gross profit?
- Which products have low margin?
- Are top-selling products also profitable?
- Which products should receive more shelf attention?

### category_profit_summary

Purpose:

Summarizes profit performance by product category. This table supports category-level dashboard reporting and business planning.

Important columns:

| Column | Description |
| --- | --- |
| category | Product category |
| total_quantity_sold | Total units sold in the category |
| total_revenue | Total revenue by category |
| estimated_total_cost | Estimated product cost by category |
| gross_profit | Gross profit by category |
| gross_margin_percent | Gross margin percentage by category |

Example business questions:

- Which category is most profitable?
- Which categories have the highest margin?
- Which categories drive the most revenue?
- Should the shop expand or reduce a category?

### business_summary

Purpose:

Provides a top-level financial summary for the shop.

Important columns:

| Column | Description |
| --- | --- |
| total_revenue | Total sales revenue |
| total_gross_profit | Total revenue minus estimated cost of goods sold |
| total_expenses | Total operating expenses |
| estimated_net_profit | Gross profit minus expenses |

Example business questions:

- How much revenue did the shop make?
- What is estimated gross profit?
- How much did expenses reduce profit?
- Is the shop profitable after expenses?

### reorder_recommendations

Purpose:

Recommends which products should be reordered. This table combines stock level, reorder level, recent sales speed, margin, and business rules.

Important columns:

| Column | Description |
| --- | --- |
| product_id | Product identifier |
| product_name | Product name |
| category | Product category |
| current_stock | Current stock quantity |
| reorder_level | Minimum stock level |
| avg_daily_sales_30d | Recent average daily sales |
| days_of_stock_remaining | Estimated days before stock runs out |
| gross_margin_percent | Estimated gross margin |
| recommended_order_qty | Suggested reorder quantity |
| priority | HIGH, MEDIUM, or LOW |
| reason | Human-readable reason for recommendation |

Example business questions:

- Which products should be reordered this week?
- Which reorder items are high priority?
- How many units should be ordered?
- Why was this product recommended for reorder?

## Why This Model Is Useful

### Dashboard Reporting

The model separates raw business events from analytics outputs. The dashboard can read ready-made tables such as `inventory_summary`, `business_summary`, and `reorder_recommendations` instead of recalculating every metric on each page.

This makes the dashboard easier to build, faster to load, and easier to explain.

### Reorder Logic

Reorder logic needs product details, stock movement, sales speed, reorder levels, and supplier lead time. The model supports this by connecting:

- `dim_products`
- `dim_suppliers`
- `fact_sales`
- `fact_purchases`
- `inventory_summary`
- `reorder_recommendations`

This makes reorder decisions traceable and practical.

### Profit Analysis

Profit analysis needs sales revenue, estimated product cost, category grouping, and expenses. The model supports this through:

- `dim_products` for product cost and category
- `fact_sales` for revenue and quantity
- `fact_expenses` for operating expenses
- `product_profit_summary`
- `category_profit_summary`
- `business_summary`

This allows the shop owner to review both gross profit and estimated net profit.

### AI Assistant Context

The AI assistant uses this data model to answer structured business questions. For example:

- Reorder questions use `reorder_recommendations` and `inventory_summary`.
- Profit questions use `product_profit_summary`, `category_profit_summary`, and `business_summary`.
- Stock questions use `inventory_summary`.
- Category questions use `category_profit_summary`.

This keeps AI answers grounded in actual analytics tables instead of relying only on unstructured text documents.

