import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

db_url = os.environ.get("DATABASE_URL")
if not db_url or "mysql+pymysql://" not in db_url:
    print("❌ Invalid or missing DATABASE_URL in .env")
    exit(1)

# Extract connection details
# Format: mysql+pymysql://user:password@host:port/dbname
try:
    parts = db_url.split("://")[1]
    credentials_host = parts.split("@")
    credentials = credentials_host[0].split(":")
    user = credentials[0]
    password = credentials[1] if len(credentials) > 1 else ""
    
    host_db = credentials_host[1].split("/")
    host_port = host_db[0].split(":")
    host = host_port[0]
    port = int(host_port[1]) if len(host_port) > 1 else 3306
    dbname = host_db[1]
except Exception as e:
    print(f"❌ Error parsing DATABASE_URL: {e}\nMake sure it is in format: mysql+pymysql://user:password@host:port/dbname")
    exit(1)

print(f"Connecting to MySQL at {host}:{port} as {user}...")

try:
    # Connect without database first
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password
    )
    cursor = conn.cursor()
    
    # Create database if not exists
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {dbname}")
    print(f"✅ Database '{dbname}' checked/created successfully!")
    
    cursor.close()
    conn.close()

    print("\nNext: Run `python App.py` to create tables and seed initial data.")

except pymysql.MySQLError as e:
    print(f"❌ MySQL Error: {e}")
    print("\nPlease verify your credentials in .env and ensure your MySQL server is running.")
