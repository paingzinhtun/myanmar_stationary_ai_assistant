# Architecture

## 1. Overview

The Myanmar Stationary Retail Data + AI Assistant is a local-first analytics system for a small stationary shop in Myanmar. The system turns raw shop data and business documents into clean database tables, analytics outputs, dashboard views, and AI assistant answers.

The current version is intentionally simple and practical. It uses CSV files, Python, Pandas, SQLite, Streamlit, and ChromaDB so the full system can run on a laptop without cloud infrastructure.

Core flow:

```text
Raw CSV + Documents
        |
        v
ETL Pipeline
        |
        v
SQLite Database
        |
        v
Analytics Tables
        |
        +--------------------> Streamlit Dashboard
        |
        +--------------------> RAG AI Assistant
```

## 2. Source Layer

The source layer contains the raw inputs for the system.

Structured data is stored in `data/raw/`:

- `products.csv`
- `suppliers.csv`
- `customers.csv`
- `sales.csv`
- `purchases.csv`
- `expenses.csv`

Unstructured business documents are stored in `data/documents/`:

- Shop rules
- Supplier policy
- Reorder guidelines
- Customer service FAQ
- Product category notes

The project currently uses generated sample data. The generator intentionally includes manageable data quality issues such as inconsistent spacing, missing customer IDs, and category naming inconsistencies.

## 3. ETL Layer

The ETL layer extracts raw data, cleans it, transforms it, validates it, and loads it into SQLite.

Main files:

- `src/extract.py`
- `src/transform.py`
- `src/load.py`
- `src/run_etl.py`

The ETL process:

1. Reads raw CSV files from `data/raw/`.
2. Cleans column names.
3. Strips whitespace from text fields.
4. Standardizes product names and categories.
5. Parses date fields.
6. Fills missing sales customer IDs with `WALK_IN`.
7. Calculates sales revenue.
8. Calculates purchase total cost.
9. Calculates estimated product margin and margin percentage.
10. Saves processed CSV files to `data/processed/`.
11. Loads clean tables into SQLite.

## 4. Data Quality Layer

The data quality layer checks important business rules before the data is used for analytics.

Main file:

- `src/data_quality.py`

Examples of checks:

- Product IDs must not be null.
- Product IDs must be unique.
- Product cost and selling price must be greater than zero.
- Selling price should be greater than cost price.
- Sales quantity must be greater than zero.
- Sales product IDs must exist in the products table.
- Purchase supplier IDs must exist in the suppliers table.
- Expense amounts must be greater than zero.

The quality checks do not stop execution on the first failure. They return clear results with table name, check name, status, issue count, and message.

## 5. Storage Layer

SQLite is used as the local analytical database.

Database file:

- `database/retail.db`

Core loaded tables:

- `dim_products`
- `dim_suppliers`
- `dim_customers`
- `fact_sales`
- `fact_purchases`
- `fact_expenses`

SQLite is a good fit for this version because it is lightweight, easy to inspect, and does not require a server.

## 6. Analytics Layer

The analytics layer creates business-ready outputs from the cleaned database tables.

Main files:

- `src/inventory.py`
- `src/profit_analysis.py`
- `src/reorder_engine.py`
- `src/run_analytics.py`

Analytics tables:

- `inventory_summary`
- `product_profit_summary`
- `category_profit_summary`
- `business_summary`
- `reorder_recommendations`

Key analytics logic:

- Current stock = opening stock + purchases - sales
- Stock status = healthy, low stock, or out of stock
- Average daily sales over the last 30 days
- Days of stock remaining
- Slow-moving and fast-moving flags
- Product and category gross profit
- Estimated net profit
- Reorder priority and recommended order quantity

The analytics outputs are saved to both `data/processed/` and SQLite.

## 7. Dashboard Layer

The dashboard layer gives the shop owner a simple visual interface for business review.

Main file:

- `dashboard/app.py`

Dashboard technology:

- Streamlit
- Plotly
- SQLite reads with caching

Dashboard pages:

- Business Overview
- Sales Analysis
- Inventory
- Reorder Recommendations
- Profit Analysis
- AI Assistant

The dashboard focuses on practical operational decisions: checking profit, identifying stock problems, reviewing reorder recommendations, and asking assistant questions.

## 8. AI/RAG Layer

The AI/RAG layer helps the shop owner ask questions using business documents and structured analytics data.

Main files:

- `ai/ingest_documents.py`
- `ai/prompts.py`
- `ai/business_context.py`
- `ai/rag_assistant.py`

RAG process:

1. Load text documents from `data/documents/`.
2. Split documents into chunks.
3. Save chunks to `data/processed/document_chunks.csv`.
4. Store document chunks in ChromaDB.
5. Retrieve relevant document context for a user question.
6. Pull structured business context from SQLite based on keywords.
7. Generate an answer using OpenAI if an API key is available.
8. If no API key is available, return a retrieval-based answer.

The assistant can answer questions about:

- Reorder recommendations
- Low-stock products
- Slow-moving products
- Profit and margin
- Category performance
- Supplier ordering rules
- Damaged goods and customer service policies

The assistant should avoid inventing facts. If information is not available in the documents or database, it should say so clearly.

## 9. Future Production Architecture

A production version would use more robust infrastructure and stronger operational controls.

Potential future architecture:

```text
POS / Spreadsheet / Supplier Files / Documents
        |
        v
Airflow Orchestration
        |
        v
Raw Storage
        |
        v
dbt Transformations + Data Quality Automation
        |
        v
PostgreSQL / Analytics Warehouse
        |
        +--------------------> FastAPI Backend
        |                       |
        |                       v
        |                  Streamlit or Web App
        |
        +--------------------> Vector Database
                                |
                                v
                           RAG AI Assistant
```

Future production improvements:

- PostgreSQL instead of SQLite for multi-user and larger data workloads
- Airflow for scheduled ETL orchestration
- dbt for SQL-based transformations, testing, and lineage
- FastAPI for a backend API layer
- Cloud deployment for remote access
- User authentication and role-based access
- Monitoring for jobs, dashboard usage, and system health
- LLMOps for prompt versioning, evaluation, logging, and safety checks
- Automated data quality checks with alerts
- Backup and restore strategy for business-critical data
- Audit logs for inventory adjustments, refunds, and reorder decisions

The current version is a portfolio-ready local prototype. The future architecture describes how it could evolve into a more reliable production system.

