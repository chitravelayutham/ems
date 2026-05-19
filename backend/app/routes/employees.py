from fastapi import APIRouter, Depends, status
from app.models.employees import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.controller.employees import EmployeeController
from app.dependencies.employees import get_employee_controller
from app.dependencies.users import get_current_user, required_role


router = APIRouter(prefix="/employees", tags=["employees"], dependencies=[Depends(get_current_user)])

@router.get("", status_code=status.HTTP_200_OK, response_model=list[EmployeeResponse])
async def get_all_employees(controller: EmployeeController = Depends(get_employee_controller)) -> list[EmployeeResponse]:
    return await controller.get_all_employees()


@router.post("", status_code=status.HTTP_201_CREATED, response_model=EmployeeResponse, dependencies=[Depends(required_role("admin"))])
async def create_employee(payload: EmployeeCreate, 
                          controller: EmployeeController = Depends(get_employee_controller)) -> EmployeeResponse:
    return await controller.create_employee(payload)


@router.get("/{employeeId}", status_code=status.HTTP_200_OK, response_model=EmployeeResponse)
async def get_employee(employeeId: str, controller: EmployeeController = Depends(get_employee_controller)) -> EmployeeResponse:
    return await controller.get_employee(employeeId)


@router.put("/{employeeId}", status_code=status.HTTP_200_OK, response_model=EmployeeResponse, dependencies=[Depends(required_role("admin"))])
async def update_employee(employeeId: str, payload: EmployeeUpdate,
                          controller: EmployeeController = Depends(get_employee_controller)) -> EmployeeResponse:
    return await controller.update_employee(employeeId, payload)


@router.delete("/{employeeId}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(required_role("admin"))])
async def delete_employee(employeeId: str,
                          controller: EmployeeController = Depends(get_employee_controller)):
    await controller.delete_employee(employeeId)