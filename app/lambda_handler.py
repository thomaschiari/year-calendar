import hmac
import os

from mangum import Mangum

from app.main import app

adapter = Mangum(app, lifespan="off")


def handler(event, context):
    expected = os.getenv("ORIGIN_VERIFY_SECRET", "")
    headers = event.get("headers") or {}
    provided = next(
        (value for key, value in headers.items() if key.lower() == "x-origin-verify"),
        "",
    )
    if (
        len(expected) != 64
        or not isinstance(provided, str)
        or not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))
    ):
        return {"statusCode": 403, "headers": {"content-type": "text/plain"}, "body": "Forbidden"}
    return adapter(event, context)
