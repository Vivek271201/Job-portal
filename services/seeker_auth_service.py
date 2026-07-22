from database.connection import get_connection
from utils.auth_utils import hash_password, verify_password


def register_seeker(email: str, password: str) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT seeker_id FROM job_seekers WHERE email = %s", (email,))
        if cursor.fetchone():
            raise ValueError("An account with this email already exists.")

        cursor.execute(
            "INSERT INTO job_seekers (email, password_hash) VALUES (%s, %s)",
            (email, hash_password(password)),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def authenticate_seeker(email: str, password: str):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM job_seekers WHERE email = %s", (email,))
        seeker = cursor.fetchone()
        if not seeker or not verify_password(password, seeker["password_hash"]):
            return None
        return seeker
    finally:
        conn.close()
