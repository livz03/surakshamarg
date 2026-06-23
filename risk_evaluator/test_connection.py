import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

supabase = create_client(url, key)
try:
    response = supabase.table("sensors").select("*").execute()
    print("✅ Connection successful! Sensors:", response.data)
except Exception as e:
    print("❌ Connection failedd:", e)
