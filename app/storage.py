import os
from functools import lru_cache

import boto3
from botocore.exceptions import ClientError


@lru_cache(maxsize=1)
def s3_client():
    return boto3.client("s3")


def get_blob_name(tz: str, date_str: str, width: int, height: int, theme: str) -> str:
    safe_tz = tz.replace("/", "_")
    return f"wallpapers/{safe_tz}/{date_str}/{width}x{height}-{theme}.png"


def download_image_if_exists(blob_name: str) -> bytes | None:
    try:
        result = s3_client().get_object(Bucket=os.environ["BUCKET_NAME"], Key=blob_name)
    except ClientError as exc:
        if exc.response["Error"]["Code"] in ("NoSuchKey", "404", "NotFound"):
            return None
        raise
    with result["Body"] as body:
        return body.read()


def upload_image(blob_name: str, image_bytes: bytes) -> None:
    s3_client().put_object(
        Bucket=os.environ["BUCKET_NAME"],
        Key=blob_name,
        Body=image_bytes,
        ContentType="image/png",
        CacheControl="public, max-age=300",
    )
