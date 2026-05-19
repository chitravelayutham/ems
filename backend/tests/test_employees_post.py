
VALID_EMPLOYEE = {
    "employeeId": "EMP12345",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "department": "Engineering",
    "position": "Software Engineer",
    "status": "Active"
}

# Success 201 
async def test_create_employee_returns_status_201_and_shape(auth_admin_client, test_db):
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    data = response.json()
    assert data["employeeId"] == VALID_EMPLOYEE["employeeId"]
    assert data["name"] == VALID_EMPLOYEE["name"]   
    assert data["email"] == VALID_EMPLOYEE["email"]
    assert data["department"] == VALID_EMPLOYEE["department"]
    assert data["position"] == VALID_EMPLOYEE["position"]
    assert data["status"] == VALID_EMPLOYEE["status"]
    assert response.status_code == 201

# Persistence test - check if the employee is actually stored in the database
async def test_create_employee_persistence(auth_admin_client, test_db):
    #Add createdAt field to the valid employee data for comparison
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response.status_code == 201

    # Check if the employee is actually stored in the database
    stored_employee = await test_db.employees.find_one({"employeeId": VALID_EMPLOYEE["employeeId"]})
    assert stored_employee is not None
    assert stored_employee["name"] == VALID_EMPLOYEE["name"]
    assert stored_employee["email"] == VALID_EMPLOYEE["email"]
    assert stored_employee["department"] == VALID_EMPLOYEE["department"]
    assert stored_employee["position"] == VALID_EMPLOYEE["position"]
    assert stored_employee["status"] == VALID_EMPLOYEE["status"]
    
   # assert stored_employee["createdAt"] == VALID_EMPLOYEE["createdAt"] 
   # Re-check on Pydantic model - Day 5

# Validation test - missing required field
async def test_create_employee_missing_required_field(auth_admin_client):
    invalid_employee = VALID_EMPLOYEE.copy()
    del invalid_employee["employeeId"]  # Remove required field

    response = await auth_admin_client.post("/employees", json=invalid_employee)
    assert response.status_code == 422  # Unprocessable Entity

# Validation test - None for employeeid required field
async def test_create_employee_none_required_field(auth_admin_client):
    invalid_employee = VALID_EMPLOYEE.copy()
    invalid_employee["employeeId"] = None  # Set required field to None

    response = await auth_admin_client.post("/employees", json=invalid_employee)
    assert response.status_code == 422  # Unprocessable Entity

# Validation test - invalid email format
async def test_create_employee_invalid_email(auth_admin_client):
    invalid_employee = VALID_EMPLOYEE.copy()
    invalid_employee["email"] = "invalid-email"  # Invalid email format

    response = await auth_admin_client.post("/employees", json=invalid_employee)
    assert response.status_code == 422  # Unprocessable Entity
    assert "email" in response.json()["detail"][0]["loc"]  
    # Check if the error is related to the email field and not other fields in the schema/model

# Validation test - short name field
async def test_create_employee_short_name(auth_admin_client):
    invalid_employee = VALID_EMPLOYEE.copy()
    invalid_employee1 = VALID_EMPLOYEE.copy()
    invalid_employee2 = VALID_EMPLOYEE.copy()
    invalid_employee["name"] = ""  # Empty name
    invalid_employee1["name"] = "A"  # Too short name
    invalid_employee2["name"] = "AB"  # Allowed short name

    response = await auth_admin_client.post("/employees", json=invalid_employee)
    response1 = await auth_admin_client.post("/employees", json=invalid_employee1)
    response2 = await auth_admin_client.post("/employees", json=invalid_employee2)

    assert response.status_code == 422  # Unprocessable Entity
    assert response1.status_code == 422  # Unprocessable Entity
    assert response2.status_code == 201  # Created

    assert "name" in response.json()["detail"][0]["loc"]  
    assert "name" in response1.json()["detail"][0]["loc"]  
    # Check if the error is related to the name field and not other fields in the schema/model

# Duplicate employeeId test - should return 409 Conflict
async def test_create_employee_duplicate_employeeId(auth_admin_client):
    # First, create an employee with a specific employeeId
    response1 = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response1.status_code == 201

    # Try to create another employee with the same employeeId
    response2 = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response2.status_code == 409  # Conflict

# Test duplicate check with HTTPException
async def test_create_employee_duplicate_check_raises_409(auth_admin_client, test_db):
    """Verify HTTPException with 409 status when duplicate employeeId exists"""
    # First create
    await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    # Second attempt with same ID
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]

# Test response model transformation
async def test_create_employee_response_contains_all_fields(auth_admin_client, test_db):
    """Verify EmployeeResponse includes all required fields"""
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    data = response.json()
    assert "employeeId" in data
    assert "name" in data
    assert "email" in data
    assert "department" in data
    assert "position" in data
    assert "status" in data
    assert "createdAt" in data

