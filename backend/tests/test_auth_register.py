
VALID_USER = {"email": "test@example.com", "password": "password123"}

async def test_register_user_with_201_with_email_and_password(client):
    response = await client.post("/auth/register", json=VALID_USER)
    assert response.status_code == 201
    assert "id" in response.json()
    assert response.json()["email"] == VALID_USER["email"]
    assert "password" not in response.json()  # Ensure password is not returned
    assert "hashed_password" not in response.json()  # Ensure hashed password is not returned

async def test_register_stores_hashed_password_in_db(client, test_db):
    # Register a new user
    response = await client.post("/auth/register", json=VALID_USER)
    assert response.status_code == 201

    # Check the database for the stored user
    stored_user = await test_db.users.find_one({"email": VALID_USER["email"]})
    assert stored_user is not None
    assert "hashed_password" in stored_user
    assert stored_user["hashed_password"] != VALID_USER["password"]  # Ensure password is hashed
    assert stored_user["hashed_password"].startswith("$argon2id$")  # Check if it's a argon2id hash

async def test_register_user_with_existing_email_returns_409_conflict(client):
    # Register a new user
    response = await client.post("/auth/register", json=VALID_USER)
    assert response.status_code == 201

    # Attempt to register the same user again
    response = await client.post("/auth/register", json=VALID_USER)
    assert response.status_code == 409
    assert response.json()["detail"] == "User with this email already exists"