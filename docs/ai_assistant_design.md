# AI Assistant Design

## Purpose

The AI assistant will help the shop owner ask business questions using natural language. It is not intended to replace the dashboard. Instead, it will make the data easier to explore for users who prefer asking questions instead of filtering charts.

## Example Questions

- What products should I reorder this week?
- Which products have low stock?
- Which notebooks sold the most this month?
- What were my most profitable products?
- Which products are not selling well?
- What does the supplier note say about minimum order quantity?

## RAG Approach

The assistant will use Retrieval-Augmented Generation. This means it will search the shop data and documents first, then use the retrieved information to answer the question.

Planned steps:

1. Load documents from `data/documents/`.
2. Load selected business summaries from SQLite or processed CSV files.
3. Split text into chunks.
4. Convert chunks into embeddings.
5. Store embeddings in ChromaDB or FAISS.
6. Retrieve the most relevant chunks for a user question.
7. Generate an answer using the retrieved context.

## Knowledge Sources

The assistant may use:

- `data/documents/shop_rules.txt` for damaged goods, returns, exchanges, daily sales rules, and stock checking process
- `data/documents/supplier_policy.txt` for supplier order process, payment terms, lead time, and damaged supplier delivery handling
- `data/documents/reorder_guidelines.txt` for reorder decision rules, safety buffer, slow-moving product handling, and school season demand
- `data/documents/customer_service_faq.txt` for common customer service answers
- `data/documents/product_category_notes.txt` for category-specific demand and stocking notes
- Processed analytics files such as inventory summaries, profit summaries, sales summaries, and reorder recommendations

## Questions the Assistant Should Answer

The assistant should answer practical shop questions grounded in the documents and data. Examples include:

- What should we do with damaged notebooks or wet paper?
- Can a customer exchange an opened pen?
- Which products should be reordered this week?
- Why is a product marked high priority for reorder?
- How should we handle slow-moving gift bags?
- Which categories usually sell more during school season?
- What payment terms do suppliers usually offer?
- How should staff check stock before placing an order?
- What products are low in stock or out of stock?
- Which products or categories are most profitable?

For numeric questions, the assistant should use the database or processed analytics outputs instead of relying only on text documents.

## Questions the Assistant Should Not Answer

The assistant should not answer questions that are outside the shop data or documents. It should not:

- Invent supplier prices, customer names, or stock quantities
- Give legal, tax, accounting, or banking advice beyond the project data
- Promise that a supplier will accept a return if the policy does not say so
- Recommend ordering products when there is no sales, inventory, or policy support
- Answer personal customer questions that are not available in the data
- Make final business decisions without explaining the data or policy basis

If the answer is not available, the assistant should say that the information is not found in the current shop data or documents.

## Safety and Accuracy

The assistant should be designed to avoid guessing. If the answer is not found in the data or documents, it should clearly say that the information is not available.

For numeric business questions, the assistant should rely on calculated data from the database or processed files instead of inventing values.

## Optional OpenAI API Usage

The OpenAI API can be used as the language model provider. The project should also be designed so that the language model can be changed later if needed.
