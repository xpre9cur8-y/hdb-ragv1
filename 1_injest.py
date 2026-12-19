import requests
import sqlite3

base = "https://data.gov.sg"
path = "/api/action/datastore_search"
url = base + path

params = {
    "resource_id": "d_8b84c4ee58e3cfc0ece0d773c8ca6abc",
    "limit": 1000,
    "sort": "month desc"
}
headers = {"User-Agent": "Mozilla/5.0"}

print("Fetching data from Data.gov.sg...")
res = requests.get(url, params=params, headers=headers)
print("Status code:", res.status_code)

response = res.json()
records = response["result"]["records"]

# 2. Save into a local SQLite database
conn = sqlite3.connect("hdb.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS resale")
cursor.execute("""
    CREATE TABLE resale (
        month TEXT,
        town TEXT,
        flat_type TEXT,
        block TEXT,
        street_name TEXT,
        floor_area_sqm REAL,
        resale_price REAL
    )
""")

for r in records:
    cursor.execute("""
        INSERT INTO resale VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        r["month"], r["town"], r["flat_type"], r["block"],
        r["street_name"], float(r["floor_area_sqm"]), float(r["resale_price"])
    ))

conn.commit()
conn.close()
print(f"Done! Saved {len(records)} records to hdb.db.")