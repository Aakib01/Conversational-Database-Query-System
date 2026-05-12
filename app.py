# ============================================================
# app.py – Project 4: Text to SQL  (FRONTEND)
# ============================================================
# This file contains ONLY the Streamlit UI code.
# All database creation and SQL agent logic lives in backend.py.
#
# How to run:
#   1. pip install -r requirements.txt
#   2. streamlit run app.py
#   (The SQLite database is created automatically on first run)
# ============================================================

from langchain_groq import ChatGroq
from langchain_groq import ChatGroq
import streamlit as st
from backend import (  # import database + AI logic from backend module
    build_llm,
    create_sample_database,
    get_table_preview,
    ask_database,
)

# ── Page setup ──────────────────────────────────────────────
st.set_page_config(page_title="Text to SQL", page_icon="🗃️")
st.title("🗃️ Text to SQL")
st.write("Ask questions in plain English — I'll write and run the SQL for you!")

# ── Sidebar settings ─────────────────────────────────────────
st.sidebar.header("⚙️ Settings")
llm_choice = st.sidebar.radio(
    "Choose your AI model:",
    ["Groq (needs API key)", "Ollama (runs locally, free)"],
)

if llm_choice == "Groq (needs API key)":
    apikey = st.secrets["GROQ_API_KEY"]
    api_key = st.sidebar.text_input("Groq API Key", type="password", value=apikey)
    model_name = st.sidebar.selectbox(
        "Model",
        [
            "llama-3.3-70b-versatile",
            "llama3-8b-8192",
            "mixtral-8x7b-32768"
        ]
    )    
    provider = "groq"
    llm = ChatGroq(
        groq_api_key=api_key,
        model_name=model_name,
        temperature=0
    )
else:
    api_key = None
    model_name = st.sidebar.text_input("Ollama model name", value="phi3:mini")
    provider = "ollama"

# ── Create the sample DB (backend logic, runs once) ──────────
create_sample_database()

# ── Show database schema ─────────────────────────────────────
with st.expander("🗄️ View database tables"):
    # get_table_preview() is defined in backend.py
    previews = get_table_preview()
    for table_name, df in previews.items():
        st.write(f"**{table_name}**")
        st.dataframe(df)

# ── Sample questions ─────────────────────────────────────────
st.subheader("💡 Try these questions:")
sample_questions = [
    "How many customers are there?",
    "Which city has the most customers?",
    "What is the most expensive product?",
    "Show me all Electronics products",
    "Which customer spent the most money?",
    "How many orders were placed in March 2024?",
]
for q in sample_questions:
    if st.button(q):
        st.session_state["user_question"] = q

# ── Main input ───────────────────────────────────────────────
question = st.text_input(
    "Your question:",
    value=st.session_state.get("user_question", ""),
    placeholder="e.g. Show me top 3 customers by number of orders",
)

if st.button("Generate & Run SQL 🚀"):
    if not question.strip():
        st.warning("Please enter a question!")
    elif provider == "openai" and not api_key:
        st.warning("Please enter your OpenAI API key in the sidebar.")
    else:
        with st.spinner("Converting your question to SQL and running it..."):
            # Build LLM then delegate everything to backend
            llm = build_llm(provider, model_name, api_key)
            answer = ask_database(llm, question)

        st.success("Done!")
        st.subheader("💬 Answer:")
        st.write(answer)

# ── How it works explainer ───────────────────────────────────
with st.expander("ℹ️ How does Text-to-SQL work?"):
    st.write(
        """
        1. **Schema reading** – LangChain reads your database structure (table names, columns, types)
        2. **Prompt building** – It tells the LLM: "Here is the schema. Write SQL to answer: [your question]"
        3. **SQL generation** – The LLM writes a SQL query
        4. **Execution** – The query runs against the real database
        5. **Answer** – The result is explained back to you in plain English

        No SQL knowledge needed — just ask in plain English!
        """
    )
