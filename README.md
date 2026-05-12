# 🗃️ Project 4 – Text to SQL

> **What it is:** Type a question in plain English and the AI writes and runs the SQL query for you.

## What you learn
- Grounding LLMs with structured/relational data
- How LLMs read and understand database schemas
- Using `create_sql_agent` from LangChain
- Creating and querying a SQLite database

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

The SQLite database (`sample_store.db`) is created automatically on the first run with sample customers, products, and orders.

## Sample questions to try
- "How many customers are there?"
- "Which customer spent the most money?"
- "Show me all Electronics products"
- "How many orders were placed in March 2024?"

## Database schema

| Table | Columns |
|-------|---------|
| customers | id, name, email, city |
| products | id, name, category, price |
| orders | id, customer_id, product_id, quantity, order_date |
