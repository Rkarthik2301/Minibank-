def create_transfer_transaction(cursor, sender_id, receiver_id, amount):
    cursor.execute(
        """
        INSERT INTO minibank.transactions
        (sender_account_id, recipient_account_id, amount,
         transaction_type, admin_user_id)
        VALUES (%s, %s, %s, 'transfer', NULL)
        """,
        (sender_id, receiver_id, amount)
    )
    
def create_funding_transaction(cursor, recipient_id, amount, admin_user_id):
    cursor.execute(
        """
        INSERT INTO minibank.transactions
        (sender_account_id, recipient_account_id, amount,
         transaction_type, admin_user_id)
        VALUES (NULL, %s, %s, 'funding', %s)
        """,
        (recipient_id, amount, admin_user_id)
    )
    
def get_transactions_for_user(cursor, user_id):
    cursor.execute(
        """
        SELECT
            t.id,
            t.transaction_type,
            t.amount,
            t.created_at,
            CASE
                WHEN t.transaction_type = 'funding'
                    THEN 'credit'
                WHEN t.sender_account_id = own_account.id
                    THEN 'debit'
                ELSE 'credit'
            END AS direction,
            CASE
                WHEN t.transaction_type = 'funding'
                    THEN 'Admin'
                WHEN t.sender_account_id = own_account.id
                    THEN recipient.account_number
                ELSE sender.account_number
            END AS counterparty
        FROM minibank.transactions AS t
        JOIN minibank.accounts AS own_account
            ON (
                own_account.id = t.sender_account_id
                OR own_account.id = t.recipient_account_id
            )
        LEFT JOIN minibank.accounts AS sender
            ON sender.id = t.sender_account_id
        LEFT JOIN minibank.accounts AS recipient
            ON recipient.id = t.recipient_account_id
        WHERE own_account.user_id = %s
        ORDER BY t.created_at DESC, t.id DESC
        LIMIT 50
        """,
        (user_id,)
    )

    return cursor.fetchall()
    