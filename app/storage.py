from google.cloud import storage
from google.api_core.exceptions import NotFound
import os

BUCKET_NAME = os.getenv("BUCKET_NAME")
storage_client = storage.Client()

def get_blob_name(tz: str, date_str: str, width: int, height: int, theme: str) -> str:
    safe_tz = tz.replace("/", "_")
    return f"wallpapers/{safe_tz}/{date_str}/{width}x{height}-{theme}.png"

def download_image_if_exists(blob_name: str) -> bytes | None:
    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)

    if not blob.exists():
        return None

    return blob.download_as_bytes()

def upload_image(blob_name: str, image_bytes: bytes) -> None:
    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)
    blob.cache_control = "public, max-age=86400"
    blob.upload_from_string(image_bytes, content_type="image/png")