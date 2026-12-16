# Clinical Trial Finder

A Python and Flask web app for exploring public ClinicalTrials.gov study records.

## Current capabilities

Search by condition, intervention, study location, and overall status. Choose 1–100 results per page, follow trial links, and browse additional results using Next page. First page returns to the beginning. Submitting the search form resets pagination while keeping the selected filters.

API failures display a retry message. Search results describe public studies and do not determine individual eligibility.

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

## Latest verification — December 14, 2026

All five backend unittest tests passed with mocked registry responses. Live ClinicalTrials.gov smoke checks passed in Chromium at 390px and 1280px widths: results, Next page, First page, and pagination reset on resubmission. No horizontal overflow was detected in the checked layouts. This does not replace full accessibility or device testing.

## Development plan

Named saved searches, filter explanations, interface improvements, broader regression coverage, and CI remain planned. See [project progress](docs/PROJECT_PROGRESS.md) for implementation and verification status.
