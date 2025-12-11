import pandas as pd
from connection import get_connection

CSV_PATH = "data/raw/claims.csv"

def seed_database():
    df = pd.read_csv(CSV_PATH)
    
    conn = get_connection()
    df.to_sql("claims", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()
