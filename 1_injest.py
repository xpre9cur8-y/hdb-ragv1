import requests
import sqlite3
import time

base = "https://data.gov.sg"
path = "/api/action/datastore_search"
url = base + path
headers = {"User-Agent": "Mozilla/5.0"}

all_records = []
batch_size = 5000
total_wanted = 25000

print(f"Fetching {total_wanted} records in batches of {batch_size}...")

for offset in range(0, total_wanted, batch_size): #avoid rate-limiting
    params = {
        "resource_id": "d_8b84c4ee58e3cfc0ece0d773c8ca6abc",
        "limit": batch_size,
        "offset": offset,
        "sort": "month desc"
    }
    res = requests.get(url, params=params, headers=headers)
    print(f"Offset {offset} -> Status code: {res.status_code}")
    res.raise_for_status()

    batch = res.json()["result"]["records"]
    if not batch:
        break
    all_records.extend(batch)
    time.sleep(0.5)  # Brief pause so Data.gov.sg doesn't rate-limit you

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
        storey_range TEXT,
        floor_area_sqm REAL,
        flat_model TEXT,
        remaining_lease TEXT,
        resale_price REAL
    )
""")

for r in all_records:
    cursor.execute("""
        INSERT INTO resale VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        r["month"],
        r["town"],
        r["flat_type"],
        r["block"],
        r["street_name"],
        r["storey_range"],
        float(r["floor_area_sqm"]),
        r["flat_model"],
        r["remaining_lease"],
        float(r["resale_price"])
    ))

conn.commit()
conn.close()
print(f"Done! Saved {len(all_records)} records with expanded columns to hdb.db.")