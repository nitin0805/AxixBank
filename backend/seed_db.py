import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
import certifi
from dotenv import load_dotenv

load_dotenv()

async def seed():
    uri = os.getenv("MONGODB_URI")
    db_name = os.getenv("MONGODB_DB_NAME", "AsixTestDB")
    
    client = AsyncIOMotorClient(
        uri, 
        tlsCAFile=certifi.where(),
        tlsAllowInvalidCertificates=True
    )
    db = client[db_name]
    
    # 1. Seed Credentials
    creds_col = db["Axis_credentials"]
    await creds_col.delete_many({})
    await creds_col.insert_many([
        {"userId": "admin", "password": "password123"},
        {"userId": "axis_user", "password": "axis_password"},
        {"userId": "Nitin_G", "password": "Nitin12345"}
    ])
    print("Seeded Axis_credentials")
    
    # 2. Ensure data directory exists and has a sample file
    data_dir = os.path.join(os.getcwd(), "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    sample_file = os.path.join(data_dir, "Axis_Leave_Policy.txt")
    if not os.path.exists(sample_file):
        with open(sample_file, "w") as f:
            f.write("Axis Bank Leave Policy:\n1. Employees are entitled to 20 days of privilege leave per year.\n2. Sick leave of 12 days is provided.\n3. Maternity leave is for 6 months.")
    
    print(f"Sample file created at {sample_file}")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed())
