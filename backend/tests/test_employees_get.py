VALID_EMPLOYEE = {
    "employeeId": "EMP00100",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "department": "Engineering",
    "position": "Software Engineer",
    "status": "Active"
}

async def test_get_all_employee_success_200(auth_user_client):
    """Test retrieving all employees successfully returns 200"""
    response = await auth_user_client.get("/employees")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    
#Get employee by id test
async def test_get_employee_by_id_success_200(auth_user_client, auth_admin_client):
    """Test retrieving an employee by ID successfully returns 200"""
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response.status_code == 201
    response = await auth_user_client.get("/employees/EMP00100")
    assert response.status_code == 200
    data = response.json()
    assert data["employeeId"] == "EMP00100"
