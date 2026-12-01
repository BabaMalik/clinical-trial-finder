"""Browser entry point for Clinical Trial Finder."""
from flask import Flask, render_template, request

from registry import search_by_condition

app = Flask(__name__, template_folder=".")


@app.get("/")
def home():
    condition = request.args.get("condition", "").strip()
    intervention = request.args.get("intervention", "").strip()
    location = request.args.get("location", "").strip()
    allowed_statuses = ("RECRUITING", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED")
    statuses = tuple(dict.fromkeys(
        value for value in request.args.getlist("status") if value in allowed_statuses
    ))
    trials = None
    error = None
    if condition or intervention or location or statuses:
        try:
            trials = search_by_condition(condition, intervention=intervention, location=location, status=','.join(statuses))
        except (OSError, ValueError, KeyError, TypeError):
            error = "ClinicalTrials.gov results are unavailable. Try again."
    return render_template("index.html", condition=condition, intervention=intervention, location=location, statuses=statuses, trials=trials, error=error)
