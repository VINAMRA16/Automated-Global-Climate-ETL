# 🌍 Automated Global Climate ETL Pipeline

An event-driven Data Engineering pipeline designed to extract live weather telemetry for global logistics hubs. The architecture utilizes a dynamic parameters engine to interface with the WeatherAPI, parses multi-level nested JSON responses, and maintains an idempotent state in a local MySQL database.

## 🏗️ Architecture & Engineering Flow

1. **Extract (Dynamic API Interface):** Connects to the WeatherAPI using secure API Key authentication. Replaces hardcoded URL strings with a dynamic `params` dictionary to safely loop through multiple global cities without breaking HTTP request syntax.
2. **Transform (Inception Parsing):** Safely navigates deeply nested JSON architectures (extracting from both `location` and `current` sub-dictionaries) to isolate specific telemetry like temperature, wind speed, and weather conditions.
3. **Load (Idempotent SQL Vault):** - Connects to a local MySQL instance using hidden environment variables loaded via absolute paths.
   - Utilizes `ON DUPLICATE KEY UPDATE` to achieve database idempotency. Instead of ignoring or duplicating data, the pipeline intelligently overwrites existing city rows with the absolute latest weather telemetry.
4. **Automate (Event-Driven Execution):** The entire pipeline is bound to the Windows Task Scheduler, configured to trigger automatically upon user login, eliminating the need for manual execution or expensive cloud compute.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Libraries:** `requests`, `pandas`, `mysql-connector-python`, `python-dotenv`
* **Database:** MySQL
* **Automation:** Windows Task Scheduler (Event-Driven)

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/VINAMRA16/Automated-Global-Climate-ETL.git](https://github.com/VINAMRA16/Automated-Global-Climate-ETL.git)