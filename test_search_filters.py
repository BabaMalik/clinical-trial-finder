import io
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from app import app


class SearchFilterTests(unittest.TestCase):
    def test_combined_filters_are_forwarded_to_registry(self):
        filters = [
            ("condition", "type 2 diabetes"),
            ("intervention", "diet & exercise"),
            ("location", "New York"),
            ("status", "RECRUITING"),
            ("status", "COMPLETED"),
        ]

        with patch("registry.urlopen", return_value=io.BytesIO(b'{"studies":[]}')) as fetch:
            response = app.test_client().get("/", query_string=filters)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No trials matched", response.data)
        fetch.assert_called_once()
        url = fetch.call_args.args[0].full_url
        self.assertEqual(parse_qs(urlsplit(url).query), {
            "format": ["json"],
            "pageSize": ["10"],
            "query.cond": ["type 2 diabetes"],
            "query.intr": ["diet & exercise"],
            "query.locn": ["New York"],
            "filter.overallStatus": ["RECRUITING,COMPLETED"],
        })
