import re
import secrets

import psycopg
from decimal import Decimal, InvalidOperation
from werkzeug.security import generate_password_hash, check_password_hash

from backend.database.connection import get_db_connection
from backend.models.user import get_user_by_email, create_user
from backend.models.account import (
    create_account,
    get_account_by_user_id,
    get_account_by_number_for_update,
    get_accounts_for_transfer,
    update_balance
)
from backend.models.transaction import (
    create_transfer_transaction,
    create_funding_transaction,
    get_transactions_for_user
)


MAX_AMOUNT = Decimal("9999999999999.99")


class BankingError(Exception):
    def __init__(self, message, status_code):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        
def validate_amount(raw_amount):
    if isinstance(raw_amount, bool) or raw_amount is None:
        raise BankingError("Valid amount is required", 400)

    try:
        amount = Decimal(str(raw_amount))
    except (InvalidOperation, ValueError, TypeError):
        raise BankingError("Invalid amount", 400)

    if not amount.is_finite() or amount <= 0:
        raise BankingError("Amount must be positive", 400)

    if amount.as_tuple().exponent < -2:
        raise BankingError(
            "Amount cannot have more than two decimal places", 400
        )

    if amount > MAX_AMOUNT:
        raise BankingError("Amount exceeds the permitted limit", 400)

    return amount


def validate_email(email):
    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if len(email) > 255 or not re.match(email_pattern, email):
        raise BankingError("Invalid email address", 400)
    
def register_user(first_name, last_name, email, password, confirm_password):
    if not all(
        isinstance(value, str) and value.strip()
        for value in (first_name, last_name, email, password, confirm_password)
    ):
        raise BankingError("All registration fields are required", 400)

    first_name = first_name.strip()
    last_name = last_name.strip()
    email = email.strip().lower()

    if len(first_name) > 50 or len(last_name) > 50:
        raise BankingError("Names cannot exceed 50 characters", 400)

    validate_email(email)

    if len(password) < 8 or len(password) > 128:
        raise BankingError("Password must contain 8-128 characters", 400)

    if password != confirm_password:
        raise BankingError("Passwords do not match", 400)

    password_hash = generate_password_hash(password)

    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:

                if get_user_by_email(cursor, email) is not None:
                    raise BankingError("Email already registered", 409)

                user_id = create_user(
                    cursor,
                    first_name,
                    last_name,
                    email,
                    password_hash
                )

                account_number = None

                for attempt in range(5):
                    candidate = str(
                        secrets.randbelow(900000000000) + 100000000000
                    )

                    result = create_account(
                        cursor,
                        user_id,
                        candidate
                    )

                    if result is not None:
                        account_number = result
                        break

                if account_number is None:
                    raise RuntimeError(
                        "Could not generate unique account number"
                    )

        return {"accountNumber": account_number}

    except psycopg.errors.UniqueViolation:
        raise BankingError("Email already registered", 409)
    
    
def authenticate_user(email, password):
    if not isinstance(email, str) or not isinstance(password, str):
        raise BankingError("Invalid input", 400)

    email = email.strip().lower()

    if not email or not password:
        raise BankingError("Email and password are required", 400)

    try:
        validate_email(email)
    except BankingError:
        raise BankingError("Invalid email or password", 401)

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            user = get_user_by_email(cursor, email)

    if user is None:
        raise BankingError("Invalid email or password", 401)

    user_id, stored_hash = user

    if not check_password_hash(stored_hash, password):
        raise BankingError("Invalid email or password", 401)

    return user_id

def get_account_details(user_id):
    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            account = get_account_by_user_id(cursor, user_id)

    if account is None:
        raise BankingError("Account not found", 404)

    return {
        "accountNumber": account[0],
        "balance": str(account[1])
    }
    
def fund_account_services(account_number, raw_amount, admin_user_id):
    if not isinstance(account_number, str) or not account_number.strip():
        raise BankingError("Account number is required", 400)

    account_number = account_number.strip()
    amount = validate_amount(raw_amount)

    with get_db_connection() as connection:
        with connection.cursor() as cursor:

            account = get_account_by_number_for_update(
                cursor,
                account_number
            )

            if account is None:
                raise BankingError("Account not found", 404)

            account_id, current_balance = account
            new_balance = current_balance + amount

            if new_balance > MAX_AMOUNT:
                raise BankingError("Balance limit exceeded", 400)

            update_balance(cursor, account_id, new_balance)

            create_funding_transaction(
                cursor,
                account_id,
                amount,
                admin_user_id
            )

    return {"newBalance": str(new_balance)}

def transfer_money(user_id, recipient, raw_amount):
    if not isinstance(recipient, str) or not recipient.strip():
        raise BankingError("Recipient account is required", 400)

    recipient = recipient.strip()
    amount = validate_amount(raw_amount)

    with get_db_connection() as connection:
        with connection.cursor() as cursor:

            accounts = get_accounts_for_transfer(
                cursor,
                user_id,
                recipient
            )

            sender = next(
                (row for row in accounts if row[1] == user_id),
                None
            )

            receiver = next(
                (row for row in accounts if row[2] == recipient),
                None
            )

            if sender is None:
                raise BankingError("Sender account not found", 404)

            if receiver is None:
                raise BankingError("Recipient account not found", 404)

            sender_id, _, _, sender_balance = sender
            receiver_id, _, _, receiver_balance = receiver

            if sender_id == receiver_id:
                raise BankingError("Cannot transfer to your own account", 400)

            if sender_balance < amount:
                raise BankingError("Insufficient balance", 400)

            new_sender_balance = sender_balance - amount
            new_receiver_balance = receiver_balance + amount

            if new_receiver_balance > MAX_AMOUNT:
                raise BankingError("Recipient balance limit exceeded", 400)

            update_balance(cursor, sender_id, new_sender_balance)
            update_balance(cursor, receiver_id, new_receiver_balance)

            create_transfer_transaction(
                cursor,
                sender_id,
                receiver_id,
                amount
            )

    return {"balance": str(new_sender_balance)}

def get_user_transaction_history(user_id):
    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            rows = get_transactions_for_user(cursor, user_id)

    transactions = []

    for row in rows:
        transactions.append({
            "id": row[0],
            "type": row[1],
            "amount": str(row[2]),
            "date": row[3].isoformat(),
            "direction": row[4],
            "counterparty": row[5]
        })

    return {"transactions": transactions}