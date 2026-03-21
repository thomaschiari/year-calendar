from PIL import Image, ImageDraw, ImageFont
from datetime import date
import calendar
import io

FONT_REGULAR = "assets/fonts/EBGaramond-Regular.ttf"
FONT_ITALIC = "assets/fonts/EBGaramond-Italic.ttf"

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, current = [], []

    for word in words:
        test = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]

    if current:
        lines.append(" ".join(current))

    return "\n".join(lines)

def draw_year_calendar(draw, year, day_of_year, x, y, dot=10, gap=9):
    total_days = 366 if calendar.isleap(year) else 365
    cols = 7

    for i in range(total_days):
        row = i // cols
        col = i % cols
        left = x + col * (dot + gap)
        top = y + row * (dot + gap)
        box = [left, top, left + dot, top + dot]

        if i < day_of_year:
            draw.ellipse(box, fill=(235, 230, 220))
        else:
            draw.ellipse(box, outline=(85, 85, 85), width=1)

def render_wallpaper(width, height, local_date: date, quote: dict, theme="dark") -> bytes:
    bg = (18, 18, 18) if theme == "dark" else (244, 240, 232)
    fg = (238, 233, 226) if theme == "dark" else (30, 30, 30)
    subtle = (140, 135, 128) if theme == "dark" else (120, 110, 100)

    image = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(image)

    margin = int(width * 0.08)

    title_font = ImageFont.truetype(FONT_ITALIC, size=max(36, width // 24))
    quote_font = ImageFont.truetype(FONT_REGULAR, size=max(32, width // 17))
    author_font = ImageFont.truetype(FONT_ITALIC, size=max(24, width // 34))

    draw.text((margin, margin), str(local_date.year), font=title_font, fill=subtle)

    draw_year_calendar(
        draw,
        year=local_date.year,
        day_of_year=local_date.timetuple().tm_yday,
        x=margin,
        y=margin + 100,
        dot=max(8, width // 120),
        gap=max(7, width // 130),
    )

    quote_y = int(height * 0.58)
    quote_w = width - 2 * margin
    wrapped = wrap_text(draw, quote["text"], quote_font, quote_w)

    draw.multiline_text((margin, quote_y), wrapped, font=quote_font, fill=fg, spacing=10)

    bbox = draw.multiline_textbbox((margin, quote_y), wrapped, font=quote_font, spacing=10)
    draw.text((margin, bbox[3] + 28), f"— {quote['author']}", font=author_font, fill=subtle)

    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()