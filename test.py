from backend.database.connection import get_db_connection

try:
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT current_database(), current_user;")

    result = cursor.fetchone()

    print("Database:", result[0])
    print("Connected as:", result[1])

    cursor.close()
    connection.close()

    print("Database connection successful")

except Exception as error:
    print("Database connection failed:", error)