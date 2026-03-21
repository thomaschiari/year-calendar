from datetime import date
import hashlib
import httpx
import os

QUOTES_URL = os.getenv("ZEN_QUOTES_URL")

async def fetch_quotes() -> list[dict]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(QUOTES_URL)
        response.raise_for_status()
        data = response.json()

    quotes = []
    for item in data:
        text = item.get("q")
        author = item.get("a")
        if text and author:
            quotes.append({"text": text, "author": author})

    if not quotes:
        raise RuntimeError("No quotes returned by ZenQuotes")

    return quotes

def choose_quote(quotes: list[dict], local_date: date, tz: str) -> dict:
    seed = f"{local_date.isoformat()}|{tz}|zenquotes-v1"
    idx = int(hashlib.sha256(seed.encode()).hexdigest(), 16) % len(quotes)
    return quotes[idx]