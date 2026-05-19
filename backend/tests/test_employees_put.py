VALID_EMPLOYEE = {
    "employeeId": "EMP12300",
    "name": "John Doe Updated",
    "email": "john.doe.updated@example.com",
    "department": "Engineering Updated",
    "position": "Software Engineer Updated  ",
    "status": "Active"
}

async def test_update_employee_success(auth_admin_client):
    # First, create an employee to update
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response.status_code == 201
    created_employee = response.json()


    # Then Update the employee's name and email
    updated_data = {
        "employeeId": created_employee["employeeId"],
        "name": "Updated Name",
        "email": "updated.email@example.com"
    }
    response = await auth_admin_client.put(f"/employees/{created_employee['employeeId']}", json=updated_data)
    assert response.status_code == 200

    