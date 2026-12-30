def register_user(client, email="test@example.com",
                  password="password123",
                  confirm_password="password123"):

    return client.post(
        "/api/register",
        json={
            "firstName": "Test",
            "lastName": "User",
            "email": email,
            "password": password,
            "confirmPassword": confirm_password
        }
    )


def login_user(client, email="test@example.com",
               password="password123"):

    return client.post(
        "/api/login",
        json={
            "email": email,
            "password": password
        }
    )


def test_register_success(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json["message"] == "Registration successful"
    assert "accountNumber" in response.json


def test_register_missing_field(client):
    response = client.post(
        "/api/register",
        json={
            "firstName": "Test",
            "lastName": "User",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 400


def test_register_invalid_email(client):
    response = register_user(client, email="invalid-email")

    assert response.status_code == 400


def test_register_short_password(client):
    response = register_user(
        client,
        password="123",
        confirm_password="123"
    )

    assert response.status_code == 400


def test_register_password_mismatch(client):
    response = register_user(
        client,
        password="password123",
        confirm_password="different123"
    )

    assert response.status_code == 400


def test_register_duplicate_email(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 409


def test_login_success(client):
    register_user(client)

    response = login_user(client)

    assert response.status_code == 200
    assert response.json["message"] == "Login successful"


def test_login_wrong_password(client):
    register_user(client)

    response = login_user(client, password="wrongpassword")

    assert response.status_code == 401


def test_account_access_without_login(client):
    response = client.get("/api/account")

    assert response.status_code == 401


def test_logout(client):
    register_user(client)
    login_user(client)

    response = client.post("/api/logout")

    assert response.status_code == 200
    assert response.json["message"] == "Logout successful"

    # Confirm the session is no longer authenticated.
    account_response = client.get("/api/account")

    assert account_response.status_code == 401