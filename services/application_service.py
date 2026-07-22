from database.connection import get_connection


def has_applied(job_id: int, seeker_id: int) -> bool:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT application_id FROM applications WHERE job_id = %s AND seeker_id = %s",
            (job_id, seeker_id),
        )
        return cursor.fetchone() is not None
    finally:
        conn.close()


def apply_to_job(job_id: int, seeker_id: int, resume_path: str = None) -> int:
    # First layer of duplicate-application protection (see doc section 14).
    if has_applied(job_id, seeker_id):
        raise ValueError("You have already applied to this job.")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        # UNIQUE(job_id, seeker_id) in the schema is the second layer.
        cursor.execute(
            "INSERT INTO applications (job_id, seeker_id, resume_path) VALUES (%s, %s, %s)",
            (job_id, seeker_id, resume_path),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_applications_for_seeker(seeker_id: int):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT applications.*, jobs.title, companies.company_name
            FROM applications
            JOIN jobs ON applications.job_id = jobs.job_id
            JOIN companies ON jobs.company_id = companies.company_id
            WHERE applications.seeker_id = %s
            ORDER BY applications.applied_at DESC
            """,
            (seeker_id,),
        )
        return cursor.fetchall()
    finally:
        conn.close()


def get_applications_for_employer_job(employer_id: int, job_id: int):
    """
    Ownership-checked. Only returns applicants if this job actually
    belongs to this employer (doc section 15).
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT applications.*, job_seekers.full_name, job_seekers.email,
                   job_seekers.phone, job_seekers.skills, job_seekers.experience
            FROM applications
            JOIN jobs ON applications.job_id = jobs.job_id
            JOIN job_seekers ON applications.seeker_id = job_seekers.seeker_id
            WHERE jobs.job_id = %s AND jobs.employer_id = %s
            ORDER BY applications.applied_at DESC
            """,
            (job_id, employer_id),
        )
        return cursor.fetchall()
    finally:
        conn.close()


def get_resume_path_for_employer(employer_id: int, application_id: int):
    """
    Ownership-checked. Only returns a resume path if the application
    belongs to a job owned by this employer — this is what the protected
    /employer/applications/{id}/resume route relies on, instead of
    serving resumes from a public static folder.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT applications.resume_path
            FROM applications
            JOIN jobs ON applications.job_id = jobs.job_id
            WHERE applications.application_id = %s AND jobs.employer_id = %s
            """,
            (application_id, employer_id),
        )
        row = cursor.fetchone()
        return row["resume_path"] if row else None
    finally:
        conn.close()


def get_resume_path_for_seeker(seeker_id: int, application_id: int):
    """Same idea as above, but for a seeker downloading their own submitted resume."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT resume_path FROM applications WHERE application_id = %s AND seeker_id = %s",
            (application_id, seeker_id),
        )
        row = cursor.fetchone()
        return row["resume_path"] if row else None
    finally:
        conn.close()

ALLOWED_STATUSES = {"Pending", "Approved", "Rejected"}


def update_application_status(employer_id: int, application_id: int, status: str) -> bool:
    """
    Ownership-checked. Only updates the status if this application belongs
    to a job owned by this employer — the JOIN + WHERE employer_id = %s is
    what stops one employer from approving/rejecting another employer's
    applicants by editing the URL or form.
    """
    if status not in ALLOWED_STATUSES:
        raise ValueError(f"Invalid status: {status}")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE applications
            JOIN jobs ON applications.job_id = jobs.job_id
            SET applications.status = %s
            WHERE applications.application_id = %s AND jobs.employer_id = %s
            """,
            (status, application_id, employer_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()