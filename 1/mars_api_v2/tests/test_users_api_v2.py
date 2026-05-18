import requests
import json

BASE_URL = "http://127.0.0.1:8080/api/v2"

def create_test_user():
    user_data = {
        "surname": "Testov",
        "name": "Test",
        "age": 30,
        "position": "engineer",
        "speciality": "testing",
        "address": "module_0",
        "email": "test@mars.org",
        "password": "123456",
        "city_from": "Earth"
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_data)
    if resp.status_code == 201:
        return resp.json()["id"]
    resp_all = requests.get(f"{BASE_URL}/users")
    for u in resp_all.json():
        if u["email"] == "test@mars.org":
            return u["id"]
    return None

def delete_test_user(user_id):
    requests.delete(f"{BASE_URL}/users/{user_id}")

def test_get_all_users():
    resp = requests.get(f"{BASE_URL}/users")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    print("✓ GET /users: статус 200, список пользователей")

def test_get_one_user_valid():
    user_id = create_test_user()
    resp = requests.get(f"{BASE_URL}/users/{user_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == user_id
    assert data["email"] == "test@mars.org"
    print("✓ GET /users/<id>: корректное получение пользователя")

def test_get_one_user_invalid_id():
    resp = requests.get(f"{BASE_URL}/users/99999")
    assert resp.status_code == 404
    assert "error" in resp.json()
    print("✓ GET /users/<id>: неверный id -> 404")

def test_create_user_valid():
    unique_email = f"test_{__import__('time').time()}@example.com"
    user_data = {
        "surname": "Novichok",
        "name": "New",
        "age": 25,
        "position": "pilot",
        "speciality": "navigation",
        "address": "module_2",
        "email": unique_email,
        "password": "secret",
        "city_from": "Moscow"
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_data)
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == unique_email
    assert data["surname"] == "Novichok"
    requests.delete(f"{BASE_URL}/users/{data['id']}")
    print("✓ POST /users: корректное создание пользователя")

def test_create_user_missing_field():
    incomplete = {"surname": "Ivanov", "name": "Ivan"}
    resp = requests.post(f"{BASE_URL}/users", json=incomplete)
    assert resp.status_code == 400
    print("✓ POST /users: отсутствие поля -> 400")

def test_create_user_duplicate_email():
    user_id = create_test_user()
    duplicate = {
        "surname": "Dup",
        "name": "Dup",
        "age": 40,
        "position": "doctor",
        "speciality": "exobiology",
        "address": "module_3",
        "email": "test@mars.org",
        "password": "pass"
    }
    resp = requests.post(f"{BASE_URL}/users", json=duplicate)
    assert resp.status_code == 400
    assert "email already exists" in resp.json().get("error", "").lower()
    delete_test_user(user_id)
    print("✓ POST /users: дубликат email -> 400")

def test_update_user_valid():
    user_id = create_test_user()
    update_data = {"position": "chief engineer", "age": 31}
    resp = requests.put(f"{BASE_URL}/users/{user_id}", json=update_data)
    assert resp.status_code == 200
    data = resp.json()
    assert data["position"] == "chief engineer"
    assert data["age"] == 31
    assert data["email"] == "test@mars.org"
    delete_test_user(user_id)
    print("✓ PUT /users/<id>: частичное обновление прошло успешно")

def test_update_user_invalid_id():
    resp = requests.put(f"{BASE_URL}/users/99999", json={"age": 99})
    assert resp.status_code == 404
    print("✓ PUT /users/<id>: неверный id -> 404")

def test_delete_user_valid():
    user_id = create_test_user()
    resp = requests.delete(f"{BASE_URL}/users/{user_id}")
    assert resp.status_code == 200
    assert resp.json().get("success") == "User deleted"
    get_resp = requests.get(f"{BASE_URL}/users/{user_id}")
    assert get_resp.status_code == 404
    print("✓ DELETE /users/<id>: корректное удаление")

def test_delete_user_invalid_id():
    resp = requests.delete(f"{BASE_URL}/users/99999")
    assert resp.status_code == 404
    print("✓ DELETE /users/<id>: неверный id -> 404")

if __name__ == "__main__":
    test_get_all_users()
    test_get_one_user_valid()
    test_get_one_user_invalid_id()
    test_create_user_valid()
    test_create_user_missing_field()
    test_create_user_duplicate_email()
    test_update_user_valid()
    test_update_user_invalid_id()
    test_delete_user_valid()
    test_delete_user_invalid_id()
    print("\nВсе тесты API v2 успешно пройдены.")