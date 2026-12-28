
def get_user_by_email(cursor, email):
    cursor.execute(
        """
        SELECT id, password_hash
        FROM minibank.users
        WHERE email = %s
        """,
        (email,)
    )

    return cursor.fetchone()


def create_user(cursor, first_name, last_name, email, password_hash):
    cursor.execute(
        """
        INSERT INTO minibank.users
        (first_name, last_name, email, password_hash)
        VALUES (%s, %s, %s, %s)
        RETURNING id
        """,
        (first_name, last_name, email, password_hash)
    )

    return cursor.fetchone()[0]


def get_user_role(cursor, user_id):
    cursor.execute(
        """
        SELECT role
        FROM minibank.users
        WHERE id = %s
        """,
        (user_id,)
    )

    user = cursor.fetchone()

    if user is None:
        return None

    return user[0]
