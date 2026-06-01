# Version 2 Roadmap

## 1. Version 1 Summary

Version 1 is a local portfolio project for a small Myanmar stationary shop. It proves the core workflow from raw data to analytics and AI-assisted business questions.

Version 1 includes:

- Realistic sample data generator
- Raw CSV data files
- ETL pipeline using Python and Pandas
- Data quality checks
- SQLite database
- Analytics tables for inventory, profit, and reorder recommendations
- Streamlit dashboard
- Business documents for shop rules and supplier policies
- Basic RAG assistant using ChromaDB
- AI assistant that combines retrieved documents with structured analytics data
- Pytest tests for important business logic

Version 1 is useful as a local demo and portfolio project. It is not yet a production product.

## 2. Version 2 Goal

The goal of Version 2 is to move the project from a local portfolio project toward a realistic Data + AI product prototype for Myanmar stationary and small retail shops.

Version 2 should stay practical. It should improve reliability, business usefulness, and AI answer quality without adding unnecessary enterprise complexity.

Main goal:

```text
Turn the local analytics demo into a small-shop data product prototype.
```

## 3. Key Upgrades

Version 2 should focus on these upgrades:

- PostgreSQL instead of SQLite
- Incremental loading for new daily sales, purchases, and expenses
- Stronger data quality reporting
- Improved reorder logic using supplier lead time and recent demand
- Supplier analysis
- Cash flow analysis
- AI assistant with clearer document sources
- AI assistant that uses structured business data more intentionally
- Supplier order message generation
- School season planning

## 4. New Architecture

Version 1 architecture:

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

Version 2 proposed architecture:

```text
Raw CSV / Manual Uploads / Business Documents
        |
        v
Python ETL + Incremental Loading
        |
        v
PostgreSQL Database
        |
        +--------------------> Data Quality Reports
        |
        +--------------------> Analytics Tables
        |                       - inventory_summary
        |                       - reorder_recommendations
        |                       - supplier_analysis
        |                       - cash_flow_summary
        |                       - school_season_plan
        |
        +--------------------> Streamlit Dashboard
        |
        +--------------------> RAG AI Assistant
                                - document retrieval
                                - structured data context
                                - source citations
                                - supplier order drafts
```

PostgreSQL is the main infrastructure upgrade. The rest of Version 2 can still be run locally.

## 5. Data Engineering Improvements

### PostgreSQL Migration

Move from `database/retail.db` to PostgreSQL.

Benefits:

- More realistic production-style database
- Better support for larger data
- Better SQL features
- Easier future multi-user support

Planned changes:

- Add PostgreSQL connection settings to `.env.example`
- Create database connection utility
- Replace SQLite loading with PostgreSQL loading
- Keep CSV exports for easy inspection

### Incremental Loading

Version 1 rebuilds tables each time. Version 2 should support loading only new records.

Incremental keys:

- `sale_id` for sales
- `purchase_id` for purchases
- `expense_id` for expenses
- `product_id` for products
- `supplier_id` for suppliers
- `customer_id` for customers

Planned behavior:

- Insert new records
- Update changed dimension records
- Avoid duplicate transactions
- Track load timestamps

### Stronger Data Quality Reporting

Version 1 prints data quality results in the terminal. Version 2 should save quality results to a database table.

Possible table:

- `data_quality_results`

Columns:

- run_id
- run_timestamp
- table_name
- check_name
- status
- issue_count
- message

This allows the dashboard to show data quality status.

### Improved Reorder Logic

Version 1 uses simple reorder rules. Version 2 should improve this while staying understandable.

Additional factors:

- Supplier lead time
- Safety buffer days
- Recent 30-day sales
- School season flag
- Current stock value
- Product margin
- Slow-moving flag

The goal is not perfect forecasting. The goal is a better rule-based recommendation system that a shop owner can understand.

## 6. AI Engineering Improvements

### Document Sources

The assistant should show sources more clearly.

For each answer, show:

- Source document name
- Relevant chunk text
- Whether the answer used structured data

### Structured Data Context

The assistant should use analytics tables depending on the question.

Examples:

- Reorder questions use `reorder_recommendations`
- Low-stock questions use `inventory_summary`
- Profit questions use `business_summary`, `product_profit_summary`, and `category_profit_summary`
- Supplier questions use supplier tables and supplier policy documents
- School season questions use product category notes and school season planning outputs

### Supplier Order Message Generation

The assistant should draft simple supplier order messages.

Example output:

```text
Hello, I would like to order the following items:
- A4 Paper: 20 reams
- Ball Pen Blue: 100 pieces
- Exam Pad: 50 pieces

Please confirm availability, latest price, and delivery date.
Thank you.
```

This should be generated from reorder recommendations, not invented manually.

### Answer Quality Improvements

Version 2 should add a small evaluation set.

Example evaluation questions:

- Which products should I reorder?
- What should I do with damaged goods?
- Which products are slow-moving?
- Which category is most profitable?
- What should I check before ordering from suppliers?

For each question, define what a good answer should include.

## 7. Retail Business Improvements

### Supplier Analysis

Add supplier analytics such as:

- Total purchase amount by supplier
- Number of products supplied
- Average lead time
- Products often reordered from each supplier
- Supplier payment terms

Business questions supported:

- Which supplier do we buy from most?
- Which supplier has long lead time?
- Which supplier should we contact this week?

### Cash Flow Analysis

Add simple cash flow analysis using:

- Sales revenue
- Expenses
- Purchase costs
- Supplier payment terms
- Estimated reorder cost

Business questions supported:

- Can the shop afford this week's reorder list?
- How much cash is needed for high-priority reorders?
- Are expenses reducing profit too much?

### School Season Planning

Add a school season planning output for categories and products that sell more before school opening and exams.

Focus products:

- Notebooks
- Pens
- Pencils
- Erasers
- Rulers
- Exam pads
- Geometry sets
- Art supplies

Business questions supported:

- What should we prepare before school season?
- Which products need higher safety stock during exam season?
- Which categories should be reviewed before school reopening?

## 8. Dashboard Improvements

Version 2 dashboard improvements:

- Add Data Quality page
- Add Supplier Analysis page
- Add Cash Flow page
- Add School Season Planning page
- Improve AI Assistant source display
- Add date filters for sales and profit views
- Add product search filters
- Add supplier filters
- Add export buttons for reorder list and supplier order message

Keep the dashboard simple enough for a shop owner. Avoid too many technical charts.

## 9. Folder Structure Changes

Suggested Version 2 structure:

```text
myanmar-stationary-ai-assistant/
|-- config/
|   `-- settings.py
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- documents/
|-- database/
|   |-- schema/
|   `-- migrations/
|-- src/
|   |-- extract.py
|   |-- transform.py
|   |-- load.py
|   |-- data_quality.py
|   |-- inventory.py
|   |-- profit_analysis.py
|   |-- reorder_engine.py
|   |-- supplier_analysis.py
|   |-- cash_flow.py
|   `-- school_season.py
|-- ai/
|   |-- ingest_documents.py
|   |-- create_embeddings.py
|   |-- business_context.py
|   |-- rag_assistant.py
|   |-- prompts.py
|   `-- evaluation.py
|-- dashboard/
|   `-- app.py
|-- docs/
|-- tests/
`-- README.md
```

The structure should only be changed when the new files are actually added.

## 10. Step-by-Step Implementation Plan

### Step 1: Prepare PostgreSQL

- Add PostgreSQL connection settings to `.env.example`
- Create a database connection helper
- Create schema scripts for dimension, fact, and analytics tables
- Keep SQLite support temporarily if useful for comparison

### Step 2: Update Load Layer

- Modify `src/load.py` to load into PostgreSQL
- Add table creation or schema initialization
- Add safer insert and update behavior

### Step 3: Add Incremental Loading

- Track loaded IDs
- Insert only new fact records
- Update changed dimension records
- Add terminal logs showing inserted and skipped rows

### Step 4: Save Data Quality Results

- Store data quality results in PostgreSQL
- Add a data quality run ID
- Add a dashboard page for quality status

### Step 5: Improve Analytics

- Improve reorder logic
- Add supplier analysis
- Add cash flow summary
- Add school season planning output

### Step 6: Improve AI Assistant

- Add source citations in answers
- Improve structured business context selection
- Add supplier order message generation
- Add a small RAG evaluation file

### Step 7: Improve Dashboard

- Add new pages for data quality, suppliers, cash flow, and school season planning
- Add better filters
- Add export options for supplier orders

### Step 8: Test End-to-End

- Run data generation
- Run ETL
- Run analytics
- Run document ingestion
- Run embeddings
- Run dashboard
- Run pytest

## 11. Risks and Tradeoffs

### PostgreSQL Setup Complexity

PostgreSQL is more realistic than SQLite, but it requires setup. This may make the project harder for beginners to run. Clear setup instructions are important.

### Incremental Loading Complexity

Incremental loading is useful but adds more edge cases. The project must handle duplicate IDs, changed records, and failed runs carefully.

### AI Accuracy

The assistant should not invent facts. Better source display and structured data context will help, but users still need to verify important business decisions.

### Dashboard Complexity

Adding too many pages can make the dashboard harder for a shop owner. Version 2 should prioritize the most useful business views.

### Forecasting Risk

School season planning and demand prediction should start with simple rules. Advanced forecasting should only be added after enough historical data exists.

## 12. Future Version 3 Ideas

Version 3 can explore more production-style capabilities after Version 2 is stable.

Possible Version 3 ideas:

- Multi-shop SaaS-style deployment
- User login and role-based access
- Mobile-friendly dashboard
- Real POS data integration
- Barcode scanning workflow
- Inventory adjustment approval workflow
- Automated supplier order sending
- More advanced demand forecasting
- LLM tool calling with controlled SQL access
- AI answer feedback loop
- Backup and restore automation
- Cloud deployment with monitoring

Version 3 should only be started after Version 2 has a reliable PostgreSQL pipeline, useful dashboard improvements, and a more trustworthy AI assistant.

