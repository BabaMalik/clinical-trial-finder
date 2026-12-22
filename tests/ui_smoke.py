"""Run with Playwright and system Chromium installed: python tests/ui_smoke.py.

Default uses a mocked registry; --live uses ClinicalTrials.gov.
"""
import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import threading
from contextlib import nullcontext
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
from app import app


def registry_page(*args, page_token=None, **kwargs):
    if args and args[0] == 'no-results-test':
        return [], None
    if args and args[0] == 'failure-test':
        raise OSError('Registry unavailable')
    number = '2' if page_token else '1'
    return ([dict(id='NCT0000000' + number, title='Trial ' + number,
                  status='RECRUITING', url='https://clinicaltrials.gov/study/NCT0000000' + number)],
            None if page_token else 'next-token')


def run():
    live = '--live' in sys.argv
    with nullcontext() if live else patch('app.search_trial_page', side_effect=registry_page):
        server = make_server('127.0.0.1', 0, app)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None), args=['--no-sandbox'])
                for width in (320, 390, 1280):
                    context = browser.new_context(viewport={'width': width, 'height': 844})
                    page = context.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(base)
                    page.keyboard.press('Tab')
                    assert page.get_by_role('link', name='Skip to main content').evaluate('(el) => el === document.activeElement')
                    page.keyboard.press('Enter')
                    assert page.locator('#main-content').evaluate('(el) => el === document.activeElement')
                    for field in ('condition', 'intervention', 'location', 'limit'):
                        assert page.locator('#' + field).get_attribute('aria-describedby') == field + '-help'
                    page.goto(base + '/?condition=diabetes&status=RECRUITING&status=COMPLETED&limit=2')
                    assert page.locator('section[aria-labelledby="results-title"] li').count() > 0
                    first = page.locator('#results-title').locator('..').inner_text()
                    page.get_by_role('link', name='Next page', exact=True).click()
                    assert first != page.locator('#results-title').locator('..').inner_text()
                    page.locator('#search-name').fill('My diabetes search')
                    page.get_by_role('button', name='Save search', exact=True).click()
                    assert 'Saved My diabetes search.' in page.locator('#saved-searches [role="status"]').inner_text()
                    page.reload()
                    page.get_by_role('link', name='My diabetes search', exact=True).click()
                    params = parse_qs(urlsplit(page.url).query)
                    assert 'page_token' not in params
                    assert params['status'] == ['RECRUITING', 'COMPLETED']
                    assert page.locator('#condition').input_value() == 'diabetes'
                    assert page.locator('#limit').input_value() == '2'
                    page.locator('#search-name').fill('My diabetes search')
                    page.get_by_role('button', name='Save search', exact=True).click()
                    assert 'already exists' in page.locator('#saved-searches [role="status"]').inner_text()
                    page.get_by_role('button', name='Delete saved search My diabetes search', exact=True).click()
                    page.reload()
                    assert page.locator('#saved-searches li').count() == 0
                    page.evaluate("localStorage.setItem('clinical-trial-finder.saved-searches.v1', '{broken')")
                    page.reload()
                    assert 'could not be loaded' in page.locator('#saved-searches [role="status"]').inner_text()
                    page.locator('#search-name').fill('<img src=x onerror=alert(1)>')
                    page.get_by_role('button', name='Save search', exact=True).click()
                    assert page.locator('#saved-searches img').count() == 0
                    assert page.locator('#saved-searches li').count() == 1
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.get_by_role('link', name='Next page', exact=True).click()
                    page.get_by_role('button', name='Search trials', exact=True).click()
                    assert 'page_token' not in page.url
                    page.add_init_script("Storage.prototype.setItem = function() { throw new Error('Storage disabled'); }")
                    page.reload()
                    page.locator('#search-name').fill('Storage unavailable')
                    page.get_by_role('button', name='Save search', exact=True).click()
                    assert 'Could not save changes' in page.locator('#saved-searches [role="status"]').inner_text()
                    if not live:
                        page.goto(base + '/?condition=no-results-test')
                        assert 'Try a broader condition' in page.get_by_text('No trials matched your search.', exact=False).inner_text()
                        page.goto(base + '/?condition=failure-test')
                        assert 'submit Search trials to retry' in page.get_by_role('alert').inner_text()
                        assert page.locator('#condition').input_value() == 'failure-test'
                    page.goto(base + '/?condition=' + 'x' * 2001)
                    assert 'at most 2,000 characters' in page.get_by_role('alert').inner_text()
                    assert not errors, errors
                    print(f'PASS {"live" if live else "mocked"} UI {width}px: pagination, save, persistence, restore, duplicate, delete, corrupt data, escaped name, reset, overflow, storage failure')
                    context.close()
                browser.close()
        finally:
            server.shutdown()


if __name__ == '__main__':
    run()
