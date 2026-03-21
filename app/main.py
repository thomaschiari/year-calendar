from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from zoneinfo import ZoneInfo
from datetime import datetime, date
from typing import Literal

from app.storage import get_blob_name, download_image_if_exists, upload_image
from app.quotes import fetch_quotes, choose_quote
from app.renderer import render_wallpaper

app = FastAPI()

@app.get("/v1/wallpaper.png")
async def wallpaper(
    tz: str = Query(..., description="IANA timezone"),
    width: int = Query(..., ge=320, le=3000),
    height: int = Query(..., ge=480, le=4000),
    theme: Literal["dark", "light"] = Query("dark"),
    date_override: str | None = Query(None),
):
    try:
        local_date = date.fromisoformat(date_override) if date_override else datetime.now(ZoneInfo(tz)).date()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid timezone or date")

    blob_name = get_blob_name(tz, local_date.isoformat(), width, height, theme)

    cached = download_image_if_exists(blob_name)
    if cached:
        return Response(
            content=cached,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    quotes = await fetch_quotes()
    chosen = choose_quote(quotes, local_date, tz)
    image_bytes = render_wallpaper(width, height, local_date, chosen, theme)

    upload_image(blob_name, image_bytes)

    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=86400"},
    )