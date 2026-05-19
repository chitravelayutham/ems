VALID_EMPLOYEE = {
    "employeeId": "EMP99999",
    "name": "John Doe Deleted",
    "email": "john.doe@example.com",
    "department": "Engineering Deleted",
    "position": "Software Engineer",
    "status": "Active",
    "createdAt": "2024-06-01T12:00:00Z"
}

# Delete API tests for employees sucessfully returns 204
async def test_delete_employee_success_204(auth_admin_client, test_db):
    # First, create an employee to delete
    response = await auth_admin_client.post("/employees", json=VALID_EMPLOYEE)
    assert response.status_code == 201
    created_employee = response.json()

    # Delete the employee
    response = await auth_admin_client.delete(f"/employees/{created_employee['employeeId']}")
    assert response.status_code == 204

    # Check if the employee is actually deleted from the database
    deleted_employee = await test_db.employees.find_one({"employeeId": created_employee["employeeId"]})
    assert deleted_employee is None