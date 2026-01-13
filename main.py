import requests
import sqlite3 # Import the database library

# URLs
AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
DB_NAME = "weather.db"

def get_area_list():
    """Fetches the list of regions."""
    try:
        response = requests.get(AREA_URL)
        response.raise_for_status()
        data = response.json()
        return data['offices']
    except Exception as e:
        print(f"Error fetching area list: {e}")
        return None

def get_weather_json(region_code):
    """Fetches weather JSON from JMA API."""
    url = FORECAST_URL_TEMPLATE.format(region_code)
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching forecast: {e}")
        return None

# --- NEW DATABASE FUNCTIONS ---

def save_forecast_to_db(area_code, area_name, weather_data):
    """Parses JSON and saves it into SQLite."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        # 1. Save Area (Ignore if it already exists)
        cursor.execute("INSERT OR IGNORE INTO areas (area_code, area_name) VALUES (?, ?)", 
                       (area_code, area_name))

        # 2. Parse Data
        # JMA JSON structure is complex. We extract the first day's forecast.
        report = weather_data[0]
        time_series = report['timeSeries'][0]
        target_date = time_series['timeDefines'][0]
        
        # specific area data
        area_forecast = time_series['areas'][0]
        weather_code = area_forecast['weatherCodes'][0] # e.g., "100"
        weather_text = area_forecast['weathers'][0]     # e.g., "Sunny"

        # Note: We are storing the text description in the 'weather_code' column for simplicity 
        # based on your previous display, or you can store the actual number code.
        # Let's store the text description so it is easy to read.
        
        # 3. Insert Forecast (Replace if updated)
        cursor.execute("""
            INSERT OR REPLACE INTO forecasts 
            (area_code, target_date, weather_code, max_temp, min_temp)
            VALUES (?, ?, ?, ?, ?)
        """, (area_code, target_date, weather_text, None, None)) 
        # We pass None for temps for now to keep it simple and avoid errors

        conn.commit()
        print(f" >> Successfully saved forecast for {area_name} to DB.")
        
    except Exception as e:
        print(f"Error saving to DB: {e}")
    finally:
        conn.close()

def get_forecast_from_db(area_code):
    """Reads the forecast from the Database (NOT the API)."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Join tables to get the area name and forecast data
    query = """
        SELECT areas.area_name, forecasts.target_date, forecasts.weather_code
        FROM forecasts
        JOIN areas ON forecasts.area_code = areas.area_code
        WHERE forecasts.area_code = ?
        ORDER BY target_date DESC
        LIMIT 1
    """
    cursor.execute(query, (area_code,))
    result = cursor.fetchone()
    conn.close()
    return result

# --- MAIN APP ---

def main():
    print("Fetching region list from JMA...")
    offices = get_area_list()
    
    if not offices:
        return

    # Display available regions
    print("\nAvailable Regions:")
    print("-" * 30)
    valid_codes = []
    for code, info in offices.items():
        print(f"{code}: {info['name']}")
        valid_codes.append(code)
    print("-" * 30)
    
    # User Input
    selected_code = input("\nEnter the region code (e.g., 130000 for Tokyo): ").strip()

    if selected_code not in valid_codes:
        print("Invalid code.")
        return

    area_name = offices[selected_code]['name']

    # Step 1: Fetch from API
    print(f"\n1. Fetching data from API for {area_name}...")
    json_data = get_weather_json(selected_code)

    if json_data:
        # Step 2: Save to Database
        save_forecast_to_db(selected_code, area_name, json_data)

        # Step 3: Read from Database (This is the assignment requirement!)
        print("\n2. Reading data from Database...")
        db_data = get_forecast_from_db(selected_code)

        if db_data:
            name, date, weather = db_data
            print("\n" + "="*30)
            print(f"DB FORECAST FOR: {name}")
            print("="*30)
            print(f"Weather: {weather}")
            print(f"Date:   {date}")
            print("="*30 + "\n")
        else:
            print("No data found in database.")

if __name__ == "__main__":
    main()