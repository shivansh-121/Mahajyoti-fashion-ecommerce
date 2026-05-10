import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

db_url = os.environ.get("DATABASE_URL")
print(f"Testing connection for: {db_url}")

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
    
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password
    )
    print("✅ Connection connected successfully!")
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
