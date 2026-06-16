import io
import random

from django.conf import settings
from django.core.paginator import Paginator
from PIL import Image, ImageDraw, ImageFont


COLOR_BLUE = '#4A90D9'
COLOR_PURPLE = '#7B68EE'
COLOR_GREEN = '#48C774'
COLOR_RED = '#FF6B6B'
COLOR_ORANGE = '#FFA500'
COLOR_TEAL = '#20B2AA'
COLOR_ORCHID = '#DA70D6'
COLOR_CADET_BLUE = '#5F9EA0'

AVATAR_COLORS = [
    COLOR_BLUE,
    COLOR_PURPLE,
    COLOR_GREEN,
    COLOR_RED,
    COLOR_ORANGE,
    COLOR_TEAL,
    COLOR_ORCHID,
    COLOR_CADET_BLUE,
]

DEFAULT_PAGINATE_BY = 12


def paginate(request, queryset, per_page=None):
    """Универсальная функция пагинации."""
    per_page = per_page or getattr(settings, 'PAGINATE_BY', DEFAULT_PAGINATE_BY)
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)

AVATAR_WIDTH = 100
AVATAR_HEIGHT = 100
AVATAR_SIZE = (AVATAR_WIDTH, AVATAR_HEIGHT)
AVATAR_FONT_SIZE = 50
AVATAR_FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
AVATAR_TEXT_COLOR = 'white'
AVATAR_FORMAT = 'PNG'


def generate_avatar(letter):
    """Генерирует аватар с буквой на цветном фоне."""
    color = random.choice(AVATAR_COLORS)
    img = Image.new('RGB', AVATAR_SIZE, color=color)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(AVATAR_FONT_PATH, AVATAR_FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), letter, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (AVATAR_WIDTH - text_w) / 2 - bbox[0]
    y = (AVATAR_HEIGHT - text_h) / 2 - bbox[1]
    draw.text((x, y), letter, fill=AVATAR_TEXT_COLOR, font=font)
    output = io.BytesIO()
    img.save(output, format=AVATAR_FORMAT)
    output.seek(0)
    return output