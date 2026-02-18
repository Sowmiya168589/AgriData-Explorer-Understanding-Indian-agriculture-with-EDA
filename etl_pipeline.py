import pandas as pd
import mysql.connector

# =============================
# CONFIGURATION
# =============================
DATA_FILE = r"D:/sowmiya/Python/agriculture_data.csv"

MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",   # Add password if you have one
    "database": "agriculture_db"
}

# =============================
# LOAD CSV
# =============================
df = pd.read_csv(DATA_FILE)
print("CSV Loaded ✔")

df.columns = df.columns.str.strip()

# =============================
# SELECT CROPS TO TRANSFORM
# =============================
crops = [
    "RICE", "WHEAT", "MAIZE", "BARLEY",
    "CHICKPEA", "GROUNDNUT", "SUGARCANE", "COTTON"
]

records = []

# Convert wide format → long format
for _, row in df.iterrows():
    for crop in crops:

        area_col = f"{crop} AREA (1000 ha)"
        prod_col = f"{crop} PRODUCTION (1000 tons)"
        yield_col = f"{crop} YIELD (Kg per ha)"

        if area_col in df.columns:
            records.append((
                row["State Name"],
                row["Dist Name"],
                int(row["Year"]),
                crop,
                "All",
                float(row.get(area_col, 0) or 0),
                float(row.get(prod_col, 0) or 0),
                float(row.get(yield_col, 0) or 0)
            ))

new_df = pd.DataFrame(records, columns=[
    "state_name", "district_name", "year",
    "crop", "season", "area", "production", "yield_value"
])

new_df.insert(0, "id", range(1, len(new_df) + 1))

print("Transformed rows:", len(new_df))

# =============================
# CREATE DATABASE
# =============================
conn = mysql.connector.connect(
    host=MYSQL_CONFIG["host"],
    user=MYSQL_CONFIG["user"],
    password=MYSQL_CONFIG["password"]
)
cursor = conn.cursor()
cursor.execute("CREATE DATABASE IF NOT EXISTS agriculture_db")
cursor.close()
conn.close()

# =============================
# CONNECT TO DB
# =============================
conn = mysql.connector.connect(**MYSQL_CONFIG)
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS agriculture_data")

cursor.execute("""
CREATE TABLE agriculture_data (
    id INT PRIMARY KEY,
    state_name VARCHAR(100),
    district_name VARCHAR(100),
    year INT,
    crop VARCHAR(100),
    season VARCHAR(50),
    area DOUBLE,
    production DOUBLE,
    yield_value DOUBLE
)
""")

print("Table created ✔")

# =============================
# INSERT DATA IN BATCHES
# =============================
insert_sql = """
INSERT INTO agriculture_data
(id, state_name, district_name, year, crop, season, area, production, yield_value)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""

data = new_df.values.tolist()
batch_size = 5000

for i in range(0, len(data), batch_size):
    batch = data[i:i + batch_size]
    cursor.executemany(insert_sql, batch)
    conn.commit()
    print(f"Inserted {i + len(batch)} rows...")

cursor.execute("SELECT COUNT(*) FROM agriculture_data")
print("Total inserted:", cursor.fetchone()[0])

cursor.close()
conn.close()

print("✅ ETL COMPLETED SUCCESSFULLY")