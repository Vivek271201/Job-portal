from database.connection import get_connection


def list_jobs(search: str = None):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        if search:
            like = f"%{search}%"
            cursor.execute(
                """
                SELECT jobs.*, companies.company_name
                FROM jobs
                JOIN companies ON jobs.company_id = companies.company_id
                WHERE jobs.title LIKE %s OR jobs.location LIKE %s OR jobs.skills LIKE %s
                ORDER BY jobs.created_at DESC
                """,
                (like, like, like),
            )
        else:
            cursor.execute(
                """
                SELECT jobs.*, companies.company_name
                FROM jobs
                JOIN companies ON jobs.company_id = companies.company_id
                ORDER BY jobs.created_at DESC
                """
            )
        return cursor.fetchall()
    finally:
        conn.close()


def get_job_details(job_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT jobs.*, companies.company_name, companies.website, companies.industry
            FROM jobs
            JOIN companies ON jobs.company_id = companies.company_id
            WHERE jobs.job_id = %s
            """,
            (job_id,),
        )
        return cursor.fetchone()
    finally:
        conn.close()
