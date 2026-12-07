import json
import os
import unittest
import urllib.error
import urllib.request

BASE_URL = os.environ.get("STAGING_URL", "").rstrip("/")


def get(path):
    try:
        with urllib.request.urlopen(BASE_URL + path, timeout=10) as response:
            return response.status, response.headers.get_content_type(), json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, error.headers.get_content_type(), json.loads(error.read())


@unittest.skipUnless(BASE_URL, "STAGING_URL is not set")
class StagingAcceptanceTests(unittest.TestCase):

    def test_health_reports_deployed_version(self):
        status, content_type, body = get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(content_type, "application/json")
        self.assertEqual(body["status"], "ok")
        expected = os.environ.get("EXPECTED_VERSION")
        if expected:
            self.assertEqual(body["version"], expected)

    def test_home_is_ok(self):
        status, _, body = get("/")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")

    def test_menu_answers_with_json(self):
        status, content_type, body = get("/menu")
        self.assertIn(status, (200, 404))
        self.assertEqual(content_type, "application/json")
        self.assertTrue("today_special" in body or "error" in body)


if __name__ == "__main__":
    if not BASE_URL:
        raise SystemExit("STAGING_URL must be set")
    unittest.main()
