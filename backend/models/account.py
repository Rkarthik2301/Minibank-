
def create_account(cursor, user_id, account_number):
    cursor.execute(
        """
        INSERT INTO minibank.accounts
        (user_id, account_number)
        VALUES (%s, %s)
        ON CONFLICT(account_number) DO NOTHING
        RETURNING account_number
        """,
        (user_id, account_number)
    )

    result = cursor.fetchone()

    if result is None:
        return None

    return result[0]


def get_account_by_user_id(cursor, user_id):
    cursor.execute(
        """
        SELECT account_number, balance
        FROM minibank.accounts
        WHERE user_id = %s
        """,
        (user_id,)
    )

    return cursor.fetchone()


def get_account_by_number_for_update(cursor, account_number):
    cursor.execute(
        """
        SELECT id, balance
        FROM minibank.accounts
        WHERE account_number = %s
        FOR UPDATE
        """,
        (account_number,)
    )

    return cursor.fetchone()


def get_accounts_for_transfer(cursor, user_id, recipient):
    cursor.execute(
        """
        SELECT id, user_id, account_number, balance
        FROM minibank.accounts
        WHERE user_id = %s
           OR account_number = %s
        ORDER BY id
        FOR UPDATE
        """,
        (user_id, recipient)
    )

    return cursor.fetchall()


def update_balance(cursor, account_id, new_balance):
    cursor.execute(
        """
        UPDATE minibank.accounts
        SET balance = %s
        WHERE id = %s
        """,
        (new_balance, account_id)
    )
