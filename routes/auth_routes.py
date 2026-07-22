from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from services import auth_service

router = APIRouter(prefix="/employer-auth", tags=["Employer Auth"])
templates = Jinja2Templates(directory="templates")


@router.get("/register")
def register_form(request: Request):
    return templates.TemplateResponse(request, "auth/employer_register.html", {"request": request})


@router.post("/register")
def register_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
):
    if password != confirm_password:
        return templates.TemplateResponse(request, 
            "auth/employer_register.html",
            {"request": request, "error": "Passwords do not match."},
        )
    try:
        auth_service.register_employer(email, password)
    except ValueError as e:
        return templates.TemplateResponse(request, 
            "auth/employer_register.html", {"request": request, "error": str(e)}
        )
    return RedirectResponse(url="/employer-auth/login", status_code=303)


@router.get("/login")
def login_form(request: Request):
    return templates.TemplateResponse(request, "auth/employer_login.html", {"request": request})


@router.post("/login")
def login_submit(request: Request, email: str = Form(...), password: str = Form(...)):
    employer = auth_service.authenticate_employer(email, password)
    if not employer:
        return templates.TemplateResponse(request, 
            "auth/employer_login.html",
            {"request": request, "error": "Invalid email or password."},
        )
    # Session-based auth per the doc: request.session["employer_id"]
    request.session["employer_id"] = employer["employer_id"]
    return RedirectResponse(url="/employer/dashboard", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.pop("employer_id", None)
    return RedirectResponse(url="/", status_code=303)
