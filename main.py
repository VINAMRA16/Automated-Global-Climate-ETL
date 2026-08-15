import requests
import pandas as pd
import mysql.connector
import os 
from dotenv import load_dotenv

# 1. Absolute Path for Windows Task Scheduler Automation!
current_directory = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_directory, '.env')
load_dotenv(env_path)

def extract_data():
    master_list = []
    base_url = "http://api.weatherapi.com/v1/current.json"
    
    target_cities = ["New York", "London", "Tokyo", "Mumbai", "Sydney"]
    
    print("🌍 Initiating Global Climate Ping...")
    for city in target_cities:
        # 2. Dynamic Params Dictionary
        query_params = {
            "key": os.getenv("WEATHER_API_KEY"),
            "q": city
        }
        
        response = requests.get(base_url, params=query_params)
        data = response.json()
        
        location_data = data.get('location', {})
        current_data = data.get('current', {})

        city_name = location_data.get('name')
        country = location_data.get('country')
        temperature_c = current_data.get('temp_c')
        
        # FIX: Renamed 'condition' to 'condition_text' to avoid SQL errors
        condition_text = current_data.get('condition', {}).get('text')
        
        wind_kph = current_data.get('wind_kph')
        last_updated = current_data.get('last_updated')

        master_list.append({
            'city_name': city_name,
            'country': country,
            'temperature_c': temperature_c,
            'condition_text': condition_text, # Fixed here
            'wind_kph': wind_kph,
            'last_updated': last_updated
        })

    df = pd.DataFrame(master_list)
    df.to_csv("Weather_Backup.csv", index=False, float_format="%.2f")
    return df 

def load_data(df):
    print("🔒 Connecting to climate_vault...")
    try:
        db_connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASS", "")
        )
        cursor = db_connection.cursor()

        cursor.execute("CREATE DATABASE IF NOT EXISTS climate_vault")
        cursor.execute("USE climate_vault")

        # FIX: Changed 'condition' to 'condition_text'
        create_table_query = """
        CREATE TABLE IF NOT EXISTS live_weather (
            city_name VARCHAR(255) PRIMARY KEY,
            country VARCHAR(255),
            temperature_c FLOAT,
            condition_text VARCHAR(255),
            wind_kph FLOAT,
            last_updated DATETIME
        );
        """
        cursor.execute(create_table_query)

        # 3. ON DUPLICATE KEY UPDATE - The Idempotent Database Shield
        insert_query = """
        INSERT INTO live_weather (city_name, country, temperature_c, condition_text, wind_kph, last_updated)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            temperature_c = VALUES(temperature_c),
            condition_text = VALUES(condition_text),
            wind_kph = VALUES(wind_kph),
            last_updated = VALUES(last_updated);
        """

        records_to_insert = []
        for index, row in df.iterrows():
            records_to_insert.append((
                row['city_name'], 
                row['country'], 
                row['temperature_c'], 
                row['condition_text'], # Fixed here
                row['wind_kph'], 
                row['last_updated']
            ))

        cursor.executemany(insert_query, records_to_insert)
        db_connection.commit()

        print(f"🏆 MISSION ACCOMPLISHED! {cursor.rowcount} secure records locked in database.")

    except mysql.connector.Error as db_error:
        print(f"❌ Database Operations Failed: {db_error}")

    finally:
        if "db_connection" in locals() and db_connection.is_connected():
            cursor.close()
            db_connection.close()
            print("🔌 Secure vault session terminated safely.")

# 4. The Clean Command Center
if __name__ == "__main__":
    raw_data = extract_data()
    
    if raw_data is not None and not raw_data.empty:
        load_data(raw_data)
    else:
        print("⚠️ Pipeline Aborted. No data to load.")