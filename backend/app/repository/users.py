from app.models.users import UserInDB
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.users import ActivityLogEntry
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

class UserRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["users"]

    async def create_user(self, user: UserInDB) -> str | None:
        try:
            result = await self.collection.insert_one(user.model_dump(exclude={"id"}))
        except DuplicateKeyError:
            return None
        return str(result.inserted_id)



    async def get_user_by_email(self, email: str) -> UserInDB | None:
        user_data = await self.collection.find_one({"email": email})
        if user_data:
            # Convert MongoDB's ObjectId to string for the id field
            user_data["id"] = str(user_data["_id"])
            return UserInDB(**user_data )
        return None 

    async def append_activity_log(self, email:str, entry: ActivityLogEntry) -> None:
        await self.collection.update_one({"email": email}, {"$push": {"activity_log": entry.model_dump()}})