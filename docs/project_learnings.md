# Project Learnings

## Purpose

This document will track what was learned while building the project. It is useful for portfolio storytelling, interview preparation, and future improvements.

## Planned Learning Areas

### Data Engineering

- Designing a small but realistic retail data pipeline
- Cleaning sales and inventory data with Pandas
- Loading processed data into SQLite
- Creating repeatable ETL scripts
- Validating business data quality

### Business Intelligence

- Building KPIs for sales, profit, and inventory
- Designing useful dashboard pages for a shop owner
- Detecting low-stock and slow-moving products
- Turning raw transactions into business decisions

### AI Engineering

- Building a RAG assistant over business documents
- Creating embeddings and vector indexes
- Connecting structured data with natural language questions
- Designing assistant responses that are clear and grounded in data

### Software Engineering

- Organizing a production-style project structure
- Managing environment variables
- Writing tests with pytest
- Documenting architecture and design decisions

## Notes

This file should be updated throughout the project as implementation decisions are made.

## Version 2 Roadmap

Version 1 is a local prototype that proves the core workflow: generate shop data, run ETL, calculate analytics, show a dashboard, and answer questions with a RAG assistant. Version 2 should focus on making the system more reliable, easier to operate, and closer to a real small-business product.

### 1. Data Engineering

- Move from SQLite to PostgreSQL so the system can support larger data volume, concurrent users, and safer production operations.
- Add Airflow orchestration for scheduled ETL, analytics refreshes, document ingestion, and embedding updates.
- Use dbt for SQL-based transformations, model documentation, lineage, and repeatable analytics table builds.
- Add incremental loading so new sales, purchases, expenses, and inventory changes can be processed without rebuilding everything.
- Add automated data quality checks for null keys, invalid references, duplicate transactions, negative quantities, unusual price changes, and missing supplier data.
- Store data quality results in a table so failures can be reviewed from the dashboard.
- Add clear retry and failure handling for pipeline jobs.

### 2. AI Engineering

- Build a RAG evaluation set with realistic shop owner questions and expected answer criteria.
- Add source citations so each AI answer can show which document or analytics table supported the response.
- Add structured tool calling for tasks such as fetching reorder items, checking low-stock products, calculating category profit, or drafting supplier messages.
- Add a SQL agent for controlled read-only questions against analytics tables.
- Add answer quality monitoring, including unanswered questions, low-confidence answers, and user feedback.
- Version prompts so changes to the system prompt, retrieval prompt, and business context formatting can be tracked.
- Add LLMOps logging for question, retrieved context, selected tool, model response, latency, and error events.
- Add guardrails so the assistant does not invent stock quantities, supplier terms, customer details, or financial results.

### 3. Business Features

- Generate supplier order PDFs or CSV exports from reorder recommendations.
- Draft WhatsApp or Viber-style supplier order messages using recommended products, quantities, and supplier names.
- Add customer purchase history for regular customers, schools, offices, and teachers.
- Add seasonal demand prediction for school opening season, exam periods, holidays, and office purchase cycles.
- Add school season planning views for notebooks, pens, pencils, rulers, erasers, exam pads, and art supplies.
- Add cash flow analysis using sales, expenses, supplier payment terms, and expected reorder costs.
- Add damaged goods and stock adjustment tracking so inventory changes are auditable.
- Add product price change history to understand margin changes over time.

### 4. Productization

- Add user login so shop owners and staff can use separate accounts.
- Add role-based access so staff can view stock and sales while owners can view profit and settings.
- Add multi-shop support for owners with more than one branch.
- Deploy the app to a small cloud environment with managed database backups.
- Add backup and restore for PostgreSQL data, uploaded documents, and vector indexes.
- Add shop setup screens for importing products, suppliers, opening stock, and pricing.
- Add a simple pricing model for Myanmar SMEs, such as a low monthly fee per shop or a one-time setup plus support plan.
- Keep the product lightweight enough for small shops with limited technical support and inconsistent internet access.

Version 2 should avoid adding complexity only for appearance. Each improvement should make the system more useful, more reliable, or easier for a real shop owner to operate.
