import unittest
from datetime import date
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_blob_name


class WallpaperTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.params = {"tz": "America/Sao_Paulo", "width": 320, "height": 480,
                       "date_override": "2026-12-24"}

    def test_cache_hit(self):
        with patch("app.main.download_image_if_exists", return_value=b"png"), \
             patch("app.main.fetch_quotes", new_callable=AsyncMock) as fetch:
            response = self.client.get("/v1/wallpaper.png", params=self.params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"png")
        fetch.assert_not_called()

    def test_cache_miss(self):
        quotes = [{"text": "Example", "author": "Author"}]
        with patch("app.main.download_image_if_exists", return_value=None), \
             patch("app.main.fetch_quotes", new_callable=AsyncMock, return_value=quotes), \
             patch("app.main.render_wallpaper", return_value=b"png"), \
             patch("app.main.upload_image") as upload:
            response = self.client.get("/v1/wallpaper.png", params=self.params)
        self.assertEqual(response.status_code, 200)
        upload.assert_called_once()

    def test_invalid_date(self):
        response = self.client.get("/v1/wallpaper.png", params={**self.params, "date_override": "bad"})
        self.assertEqual(response.status_code, 400)

    def test_key(self):
        self.assertEqual(get_blob_name("America/Sao_Paulo", "2026-12-24", 320, 480, "dark"),
                         "wallpapers/America_Sao_Paulo/2026-12-24/320x480-dark.png")


if __name__ == "__main__":
    unittest.main()
