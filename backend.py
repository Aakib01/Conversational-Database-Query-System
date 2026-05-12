# ============================================================
# backend.py – Project 4: Text to SQL
# ============================================================
# This file contains ALL the database and AI / agent logic.
# It has NO Streamlit code — it is pure Python.
# The frontend (app.py) imports and calls these functions.
# ============================================================

import os
import sqlite3
from typing import Dict, Optional
from langchain_groq import ChatGroq
import pandas as pd
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
from langchain_community.llms import Ollama
from groq import Groq


# Path to the SQLite database file (created automatically on first run)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_store.db")


def build_llm(provider: str, model_name: str, api_key: Optional[str]):
    """
    Create and return the appropriate LLM object.

    Args:
        provider:   "groq" or "ollama"
        model_name: e.g. "llama3" or "phi3"
        api_key:    Groq API key (only required when provider="groq")
    """
    if provider == "groq":
        # temperature=0 makes SQL generation deterministic and accurate
        return ChatGroq(groq_api_key=api_key, model_name=model_name, temperature=0)
    else:
        return Ollama(model=model_name, temperature=0)


def create_sample_database():
    """
    Create a sample e-commerce SQLite database with dummy data.

    Tables created:
      - customers  (id, name, email, city)
      - products   (id, name, category, price)
      - orders     (id, customer_id, product_id, quantity, order_date)

    This function is safe to call multiple times — if the DB file
    already exists it returns immediately without doing anything.
    """
    if os.path.exists(DB_PATH):
        return  # Already created, nothing to do

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            city TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL
        )
    """)

    # Orders link customers to products
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER REFERENCES customers(id),
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER,
            order_date TEXT
        )
    """)

    customers = [
        (1, "Alice Johnson", "alice@email.com", "New York"),
        (2, "Bob Smith",     "bob@email.com",   "Los Angeles"),
        (3, "Carol White",   "carol@email.com",  "Chicago"),
        (4, "David Brown",   "david@email.com",  "Houston"),
        (5, "Eva Green",     "eva@email.com",    "Phoenix"),
    ]
    cursor.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers)

    products = [
        (1, "Laptop",     "Electronics", 999.99),
        (2, "Phone",      "Electronics", 599.99),
        (3, "Headphones", "Electronics", 149.99),
        (4, "Desk",       "Furniture",   299.99),
        (5, "Chair",      "Furniture",   199.99),
        (6, "Book",       "Education",    19.99),
    ]
    cursor.executemany("INSERT INTO products VALUES (?,?,?,?)", products)

    orders = [
        (1,  1, 1, 1, "2024-01-10"),
        (2,  1, 3, 2, "2024-01-15"),
        (3,  2, 2, 1, "2024-02-01"),
        (4,  2, 5, 2, "2024-02-14"),
        (5,  3, 1, 1, "2024-03-05"),
        (6,  3, 4, 1, "2024-03-10"),
        (7,  4, 6, 3, "2024-03-20"),
        (8,  5, 2, 2, "2024-04-01"),
        (9,  5, 3, 1, "2024-04-05"),
        (10, 1, 2, 1, "2024-04-10"),
    ]
    cursor.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders)

    conn.commit()
    conn.close()


def get_table_preview() -> Dict[str, pd.DataFrame]:
    """
    Read the first 3 rows from each table and return them as DataFrames.

    Returns:
        A dict mapping table name → DataFrame, e.g.
        {"customers": <DataFrame>, "products": <DataFrame>, "orders": <DataFrame>}
    """
    conn = sqlite3.connect(DB_PATH)
    previews = {}
    for table in ["customers", "products", "orders"]:
        previews[table] = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 3", conn)
    conn.close()
    return previews


def ask_database(llm, question: str) -> str:
    """
    Convert a plain-English question into SQL, run it, and return the answer.

    How it works:
      1. SQLDatabase reads the schema (table names, columns, types)
      2. create_sql_agent builds an agent that:
           a. Looks at the schema
           b. Writes a SQL query for the question
           c. Executes the query
           d. Returns a plain-English answer
      3. We return the agent's output string

    Args:
        llm:      A LangChain LLM instance (from build_llm).
        question: The user's plain-English question.

    Returns:
        The answer as a plain string.
    """
    # SQLDatabase wraps our SQLite file so LangChain can inspect its schema
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")

    # create_sql_agent wires the LLM to the database
    agent = create_sql_agent(
    llm=llm,
    db=db,
    verbose=True,
    agent_executor_kwargs={
        "handle_parsing_errors": True
    }
)
    result = agent.invoke({"input": question})

    return result["output"]
