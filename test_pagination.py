import io
import json
import unittest
from html import unescape
import re
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from app import app

STUDY = {'protocolSection': {'identificationModule': {'nctId': 'NCT00000001', 'briefTitle': 'Example trial'}, 'statusModule': {'overallStatus': 'RECRUITING'}}}

class PaginationTests(unittest.TestCase):
    def test_next_page_preserves_filters_and_encodes_token(self):
        with patch('registry.urlopen', return_value=io.BytesIO(json.dumps({'studies': [STUDY], 'nextPageToken': 'a+/='}).encode())):
            response = app.test_client().get('/?condition=diabetes&intervention=diet&location=Boston&status=RECRUITING&status=COMPLETED&limit=2')
        self.assertIn(b'Example trial', response.data)
        link = unescape(re.search(r'href="([^"]+)" rel="next"', response.text).group(1))
        params = parse_qs(urlsplit(link).query)
        self.assertEqual(params['page_token'], ['a+/='])
        self.assertEqual(params['status'], ['RECRUITING', 'COMPLETED'])
        self.assertEqual(params['location'], ['Boston'])
        self.assertEqual(params['limit'], ['2'])
        with patch('registry.urlopen', return_value=io.BytesIO(b'{"studies":[]}')) as fetch:
            response = app.test_client().get(link)
        self.assertEqual(parse_qs(urlsplit(fetch.call_args.args[0].full_url).query)['pageToken'], ['a+/='])
        self.assertNotIn(b'rel="next"', response.data)
        self.assertIn(b'First page', response.data)
        self.assertIn(b'<form id="search-form" method="get" action="/">', response.data)
        self.assertNotIn(b'name="page_token"', response.data)

    def test_failure_has_alert_and_no_next_link(self):
        with patch('registry.urlopen', side_effect=OSError('offline')):
            response = app.test_client().get('/?condition=diabetes')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'role="alert"', response.data)
        self.assertNotIn(b'rel="next"', response.data)

    def test_limits_are_clamped(self):
        for value, expected in [('0', 1), ('999', 100), ('bad', 10)]:
            with self.subTest(value=value), patch('app.search_trial_page', return_value=([], None)) as search:
                app.test_client().get('/?condition=diabetes&limit=' + value)
                self.assertEqual(search.call_args.kwargs['limit'], expected)
