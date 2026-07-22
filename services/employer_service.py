from database.connection import get_connection


# ---------- Company ----------

def get_company_by_employer(employer_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM companies WHERE employer_id = %s", (employer_id,))
        return cursor.fetchone()
    finally:
        conn.close()


def create_company(employer_id: int, data: dict) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO companies (employer_id, company_name, phone, website, location, industry, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                employer_id,
                data["company_name"],
                data.get("phone"),
                data.get("website"),
                data.get("location"),
                data.get("industry"),
                data.get("description"),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def update_company(employer_id: int, data: dict):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE companies
            SET company_name = %s, phone = %s, website = %s, location = %s,
                industry = %s, description = %s
            WHERE employer_id = %s
            """,
            (
                data["company_name"],
                data.get("phone"),
                data.get("website"),
                data.get("location"),
                data.get("industry"),
                data.get("description"),
                employer_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()


# ---------- Jobs ----------

def create_job(employer_id: int, data: dict) -> int:
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT company_id FROM companies WHERE employer_id = %s", (employer_id,))
        company = cursor.fetchone()
        if not company:
            raise ValueError("Add your company profile before posting a job.")

        cursor.execute(
            """
            INSERT INTO jobs (employer_id, company_id, title, description, salary, location,
                               experience, job_type, skills, deadline)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                employer_id,
                company["company_id"],
                data["title"],
                data.get("description"),
                data.get("salary"),
                data.get("location"),
                data.get("experience"),
                data.get("job_type"),
                data.get("skills"),
                data.get("deadline"),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_jobs_by_employer(employer_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM jobs WHERE employer_id = %s ORDER BY created_at DESC",
            (employer_id,),
        )
        return cursor.fetchall()
    finally:
        conn.close()


def get_job_for_employer(employer_id: int, job_id: int):
    """
    Ownership-checked fetch. Returns None if this job doesn't belong to
    this employer — the caller must treat that the same as "not found".
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM jobs WHERE job_id = %s AND employer_id = %s",
            (job_id, employer_id),
        )
        return cursor.fetchone()
    finally:
        conn.close()


def update_job(employer_id: int, job_id: int, data: dict) -> bool:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE jobs
            SET title = %s, description = %s, salary = %s, location = %s,
                experience = %s, job_type = %s, skills = %s, deadline = %s
            WHERE job_id = %s AND employer_id = %s
            """,
            (
                data["title"],
                data.get("description"),
                data.get("salary"),
                data.get("location"),
                data.get("experience"),
                data.get("job_type"),
                data.get("skills"),
                data.get("deadline"),
                job_id,
                employer_id,
            ),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def delete_job(employer_id: int, job_id: int) -> bool:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM jobs WHERE job_id = %s AND employer_id = %s",
            (job_id, employer_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()
