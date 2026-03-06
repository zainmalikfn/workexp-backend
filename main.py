from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import threading
import time
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY")

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": "Bearer " + SUPABASE_KEY,
    "Content-Type": "application/json"
}


# --- Keep-alive: pings this server every 10 minutes so Render doesn't sleep ---
def keep_alive():
    time.sleep(60)
    while True:
        try:
            requests.get(os.environ.get("RENDER_EXTERNAL_URL") + "/health")
        except:
            pass
        time.sleep(600)

threading.Thread(target=keep_alive, daemon=True).start()
# ------------------------------------------------------------------------------


class FormData(BaseModel):
    first_name:        str
    last_name:         str
    student_email:     str
    dob:               str
    gender:            str
    year_group:        str
    student_phone:     str = ""
    ethnicity:         str = ""
    emergency_name:    str
    emergency_phone:   str
    school_name:       str
    school_email:      str
    school_phone:      str
    tutor_name:        str
    postcode:          str = ""
    addr1:             str = ""
    addr2:             str = ""
    city:              str = ""
    county:            str = ""
    start_date:        str
    end_date:          str
    department:        str
    motivation:        str
    requirements:      str = ""
    marketing_consent: bool = False


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/submit")
def submit(form: FormData):

    # Basic validation
    if not form.first_name:
        return {"error": "First name is required"}
    if not form.last_name:
        return {"error": "Last name is required"}
    if "@" not in form.student_email:
        return {"error": "Student email looks invalid"}
    if "@" not in form.school_email:
        return {"error": "School email looks invalid"}
    if not form.emergency_name:
        return {"error": "Emergency contact name is required"}
    if not form.emergency_phone:
        return {"error": "Emergency contact phone is required"}
    if not form.motivation:
        return {"error": "Motivation statement is required"}

    response = requests.post(
        SUPABASE_URL + "/rest/v1/registrations",
        headers=HEADERS,
        json={
            "first_name":        form.first_name,
            "last_name":         form.last_name,
            "student_email":     form.student_email,
            "dob":               form.dob,
            "gender":            form.gender,
            "year_group":        form.year_group,
            "student_phone":     form.student_phone,
            "ethnicity":         form.ethnicity,
            "emergency_name":    form.emergency_name,
            "emergency_phone":   form.emergency_phone,
            "school_name":       form.school_name,
            "school_email":      form.school_email,
            "school_phone":      form.school_phone,
            "tutor_name":        form.tutor_name,
            "postcode":          form.postcode,
            "addr1":             form.addr1,
            "addr2":             form.addr2,
            "city":              form.city,
            "county":            form.county,
            "start_date":        form.start_date,
            "end_date":          form.end_date,
            "department":        form.department,
            "motivation":        form.motivation,
            "requirements":      form.requirements,
            "marketing_consent": form.marketing_consent,
        }
    )

    if response.status_code != 201:
        return {"error": "Database error: " + response.text}

    return {"success": True}
