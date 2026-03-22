from PIL import Image, ImageDraw, ImageFont
from datetime import date
import io

FONT_REGULAR = "assets/fonts/EBGaramond-Regular.ttf"
FONT_ITALIC  = "assets/fonts/EBGaramond-Italic.ttf"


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


def fit_multiline_text(draw, text, font_path, max_width, start_size, min_size, spacing, max_lines=4):
    for size in range(start_size, min_size - 1, -2):
        font = ImageFont.truetype(font_path, size=size)
        wrapped = wrap_text(draw, text, font, max_width)
        line_count = wrapped.count("\n") + 1
        if line_count <= max_lines:
            return font, wrapped

    font = ImageFont.truetype(font_path, size=min_size)
    wrapped = wrap_text(draw, text, font, max_width)
    return font, wrapped


def draw_year_matrix(
    draw,
    year,
    day_of_year,
    x,
    y,
    box_width,
    box_height,
    theme="dark",
    cols=14,
):
    import calendar
    import math

    total_days = 366 if calendar.isleap(year) else 365
    rows = math.ceil(total_days / cols)

    if theme == "dark":
        filled = (230, 222, 208)   # warm ivory
        future = (74, 70, 66)      # warm dark gray
        today = (255, 255, 255)    # pure white
    else:
        filled = (58, 52, 46)
        future = (198, 190, 180)
        today = (20, 20, 20)

    pad_x = int(box_width * 0.02)
    pad_y = int(box_height * 0.02)

    usable_w = box_width - 2 * pad_x
    usable_h = box_height - 2 * pad_y

    step_x = usable_w / (cols - 1)
    step_y = usable_h / (rows - 1)

    # dots um pouco maiores
    dot = max(9, int(min(step_x, step_y) * 0.68))
    r = dot // 2

    origin_x = x + pad_x
    origin_y = y + pad_y

    for i in range(total_days):
        col = i % cols
        row = i // cols

        cx = int(origin_x + col * step_x)
        cy = int(origin_y + row * step_y)

        if i + 1 < day_of_year:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=filled)
        elif i + 1 == day_of_year:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=today)
        else:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=future)


def render_wallpaper(width, height, local_date: date, quote: dict, theme="dark") -> bytes:
    if theme == "dark":
        bg = (18, 18, 18)
        fg = (228, 220, 206)       # warm ivory text
        subtle = (148, 136, 122)   # warm taupe
    else:
        bg = (244, 240, 232)
        fg = (38, 34, 30)
        subtle = (120, 110, 100)

    image = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(image)

    margin_x = int(width * 0.08)

    top_safe = int(height * 0.28)
    bottom_safe = int(height * 0.12)

    content_top = top_safe
    content_bottom = height - bottom_safe
    content_h = content_bottom - content_top
    content_w = width - 2 * margin_x

    year_font = ImageFont.truetype(FONT_ITALIC, size=max(26, width // 40))
    author_font = ImageFont.truetype(FONT_ITALIC, size=max(20, width // 46))

    # Ano
    year_y = content_top + int(content_h * 0.01)
    draw.text((margin_x, year_y), str(local_date.year), font=year_font, fill=subtle)

    year_bbox = draw.textbbox((margin_x, year_y), str(local_date.year), font=year_font)
    year_bottom = year_bbox[3]

    # Grid principal maior
    matrix_top = year_bottom + int(height * 0.025)
    matrix_h = int(content_h * 0.56)

    draw_year_matrix(
        draw=draw,
        year=local_date.year,
        day_of_year=local_date.timetuple().tm_yday,
        x=margin_x,
        y=matrix_top,
        box_width=content_w,
        box_height=matrix_h,
        theme=theme,
        cols=14,
    )

    # Quote mais abaixo
    quote_top = matrix_top + matrix_h + int(height * 0.05)
    quote_w = int(content_w * 0.84)

    line_spacing = int(height * 0.004)

    quote_font, wrapped = fit_multiline_text(
        draw=draw,
        text=quote["text"],
        font_path=FONT_REGULAR,
        max_width=quote_w,
        start_size=max(26, width // 24),
        min_size=max(18, width // 34),
        spacing=line_spacing,
        max_lines=4,
    )

    draw.multiline_text(
        (margin_x, quote_top),
        wrapped,
        font=quote_font,
        fill=fg,
        spacing=line_spacing,
    )

    quote_bbox = draw.multiline_textbbox(
        (margin_x, quote_top),
        wrapped,
        font=quote_font,
        spacing=line_spacing,
    )

    author_y = quote_bbox[3] + int(height * 0.014)
    draw.text((margin_x, author_y), f"— {quote['author']}", font=author_font, fill=subtle)

    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()