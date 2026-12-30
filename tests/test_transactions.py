
from decimal import Decimal


def register_user(client, email, first_name):
    return client.post(
        "/api/register",
        json={
            "firstName": first_name,
            "lastName": "User",
            "email": email,
            "password": "password123",
            "confirmPassword": "password123"
        }
    )


def login_user(client, email):
    return client.post(
        "/api/login",
        json={
            "email": email,
            "password": "password123"
        }
    )


def get_balance(client):
    response = client.get("/api/account")
    assert response.status_code == 200
    return Decimal(str(response.json["balance"]))


def test_successful_transfer(client,db_connection):
    
    sender = register_user(client, "sender@example.com", "Sender")
    recipient = register_user(client, "recipient@example.com", "Recipient")

    recipient_account = recipient.json["accountNumber"]

   
    login_user(client, "sender@example.com")

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE minibank.accounts
            SET balance = 5000
            WHERE account_number = %s
            """,
            (sender.json["accountNumber"],)
        )
        
        db_connection.commit()

    response = client.post(
        "/api/transfers",
        json={
            "recipient": recipient_account,
            "amount": 1000
        }
    )

    assert response.status_code == 200
    assert Decimal(str(response.json["balance"])) == Decimal("4000.00")


    sender_balance = get_balance(client)
    assert sender_balance == Decimal("4000.00")


    client.post("/api/logout")
    login_user(client, "recipient@example.com")

    recipient_balance = get_balance(client)
    assert recipient_balance == Decimal("1000.00")


def test_transfer_insufficient_balance(client):
    register_user(client, "sender@example.com", "Sender")
    recipient = register_user(client, "recipient@example.com", "Recipient")

    login_user(client, "sender@example.com")

    response = client.post(
        "/api/transfers",
        json={
            "recipient": recipient.json["accountNumber"],
            "amount": 1000
        }
    )

    assert response.status_code == 400


def test_transfer_invalid_amount(client):
    register_user(client, "sender@example.com", "Sender")
    recipient = register_user(client, "recipient@example.com", "Recipient")

    login_user(client, "sender@example.com")

    response = client.post(
        "/api/transfers",
        json={
            "recipient": recipient.json["accountNumber"],
            "amount": -100
        }
    )

    assert response.status_code == 400


def test_transfer_nonexistent_recipient(client):
    register_user(client, "sender@example.com", "Sender")

    login_user(client, "sender@example.com")

    response = client.post(
        "/api/transfers",
        json={
            "recipient": "999999999999",
            "amount": 100
        }
    )

    assert response.status_code == 404


def test_transfer_to_self(client):
    sender = register_user(client, "sender@example.com", "Sender")

    login_user(client, "sender@example.com")

    response = client.post(
        "/api/transfers",
        json={
            "recipient": sender.json["accountNumber"],
            "amount": 100
        }
    )

    assert response.status_code == 400


def test_transfer_without_login(client):
    response = client.post(
        "/api/transfers",
        json={
            "recipient": "123456789012",
            "amount": 100
        }
    )

    assert response.status_code == 401


def test_transaction_history(client,db_connection):
    sender = register_user(client, "sender@example.com", "Sender")
    recipient = register_user(client, "recipient@example.com", "Recipient")

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE minibank.accounts
            SET balance = 5000
            WHERE account_number = %s
            """,
            (sender.json["accountNumber"],)
        )
        
        db_connection.commit()

    login_user(client, "sender@example.com")

    transfer_response = client.post(
        "/api/transfers",
        json={
            "recipient": recipient.json["accountNumber"],
            "amount": 1000
        }
    )

    assert transfer_response.status_code == 200

    history_response = client.get("/api/transactions")

    assert history_response.status_code == 200
    assert len(history_response.json["transactions"]) == 1

    transaction = history_response.json["transactions"][0]

    assert transaction["type"] == "transfer"
    assert Decimal(str(transaction["amount"])) == Decimal("1000.00")
    assert transaction["direction"] == "debit"
    assert transaction["counterparty"] == recipient.json["accountNumber"]
    
    client.post("/api/logout")
    login_user(client, "recipient@example.com")

    recipient_history = client.get("/api/transactions")

    assert recipient_history.status_code == 200
    assert len(recipient_history.json["transactions"]) == 1

    recipient_transaction = recipient_history.json["transactions"][0]

    assert recipient_transaction["type"] == "transfer"
    assert Decimal(str(recipient_transaction["amount"])) == Decimal("1000.00")
    assert recipient_transaction["direction"] == "credit"
    assert recipient_transaction["counterparty"] == sender.json["accountNumber"]
