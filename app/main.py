from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from zoneinfo import ZoneInfo
from datetime import datetime, date
from typing import Literal
from pathlib import Path
import os

from app.storage import get_blob_name, download_image_if_exists, upload_image
from app.quotes import fetch_quotes, choose_quote
from app.renderer import render_wallpaper

app = FastAPI()


def resolve_local_date(tz: str, date_override: str | None) -> date:
    try:
        zone = ZoneInfo(tz)
        return date.fromisoformat(date_override) if date_override else datetime.now(zone).date()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid timezone or date")

@app.get("/v1/wallpaper.png")
async def wallpaper(
    tz: str = Query(..., description="IANA timezone"),
    width: int = Query(..., ge=320, le=3000),
    height: int = Query(..., ge=480, le=4000),
    theme: Literal["dark", "light"] = Query("dark"),
    date_override: str | None = Query(None),
):
    local_date = resolve_local_date(tz, date_override)

    blob_name = get_blob_name(tz, local_date.isoformat(), width, height, theme)

    cached = download_image_if_exists(blob_name)
    if cached:
        return Response(
            content=cached,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=300"},
        )

    quotes = await fetch_quotes()
    chosen = choose_quote(quotes, local_date, tz)
    image_bytes = render_wallpaper(width, height, local_date, chosen, theme)

    upload_image(blob_name, image_bytes)

    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=300"},
    )


@app.get("/v1/local/wallpaper")
@app.post("/v1/local/wallpaper")
async def wallpaper_local(
    tz: str = Query(..., description="IANA timezone"),
    width: int = Query(1290, ge=320, le=3000),
    height: int = Query(2796, ge=480, le=4000),
    theme: Literal["dark", "light"] = Query("dark"),
    date_override: str | None = Query(None),
    output_dir: str = Query("output", description="Directory to save the generated image"),
):
    if os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        raise HTTPException(status_code=404)
    local_date = resolve_local_date(tz, date_override)

    quotes = await fetch_quotes()
    chosen = choose_quote(quotes, local_date, tz)
    image_bytes = render_wallpaper(width, height, local_date, chosen, theme)

    safe_tz = tz.replace("/", "_")
    file_name = f"wallpaper-{local_date.isoformat()}-{safe_tz}-{width}x{height}-{theme}.png"
    output_path = Path(output_dir) / file_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(image_bytes)

    return {
        "saved": True,
        "path": str(output_path.resolve()),
        "date": local_date.isoformat(),
        "timezone": tz,
        "width": width,
        "height": height,
        "theme": theme,
        "quote": chosen,
    }
