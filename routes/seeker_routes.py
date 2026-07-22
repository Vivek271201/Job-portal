import os
import uuid

from fastapi import APIRouter, Request, Form, Depends, UploadFile, File
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates

from config import settings
from utils.auth_utils import require_seeker
from services import seeker_service, application_service

router = APIRouter(prefix="/seeker", tags=["Seeker"])
templates = Jinja2Templates(directory="templates")


@router.get("/profile")
def profile(request: Request, seeker_id: int = Depends(require_seeker)):
    seeker = seeker_service.get_profile(seeker_id)
    return templates.TemplateResponse(request, 
        "job_seekers/seeker_profile.html", {"request": request, "seeker": seeker}
    )


@router.get("/add")
def add_profile_form(request: Request, seeker_id: int = Depends(require_seeker)):
    seeker = seeker_service.get_profile(seeker_id)
    return templates.TemplateResponse(request, 
        "job_seekers/add_profile.html", {"request": request, "seeker": seeker}
    )


@router.post("/add")
def add_profile_submit(
    request: Request,
    seeker_id: int = Depends(require_seeker),
    full_name: str = Form(...),
    phone: str = Form(""),
    education: str = Form(""),
    skills: str = Form(""),
    experience: str = Form(""),
    address: str = Form(""),
    resume: UploadFile = File(None),
):
    resume_path = None
    if resume and resume.filename:
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        ext = os.path.splitext(resume.filename)[1]
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(settings.UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(resume.file.read())
        resume_path = filepath

    seeker_service.update_profile(
        seeker_id,
        {
            "full_name": full_name,
            "phone": phone,
            "education": education,
            "skills": skills,
            "experience": experience,
            "address": address,
        },
        resume_path=resume_path,
    )
    return RedirectResponse(url="/seeker/profile", status_code=303)


@router.get("/applications")
def my_applications(request: Request, seeker_id: int = Depends(require_seeker)):
    applications = application_service.get_applications_for_seeker(seeker_id)
    return templates.TemplateResponse(request, 
        "applications/my_applications.html", {"request": request, "applications": applications}
    )


@router.get("/applications/{application_id}/resume")
def download_my_resume(application_id: int, seeker_id: int = Depends(require_seeker)):
    resume_path = application_service.get_resume_path_for_seeker(seeker_id, application_id)
    if not resume_path or not os.path.exists(resume_path):
        return RedirectResponse(url="/seeker/applications", status_code=303)
    return FileResponse(resume_path)
