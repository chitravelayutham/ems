import pytest
import app.core.settings as settings
from app.db.mongo_db import get_client, get_test_db
from unittest.mock import MagicMock, AsyncMock

# Test cases to verify MongoDB connection and operations
async def test_mongo_connection_ok(test_db): # driving test cases
    # This test will pass if the connection to MongoDB is successful
    assert test_db.name == settings.settings.MONGO_TEST_DB_NAME


async def test_mongo_connection_testdb_ping(test_db):
    # This test will pass if we can ping the MongoDB server
    ping_result = await test_db.command("ping")
    assert ping_result.get("ok") == 1.0
""" 
# This pings dev database
async def test_mongo_connection_ping(client): # a characterization test case === green
    #client = await get_client()
    # This test will pass if we can ping the MongoDB server
    ping_result = await client.admin.command("ping")
    assert ping_result.get("ok") == 1.0 """

# To test document insertion and retrieval
# If document is not inserted, database and collection will not be created, 
# so this also tests the connection and basic operations 
async def test_mongo_connection_test_db_insert_and_find(test_db): 
    # Insert a test document
    test_doc = {"name": "John Doe", "age": 30}
    insert_result = await test_db.test_collection.insert_one(test_doc)
    assert insert_result.inserted_id is not None

    # Retrieve the inserted document
    retrieved_doc = await test_db.test_collection.find_one({"_id": insert_result.inserted_id})
    assert retrieved_doc is not None
    assert retrieved_doc["name"] == "John Doe"
    assert retrieved_doc["age"] == test_doc["age"]  


# Using mock

async def test_mongo_connection_testdb_mock_ping(test_db):
  fake_client = MagicMock() # Create a mock client
  fake_client.admin.command = AsyncMock(return_value={"ok": 1.0}) # Mock the ping command to return a successful response

  result = await fake_client.admin.command("ping") # Call the mocked ping command
  assert result.get("ok") == 1.0 # Assert that the mocked response is as expected