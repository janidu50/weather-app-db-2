import sqlite3

def init_database():
    # This creates a file named 'weather.db'
    dbname = 'weather.db'
    conn = sqlite3.connect(dbname)
    cur = conn.cursor()

    # 1. Create Areas Table (Stores Area Code & Name)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS areas (
        area_code TEXT PRIMARY KEY,
        area_name TEXT NOT NULL
    );
    """)

    # 2. Create Forecasts Table (Stores weather data)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS forecasts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        area_code TEXT,
        target_date TEXT,
        weather_code TEXT,
        max_temp REAL,
        min_temp REAL,
        FOREIGN KEY(area_code) REFERENCES areas(area_code),
        UNIQUE(area_code, target_date)
    );
    """)

    conn.commit()
    conn.close()
    print("Success! Database 'weather.db' created.")

if __name__ == '__main__':
    init_database()