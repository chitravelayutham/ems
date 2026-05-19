from fastapi import HTTPException, status

from app.models.employees import EmployeeResponse, EmployeeCreate, EmployeeUpdate
from app.repository.employees import EmployeeRepository


class EmployeeController:
    def __init__(self, repo: EmployeeRepository):
        self.repo = repo

    async def get_all_employees(self) -> list[EmployeeResponse]:
        employees = await self.repo.get_all()
        return [EmployeeResponse(**employee) for employee in employees]



    async def create_employee(self, payload: EmployeeCreate) -> EmployeeResponse:
        employee = await self.repo.create(payload)
        if not employee:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, 
                                detail="Employee with this employeeId already exists")
        return EmployeeResponse(**employee)



    async def get_employee(self, employeeId: str) -> EmployeeResponse:
        employee = await self.repo.find_by_employee_id(employeeId)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail="Employee not found")
        return EmployeeResponse(**employee)
    


    async def update_employee(self, employeeId: str, payload: EmployeeUpdate) -> EmployeeResponse:
        existing_employee = await self.repo.find_by_employee_id(employeeId)
        if not existing_employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail="Employee not found")
        
        if employeeId != payload.employeeId:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                                detail="employeeId in the payload does not match the employeeId in the path")
        employee = await self.repo.update(employeeId, payload)
        return EmployeeResponse(**employee)
        
        
    async def delete_employee(self, employeeId: str) -> None:
        existing_employee = await self.repo.find_by_employee_id(employeeId)
        if not existing_employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail="Employee not found")
        await self.repo.delete(employeeId)