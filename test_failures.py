"""Regression coverage for invalid inputs and untrusted registry responses."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from app import app
from test_pagination import STUDY


class FailureTests(unittest.TestCase):
    def test_invalid_filters_do_not_call_registry(self):
        for query in ({'condition': 'x' * 2001}, {'location': 'Boston\x00'},
                      {'condition': 'diabetes', 'page_token': 'x' * 4097}):
            with self.subTest(query=list(query)), patch('app.search_trial_page') as search:
                response = app.test_client().get('/', query_string=query)
                self.assertEqual(response.status_code, 200)
                self.assertIn('role="alert"', response.text)
                search.assert_not_called()

    def test_http_network_and_timeout_failures_keep_filters(self):
        for error in (HTTPError('url', 429, 'rate limited', {}, None), URLError('offline'), TimeoutError()):
            with self.subTest(error=type(error)), patch('registry.urlopen', side_effect=error):
                response = app.test_client().get('/?condition=diabetes&location=Boston')
                self.assertIn('results are unavailable', response.text)
                self.assertIn('value="Boston"', response.text)
                self.assertNotIn('rel="next"', response.text)

    def test_malformed_registry_data_shows_alert(self):
        bodies = [b'not json', b'\xff', b'[]', b'{}', b'{"studies":{}}']
        for item in (None, {}, {'protocolSection': None}):
            bodies.append(json.dumps({'studies': [item]}).encode())
        bodies += [json.dumps({'studies': [STUDY], 'nextPageToken': token}).encode()
                   for token in (42, {}, 'x' * 4097)]
        invalid = json.loads(json.dumps(STUDY))
        invalid['protocolSection']['identificationModule']['nctId'] = 'invalid/id'
        bodies.append(json.dumps({'studies': [invalid]}).encode())
        for body in bodies:
            with self.subTest(body=body[:80]), patch('registry.urlopen', return_value=io.BytesIO(body)):
                response = app.test_client().get('/?condition=diabetes')
                self.assertEqual(response.status_code, 200)
                self.assertIn('results are unavailable', response.text)
                self.assertNotIn('rel="next"', response.text)
