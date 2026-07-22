from database.connection import get_connection


def get_profile(seeker_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM job_seekers WHERE seeker_id = %s", (seeker_id,))
        return cursor.fetchone()
    finally:
        conn.close()


def update_profile(seeker_id: int, data: dict, resume_path: str = None):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        if resume_path:
            cursor.execute(
                """
                UPDATE job_seekers
                SET full_name = %s, phone = %s, education = %s, skills = %s,
                    experience = %s, address = %s, resume_path = %s
                WHERE seeker_id = %s
                """,
                (
                    data.get("full_name"),
                    data.get("phone"),
                    data.get("education"),
                    data.get("skills"),
                    data.get("experience"),
                    data.get("address"),
                    resume_path,
                    seeker_id,
                ),
            )
        else:
            # No new resume uploaded — keep whatever was on file before.
            cursor.execute(
                """
                UPDATE job_seekers
                SET full_name = %s, phone = %s, education = %s, skills = %s,
                    experience = %s, address = %s
                WHERE seeker_id = %s
                """,
                (
                    data.get("full_name"),
                    data.get("phone"),
                    data.get("education"),
                    data.get("skills"),
                    data.get("experience"),
                    data.get("address"),
                    seeker_id,
                ),
            )
        conn.commit()
    finally:
        conn.close()
