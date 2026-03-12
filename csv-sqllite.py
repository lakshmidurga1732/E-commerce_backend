import sqlite3
import pandas as pd

# 1. Load the CSV file
csv_file = "/Users/2000112389/Downloads/myntra_dataset_clipped.csv"
df = pd.read_csv(csv_file)

# 2. Connect to SQLite (creates a new database if it doesn't exist)
db_file = "myntra_products.db"
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# 3. Create the 'products' table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        img TEXT,
        asin TEXT,
        price REAL,
        mrp REAL,
        rating REAL,
        ratingTotal INTEGER,
        discount TEXT,
        seller TEXT,
        purl TEXT,
        description TEXT DEFAULT 'No description available',
        category TEXT
    )
''')

# 4. Insert data into the table
for _, row in df.iterrows():
    # Infer category from product name (first word)
    category = row["name"].split()[0].lower() if pd.notna(row["name"]) else None

    cursor.execute('''
        INSERT INTO products (
            id, name, img, asin, price, mrp, rating, ratingTotal, discount, seller, purl, description, category
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        row["id"],
        row["name"],
        row["img"],
        row["asin"],
        row["price"],
        row["mrp"],
        row["rating"],
        row["ratingTotal"],
        row["discount"],
        row["seller"],
        row["purl"],
        "No description available",  # Default description
        category
    ))

# 5. Commit changes and close the connection
conn.commit()
conn.close()

print(f"Successfully created SQLite database: {db_file}")
