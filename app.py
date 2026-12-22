"""Browser entry point for Clinical Trial Finder."""
from flask import Flask, render_template, request, url_for

from registry import search_trial_page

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
    limit = request.args.get('limit', default=10, type=int)
    limit = max(1, min(100, limit))
    trials = None
    error = None
    next_url = None
    first_url = None
    page_token = request.args.get("page_token")
    if any(len(value) > 2000 or any(ord(char) < 32 for char in value)
           for value in (condition, intervention, location)):
        error = "Search filters must be at most 2,000 characters and contain no control characters."
    elif page_token and (len(page_token) > 4096 or any(ord(char) < 32 for char in page_token)):
        error = "This page link is invalid. Submit Search trials to restart from the first page."
    elif condition or intervention or location or statuses:
        try:
            trials, next_token = search_trial_page(condition, intervention=intervention, location=location, status=','.join(statuses), limit=limit, page_token=page_token)
            filters = dict(condition=condition, intervention=intervention, location=location, status=statuses, limit=limit)
            if next_token:
                next_url = url_for('home', **filters, page_token=next_token)
            if page_token:
                first_url = url_for('home', **filters)
        except (OSError, ValueError, KeyError, TypeError):
            error = "ClinicalTrials.gov results are unavailable. Try again."
    return render_template("index.html", condition=condition, intervention=intervention, location=location, statuses=statuses, limit=limit, trials=trials, error=error, next_url=next_url, first_url=first_url)
