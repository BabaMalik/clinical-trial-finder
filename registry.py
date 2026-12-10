"""HTTP client for the public ClinicalTrials.gov registry."""

import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

STUDIES_URL = "https://clinicaltrials.gov/api/v2/studies"


def fetch_studies(condition=None, *, intervention=None, location=None, status=None, limit=10, page_token=None):
    """Return the raw JSON bytes for the requested page of study records."""
    params = {"format": "json", "pageSize": limit}
    if condition:
        params["query.cond"] = condition
    if intervention:
        params["query.intr"] = intervention
    if location:
        params["query.locn"] = location
    if status:
        params["filter.overallStatus"] = status
    if page_token:
        params["pageToken"] = page_token
    query = urlencode(params)
    request = Request(f"{STUDIES_URL}?{query}", headers={"Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        return response.read()


def fetch_study_page(condition=None, *, intervention=None, location=None, status=None, limit=10, page_token=None):
    """Return the decoded requested page, including any pagination token."""
    page = json.loads(fetch_studies(condition, intervention=intervention, location=location, status=status, limit=limit, page_token=page_token))
    if not isinstance(page, dict) or not isinstance(page.get("studies"), list):
        raise ValueError("Expected a ClinicalTrials.gov response with a studies list.")
    return page


def search_by_condition(condition, *, intervention=None, location=None, status=None, limit=10):
    """Return display fields for the first page of matching studies."""
    trials, _ = search_trial_page(
        condition, intervention=intervention, location=location, status=status, limit=limit
    )
    return trials


def search_trial_page(
    condition=None, *, intervention=None, location=None, status=None, limit=10, page_token=None
):
    """Return display-ready trials and the token for the next page, if available."""
    page = fetch_study_page(
        condition, intervention=intervention, location=location, status=status,
        limit=limit, page_token=page_token,
    )
    trials = []
    for study in page["studies"][:limit]:
        protocol = study["protocolSection"]
        identity = protocol["identificationModule"]
        nct_id = identity["nctId"]
        trials.append({
            "id": nct_id,
            "title": identity["briefTitle"],
            "status": protocol["statusModule"]["overallStatus"],
            "url": f"https://clinicaltrials.gov/study/{nct_id}",
        })
    return trials, page.get("nextPageToken")
