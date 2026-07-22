from database.connection import get_connection


try:
    conn = get_connection()

    print("Database connection successful!")

    cursor = conn.cursor()

    cursor.execute("SELECT 1")

    result = cursor.fetchone()

    print("Query result:", result)

    cursor.close()
    conn.close()

except Exception as e:
    print("Database connection failed!")
    print(type(e).__name__)
    print(e)