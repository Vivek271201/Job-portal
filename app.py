from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from config import settings
from utils.auth_utils import AuthRedirect
from routes import (
    auth_routes,
    seeker_auth_routes,
    employer_routes,
    seeker_routes,
    job_routes,
    application_routes,
)

app = FastAPI(title="Job Portal")

# Cookie-based sessions -> this is what request.session["employer_id"]
# and request.session["seeker_id"] read/write throughout the app.
app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET)

# Public static assets only (CSS, images). Resumes are NOT served from
# here — see routes/employer_routes.py and routes/seeker_routes.py for
# the protected, ownership-checked download routes instead.
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.exception_handler(AuthRedirect)
async def auth_redirect_handler(request: Request, exc: AuthRedirect):
    return RedirectResponse(url=exc.location, status_code=303)


app.include_router(auth_routes.router)
app.include_router(seeker_auth_routes.router)
app.include_router(employer_routes.router)
app.include_router(seeker_routes.router)
app.include_router(job_routes.router)
app.include_router(application_routes.router)


@app.get("/")
def homepage(request: Request):
    return templates.TemplateResponse(request, "home.html", {"request": request})
