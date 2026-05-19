import datetime

from pymongo.errors import DuplicateKeyError
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.employees import EmployeeCreate, EmployeeUpdate


class EmployeeRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def get_all(self) -> list[dict]:
        employees = await self.db.employees.find().to_list(length=None)
        return employees

    async def create(self, payload: EmployeeCreate) -> dict | None:
        employee = payload.model_dump()
        employee["createdAt"] = datetime.datetime.now(datetime.timezone.utc)
        try:
             result = await self.db.employees.insert_one(employee)
        except DuplicateKeyError:
            return None
        employee["id"] = str(result.inserted_id)
        return employee
    
    async def update(self, employeeId: str, payload: EmployeeUpdate) -> dict:
        update_data = payload.model_dump(exclude_none=True) # Exclude fields that are None (not provided in the update)
        update_data["updatedAt"] = datetime.datetime.now(datetime.timezone.utc)
        result = await self.db.employees.find_one_and_update(
            {"employeeId": employeeId},
            {"$set": update_data},
            return_document=True
        )
        return result
    
    async def delete(self, employeeId: str) -> None:
        await self.db.employees.delete_one({"employeeId": employeeId})
    
    #find an employee by employeeId
    async def find_by_employee_id(self, employeeId: str) -> dict | None: 
        return await self.db.employees.find_one({"employeeId": employeeId})
    
