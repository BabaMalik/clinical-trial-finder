# Clinical Trial Finder

A Python and Flask web app for exploring public ClinicalTrials.gov study records.

## Current capabilities

Search by condition, intervention, study location, and overall status. Choose 1–100 results per page, follow trial links, and browse additional results using Next page. First page returns to the beginning. Submitting the search form resets pagination while keeping the selected filters.

Each filter includes an explanation, with descriptions linked to its input for assistive technology. Mobile forms use stacked controls, visible keyboard focus, and a skip link. Empty results suggest ways to broaden a search. API failures display a retry message and preserve the filters. Text filters accept up to 2,000 characters and reject control characters. Invalid continuation links prompt a fresh search. Malformed registry records display the API error state rather than broken results. Search results describe public studies and do not determine individual eligibility.

## Saved searches

Enter filters, give them a name, and select Save search. Select a saved name to run those filters from page one; Delete removes it. Up to 20 names (80 characters each) are supported. Duplicate names are rejected.

Saved searches use versioned browser localStorage, require JavaScript, and stay on this browser and site address. They are not stored on the server or synced between devices. Clearing browser data removes them; avoid saving sensitive personal information on a shared device. Storage errors appear beside the controls. Invalid stored data can be replaced by saving a new search.

## Run locally

Use Python 3.10 or newer.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app app run
```

Open http://127.0.0.1:5000/.

## Tests

```sh
.venv/bin/python -m unittest -v
```

The automated tests use mocked registry responses. Also check the running app against the live registry, including search, Next page, First page, and submitting revised filters. Verify the layout at desktop and mobile sizes and record results in the progress document.

## Browser checks

Install the optional development dependencies with `pip install -r requirements-dev.txt`. The repeatable script requires system Chromium at `/usr/bin/chromium` (adjust the executable path for your machine):

```sh
python tests/ui_smoke.py
python tests/ui_smoke.py --live
```

The default run mocks registry results; `--live` queries ClinicalTrials.gov. Each uses isolated browser storage and checks at 320px, 390px, and 1280px.

## Latest verification — filter and accessibility follow-up

All eight backend tests passed with mocked responses, including HTTP rate limits, network/timeouts, malformed JSON/records/tokens, and invalid user input. A fresh virtual environment installed runtime requirements and passed all eight tests. Chromium checks passed at 320px, 390px, and 1280px using mocked and live ClinicalTrials.gov results: search, pagination, saved-search persistence/restore/delete, skip-link keyboard focus, input descriptions, and no horizontal overflow. Empty/error states were tested with mocked registry responses. Duplicate names, damaged storage, HTML-like names, and storage-write failures were also checked. These smoke checks do not replace a screen-reader audit or physical-device testing.

## Development plan

A GitHub Actions workflow runs backend tests and mocked Chromium checks on pushes and pull requests. The first hosted backend/browser run passed; checks for subsequent documentation commits are tracked in [PR #2](https://github.com/BabaMalik/clinical-trial-finder/pull/2). Full accessibility/device review and final acceptance verification remain planned. See [project progress](docs/PROJECT_PROGRESS.md) for implementation and verification status.
