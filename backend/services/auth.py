from db.mongodb import db_client

async def authenticate_user(username, password):
    """Authenticate user against Axis_credentials collection."""
    collection = db_client.async_db["Axis_credentials"]
    user = await collection.find_one({"userId": username, "password": password})
    if user:
        return {"userId": user["userId"]}
    return None
