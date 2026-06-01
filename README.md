# Myanmar Stationary Retail Data + AI Assistant

## One-Line Summary

A practical data engineering, retail analytics, inventory intelligence, BI dashboard, and RAG AI assistant project for a small stationary shop in Myanmar.

## Business Problem

Small stationary and retail shops often manage sales, stock, supplier orders, and profit using notebooks, spreadsheets, or memory. This makes it difficult to answer daily business questions quickly:

- Which products are selling well?
- Which products are low in stock or out of stock?
- Which items are slow-moving?
- How much profit did the shop make?
- What should be reordered this week?
- What do shop rules say about damaged goods, returns, or supplier ordering?

This project builds a local-first analytics system that turns shop data and documents into usable business insight.

## Why This Project Matters

This project is designed around a realistic small-business workflow, not only a technical demo. It shows how data engineering and AI can support practical decisions such as stock checking, reorder planning, profit review, and customer service.

The project demonstrates:

- Data Engineering
- Retail Analytics
- Inventory Intelligence
- RAG AI Assistant
- Business Workflow Automation

## Target Users

- Small stationary shop owners
- Retail staff responsible for stock checking
- Business analysts learning retail analytics
- Data engineering portfolio reviewers
- AI engineers exploring practical RAG use cases

## Features

- Generate realistic Myanmar stationary shop sample data
- Clean and transform raw CSV files with Pandas
- Validate data quality before loading
- Load structured data into SQLite
- Calculate inventory health and stock value
- Detect low-stock, out-of-stock, slow-moving, and fast-moving products
- Calculate product-level and category-level profit
- Create reorder recommendations with priority and reason
- Build a Streamlit dashboard for shop owner analysis
- Ingest business documents for RAG
- Use ChromaDB for local document retrieval
- Combine retrieved documents with structured analytics context
- Provide pytest coverage for core business logic

## Architecture

```text
Raw CSV Data + Business Documents
        |
        v
Data Extraction
        |
        v
Data Cleaning + Transformation
        |
        v
Data Quality Checks
        |
        v
SQLite Database + Processed CSV Files
        |
        +---------------------> Analytics Modules
        |                       - inventory summary
        |                       - profit summaries
        |                       - reorder recommendations
        |
        +---------------------> Streamlit Dashboard
        |
        +---------------------> RAG AI Assistant
                                - document chunks
                                - ChromaDB retrieval
                                - optional OpenAI generation
```

## Data Sources

The project uses generated sample data for a small stationary shop in Myanmar. The data is realistic enough for portfolio development but does not represent a real business.

Raw CSV files:

- `products.csv`
- `suppliers.csv`
- `customers.csv`
- `sales.csv`
- `purchases.csv`
- `expenses.csv`

Business documents:

- `shop_rules.txt`
- `supplier_policy.txt`
- `reorder_guidelines.txt`
- `customer_service_faq.txt`
- `product_category_notes.txt`

## Data Pipeline

The ETL pipeline is split into modular Python files:

- `src/extract.py` loads raw CSV files
- `src/transform.py` cleans and enriches data
- `src/data_quality.py` validates core data rules
- `src/load.py` loads clean tables into SQLite
- `src/run_etl.py` runs the full ETL process

Transformations include:

- Clean column names
- Strip whitespace from text fields
- Standardize product names and categories
- Parse dates
- Fill missing sales customer IDs as `WALK_IN`
- Calculate sales revenue
- Calculate purchase total cost
- Calculate product margin and margin percentage

## Analytics Outputs

The analytics layer creates processed CSV files and SQLite tables:

- `inventory_summary`
- `product_profit_summary`
- `category_profit_summary`
- `business_summary`
- `reorder_recommendations`

Key metrics include:

- Total revenue
- Gross profit
- Total expenses
- Estimated net profit
- Current stock
- Stock status
- Average daily sales over the last 30 days
- Days of stock remaining
- Stock value
- Recommended order quantity
- Reorder priority and reason

## AI Assistant Design

The AI assistant uses a simple RAG architecture:

1. Business documents are loaded from `data/documents/`.
2. Documents are split into chunks and saved to `data/processed/document_chunks.csv`.
3. Chunks are indexed in ChromaDB with `python ai/create_embeddings.py`.
4. User questions retrieve relevant shop document chunks.
5. Structured analytics context is pulled from SQLite based on question keywords.
6. If an OpenAI API key exists in `.env`, the assistant can use OpenAI for generation.
7. If no API key exists, the assistant returns a retrieval-based answer from documents and business context.

The assistant is designed to answer practical questions about:

- Reordering products
- Low-stock and out-of-stock items
- Slow-moving products
- Profit and category performance
- Damaged goods handling
- Supplier ordering rules
- Customer service policies

The assistant should not invent facts, supplier promises, prices, or stock quantities.

## Dashboard Pages

The Streamlit dashboard includes:

1. Business Overview
   - Revenue, gross profit, expenses, net profit, product count, stock alerts, reorder alerts

2. Sales Analysis
   - Daily revenue trend, top selling products, category sales, payment method breakdown

3. Inventory
   - Inventory table, stock status filter, low-stock products, slow-moving products, stock value by category

4. Reorder Recommendations
   - Reorder table, priority filter, recommended quantity, reason, CSV download

5. Profit Analysis
   - Product profit table, category profit table, gross margin by category, top profitable products

6. AI Assistant
   - Business question input, example questions, answer display, retrieved context, structured business context

## Tech Stack

- Python
- Pandas
- SQLite
- Streamlit
- Plotly
- ChromaDB
- OpenAI API optional
- python-dotenv
- pytest

## Folder Structure

```text
myanmar-stationary-ai-assistant/
|-- README.md
|-- requirements.txt
|-- .env.example
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- documents/
|-- database/
|-- notebooks/
|-- src/
|-- ai/
|-- dashboard/
|-- docs/
`-- tests/
```

## How to Run

Recommended Version 1 local run order:

```bash
pip install -r requirements.txt
python src/generate_sample_data.py
python src/run_etl.py
python src/run_analytics.py
python ai/ingest_documents.py
python ai/create_embeddings.py
streamlit run dashboard/app.py
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Generate sample data:

```bash
python src/generate_sample_data.py
```

Run ETL:

```bash
python src/run_etl.py
```

Run analytics:

```bash
python src/run_analytics.py
```

Ingest documents for RAG:

```bash
python ai/ingest_documents.py
```

Create local ChromaDB embeddings:

```bash
python ai/create_embeddings.py
```

Run the AI assistant in terminal:

```bash
python ai/rag_assistant.py
```

Run tests:

```bash
pytest
```

Run the dashboard:

```bash
streamlit run dashboard/app.py
```

## Example Business Questions

- Which products should I reorder this week?
- Which products are slow-moving?
- Which products are out of stock?
- Which category is most profitable?
- Why might profit be low?
- What should I do with damaged goods?
- What should staff check before ordering from suppliers?
- Draft a supplier order message.
- Which products have high stock value but low recent sales?

## Screenshots Placeholder

Screenshots can be added here after running the dashboard:

- Business Overview page
- Sales Analysis page
- Inventory page
- Reorder Recommendations page
- Profit Analysis page
- AI Assistant page

## Future Improvements

- Add real data import templates for shop owners
- Add inventory adjustment and damaged goods tracking
- Add supplier-specific purchase order exports
- Add more robust forecasting for reorder quantity
- Add product search and date filters in the dashboard
- Add authentication for dashboard access
- Add better embedding models for improved retrieval quality
- Add richer AI responses with citations and confidence notes
- Add deployment instructions for a local shop computer or small cloud server

## What I Learned

This project shows how a small retail business workflow can be translated into a data and AI system. Key learning areas include:

- Designing a realistic data model for retail sales, purchases, products, suppliers, customers, and expenses
- Building a repeatable ETL pipeline with validation
- Creating analytics outputs that support real business decisions
- Turning inventory rules into reusable Python logic
- Building a simple but useful reorder recommendation engine
- Designing a dashboard for operational decision-making
- Creating RAG-ready documents and document chunks
- Combining unstructured policy documents with structured analytics data
- Writing tests for business-critical calculations
