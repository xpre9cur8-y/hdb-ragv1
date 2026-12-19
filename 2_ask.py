import os
import sqlite3
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")

subdomain = "generativelanguage"
domain = "googleapis.com"
path = "/v1beta/models/gemini-3.5-flash-lite:generateContent"
URL = f"https://{subdomain}.{domain}{path}?key={API_KEY}"

def call_gemini(prompt: str, temperature: float = 0.0) -> str:
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature}
    }
    response = requests.post(URL, json=payload)
    response.raise_for_status()
    return response.json()["candidates"][0]["content"]["parts"][0]["text"]

def ask_hdb(question: str):
    if not API_KEY:
        print("Error: GEMINI_API_KEY not found. Run: export GEMINI_API_KEY='your_key'")
        return

    # STEP 1: Ask Gemini to translate English into SQL
    sql_prompt = f"""
    You are a SQLite expert. Convert the user's question into a single SQL SELECT query.
    Table name: resale
    Columns: month (YYYY-MM), town (UPPERCASE, e.g. 'SENGKANG', 'PUNGGOL'), flat_type (UPPERCASE, e.g. '4 ROOM'), block, street_name, floor_area_sqm, resale_price.
    Rules: Return ONLY the raw SQL query. No markdown, no explanations. Limit to 10 rows.
    Question: {question}
    """
    sql_query = call_gemini(sql_prompt, temperature=0.0)
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
    print(f"\n[Generated SQL]: {sql_query}")

    # STEP 2: Run the SQL against your local SQLite database
    conn = sqlite3.connect("hdb.db")
    cursor = conn.cursor()
    try:
        rows = cursor.execute(sql_query).fetchall()
    except Exception as e:
        print(f"SQL Error: {e}")
        return
    finally:
        conn.close()

    if not rows:
        print("No matching flats found.")
        return

    # STEP 3: Feed the retrieved rows back to Gemini to write a natural answer
    answer_prompt = f"""
    Answer the user's question using ONLY the following HDB transaction rows:
    {rows}
    
    Rules: Cite exact block numbers, street names, months, and prices. Do not make up any numbers.
    Question: {question}
    """
    final_answer = call_gemini(answer_prompt, temperature=0.2)
    print(f"\n[Answer]:\n{final_answer}")

if __name__ == "__main__":
    user_q = input("Ask about HDB resale prices: ")
    ask_hdb(user_q)