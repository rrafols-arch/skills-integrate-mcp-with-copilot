"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import json
import os
from pathlib import Path
from typing import Any, Dict

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

DATA_FILE = current_dir / "school_data.json"

# Load persistent school data from JSON
def load_school_data() -> Dict[str, Any]:
    if not DATA_FILE.exists():
        raise RuntimeError(f"School data file not found: {DATA_FILE}")
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

# Write the current school data back to JSON
def save_school_data(data: Dict[str, Any]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

school_data = load_school_data()
activities = school_data.get("activities", {})

@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.get("/students")
def get_students():
    return school_data.get("students", {})


@app.get("/staff")
def get_staff():
    return school_data.get("staff", {})


@app.get("/classes")
def get_classes():
    return school_data.get("classes", {})


@app.get("/subjects")
def get_subjects():
    return school_data.get("subjects", {})


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student exists
    if email not in school_data.get("students", {}):
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Add student and persist
    activity["participants"].append(email)
    save_school_data(school_data)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is signed up
    if email not in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Remove student and persist
    activity["participants"].remove(email)
    save_school_data(school_data)
    return {"message": f"Unregistered {email} from {activity_name}"}
