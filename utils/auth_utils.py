import bcrypt
from fastapi import Request


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


class AuthRedirect(Exception):
    """
    Raised by the require_employer / require_seeker dependencies when
    there's no valid session. Caught by a global handler in app.py that
    turns it into a redirect to the right login page.
    """

    def __init__(self, location: str):
        self.location = location


def require_employer(request: Request) -> int:
    """
    FastAPI dependency. Returns the logged-in employer_id from the session,
    or redirects to the employer login page.

    This is the single choke point that enforces the doc's core security
    rule: employer routes must always use the SESSION employer_id, never
    an id taken from the URL or a form field.
    """
    employer_id = request.session.get("employer_id")
    if not employer_id:
        raise AuthRedirect("/employer-auth/login")
    return employer_id


def require_seeker(request: Request) -> int:
    seeker_id = request.session.get("seeker_id")
    if not seeker_id:
        raise AuthRedirect("/seeker-auth/login")
    return seeker_id
