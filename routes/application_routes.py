import os
import uuid

from fastapi import APIRouter, Request, Depends, UploadFile, File
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from config import settings
from utils.auth_utils import require_seeker
from services import application_service, job_service

router = APIRouter(tags=["Applications"])
templates = Jinja2Templates(directory="templates")


@router.get("/jobs/{job_id}/apply")
def apply_form(request: Request, job_id: int, seeker_id: int = Depends(require_seeker)):
    job = job_service.get_job_details(job_id)
    return templates.TemplateResponse(request, "applications/apply_job.html", {"request": request, "job": job})


@router.post("/jobs/{job_id}/apply")
def apply_submit(
    request: Request,
    job_id: int,
    seeker_id: int = Depends(require_seeker),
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

    try:
        application_service.apply_to_job(job_id, seeker_id, resume_path=resume_path)
    except ValueError:
        # Already applied — treat as a no-op and just show the job again.
        pass

    return RedirectResponse(url=f"/jobs/{job_id}", status_code=303)
