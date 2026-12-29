import unittest
from android_app.scanner_mobile import assess_header


class TestCSP(unittest.TestCase):

    def test_missing_object_src_is_weak(self):
        result = assess_header(
            "Content-Security-Policy",
            "default-src 'self'; base-uri 'self'"
        )
        self.assertEqual(result[1], "Weak")

    def test_missing_base_uri_is_weak(self):
        result = assess_header(
            "Content-Security-Policy",
            "default-src 'self'; object-src 'none'"
        )
        self.assertEqual(result[1], "Weak")


    def test_object_src_not_none_is_weak(self):
        result = assess_header(
            "Content-Security-Policy",
            "default-src 'self'; object-src 'self'; base-uri 'self'"
        )
        self.assertEqual(result[1], "Weak")


if __name__ == "__main__":
    unittest.main()


class TestHTTPErrorResponse(unittest.TestCase):
    def test_http_404_headers_are_scanned(self):
        from unittest.mock import patch
        from urllib.error import HTTPError
        from io import BytesIO
        from android_app.scanner_mobile import scan
        error = HTTPError("https://example.com", 404, "Not Found", {"X-Content-Type-Options": "nosniff"}, BytesIO(b""))
        with patch("android_app.scanner_mobile.urlopen", side_effect=error):
            result = scan("https://example.com")
        self.assertNotIn("error", result)
        self.assertEqual(result["status_code"], 404)
        self.assertEqual(result["findings"][2]["quality"], "Valid")

    def test_http_403_headers_are_scanned(self):
        from unittest.mock import patch
        from urllib.error import HTTPError
        from io import BytesIO
        from android_app.scanner_mobile import scan
        error = HTTPError("https://example.com", 403, "Forbidden", {"X-Content-Type-Options": "nosniff"}, BytesIO(b""))
        with patch("android_app.scanner_mobile.urlopen", side_effect=error):
            result = scan("https://example.com")
        self.assertNotIn("error", result)
        self.assertEqual(result["status_code"], 403)
        self.assertEqual(result["findings"][2]["quality"], "Valid")


class TestRedirect(unittest.TestCase):
    def test_final_url_is_saved(self):
        from unittest.mock import patch, MagicMock
        from android_app.scanner_mobile import scan
        response = MagicMock()
        response.status = 200
        response.headers = {"X-Content-Type-Options": "nosniff"}
        response.geturl.return_value = "https://www.example.com/"
        response.__enter__.return_value = response
        with patch("android_app.scanner_mobile.urlopen", return_value=response):
            result = scan("http://example.com")
        self.assertEqual(result.get("final_url"), "https://www.example.com/")


class TestPermissionsPolicy(unittest.TestCase):
    def test_disabled_feature_is_valid(self):
        result = assess_header("Permissions-Policy", "geolocation=()")
        self.assertEqual(result[1], "Valid")

    def test_wildcard_feature_is_weak(self):
        result = assess_header("Permissions-Policy", "geolocation=(*)")
        self.assertEqual(result[1], "Weak")

    def test_empty_header_is_missing(self):
        result = assess_header("Permissions-Policy", "")
        self.assertEqual(result[1], "N/A")

    def test_self_allowlist_needs_review(self):
        result = assess_header("Permissions-Policy", "camera=(self)")
        self.assertEqual(result[1], "Review")

    def test_duplicate_feature_is_weak(self):
        result = assess_header("Permissions-Policy", "camera=(), camera=()")
        self.assertEqual(result[1], "Weak")

    def test_unknown_feature_needs_review(self):
        result = assess_header("Permissions-Policy", "fake-feature=()")
        self.assertEqual(result[1], "Review")

    def test_malformed_allowlist_is_weak(self):
        result = assess_header("Permissions-Policy", "camera=(self")
        self.assertEqual(result[1], "Weak")

    def test_empty_allowlist_with_spaces_is_weak(self):
        result = assess_header("Permissions-Policy", "camera=( )")
        self.assertEqual(result[1], "Weak")
