from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services import seeker_auth_service

router = APIRouter(prefix="/seeker-auth", tags=["Seeker Auth"])
templates = Jinja2Templates(directory="templates")


@router.get("/register")
def register_form(request: Request):
    return templates.TemplateResponse(request, "auth/seeker_register.html", {"request": request})


@router.post("/register")
def register_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
):
    if password != confirm_password:
        return templates.TemplateResponse(request, 
            "auth/seeker_register.html",
            {"request": request, "error": "Passwords do not match."},
        )
    try:
        seeker_auth_service.register_seeker(email, password)
    except ValueError as e:
        return templates.TemplateResponse(request, 
            "auth/seeker_register.html", {"request": request, "error": str(e)}
        )
    return RedirectResponse(url="/seeker-auth/login", status_code=303)


@router.get("/login")
def login_form(request: Request):
    return templates.TemplateResponse(request, "auth/seeker_login.html", {"request": request})


@router.post("/login")
def login_submit(request: Request, email: str = Form(...), password: str = Form(...)):
    seeker = seeker_auth_service.authenticate_seeker(email, password)
    if not seeker:
        return templates.TemplateResponse(request, 
            "auth/seeker_login.html",
            {"request": request, "error": "Invalid email or password."},
        )
    request.session["seeker_id"] = seeker["seeker_id"]
    return RedirectResponse(url="/seeker/profile", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.pop("seeker_id", None)
    return RedirectResponse(url="/", status_code=303)
