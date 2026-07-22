# Job Portal

A FastAPI job portal with separate employer and job-seeker auth, session-based
access control, and raw SQL via `mysql-connector-python`.

## Project layout

```
database/    -> DB connection + schema.sql
routes/      -> HTTP layer (one file per feature area)
services/    -> business logic + ownership checks + raw SQL queries
utils/       -> password hashing, session auth dependencies
templates/   -> Jinja2 HTML templates (Tailwind via CDN)
static/      -> public assets (CSS/images) — nothing sensitive
uploads/     -> private resume storage — never served directly, only through
                a protected, ownership-checked download route
```

## Local setup (XAMPP + MySQL)

1. Start MySQL in XAMPP.
2. Create the database and tables:
   ```
   mysql -u root -p < database/schema.sql
   ```
3. Create a virtual environment and install dependencies:
   ```
   python -m venv venv
   venv\Scripts\activate        (Windows)
   source venv/bin/activate     (Mac/Linux)
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` (already done for you here) and adjust
   `DB_USER` / `DB_PASSWORD` if your XAMPP MySQL isn't the default `root`
   with no password.
5. Run the app:
   ```
   uvicorn app:app --reload
   ```
6. Visit `http://127.0.0.1:8000`.

## How auth works

- Employer session: `request.session["employer_id"]`
- Seeker session: `request.session["seeker_id"]`
- These are two separate cookies-worth of session data — a logged-in
  employer and a logged-in seeker are tracked independently, never mixed
  into one generic `user_id`.
- Every route that touches an employer's own data (`/employer/jobs/...`,
  `/employer/company/...`) re-derives the owner from the session, not from
  the URL. See `services/employer_service.py` — every query includes
  `WHERE employer_id = %s`, sourced from the session, never from a form
  field or URL parameter.

## Resume file access

Resumes are saved under `uploads/resumes/`, which is **not** mounted as a
static folder. The only way to download one is through:

- `/employer/applications/{application_id}/resume` (employer, ownership-checked)
- `/seeker/applications/{application_id}/resume` (seeker, ownership-checked)

Both routes verify the requester actually owns that application/job before
returning the file.

## Deploying (Render + TiDB Cloud)

1. Create a TiDB Cloud cluster, then run `database/schema.sql` against it
   (TiDB is MySQL-wire-compatible).
2. On Render, create a new Web Service pointing at this repo.
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
3. Set the environment variables from `.env.example` in Render's dashboard
   (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_SSL_CA` if
   your cluster needs it, and a real random `SESSION_SECRET`).

**Important:** Render's filesystem is ephemeral — anything written to
`uploads/resumes/` at runtime is wiped on every redeploy or restart. This
skeleton works as-is for coursework/demo purposes, but for a real deployment
you'd want to move resume storage to something persistent (a Render Disk or
S3-compatible storage) instead of local disk.

## Notes on a couple of small design choices

- `templates/employer/company_list.html` and a separate `add_seeker.html`
  from the original file tree were intentionally left out / merged — there's
  no "browse all companies" feature in the workflow, and `add_profile.html`
  already handles both first-time profile creation and later edits, so a
  second near-duplicate template wasn't needed.
- Employer registration only asks for email/password. Company details are
  filled in afterward on `/employer/company/add`, mirroring how seeker
  registration is separate from seeker profile completion.
