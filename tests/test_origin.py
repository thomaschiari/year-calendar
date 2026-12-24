import os
import unittest
from unittest.mock import patch

from app.lambda_handler import handler


class OriginVerificationTests(unittest.TestCase):
    def test_rejects_missing_or_wrong_header(self):
        for headers in ({}, {"x-origin-verify": "b" * 64}, {"x-origin-verify": "é"}):
            with self.subTest(headers=headers), patch.dict(os.environ, {"ORIGIN_VERIFY_SECRET": "a" * 64}), \
                 patch("app.lambda_handler.adapter") as adapter:
                response = handler({"headers": headers}, {})
                self.assertEqual(response["statusCode"], 403)
                adapter.assert_not_called()

    def test_fails_closed_without_secret(self):
        with patch.dict(os.environ, {"ORIGIN_VERIFY_SECRET": ""}), \
             patch("app.lambda_handler.adapter") as adapter:
            response = handler({"headers": {"x-origin-verify": ""}}, {})
            self.assertEqual(response["statusCode"], 403)
            adapter.assert_not_called()

    def test_accepts_valid_header_case_insensitively(self):
        with patch.dict(os.environ, {"ORIGIN_VERIFY_SECRET": "a" * 64}), \
             patch("app.lambda_handler.adapter", return_value={"statusCode": 200}) as adapter:
            event = {"headers": {"X-Origin-Verify": "a" * 64}}
            self.assertEqual(handler(event, {})["statusCode"], 200)
            adapter.assert_called_once()
