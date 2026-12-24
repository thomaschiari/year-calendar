import base64
import os
import unittest
from unittest.mock import AsyncMock, patch

from app.lambda_handler import handler
from app.renderer import render_wallpaper
from datetime import date


class LambdaTests(unittest.TestCase):
    def test_binary_response(self):
        event = {
            "version": "2.0",
            "routeKey": "GET /v1/wallpaper.png",
            "rawPath": "/v1/wallpaper.png",
            "rawQueryString": "tz=UTC&width=320&height=480",
            "headers": {"host": "example.com", "x-origin-verify": "a" * 64},
            "requestContext": {"http": {"method": "GET", "path": "/v1/wallpaper.png",
                                        "sourceIp": "127.0.0.1", "protocol": "HTTP/1.1"}},
            "isBase64Encoded": False,
        }
        with patch.dict(os.environ, {"ORIGIN_VERIFY_SECRET": "a" * 64}), \
             patch("app.main.download_image_if_exists", return_value=b"png"):
            result = handler(event, {})
        self.assertEqual(result["statusCode"], 200)
        self.assertTrue(result["isBase64Encoded"])
        self.assertEqual(base64.b64decode(result["body"]), b"png")

    def test_renderer(self):
        image = render_wallpaper(1290, 2796, date(2026, 12, 24),
                                 {"text": "Example quote", "author": "Example"}, "dark")
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertLess(len(base64.b64encode(image)), 6 * 1024 * 1024)
