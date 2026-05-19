import datetime
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field

StatusLiteral = Literal["Active", "Inactive", "On Leave", "Terminated", "Retired"]

# Request/Response patterns models for Employees collection
class Employee(BaseModel):
    employeeId: str
    name: str
    email: EmailStr
    department: str
    position: str
    status: StatusLiteral = "Active"

class EmployeeCreate(Employee):
    employeeId: str = Field(..., pattern=r"^EMP[0-9]{1,5}$", examples=["EMP12345"])
    name: str = Field(..., min_length=2, examples=["John Doe"])
    email: EmailStr = Field(..., examples=["john.doe@example.com"])
    department: str = Field(..., examples=["Engineering"])
    position: str = Field(..., examples=["Software Engineer"])
    status: StatusLiteral = Field(..., examples=["Active"])
    

class EmployeeUpdate(Employee):
    employeeId: Optional[str] = Field(None, pattern=r"^EMP[0-9]{1,5}$", examples=["EMP12345"])
    name: Optional[str] = Field(None, examples=["John Doe"])
    email: Optional[EmailStr] = Field(None, examples=["john.doe@example.com"])
    department: Optional[str] = Field(None, examples=["Engineering"])
    position: Optional[str] = Field(None, examples=["Software Engineer"])
    status: Optional[StatusLiteral] = Field(None, examples=["Active"])
  

class EmployeeResponse(Employee):   
    createdAt: datetime.datetime
    updatedAt: Optional[datetime.datetime] = None