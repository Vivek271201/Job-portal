import os

from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates

from utils.auth_utils import require_employer
from services import employer_service, application_service

router = APIRouter(prefix="/employer", tags=["Employer"])
templates = Jinja2Templates(directory="templates")


# ---------- Dashboard ----------

@router.get("/dashboard")
def dashboard(request: Request, employer_id: int = Depends(require_employer)):
    company = employer_service.get_company_by_employer(employer_id)
    jobs = employer_service.get_jobs_by_employer(employer_id)
    return templates.TemplateResponse(request, 
        "employer/company_profile.html",
        {"request": request, "company": company, "jobs": jobs},
    )


# ---------- Company ----------

@router.get("/company/add")
def add_company_form(request: Request, employer_id: int = Depends(require_employer)):
    return templates.TemplateResponse(request, "employer/add_company.html", {"request": request})


@router.post("/company/add")
def add_company_submit(
    request: Request,
    employer_id: int = Depends(require_employer),
    company_name: str = Form(...),
    phone: str = Form(""),
    website: str = Form(""),
    location: str = Form(""),
    industry: str = Form(""),
    description: str = Form(""),
):
    employer_service.create_company(
        employer_id,
        {
            "company_name": company_name,
            "phone": phone,
            "website": website,
            "location": location,
            "industry": industry,
            "description": description,
        },
    )
    return RedirectResponse(url="/employer/dashboard", status_code=303)


@router.get("/company/edit")
def edit_company_form(request: Request, employer_id: int = Depends(require_employer)):
    company = employer_service.get_company_by_employer(employer_id)
    return templates.TemplateResponse(request, 
        "employer/edit_company.html", {"request": request, "company": company}
    )


@router.post("/company/edit")
def edit_company_submit(
    request: Request,
    employer_id: int = Depends(require_employer),
    company_name: str = Form(...),
    phone: str = Form(""),
    website: str = Form(""),
    location: str = Form(""),
    industry: str = Form(""),
    description: str = Form(""),
):
    employer_service.update_company(
        employer_id,
        {
            "company_name": company_name,
            "phone": phone,
            "website": website,
            "location": location,
            "industry": industry,
            "description": description,
        },
    )
    return RedirectResponse(url="/employer/dashboard", status_code=303)


# ---------- Jobs (private management, separate from public /jobs) ----------

@router.get("/jobs")
def my_jobs(request: Request, employer_id: int = Depends(require_employer)):
    jobs = employer_service.get_jobs_by_employer(employer_id)
    return templates.TemplateResponse(request, 
        "jobs/jobs_list.html", {"request": request, "jobs": jobs, "mode": "employer"}
    )


@router.get("/jobs/add")
def add_job_form(request: Request, employer_id: int = Depends(require_employer)):
    return templates.TemplateResponse(request, "jobs/add_job.html", {"request": request})


@router.post("/jobs/add")
def add_job_submit(
    request: Request,
    employer_id: int = Depends(require_employer),
    title: str = Form(...),
    description: str = Form(""),
    salary: str = Form(""),
    location: str = Form(""),
    experience: str = Form(""),
    job_type: str = Form(""),
    skills: str = Form(""),
    deadline: str = Form(""),
):
    try:
        employer_service.create_job(
            employer_id,
            {
                "title": title,
                "description": description,
                "salary": salary,
                "location": location,
                "experience": experience,
                "job_type": job_type,
                "skills": skills,
                "deadline": deadline or None,
            },
        )
    except ValueError as e:
        return templates.TemplateResponse(request, 
            "jobs/add_job.html", {"request": request, "error": str(e)}
        )
    return RedirectResponse(url="/employer/jobs", status_code=303)


@router.get("/jobs/{job_id}/edit")
def edit_job_form(request: Request, job_id: int, employer_id: int = Depends(require_employer)):
    # Ownership check happens inside the service — never trust job_id from the URL alone.
    job = employer_service.get_job_for_employer(employer_id, job_id)
    if not job:
        return RedirectResponse(url="/employer/jobs", status_code=303)
    return templates.TemplateResponse(request, "jobs/edit_job.html", {"request": request, "job": job})


@router.post("/jobs/{job_id}/edit")
def edit_job_submit(
    request: Request,
    job_id: int,
    employer_id: int = Depends(require_employer),
    title: str = Form(...),
    description: str = Form(""),
    salary: str = Form(""),
    location: str = Form(""),
    experience: str = Form(""),
    job_type: str = Form(""),
    skills: str = Form(""),
    deadline: str = Form(""),
):
    employer_service.update_job(
        employer_id,
        job_id,
        {
            "title": title,
            "description": description,
            "salary": salary,
            "location": location,
            "experience": experience,
            "job_type": job_type,
            "skills": skills,
            "deadline": deadline or None,
        },
    )
    return RedirectResponse(url="/employer/jobs", status_code=303)


@router.post("/jobs/{job_id}/delete")
def delete_job_submit(job_id: int, employer_id: int = Depends(require_employer)):
    employer_service.delete_job(employer_id, job_id)
    return RedirectResponse(url="/employer/jobs", status_code=303)


# ---------- Applications ----------

@router.get("/jobs/{job_id}/applications")
def job_applications(request: Request, job_id: int, employer_id: int = Depends(require_employer)):
    job = employer_service.get_job_for_employer(employer_id, job_id)
    if not job:
        return RedirectResponse(url="/employer/jobs", status_code=303)
    applicants = application_service.get_applications_for_employer_job(employer_id, job_id)
    return templates.TemplateResponse(request, 
        "applications/employer_applications.html",
        {"request": request, "job": job, "applicants": applicants},
    )
@router.post("/applications/{application_id}/status")
def update_application_status(
    application_id: int,
    employer_id: int = Depends(require_employer),
    status: str = Form(...),
    job_id: int = Form(...),
):
    # job_id is only used to know which page to redirect back to —
    # the actual permission check happens inside the service, using the
    # employer_id from the session joined against jobs.employer_id.
    try:
        application_service.update_application_status(employer_id, application_id, status)
    except ValueError:
        pass
    return RedirectResponse(url=f"/employer/jobs/{job_id}/applications", status_code=303)

@router.get("/applications/{application_id}/resume")
def download_resume(application_id: int, employer_id: int = Depends(require_employer)):
    # Ownership-checked — an employer can only download a resume attached
    # to an application on one of THEIR OWN job postings.
    resume_path = application_service.get_resume_path_for_employer(employer_id, application_id)
    if not resume_path or not os.path.exists(resume_path):
        return RedirectResponse(url="/employer/jobs", status_code=303)
    return FileResponse(resume_path)
