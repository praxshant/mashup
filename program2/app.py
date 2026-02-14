import os
import traceback
import uuid
import smtplib
from pathlib import Path
from email.message import EmailMessage

from dotenv import load_dotenv
from email_validator import validate_email, EmailNotValidError

from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from mashup_core import build_mashup, zip_file

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)

BASE_DIR = Path(__file__).parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI()


def send_email_with_attachment(to_email: str, subject: str, body: str, attachment_path: Path):
    msg = EmailMessage()
    msg["From"] = FROM_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    data = attachment_path.read_bytes()
    msg.add_attachment(data, maintype="application", subtype="zip", filename=attachment_path.name)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)


def run_job_and_email(job_id: str, singer: str, n: int, y: int, email: str):
    workdir = BASE_DIR / "jobs" / job_id
    workdir.mkdir(parents=True, exist_ok=True)

    log_path = workdir / "job.log"
    err_path = workdir / "error.txt"

    def log(line: str):
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    try:
        log(f"job_id={job_id}")
        log(f"singer={singer}, videos={n}, duration={y}, email={email}")

        output_name = f"{job_id}-mashup.mp3"
        mp3_path = build_mashup(singer, n, y, workdir, output_name)
        log(f"mp3_created={mp3_path}")

        zip_path = workdir / f"{job_id}-mashup.zip"
        zip_file(mp3_path, zip_path)
        log(f"zip_created={zip_path}")

        results_dir = BASE_DIR / "results"
        results_dir.mkdir(parents=True, exist_ok=True)
        public_zip = results_dir / zip_path.name
        public_zip.write_bytes(zip_path.read_bytes())
        log(f"copied_zip_to={public_zip}")

        subject = "Mashup result"
        body = f"Singer: {singer}\nVideos: {n}\nDuration: {y} sec\n\nAttached is your mashup zip."
        send_email_with_attachment(email, subject, body, zip_path)
        log("email_sent=1")

    except Exception:
        tb = traceback.format_exc()
        with open(err_path, "w", encoding="utf-8") as f:
            f.write(tb)
        log("email_sent=0")
        log("error_saved=1")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return TEMPLATES.TemplateResponse("index.html", {"request": request})


@app.post("/submit", response_class=HTMLResponse)
def submit(
    request: Request,
    background_tasks: BackgroundTasks,
    singer: str = Form(...),
    videos: int = Form(...),
    duration: int = Form(...),
    email: str = Form(...)
):
    singer = singer.strip()

    if videos <= 10:
        return TEMPLATES.TemplateResponse("index.html", {"request": request, "error": "Number of videos must be greater than 10."})
    if duration <= 20:
        return TEMPLATES.TemplateResponse("index.html", {"request": request, "error": "Duration must be greater than 20 seconds."})

    try:
        validate_email(email)
    except EmailNotValidError:
        return TEMPLATES.TemplateResponse("index.html", {"request": request, "error": "Please enter a valid email address."})

    if not SMTP_HOST or not SMTP_USER or not SMTP_PASS:
        return TEMPLATES.TemplateResponse("index.html", {"request": request, "error": "Email not configured. Fill SMTP details in .env"})

    job_id = uuid.uuid4().hex
    background_tasks.add_task(run_job_and_email, job_id, singer, videos, duration, email)

    return TEMPLATES.TemplateResponse("success.html", {
        "request": request,
        "job_id": job_id,
        "email": email,
        "singer": singer,
        "videos": videos,
        "duration": duration
    })