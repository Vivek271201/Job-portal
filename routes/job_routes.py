from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from services import job_service, application_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])
templates = Jinja2Templates(directory="templates")


@router.get("")
def jobs_list(request: Request, q: str = None):
    jobs = job_service.list_jobs(search=q)
    return templates.TemplateResponse(request, 
        "jobs/jobs_list.html",
        {"request": request, "jobs": jobs, "mode": "public", "q": q or ""},
    )


@router.get("/{job_id}")
def job_details(request: Request, job_id: int):
    job = job_service.get_job_details(job_id)
    already_applied = False
    seeker_id = request.session.get("seeker_id")
    if seeker_id and job:
        already_applied = application_service.has_applied(job_id, seeker_id)
    return templates.TemplateResponse(request, 
        "jobs/job_details.html",
        {"request": request, "job": job, "already_applied": already_applied},
    )
