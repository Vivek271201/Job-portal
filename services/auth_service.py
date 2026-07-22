from database.connection import get_connection
from utils.auth_utils import hash_password, verify_password


def register_employer(email: str, password: str) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT employer_id FROM employers WHERE email = %s", (email,))
        if cursor.fetchone():
            raise ValueError("An account with this email already exists.")

        cursor.execute(
            "INSERT INTO employers (email, password_hash) VALUES (%s, %s)",
            (email, hash_password(password)),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def authenticate_employer(email: str, password: str):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM employers WHERE email = %s", (email,))
        employer = cursor.fetchone()
        if not employer or not verify_password(password, employer["password_hash"]):
            return None
        return employer
    finally:
        conn.close()
