def register_user(client, email="user@example.com"):
    return client.post(
        "/api/register",
        json={
            "firstName": "Test",
            "lastName": "User",
            "email": email,
            "password": "password123",
            "confirmPassword": "password123"
        }
    )


def login_user(client, email="user@example.com"):
    return client.post(
        "/api/login",
        json={
            "email": email,
            "password": "password123"
        }
    )


def test_account_access_without_login(client):
    response = client.get("/api/account")

    assert response.status_code == 401


def test_get_account_details(client):
    register_response = register_user(client)
    account_number = register_response.json["accountNumber"]

    login_user(client)

    response = client.get("/api/account")

    assert response.status_code == 200
    assert response.json["accountNumber"] == account_number
    assert "balance" in response.json


def test_normal_user_cannot_fund_account(client,):
    register_response = register_user(client)
    account_number = register_response.json["accountNumber"]

    login_user(client)

    response = client.post(
        "/api/admin/fund",
        json={
            "accountNumber": account_number,
            "amount": 1000
        }
    )

    assert response.status_code == 403


def test_admin_can_fund_account(client, db_connection):
    register_response = register_user(client)
    account_number = register_response.json["accountNumber"]

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE minibank.users
            SET role = 'admin'
            WHERE email = %s
            """,
            ("user@example.com",)
        )
        
    db_connection.commit()

    login_user(client)

    response = client.post(
        "/api/admin/fund",
        json={
            "accountNumber": account_number,
            "amount": 1000
        }
    )

    assert response.status_code == 200
    assert float(response.json["newBalance"]) == 1000.0